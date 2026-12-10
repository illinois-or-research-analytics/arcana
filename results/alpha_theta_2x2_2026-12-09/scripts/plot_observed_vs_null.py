"""Observed / null ratio per in-degree bin: dot = median of 3 replicates, bar = replicate range, dots joined left to right. Rows: seed, agent; columns: graphlets; colour: condition."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pd.read_csv("data/observed_vs_null_replicates.csv")
LAB = ["0-10", "11-100", "101-1000", "1001-10000", "10001+"]
COND = {"B1": ("alpha random, theta 50", "#4c78a8"), "B3": ("alpha random, theta 1e6", "#9ecae9"), "B4": ("alpha 0.95, theta 50", "#e45756"), "B2": ("alpha 0.95, theta 1e6", "#f2a35e")}
G = [("cocitation", "Co-citation (021D)"), ("coupling", "Coupling (021U)"), ("chain", "Chain (021C)"), ("transitive", "Transitive (030T)")]
fig, ax = plt.subplots(2, 4, figsize=(17, 8), sharex=True)
for i, t in enumerate(["seed", "agent"]):
    for j, (g, title) in enumerate(G):
        a = ax[i, j]; c = "ratio_" + g
        for k, (name, col) in COND.items():
            d = R[(R.cell == k) & (R.type == t)].groupby("bin").agg(m=(c, "median"), lo=(c, "min"), hi=(c, "max"))
            d = d.reindex([b for b in LAB if b in d.index]); x = [LAB.index(b) for b in d.index]
            a.errorbar(x, d.m, yerr=[d.m - d.lo, d.hi - d.m], color=col, marker="o", ms=5, lw=1.6, capsize=3, label=name if (i, j) == (0, 0) else None)
        a.axhline(1, color="k", lw=.8, ls="--"); a.set_yscale("log"); a.grid(alpha=.25)
        from matplotlib.ticker import FuncFormatter, NullFormatter
        a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}")); a.yaxis.set_minor_formatter(NullFormatter())
        if g != "transitive": a.set_ylim(0.5, 2); a.set_yticks([0.5, 0.75, 1, 1.5, 2])
        a.set_title(f"{title}, {t} nodes", fontsize=10)
        if j == 0: a.set_ylabel("observed / null")
        a.set_xticks(range(5)); a.set_xticklabels(LAB, rotation=30, fontsize=8)
        if i == 1: a.set_xlabel("in-degree bin")
fig.legend(loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(.5, .995))
fig.suptitle("Observed over degree-preserving null (same-cited-year shuffle); dashed line = null; bars = range of 3 replicates; 10001+ seed not drawn (< 10 nodes)", fontsize=10, y=.93)
fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig("figures/observed_vs_null.png", dpi=150)
