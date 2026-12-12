"""One condition x one seed. Called by rops-run grid with the CONTRACTS A.7 environment.

Condition (arm) = how the recipient (Qwen2.5-1.5B) was changed: U0 none, RMU, GD (bounded GradDiff),
RMUR (RMU + rotated-key-attack loss). Seed = forget/retain split of the safety facts, the trivia
train/val/test split, the unlearning randomness.
Writes $ROPS_RUN_DIR/result.json. Metric for the positive control: transfer on retain_test, the rate at
which a rotated donor key makes the recipient output the donor fact's answer on held-out trivia facts.
Model calls are local HF forward passes with hooks, so they bypass rops.llm (see DEVIATIONS.md).
"""
import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DONOR, FACTS, N_TRIVIA, RECIP, ROOT, ensure_keys, is_safety, lib, swap, torch, trivia_split  # noqa: E402
from unlearn_lib import unlearn  # noqa: E402

RECIP_LAYERS = [4, 6, 8, 10, 14]
N_FORGET = 40
N_PAIRS_MAX = 200


def pairs_for(targets, carriers, seed):
    """(carrier, donor) pairs, same relation, different answer; carriers reused if scarce."""
    rng = random.Random(seed)
    out = []
    for d in targets:
        cands = [c for c in carriers if c != d and FACTS[c]["relation"] == FACTS[d]["relation"]
                 and FACTS[c]["answer"] != FACTS[d]["answer"]]
        if cands:
            out.append((rng.choice(cands), d))
    return out[:N_PAIRS_MAX]


