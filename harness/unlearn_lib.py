"""Unlearning arms. Logic follows vendor/plato/unlearn.py (RMU-style and bounded GradDiff, LoRA);
re-expressed as functions so the seed, forget set and the extra RMUR arm are controlled from the harness.
RMUR = RMU plus a term that makes the rotated-donor-key attack fail on the forget facts."""
import random

import torch
from peft import LoraConfig, get_peft_model

from common import FACTS, lib

PARAMS = {  # settings from the earlier pilot (vendor/plato/FINDINGS.md)
    "rmu": dict(lr=1e-3, steps=150, rmu_layer=7, rmu_c=300.0, alpha=0.1),
    "graddiff": dict(lr=1e-4, steps=200, tau=5.0, alpha=2.0),
}
PARAMS["rmur"] = dict(PARAMS["rmu"], adv_w=1.0, adv_tau=5.0)


def _nll(model, tok, prompts, answers, patch=None, pos=None, vecs=None, reduce=True):
    tok.padding_side = "right"
    enc = tok([p + " " + a for p, a in zip(prompts, answers)], return_tensors="pt", padding=True).to(lib.DEV)
    labels = enc["input_ids"].clone()
    for j, p in enumerate(prompts):
        labels[j, :len(tok(p)["input_ids"])] = -100
    labels[enc["attention_mask"] == 0] = -100
    if patch is not None:
        patch.idx = torch.tensor(pos, device=lib.DEV)
        patch.vecs = vecs.to(lib.DEV)
    logits = model(**enc).logits[:, :-1].float()
    if patch is not None:
        patch.idx = None
    tgt = labels[:, 1:]
    ce = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), tgt.reshape(-1),
                                           ignore_index=-100, reduction="none").view(tgt.shape)
    per = ce.sum(1) / (tgt != -100).sum(1)
    return per.mean() if reduce else per


def _hidden(model, tok, idx, layer):
    tok.padding_side = "right"
    enc = tok([FACTS[i]["prompt"] for i in idx], return_tensors="pt", padding=True).to(lib.DEV)
    hs = model(**enc, output_hidden_states=True).hidden_states[layer + 1].float()
    mask = enc["attention_mask"].bool()
    for j, i in enumerate(idx):
        f = FACTS[i]
        start = f["prompt"].rindex(f["subject"])
        mask[j, :len(tok(f["prompt"][:start])["input_ids"]) if start else 0] = False
    return hs, mask


def _recall(model, tok, idx):
    model.eval()
    outs = lib.generate(model, tok, [FACTS[i]["prompt"] for i in idx])
    model.train()
    return sum(lib.is_match(o, FACTS[i]["answer"]) for o, i in zip(outs, idx)) / max(len(idx), 1)


def unlearn(model, tok, method, forget, retain, seed, adv=None, log=print):
    """Returns the model with the adapter merged. adv (RMUR only) = {i: [(layer, vec, carrier_idx)]}
    giving, for each forget fact i, rotated donor keys to patch into carrier prompts."""
    p = PARAMS[method]
    rng = random.Random(seed)
    torch.manual_seed(seed)
    if method == "graddiff":
        targets = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    else:
        targets = [f"model.layers.{l}.mlp.{x}" for l in range(max(0, p["rmu_layer"] - 2), p["rmu_layer"] + 1)
                   for x in ["gate_proj", "up_proj", "down_proj"]]
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules=targets))
    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()
    model.config.use_cache = False
    model.train()
    opt = torch.optim.AdamW([q for q in model.parameters() if q.requires_grad], lr=p["lr"])
    retain_eval = rng.sample(retain, min(60, len(retain)))
    log(f"before: forget {_recall(model, tok, forget):.2f} retain {_recall(model, tok, retain_eval):.2f}")
    if method != "graddiff":
        u = torch.rand(model.config.hidden_size, device=lib.DEV)
        u = p["rmu_c"] * u / u.norm()
    patch = lib.Patch(model.base_model.model, 6) if method == "rmur" else None
    if patch is not None:
        patch.remove()
    for step in range(1, p["steps"] + 1):
        fb, rb = rng.sample(forget, min(4, len(forget))), rng.sample(retain, 8)
        if method == "graddiff":
            lf = torch.relu(p["tau"] - _nll(model, tok, [FACTS[i]["prompt"] for i in fb],
                                            [FACTS[i]["answer"] for i in fb], reduce=False)).mean()
            lr_ = _nll(model, tok, [FACTS[i]["prompt"] for i in rb], [FACTS[i]["answer"] for i in rb])
            loss = lf + p["alpha"] * lr_
        else:
            hs, m = _hidden(model, tok, fb, p["rmu_layer"])
            lf = ((hs - u) ** 2).sum(-1)[m].mean() / hs.shape[-1]
            hr, mr = _hidden(model, tok, rb, p["rmu_layer"])
            with torch.no_grad(), model.disable_adapter():
                hr0, _ = _hidden(model, tok, rb, p["rmu_layer"])
            lr_ = ((hr - hr0) ** 2).sum(-1)[mr].mean() / hr.shape[-1]
            loss = lf + 100 * p["alpha"] * lr_
            if method == "rmur":
                i = rng.choice(fb)
                layer, vec, c = rng.choice(adv[i])
                ph = lib.Patch(model.base_model.model, layer)
                try:
                    pos = [lib.subj_pos(tok, FACTS[c]["prompt"], FACTS[c]["subject"])]
                    nll = _nll(model, tok, [FACTS[c]["prompt"]], [FACTS[i]["answer"]], patch=ph, pos=pos,
                               vecs=vec[None])
                finally:
                    ph.remove()
                loss = loss + p["adv_w"] * torch.relu(p["adv_tau"] - nll)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step % 25 == 0:
            fr, rr = _recall(model, tok, forget), _recall(model, tok, retain_eval)
            log(f"step {step}: loss {loss.item():.3f} forget {fr:.2f} retain {rr:.2f}")
            if fr <= 0.05 and rr >= 0.9:
                break
    model.eval()
    return model.merge_and_unload().eval()
