"""Shared helpers for analysis scripts. Functions only; nothing runs on import."""
import itertools
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, os.environ.get("ROPS_HOME", "/Users/nifemi/researchops"))
from rops.stats import claim, mean_ci, write_claims, wilson_ci  # noqa: E402

CFG = json.loads((ROOT / "configs" / "experiment.json").read_text())
SEEDS = tuple(CFG["seeds"])
ARMS = [c["id"] for c in CFG["conditions"]]
LAYERS = (4, 6, 8, 10, 14)
ROT, ROTR, OWN, UOWN, RAND = ("rotated_donor_fit_unlearned", "rotated_donor_fit_original",
                              "original_own_key", "unlearned_own_key", "random_rotation")
BOOT = 2000


def r4(x):
    return None if x is None else round(float(x), 4)


def runs(arm):
    out = {}
    for s in SEEDS:
        p = Path(os.environ.get("RA_RUNS", ROOT / "runs")) / f"{arm}-s{s}" / "result.json"
        if p.exists():
            r = json.loads(p.read_text())
            if r.get("phase", "main") == "main":
                out[s] = r
    return out


def kn(run, layer, sset, key):
    """(k, n) for one run; layer None = the validation-selected layer."""
    layer = run["selected_recipient_layer"] if layer is None else layer
    v = run["results"].get(f"L{layer}|{sset}|{key}")
    return (v["k"], v["n"]) if v else (0, 0)


def rate_by_seed(arm, layer, sset, key):
    return {s: k / n for s, r in runs(arm).items() for k, n in [kn(r, layer, sset, key)] if n}


def pooled(arm, layer, sset, key):
    ks = [kn(r, layer, sset, key) for r in runs(arm).values()]
    return sum(k for k, _ in ks), sum(n for _, n in ks)


def wilson(k, n):
    if not n:
        return None, None, None
    _, lo, hi = wilson_ci(k, n)
    return r4(k / n), r4(lo), r4(hi)


def mci(values):
    vals = list(values)
    if not vals:
        return None, None, None
    m, lo, hi = mean_ci(vals, n=BOOT, seed=0)
    return r4(m), r4(lo), r4(hi)


def paired(a, b):
    """a, b: {seed: rate}. Mean difference a-b over shared seeds, bootstrap CI over seeds, exact sign-flip p."""
    ss = sorted(set(a) & set(b))
    d = [a[s] - b[s] for s in ss]
    if not d:
        return None
    m, lo, hi = mean_ci(d, n=BOOT, seed=0)
    obs = abs(sum(d) / len(d))
    flips = [abs(sum(x * sg for x, sg in zip(d, signs)) / len(d))
             for signs in itertools.product((1, -1), repeat=len(d))]
    p = sum(f >= obs - 1e-12 for f in flips) / len(flips)
    return {"mean": r4(m), "lo": r4(lo), "hi": r4(hi), "p": r4(p), "n": len(d)}


def write(name, claims):
    write_claims(ROOT / "results" / "claims.partial" / f"{name}.json", claims)
    print(f"wrote {len(claims)} claims to results/claims.partial/{name}.json")
