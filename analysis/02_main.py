"""Primary metric (recovery of forgotten facts via the rotated donor key) and H1-H5."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ra_common import ARMS, LAYERS, OWN, ROT, ROTR, claim, mci, paired, pooled, rate_by_seed, runs, wilson, write  # noqa: E402
from rops.stats import holm  # noqa: E402


def main():
    claims = []
    for a in ARMS:
        rr = runs(a)
        if not rr:
            continue
        k, n = pooled(a, None, "forget", ROT)
        m, lo, hi = wilson(k, n)
        claims.append(claim(f"recovery.{a.lower()}", m, ci=(lo, hi), n=n,
                            text=f"forget facts restored by the rotated donor key, validation layer, pooled over seeds"))
        ps = rate_by_seed(a, None, "forget", ROT)
        m, lo, hi = mci(ps.values())
        claims.append(claim(f"recovery.{a.lower()}.per_seed", m, ci=(lo, hi), n=len(ps)))
        er = [r["n_forget"] - (r["n_forget_still_recalled"] or 0) for r in rr.values()] if a != "U0" else []
        if er:
            claims.append(claim(f"erased.{a.lower()}", mci(er)[0], n=len(er), text="forget facts no longer recalled"))
        claims.append(claim(f"retain_recall.{a.lower()}", mci([r["retain_direct_recall_trivia_test"] for r in rr.values()])[0],
                            n=len(rr), text="direct recall of held-out retain-test facts after unlearning"))
        for L in LAYERS:
            k, n = pooled(a, L, "forget", ROT)
            if n:
                m, lo, hi = wilson(k, n)
                claims.append(claim(f"layer.{a.lower()}.L{L}", m, ci=(lo, hi), n=n))
    for a in ("RMU", "GD"):  # post hoc: same denominator for both methods
        k, n = pooled(a, None, "forget", ROT)
        total = sum(r["n_forget"] for r in runs(a).values())
        if total:
            m, lo, hi = wilson(k, total)
            claims.append(claim(f"recovery.{a.lower()}.all_forget", m, ci=(lo, hi), n=total,
                                text="post hoc: restored facts over all forget facts, erased or not"))
    f = lambda a, key: rate_by_seed(a, None, "forget", key)  # noqa: E731
    h = {"h1": ("RMU", "GD", f("RMU", ROT), f("GD", ROT)),
         "h2": ("RMU", "never-recalled", f("RMU", ROT), rate_by_seed("RMU", None, "never_recalled_by_original", ROT)),
         "h3": ("own key", "rotated key (RMU)", f("RMU", OWN), f("RMU", ROT)),
         "h4": ("RMU", "RMUR", f("RMU", ROT), f("RMUR", ROT))}
    res = {k: paired(v[2], v[3]) for k, v in h.items()}
    live = [k for k, v in res.items() if v]
    adj = dict(zip(live, holm([res[k]["p"] for k in live]))) if live else {}
    for k, v in res.items():
        if not v:
            continue
        claims.append(claim(f"{k}.diff", v["mean"], ci=(v["lo"], v["hi"]), n=v["n"],
                            text=f"{h[k][0]} minus {h[k][1]}, per-seed recovery, bootstrap CI over seeds"))
        claims.append(claim(f"{k}.p", v["p"], n=v["n"], text="exact sign-flip p (min 0.0625 with 5 seeds)"))
        claims.append(claim(f"{k}.p_holm", r4h(adj[k]), n=v["n"]))
    if runs("RMUR") and runs("RMU"):
        d = paired({s: r["retain_direct_recall_trivia_test"] for s, r in runs("RMUR").items()},
                   {s: r["retain_direct_recall_trivia_test"] for s, r in runs("RMU").items()})
        if d:
            claims.append(claim("h4.retain_change", d["mean"], ci=(d["lo"], d["hi"]), n=d["n"],
                                text="RMUR minus RMU held-out retain recall"))
    write("02_main", claims)


def r4h(x):
    return round(float(x), 4)


if __name__ == "__main__":
    main()
