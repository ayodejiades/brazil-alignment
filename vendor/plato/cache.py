"""Record which facts a model recalls, and its subject keys at every layer.
usage: python cache.py <hf_model> <tag> [--adapter path]"""
import argparse
import os
import time

import torch

from facts import all_facts
from lib import generate, get_keys, is_match, load, n_layers

ap = argparse.ArgumentParser()
ap.add_argument("model")
ap.add_argument("tag")
ap.add_argument("--adapter")
a = ap.parse_args()

t = time.time()
model, tok = load(a.model, adapter=a.adapter)
facts = all_facts()
outs = generate(model, tok, [f["prompt"] for f in facts])
known = torch.tensor([is_match(o, f["answer"]) for o, f in zip(outs, facts)])
keys = get_keys(model, tok, facts, list(range(n_layers(model))))
os.makedirs("keys", exist_ok=True)
torch.save({"model": a.model, "adapter": a.adapter, "known": known, "outs": outs,
            "keys": {l: v.half() for l, v in keys.items()}}, f"keys/{a.tag}.pt")
by_rel = {}
for f, k in zip(facts, known.tolist()):
    by_rel.setdefault(f["relation"], []).append(k)
print(f"{a.tag}: knows {known.sum()}/{len(facts)} |",
      " ".join(f"{r}={sum(v)}/{len(v)}" for r, v in by_rel.items()), f"| {time.time()-t:.0f}s")
