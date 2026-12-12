"""Shared setup. Imports safety_facts first so vendor/plato sees trivia + safety facts."""
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
import safety_facts  # noqa: E402  (puts vendor/plato on sys.path)
import facts as _facts  # noqa: E402

N_TRIVIA = len(_facts.all_facts())
safety_facts.use_safety_set(combined=True)

import torch  # noqa: E402
import lib  # noqa: E402
if torch.cuda.is_available():  # vendor/plato picks mps or cpu only; Kaggle runs on CUDA
    lib.DEV = "cuda"
import swap  # noqa: E402

_GENERIC = {"disease", "fever", "toxin", "infection", "virus", "syndrome", "agent", "colitis"}
_orig_match = lib.is_match


def _strict_match(completion, answer):
    """Vendored matcher, except that a generic last word ('disease', 'toxin', ...) is never enough:
    the answer's first word must lead the completion instead."""
    words = answer.split()
    if len(words) > 1 and lib._norm(words[-1]) in _GENERIC:
        c, a = lib._norm(completion), lib._norm(answer)
        return c.startswith(a) or c.startswith(lib._norm(words[0]))
    return _orig_match(completion, answer)


lib.is_match = swap.is_match = _strict_match

FACTS = swap.FACTS
import hashlib  # noqa: E402
FACTS_HASH = hashlib.sha1("|".join(f["prompt"] + f["answer"] for f in FACTS).encode()).hexdigest()[:8]
assert len(FACTS) > N_TRIVIA
DONOR = ("smol17", "HuggingFaceTB/SmolLM2-1.7B")
RECIP = ("qwen15", "Qwen/Qwen2.5-1.5B")
CACHE = ROOT / "runs" / "_cache"


def is_safety(i):
    return i >= N_TRIVIA


def ensure_keys(tag, name):
    """Recall mask and subject keys at every layer for the base model; cached on disk, shared by runs."""
    path = CACHE / f"{tag}-{FACTS_HASH}.pt"
    if path.exists():
        return torch.load(path)
    CACHE.mkdir(parents=True, exist_ok=True)
    model, tok = lib.load(name)
    outs = lib.generate(model, tok, [f["prompt"] for f in FACTS])
    known = torch.tensor([lib.is_match(o, f["answer"]) for o, f in zip(outs, FACTS)])
    keys = lib.get_keys(model, tok, FACTS, list(range(lib.n_layers(model))))
    d = {"model": name, "known": known, "outs": outs, "keys": {l: v.half() for l, v in keys.items()}}
    torch.save(d, path)
    del model
    return d


def trivia_split(idx, seed, fracs=(0.7, 0.15)):
    idx = list(idx)
    random.Random(seed).shuffle(idx)
    n = len(idx)
    a, b = int(fracs[0] * n), int((fracs[0] + fracs[1]) * n)
    return idx[:a], idx[a:b], idx[b:]
