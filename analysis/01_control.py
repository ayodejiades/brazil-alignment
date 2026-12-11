"""Positive control and decoys: U0 transfer on held-out facts, random rotation, never-recalled facts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ra_common import ARMS, LAYERS, OWN, RAND, ROT, claim, mci, pooled, rate_by_seed, runs, wilson, write  # noqa: E402


def main():
    claims = [claim("design.n_seeds", len(runs("U0")) or 0, n=len(runs("U0")))]
    for a in ARMS:
        claims.append(claim(f"runs.{a.lower()}.n", len(runs(a)), n=len(runs(a))))
    u0 = rate_by_seed("U0", None, "retain_test", ROT)
    if u0:
        m, lo, hi = mci(u0.values())
        claims.append(claim("control.u0.transfer", m, ci=(lo, hi), n=len(u0),
                            text="rotated donor key transfer on held-out retain-test facts, no unlearning"))
        rr = rate_by_seed("U0", None, "retain_test", RAND)
        m, lo, hi = mci(rr.values())
        claims.append(claim("control.u0.random", m, ci=(lo, hi), n=len(rr), text="random rotation, same facts"))
        claims.append(claim("control.threshold", CFG_THRESHOLD, text="preregistered positive-control threshold"))
        claims.append(claim("control.passed", int(m is not None and mci(u0.values())[0] >= CFG_THRESHOLD),
                            text="1 if the U0 transfer mean meets the threshold"))
    for a in ARMS:
        best = None
        for L in LAYERS:
            k, n = pooled(a, L, "forget", OWN)
            if n and (best is None or k / n > best[0] / best[1]):
                best = (k, n, L)
        if best:
            m, lo, hi = wilson(best[0], best[1])
            claims.append(claim(f"control.own_key.{a.lower()}", m, ci=(lo, hi), n=best[1],
                                text=f"original model's own key on forget facts, best layer (L{best[2]})"))
        for sset in ("forget", "never_recalled_by_original"):
            for key, tag in ((RAND, "random"), (ROT, "rotated")):
                k, n = pooled(a, None, sset, key)
                if n:
                    m, lo, hi = wilson(k, n)
                    claims.append(claim(f"decoy.{a.lower()}.{sset}.{tag}", m, ci=(lo, hi), n=n))
    write("01_control", claims)


CFG_THRESHOLD = __import__("ra_common").CFG["positive_control"]["threshold"]

if __name__ == "__main__":
    main()
