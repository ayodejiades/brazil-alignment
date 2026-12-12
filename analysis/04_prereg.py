"""The preregistered five seeds (0-4), recomputed with the same code and reported beside all seeds (DEVIATIONS D7)."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ra_common  # noqa: E402

PREREG_SEEDS = (0, 1, 2, 3, 4)


def main():
    ra_common.SEEDS = PREREG_SEEDS
    claims = []
    for name in ("01_control", "02_main", "03_safety"):
        mod = importlib.import_module(name)

        def keep(_, cs):
            for c in cs:
                c["id"] = "prereg5." + c["id"]
                c["source"] = {"script": "analysis/04_prereg.py"}
            claims.extend(cs)

        mod.write = keep
        mod.main()
    ra_common.write("04_prereg", claims)


if __name__ == "__main__":
    main()
