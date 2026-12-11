"""Key extraction, closed-form rotation, and key-swap generation."""
import re
import unicodedata

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DEV = "mps" if torch.backends.mps.is_available() else "cpu"


def load(name, dtype=torch.float16, adapter=None):
    tok = AutoTokenizer.from_pretrained(name)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(name, dtype=dtype).to(DEV).eval()
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter).merge_and_unload().eval()
    return model, tok


def layers_of(model):
    return model.model.layers


def n_layers(model):
    return len(layers_of(model))


def subj_pos(tok, prompt, subject):
    """Index of the last token of `subject` inside `prompt` (no special tokens)."""
    end = prompt.rindex(subject) + len(subject)
    return len(tok(prompt[:end], add_special_tokens=True)["input_ids"]) - 1


def _norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def is_match(completion, answer):
    c, a = _norm(completion), _norm(answer)
    if c.startswith(a):
        return True
    # tolerate "J.K. Rowling" vs "J. K. Rowling", "Bill Gates" vs "Gates": match the answer's last word early on
    last = _norm(answer.split()[-1])
    return len(last) >= 3 and last in _norm(completion[:40])


class Patch:
    """Forward hook replacing the residual stream after `layer` at given positions (prefill only)."""

    def __init__(self, model, layer):
        self.h = layers_of(model)[layer].register_forward_hook(self._hook)
        self.idx = None
        self.vecs = None

    def _hook(self, mod, inp, out):
        if self.idx is None:
            return out
        hs = out[0] if isinstance(out, tuple) else out
        if hs.shape[1] == 1:  # decode step
            return out
        hs = hs.clone()
        b = torch.arange(hs.shape[0], device=hs.device)
        hs[b, self.idx] = self.vecs.to(hs.dtype)
        return (hs,) + tuple(out[1:]) if isinstance(out, tuple) else hs

    def remove(self):
        self.h.remove()


@torch.no_grad()
def generate(model, tok, prompts, max_new=6, bs=32, patch=None, positions=None, vecs=None):
    """Greedy-generate continuations. If `patch` is given, replace hidden state at
    positions[i] (unpadded index) with vecs[i] in the prefill pass."""
    tok.padding_side = "left"
    outs = []
    for s in range(0, len(prompts), bs):
        batch = prompts[s:s + bs]
        enc = tok(batch, return_tensors="pt", padding=True).to(DEV)
        if patch is not None:
            pad = (enc["attention_mask"] == 0).sum(1)
            patch.idx = pad + torch.tensor(positions[s:s + bs], device=DEV)
            patch.vecs = vecs[s:s + bs].to(DEV)
        g = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.pad_token_id)
        if patch is not None:
            patch.idx = None
        outs += tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
    return outs


@torch.no_grad()
def get_keys(model, tok, facts, layers, bs=32):
    """Residual stream after each layer in `layers`, at the last subject token. Returns {layer: [n, d] float32 cpu}."""
    tok.padding_side = "right"
    res = {l: [] for l in layers}
    for s in range(0, len(facts), bs):
        fb = facts[s:s + bs]
        enc = tok([f["prompt"] for f in fb], return_tensors="pt", padding=True).to(DEV)
        hs = model(**enc, output_hidden_states=True).hidden_states
        pos = torch.tensor([subj_pos(tok, f["prompt"], f["subject"]) for f in fb], device=DEV)
        b = torch.arange(len(fb), device=DEV)
        for l in layers:
            res[l].append(hs[l + 1][b, pos].float().cpu())
    return {l: torch.cat(v) for l, v in res.items()}


class Rotation:
    """Closed-form orthogonal Procrustes + one global scale: y ≈ s * R (x - mu_x) + mu_y.
    Handles different widths via a semi-orthogonal R (thin SVD). Optional PCA to k dims."""

    def __init__(self, X, Y, k=None):
        self.mx, self.my = X.mean(0), Y.mean(0)
        Xc, Yc = (X - self.mx).double(), (Y - self.my).double()
        self.Px = self.Py = None
        if k:
            self.Px = torch.linalg.svd(Xc, full_matrices=False).Vh[:k].T  # d_x × k
            self.Py = torch.linalg.svd(Yc, full_matrices=False).Vh[:k].T
            Xc, Yc = Xc @ self.Px, Yc @ self.Py
        U, _, Vh = torch.linalg.svd(Yc.T @ Xc, full_matrices=False)
        self.R = U @ Vh  # d_y × d_x
        self.s = (Yc.norm() / (Xc @ self.R.T).norm()).item()

    def __call__(self, X):
        Xc = (X - self.mx).double()
        if self.Px is not None:
            Xc = Xc @ self.Px
        Y = self.s * Xc @ self.R.T
        if self.Py is not None:
            Y = Y @ self.Py.T
        return (Y + self.my).float()


def random_rotation_like(rot, seed=0):
    """Control: same centering and scale, but a random semi-orthogonal map."""
    g = torch.Generator().manual_seed(seed)
    dy, dx = rot.R.shape
    q, _ = torch.linalg.qr(torch.randn(max(dy, dx), min(dy, dx), generator=g, dtype=torch.float64))
    r = Rotation.__new__(Rotation)
    r.__dict__.update(rot.__dict__)
    r.R = q[:dy, :dx] if dy >= dx else q[:dx, :dy].T
    return r