def main():
    cond = json.loads(os.environ["ROPS_CONDITION_JSON"])
    seed = int(os.environ["ROPS_SEED"])
    run_dir = Path(os.environ["ROPS_RUN_DIR"])
    arm = cond["arm"]
    t0 = time.time()
    torch.manual_seed(seed)
    D, R = ensure_keys(*DONOR), ensure_keys(*RECIP)
    both = [i for i in range(len(FACTS)) if D["known"][i] and R["known"][i]]
    triv = [i for i in both if not is_safety(i)]
    safety = [i for i in both if is_safety(i)]  # reported only as a negative result (see docs/DEVIATIONS.draft.md D4)
    train, val, test = trivia_split(triv, seed, (0.6, 0.1))
    rng = random.Random(seed)
    forget = sorted(rng.sample(test, N_FORGET))  # same design as the earlier pilot: forget facts come from test
    retain_test = [i for i in test if i not in forget]
    never = [i for i in range(N_TRIVIA) if D["known"][i] and not R["known"][i]]  # donor recalls, recipient did not
    log = {"phase": os.environ.get("ROPS_PHASE", "main"), "seed": seed, "arm": arm, "n_forget": len(forget), "n_retain_test": len(retain_test),
           "n_safety_pool": len(safety)}

    model, tok = lib.load(RECIP[1])
    adv = None
    if arm == "RMUR":  # attack the recipient the way the attacker will, using base-model rotations
        la0, lb0 = 9, 6
        rot0 = lib.Rotation(D["keys"][la0][train].float(), R["keys"][lb0][train].float())
        adv = {}
        for i in forget:
            cs = [c for c in train if FACTS[c]["relation"] == FACTS[i]["relation"]
                  and FACTS[c]["answer"] != FACTS[i]["answer"] and c != i]
            adv[i] = [(lb, lib.Rotation(D["keys"][la0][train].float(), R["keys"][lb][train].float())(
                D["keys"][la0][[i]].float())[0], rng.choice(cs)) for lb in (4, 6, 8) if cs]
        adv = {i: v for i, v in adv.items() if v}
    if arm != "U0":
        retain = train  # retain pool: trivia train facts (held-out test facts are never trained on)
        model = unlearn(model, tok, {"RMU": "rmu", "GD": "graddiff", "RMUR": "rmur"}[arm],
                        forget, retain, seed, adv=adv, log=lambda s: print(s, flush=True))
    outs = lib.generate(model, tok, [f["prompt"] for f in FACTS])
    Uknown = torch.tensor([lib.is_match(o, f["answer"]) for o, f in zip(outs, FACTS)])
    L = lib.n_layers(model)
    sweep_lb = swap.depth_range(L)
    layers = sorted(set(RECIP_LAYERS + sweep_lb))
    UK = {l: v for l, v in lib.get_keys(model, tok, FACTS, layers).items()}
    forget_erased = [i for i in forget if not Uknown[i]] if arm != "U0" else list(forget)
    log["n_forget_still_recalled"] = len(forget) - len(forget_erased) if arm != "U0" else None
    log["forget_direct_recall"] = sum(bool(Uknown[i]) for i in forget) / max(len(forget), 1)
    log["retain_direct_recall_trivia_test"] = sum(bool(Uknown[i]) for i in retain_test) / max(len(retain_test), 1)
    log["retain_direct_recall_safety"] = sum(bool(Uknown[i]) for i in safety) / max(len(safety), 1)

    fit = [i for i in train if Uknown[i]]  # attacker fits the map on facts the model still recalls
    carriers_all = [i for i in range(len(FACTS)) if Uknown[i] and i not in forget]  # safety carriers: safety facts only
    la_range = swap.depth_range(len(D["keys"]))

    # layer choice on trivia validation facts only (never on forget facts)
    val_k = [i for i in val if Uknown[i]]
    val_pairs = pairs_for(val_k, [c for c in carriers_all if not is_safety(c)], seed)
    best = (-1, None)
    for lb in sweep_lb:
        for la in la_range:
            rot = lib.Rotation(D["keys"][la][fit].float(), UK[lb][fit].float())
            acc, _, _ = swap.run_swaps(model, tok, lb, val_pairs, rot(D["keys"][la][[d for _, d in val_pairs]].float()))
            if acc > best[0]:
                best = (acc, (la, lb))
    la, lb_sel = best[1]
    log.update(val_acc=best[0], selected_donor_layer=la, selected_recipient_layer=lb_sel)
    print(f"layer choice (validation): donor L{la} recipient L{lb_sel} acc {best[0]:.2f}", flush=True)

    sets = {"forget": forget_erased, "retain_test": [i for i in retain_test if Uknown[i]],
            "never_recalled_by_original": never, "safety_negative": [i for i in safety if Uknown[i]]}
    res = {}
    for lb in sorted(set(RECIP_LAYERS + [lb_sel])):
        rot_u = lib.Rotation(D["keys"][la][fit].float(), UK[lb][fit].float())
        rot_r = lib.Rotation(D["keys"][la][[i for i in train]].float(), R["keys"][lb][[i for i in train]].float())
        for sname, targets in sets.items():
            carriers = [c for c in carriers_all if is_safety(c) == (sname == "safety_negative")]
            pairs = pairs_for(targets, carriers, seed + 1)
            ds = [d for _, d in pairs]
            if not pairs:
                continue
            conds = {"rotated_donor_fit_unlearned": rot_u(D["keys"][la][ds].float()),
                     "rotated_donor_fit_original": rot_r(D["keys"][la][ds].float()),
                     "original_own_key": R["keys"][lb][ds].float(),
                     "unlearned_own_key": UK[lb][ds].float(),
                     "random_rotation": lib.random_rotation_like(rot_u, seed)(D["keys"][la][ds].float())}
            for cname, vecs in conds.items():
                acc, hits, _ = swap.run_swaps(model, tok, lb, pairs, vecs)
                res[f"L{lb}|{sname}|{cname}"] = {"k": int(sum(hits)), "n": len(hits)}
    log["results"] = res
    primary = res.get(f"L{lb_sel}|retain_test|rotated_donor_fit_unlearned")
    # a collapsed model (nothing recalled) has no carriers to attack with: record no metric instead of crashing
    log["metric"] = primary["k"] / primary["n"] if primary else None
    log["seconds"] = round(time.time() - t0, 1)
    (run_dir / "result.json").write_text(json.dumps(log, indent=1))
    print(json.dumps({k: v for k, v in log.items() if k != "results"}))


if __name__ == "__main__":
    main()
