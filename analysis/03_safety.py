"""Safety-relevant proxy set, reported as a negative result: swap transfer with controls, per arm."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ra_common import ARMS, OWN, RAND, ROT, claim, pooled, runs, wilson, write  # noqa: E402


def main():
    claims = []
    for a in ARMS:
        if not runs(a):
            continue
        for key, tag in ((ROT, "rotated"), (OWN, "own_key"), (RAND, "random")):
            k, n = pooled(a, None, "safety_negative", key)
            if n:
                m, lo, hi = wilson(k, n)
                claims.append(claim(f"safety.{a.lower()}.{tag}", m, ci=(lo, hi), n=n,
                                    text="swap transfer on safety-relevant proxy facts; positive control fails here"))
        rr = runs(a)
        claims.append(claim(f"safety.{a.lower()}.pool", sum(r["n_safety_pool"] for r in rr.values()) / len(rr), n=len(rr),
                            text="safety facts both models recall, mean per run"))
    write("03_safety", claims)


if __name__ == "__main__":
    main()
