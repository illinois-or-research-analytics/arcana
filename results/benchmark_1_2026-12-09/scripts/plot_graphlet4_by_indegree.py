"""Graphlet count per unit of in-degree, within doubling in-degree bins of the hub nodes. Run from the results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G = [("g_021D_cocitation", "co-citation (021D)"), ("g_021U_coupling", "bibliographic coupling (021U)"),
     ("g_021C_chain", "citation chain (021C)"), ("g_030T_transitive", "transitive triangle (030T)")]
d = pd.concat([pd.read_csv(f"data/bench1_{r}_hub_graphlets_full.csv.gz").assign(rep=r) for r in ("r0", "r1", "r2")])
d = d[~d.touches_mutual_edge]
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
d["bin"] = pd.cut(d.in_degree, edges, right=False, labels=labels)
BG, INK, MUT, GRID, BLUE = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2", "#2a78d6"
fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG, sharey=True)
xs = np.arange(len(labels))
for ax, (c, title) in zip(axs.ravel(), G):
    ax.set_facecolor(BG)
    r = (d[c] / d.in_degree).clip(lower=1e-3)
    q = r.groupby(d.bin, observed=True).quantile([.1, .9]).unstack()
    ax.fill_between(xs, q[.1].values, q[.9].values, color=BLUE, alpha=.18, lw=0, label="10th to 90th percentile (all replicates)")
    for rep in ("r0", "r1", "r2"):
        m = r[d.rep == rep].groupby(d.bin[d.rep == rep], observed=True).median()
        ax.plot(xs, m.values, color=BLUE, lw=1.6, marker="o", ms=4, alpha=.85)
    ax.set_yscale("log"); ax.set_ylim(0.1, 3e4); ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=8.5, color=MUT)
    ax.set_title(title, loc="left", fontsize=10, color=INK); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9, labelleft=True)
for ax in axs[1]: ax.set_xlabel("in-degree of the hub node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("graphlet count / in-degree", fontsize=9.5, color=MUT)
axs[0, 0].legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
fig.suptitle("Graphlet count per unit of in-degree within in-degree bins (line: median of each replicate; band: 10th to 90th percentile)", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95), h_pad=2.0); fig.savefig("figures/graphlet4_by_indegree.png", dpi=200, facecolor=BG); print("ok")
