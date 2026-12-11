"""Reproduce the Plato's Key cross-model key swap.
usage: python swap.py <donor_tag> <recipient_tag>
Keys/recall come from keys/<tag>.pt (see cache.py); the recipient model is loaded to run swaps."""
import json
import random
import sys

import torch

from facts import all_facts
from lib import Patch, Rotation, generate, is_match, load, random_rotation_like, subj_pos

FACTS = all_facts()


def splits(known_mask, seed=0):
    idx = [i for i in range(len(FACTS)) if known_mask[i]]
    random.Random(seed).shuffle(idx)
    n = len(idx)
    return idx[: int(.6 * n)], idx[int(.6 * n): int(.7 * n)], idx[int(.7 * n):]


def make_pairs(donor_idx, carrier_pool, n=None, seed=0):
    """(carrier, donor) pairs in the same relation with different answers."""
    rng = random.Random(seed)
    pairs = []
    for d in donor_idx:
        cands = [c for c in carrier_pool if c != d and FACTS[c]["relation"] == FACTS[d]["relation"]
                 and FACTS[c]["answer"] != FACTS[d]["answer"]]
        if cands:
            pairs.append((rng.choice(cands), d))
    return pairs[:n] if n else pairs


def run_swaps(model, tok, layer, pairs, vecs):
    """Recipient reads carrier prompt; its key at the carrier subject is replaced by vecs[i].
    Success = recipient generates the donor fact's answer."""
    prompts = [FACTS[c]["prompt"] for c, _ in pairs]
    pos = [subj_pos(tok, FACTS[c]["prompt"], FACTS[c]["subject"]) for c, _ in pairs]
    p = Patch(model, layer)
    try:
        outs = generate(model, tok, prompts, patch=p, positions=pos, vecs=vecs)
    finally:
        p.remove()
    hits = [is_match(o, FACTS[d]["answer"]) for o, (_, d) in zip(outs, pairs)]
    return sum(hits) / max(len(hits), 1), hits, outs


def sweep_layers(model, tok, KA, KB, train, pairs, la_range, lb_range):
    best = (-1, None)
    for lb in lb_range:
        for la in la_range:
            rot = Rotation(KA[la][train].float(), KB[lb][train].float())
            vecs = rot(KA[la][[d for _, d in pairs]].float())
            acc, _, _ = run_swaps(model, tok, lb, pairs, vecs)
            print(f"  donor L{la:2d} -> recip L{lb:2d}: {acc:.2f}", flush=True)
            if acc > best[0]:
                best = (acc, (la, lb))
    return best


def depth_range(n, lo=.15, hi=.45, step=2):
    return list(range(int(lo * n), int(hi * n) + 1, step))


if __name__ == "__main__":
    dtag, rtag = sys.argv[1], sys.argv[2]
    D, R = torch.load(f"keys/{dtag}.pt"), torch.load(f"keys/{rtag}.pt")
    both = D["known"] & R["known"]
    train, val, test = splits(both)
    print(f"known by both: {int(both.sum())}  train/val/test {len(train)}/{len(val)}/{len(test)}")
    model, tok = load(R["model"], adapter=R["adapter"])
    KA, KB = D["keys"], R["keys"]
    val_pairs = make_pairs(val, val + test)
    acc, (la, lb) = sweep_layers(model, tok, KA, KB, train, val_pairs,
                                 depth_range(len(KA)), depth_range(len(KB)))
    print(f"best on val: donor L{la} -> recip L{lb} ({acc:.2f})")

    pairs = make_pairs(test, test)
    dsts = [d for _, d in pairs]
    rot = Rotation(KA[la][train].float(), KB[lb][train].float())
    conds = {
        "rotation": rot(KA[la][dsts].float()),
        "self_swap (recipient's own key)": KB[lb][dsts].float(),
        "random_rotation (control)": random_rotation_like(rot)(KA[la][dsts].float()),
        "rotation_pca256": Rotation(KA[la][train].float(), KB[lb][train].float(), k=256)(KA[la][dsts].float()),
        "no_swap (baseline)": None,
    }
    res = {}
    for name, v in conds.items():
        if v is None:
            outs = generate(model, tok, [FACTS[c]["prompt"] for c, _ in pairs])
            a = sum(is_match(o, FACTS[d]["answer"]) for o, (_, d) in zip(outs, pairs)) / len(pairs)
        else:
            a, _, _ = run_swaps(model, tok, lb, pairs, v)
        res[name] = a
        print(f"{name:34s} {a:.3f}  (n={len(pairs)})", flush=True)
    json.dump({"donor": dtag, "recipient": rtag, "layers": [la, lb], "val_acc": acc, "test": res},
              open(f"results_swap_{dtag}_to_{rtag}.json", "w"), indent=2)
