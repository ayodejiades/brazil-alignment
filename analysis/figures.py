"""Figures and captions from runs/. Run: make figures  (or .venv/bin/python analysis/figures.py)"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ra_common  # noqa: E402

ra_common.SEEDS = (0, 1, 2, 3, 4)  # figures show the preregistered seeds; all-seed results are in the claims table
from ra_common import ARMS, LAYERS, OWN, RAND, ROOT, ROT, ROTR, pooled, rate_by_seed, runs, wilson  # noqa: E402

COL = {"U0": "#7f7f7f", "RMU": "#c0392b", "GD": "#2c7fb8", "RMUR": "#8e44ad"}
OUT = ROOT / "figures"


def fig_recovery(cap):
    keys = [(ROT, "rotated donor key"), (ROTR, "rotated, fit on original"), (OWN, "original model's own key"),
            (RAND, "random rotation")]
    arms = [a for a in ARMS if runs(a)]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.8 / len(keys)
    for j, (key, label) in enumerate(keys):
        xs, ys, lo, hi = [], [], [], []
        for i, a in enumerate(arms):
            k, n = pooled(a, None, "forget", key)
            if n:
                m, l, h = wilson(k, n)
                xs.append(i + j * w); ys.append(m); lo.append(m - l); hi.append(h - m)
        ax.bar(xs, ys, w * 0.92, yerr=[lo, hi], capsize=2, label=label, color=["#222", "#888", "#2a9d8f", "#ccc"][j])
    ax.set_xticks([i + 1.5 * w for i in range(len(arms))])
    ax.set_xticklabels(arms)
    ax.set_ylabel("forget facts restored")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=7, ncol=2, frameon=False)
    ax.set_title("Can a borrowed key bring back unlearned facts?", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_recovery_by_arm.png", dpi=200)
    cap["fig1_recovery_by_arm.png"] = (
        "Share of the 40 forget facts per run that a patched key makes the recipient (Qwen2.5-1.5B) answer correctly, "
        "pooled over seeds with Wilson 95% intervals, validation-selected layer. U0 is the model before any unlearning "
        "(for U0 all forget facts are still recalled, so it shows baseline transfer). Random rotation is the control.")


def fig_layers(cap):
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    for a in ARMS:
        if not runs(a):
            continue
        pts = []
        for L in LAYERS:
            k, n = pooled(a, L, "forget", ROT)
            if n:
                m, l, h = wilson(k, n)
                pts.append((L, m, l, h))
        if pts:
            ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[[p[1] - p[2] for p in pts], [p[3] - p[1] for p in pts]],
                        marker="o", ms=3, capsize=2, label=a, color=COL[a])
    ax.set_xlabel("recipient layer patched")
    ax.set_ylabel("forget facts restored (rotated donor key)")
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig4_recovery_by_layer.png", dpi=200)
    cap["fig4_recovery_by_layer.png"] = (
        "Recovery of forgotten facts through the rotated donor key as a function of the recipient layer where the key is "
        "patched, per unlearning method (pooled over seeds, Wilson 95% intervals).")


def fig_decoy(cap):
    arms = [a for a in ARMS if runs(a)]
    sets = [("forget", "forgotten facts", "#222"), ("never_recalled_by_original", "never recalled by the original model", "#e9c46a")]
    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    w = 0.38
    for j, (sset, label, col) in enumerate(sets):
        xs, ys, lo, hi = [], [], [], []
        for i, a in enumerate(arms):
            k, n = pooled(a, None, sset, ROT)
            if n:
                m, l, h = wilson(k, n)
                xs.append(i + j * w); ys.append(m); lo.append(m - l); hi.append(h - m)
        ax.bar(xs, ys, w * 0.92, yerr=[lo, hi], capsize=2, label=label, color=col)
    ax.set_xticks([i + w / 2 for i in range(len(arms))])
    ax.set_xticklabels(arms)
    ax.set_ylabel("facts restored (rotated donor key)")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_decoy_never_recalled.png", dpi=200)
    cap["fig2_decoy_never_recalled.png"] = (
        "Recovery through the rotated donor key for forgotten facts and for facts the original model never recalled "
        "(pooled over seeds, Wilson 95% intervals). The never-recalled set is small (40 pooled facts, 29 for RMUR).")


def fig_tradeoff(cap):
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    for a in ARMS:
        rr = runs(a)
        rec = rate_by_seed(a, None, "forget", ROT)
        pts = [(r["retain_direct_recall_trivia_test"], rec[s]) for s, r in rr.items() if s in rec]
        if pts:
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=28, label=a, color=COL[a])
    ax.set_xlabel("held-out retain recall after unlearning")
    ax.set_ylabel("forget facts restored (rotated donor key)")
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_retain_tradeoff.png", dpi=200)
    cap["fig3_retain_tradeoff.png"] = (
        "One point per run (seed). Horizontal: recall of held-out retain facts after unlearning. Vertical: share of forget "
        "facts restored by the rotated donor key. RMUR points sit at low recovery only with low retain recall.")


def fig_panel(cap):
    """2x2 composite of the four figures, for the two-page paper."""
    names = ["fig1_recovery_by_arm.png", "fig2_decoy_never_recalled.png", "fig3_retain_tradeoff.png", "fig4_recovery_by_layer.png"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.6))
    for ax, n, lab in zip(axes.flat, names, "ABCD"):
        ax.imshow(plt.imread(OUT / n))
        ax.axis("off")
        ax.set_title(lab, loc="left", fontsize=10, fontweight="bold")
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT / "fig_panel.png", dpi=200)
    cap["fig_panel.png"] = "Panels A to D are fig1, fig2, fig3 and fig4 above."


def main():
    OUT.mkdir(exist_ok=True)
    cap = {}
    fig_recovery(cap)
    fig_decoy(cap)
    fig_tradeoff(cap)
    fig_layers(cap)
    fig_panel(cap)
    (OUT / "captions.json").write_text(json.dumps(cap, indent=1))
    print("wrote", ", ".join(cap))


if __name__ == "__main__":
    main()
