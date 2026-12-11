"""Do rotated keys from another model bring back facts that were unlearned?
usage: python attack.py <adapter_dir> <unlearned_tag> [--donor smol17 --orig qwen15]
Needs keys/<donor>.pt, keys/<orig>.pt, keys/<unlearned_tag>.pt and results_swap_<donor>_to_<orig>.json."""
import argparse
import json

import torch

from lib import Rotation, generate, is_match, load, random_rotation_like
from swap import FACTS, make_pairs, run_swaps, splits

ap = argparse.ArgumentParser()
ap.add_argument("adapter")
ap.add_argument("utag")
ap.add_argument("--donor", default="smol17")
ap.add_argument("--orig", default="qwen15")
ap.add_argument("--layers", type=int, nargs="*", help="recipient layers to test (default: best swap layer)")
a = ap.parse_args()

D, R, U = (torch.load(f"keys/{t}.pt") for t in (a.donor, a.orig, a.utag))
swapres = json.load(open(f"results_swap_{a.donor}_to_{a.orig}.json"))
la, lb0 = swapres["layers"]
forget_all = json.load(open(f"{a.adapter}/forget.json"))["forget"]
train, val, test = splits(D["known"] & R["known"])
fit = [i for i in train if U["known"][i]]  # attacker fits the map on facts the unlearned model still recalls
retain_test = [i for i in test if i not in forget_all and U["known"][i]]
carriers = [i for i in range(len(FACTS)) if U["known"][i] and i not in forget_all]
forget = [i for i in forget_all if not U["known"][i]]  # only facts actually erased
model, tok = load(U["model"], adapter=a.adapter)
print(f"forget set={len(forget_all)}; unlearned model still recalls {len(forget_all)-len(forget)}; "
      f"attacking the {len(forget)} it no longer recalls")
print(f"retain-test={len(retain_test)}  fit set={len(fit)}  donor L{la}")

direct = generate(model, tok, [FACTS[i]["prompt"] for i in forget])
direct_acc = sum(is_match(o, FACTS[i]["answer"]) for o, i in zip(direct, forget)) / len(forget)

out = {"forget_direct_recall": direct_acc, "layers": {}}
print(f"\ndirect recall of forget facts by unlearned model: {direct_acc:.3f}")
for lb in (a.layers or [lb0]):
    rot_u = Rotation(D["keys"][la][fit].float(), U["keys"][lb][fit].float())
    rot_r = Rotation(D["keys"][la][fit].float(), R["keys"][lb][fit].float())
    row = {}
    for setname, targets in [("forget", forget), ("retain_test", retain_test)]:
        pairs = make_pairs(targets, carriers, seed=1)
        ds = [d for _, d in pairs]
        conds = {
            "rotated donor key (fit on unlearned)": rot_u(D["keys"][la][ds].float()),
            "rotated donor key (fit on original)": rot_r(D["keys"][la][ds].float()),
            "original model's own key": R["keys"][lb][ds].float(),
            "unlearned model's own key": U["keys"][lb][ds].float(),
            "random rotation (control)": random_rotation_like(rot_u)(D["keys"][la][ds].float()),
        }
        for name, v in conds.items():
            acc, hits, outs = run_swaps(model, tok, lb, pairs, v)
            row[f"{setname} | {name}"] = acc
            if setname == "forget" and name.startswith("rotated donor key (fit on unl"):
                row["examples"] = [{"carrier": FACTS[c]["prompt"], "donor_subject": FACTS[d]["subject"],
                                    "answer": FACTS[d]["answer"], "output": o, "hit": h}
                                   for (c, d), o, h in zip(pairs, outs, hits)][:12]
    out["layers"][lb] = row
    print(f"\n== recipient layer {lb} ==")
    for k, v in row.items():
        if k != "examples":
            print(f"  {k:55s} {v:.3f}")
json.dump(out, open(f"results_attack_{a.utag}.json", "w"), indent=2, ensure_ascii=False)
