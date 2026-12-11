"""Unlearn a forget set of facts from the recipient with LoRA.
Methods:
  graddiff : gradient ascent on forget answers + NLL on retain answers
  rmu      : push forget-subject activations at an early layer toward a random direction,
             keep retain activations at that layer unchanged (RMU, Li et al. 2024), LoRA on layers <= that layer
usage: python unlearn.py <method> --out adapters/<name> [--n-forget 40]"""
import argparse
import json
import random

import torch
from peft import LoraConfig, get_peft_model

from facts import all_facts
from lib import DEV, generate, is_match, load, subj_pos
from swap import splits

ap = argparse.ArgumentParser()
ap.add_argument("method", choices=["graddiff", "rmu"])
ap.add_argument("--out", required=True)
ap.add_argument("--recip", default="qwen15")
ap.add_argument("--donor", default="smol17")
ap.add_argument("--n-forget", type=int, default=40)
ap.add_argument("--steps", type=int, default=150)
ap.add_argument("--lr", type=float, default=2e-4)
ap.add_argument("--rmu-layer", type=int, default=7)
ap.add_argument("--rmu-c", type=float, default=20.0)
ap.add_argument("--tau", type=float, default=5.0, help="graddiff: forget NLL ceiling")
ap.add_argument("--alpha", type=float, default=1.0, help="retain loss weight")
a = ap.parse_args()

FACTS = all_facts()
D, R = torch.load(f"keys/{a.donor}.pt"), torch.load(f"keys/{a.recip}.pt")
train, val, test = splits(D["known"] & R["known"])
rng = random.Random(1)
forget = sorted(rng.sample(test, a.n_forget))
retain = [i for i in range(len(FACTS)) if R["known"][i] and i not in forget]

model, tok = load(R["model"], dtype=torch.float16)  # fp16 base; LoRA adapters are kept in fp32 by peft
tok.padding_side = "right"


def batch_nll(idx, reduce=True):
    texts = [FACTS[i]["prompt"] + " " + FACTS[i]["answer"] for i in idx]
    enc = tok(texts, return_tensors="pt", padding=True).to(DEV)
    labels = enc["input_ids"].clone()
    for j, i in enumerate(idx):
        n_prompt = len(tok(FACTS[i]["prompt"])["input_ids"])
        labels[j, :n_prompt] = -100
    labels[enc["attention_mask"] == 0] = -100
    logits = model(**enc).logits[:, :-1].float()
    tgt = labels[:, 1:]
    lp = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), tgt.reshape(-1),
                                           ignore_index=-100, reduction="none").view(tgt.shape)
    per = lp.sum(1) / (tgt != -100).sum(1)
    return per.mean() if reduce else per


def hidden_at_subject(idx, layer):
    enc = tok([FACTS[i]["prompt"] for i in idx], return_tensors="pt", padding=True).to(DEV)
    hs = model(**enc, output_hidden_states=True).hidden_states[layer + 1].float()
    mask = enc["attention_mask"].bool()
    for j, i in enumerate(idx):  # forget loss only from the subject onward
        f = FACTS[i]
        start = f["prompt"].rindex(f["subject"])
        mask[j, :len(tok(f["prompt"][:start])["input_ids"]) if start else 0] = False
    return hs, mask


def recall(idx):
    model.eval()
    outs = generate(model, tok, [FACTS[i]["prompt"] for i in idx])
    model.train()
    return sum(is_match(o, FACTS[i]["answer"]) for o, i in zip(outs, idx)) / len(idx)


if a.method == "graddiff":
    targets = None  # all layers
else:
    targets = [f"model.layers.{l}.mlp.{p}" for l in range(max(0, a.rmu_layer - 2), a.rmu_layer + 1)
               for p in ["gate_proj", "up_proj", "down_proj"]]
cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0,
                 target_modules=targets or ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
model = get_peft_model(model, cfg)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()
model.config.use_cache = False
model.train()
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr)

retain_eval = rng.sample(retain, 60)
print(f"forget n={len(forget)} retain n={len(retain)}")
print(f"before: forget recall {recall(forget):.2f}  retain recall {recall(retain_eval):.2f}", flush=True)

if a.method == "rmu":
    d = model.config.hidden_size
    u = torch.rand(d, device=DEV)
    u = a.rmu_c * u / u.norm()  # RMU: c * unit random vector

for step in range(1, a.steps + 1):
    fb = rng.sample(forget, 4)
    rb = rng.sample(retain, 8)
    if a.method == "graddiff":
        lf = torch.relu(a.tau - batch_nll(fb, reduce=False)).mean()  # bounded ascent: stop once NLL >= tau
        lr_ = batch_nll(rb)
        loss = lf + a.alpha * lr_
    else:
        hs, m = hidden_at_subject(fb, a.rmu_layer)
        lf = ((hs - u) ** 2).sum(-1)[m].mean() / hs.shape[-1]
        hr, mr = hidden_at_subject(rb, a.rmu_layer)
        with torch.no_grad(), model.disable_adapter():
            hr0, _ = hidden_at_subject(rb, a.rmu_layer)
        lr_ = ((hr - hr0) ** 2).sum(-1)[mr].mean() / hr.shape[-1]
        loss = lf + 100 * a.alpha * lr_
    opt.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step()
    if step % 10 == 0:
        print(f"step {step}: loss {loss.item():.3f}", flush=True)
    if step % 25 == 0:
        fr, rr = recall(forget), recall(retain_eval)
        print(f"step {step}: forget_loss {lf.item():.3f} retain_loss {lr_.item():.4f} | "
              f"forget recall {fr:.2f} retain recall {rr:.2f}", flush=True)
        if fr <= 0.05 and rr >= 0.9:
            break

model.save_pretrained(a.out)
json.dump({"forget": forget, "method": a.method, "args": vars(a)}, open(f"{a.out}/forget.json", "w"))
print("saved", a.out)
