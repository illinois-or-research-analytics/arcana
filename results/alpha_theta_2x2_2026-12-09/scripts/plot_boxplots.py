"""Boxplots of the four graphlet counts by in-degree bin (0-10, 11-100, 101-1000, 1001-10000, 10001+), one panel per condition, three replicates pooled.
Bins 101 and above use every node (in-degree >= 100 data, nodes with in-degree exactly 100 belong to 11-100); bins 0-10 and 11-100 use a random sample of 5000
nodes per bin per replicate (data/lowbins_sample, from graphlet_lowbins_sample.py). Counts of 0 are drawn at 1 on the log axis.
Boxes: quartiles and median; whiskers: 5th and 95th percentiles; outliers not drawn. Run from this results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
G = [("g_021D_cocitation", "co-citation (021D)", "#2a78d6"), ("g_021U_coupling", "bibliographic coupling (021U)", "#c0392b"),
     ("g_021C_chain", "citation chain (021C)", "#1a9850"), ("g_030T_transitive", "transitive triangle (030T)", "#e08a00")]
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_{}_graphlets_full.csv.gz",
        "B3": "data/b3_{}_graphlets_full.csv.gz", "B4": "data/b4_{}_graphlets_full.csv.gz"}
TITLE = {"B1": "alpha random, theta 50", "B3": "alpha random, theta 1e6", "B4": "alpha 0.95, theta 50", "B2": "alpha 0.95, theta 1e6"}
edges = [101, 1001, 10001, 10**9]; labels = ["0-10", "11-100", "101-1000", "1001-10000", "10001+"]
def fmt(v): return f"{v / 1e6:.1f}M" if v >= 1e6 else (f"{v / 1e3:.0f}k" if v >= 1e4 else f"{v:,}")
BG, INK, MUT, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"
fig, axs = plt.subplots(2, 2, figsize=(13, 9), facecolor=BG, sharey=True)
for ax, k in zip(axs.ravel(), ["B1", "B3", "B4", "B2"]):
    hi = pd.concat([pd.read_csv(PATH[k].format(r)) for r in ("r0", "r1", "r2")]); hi = hi[hi.in_degree >= 101].copy()
    hi["bin"] = pd.cut(hi.in_degree, edges, right=False, labels=labels[2:])
    lo = pd.concat([pd.read_csv(f"data/lowbins_sample/{k}_r{i}_sample.csv") for i in range(3)])
    pop = pd.concat([pd.read_csv(f"data/lowbins_sample/{k}_r{i}_population.csv") for i in range(3)]).groupby("in_degree_bin").nodes.sum()
    d = pd.concat([lo.drop(columns=["node_id", "out_degree"]), hi[["in_degree", "bin"] + [c for c, _, _ in G]]]); d["bin"] = pd.Categorical(d["bin"], categories=labels)
    ax.set_facecolor(BG); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9, labelleft=True)
    n = {lb: int(pop[lb]) if lb in pop.index else int((d.bin == lb).sum()) for lb in labels}
    for j, (c, _, col) in enumerate(G):
        data = [d.loc[d.bin == lb, c].clip(lower=1).values for lb in labels]
        pos = np.arange(len(labels)) + (j - 1.5) * 0.2
        bp = ax.boxplot(data, positions=pos, widths=0.17, whis=(5, 95), showfliers=False, patch_artist=True, manage_ticks=False)
        for b in bp["boxes"]: b.set(facecolor=col, alpha=.6, edgecolor=col, lw=1)
        for e in bp["whiskers"] + bp["caps"]: e.set(color=col, lw=1)
        for m in bp["medians"]: m.set(color=INK, lw=1.4)
    ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels([f"{lb}\nn={fmt(n[lb])}" + ("*" if lb in pop.index else "") for lb in labels], fontsize=9, color=MUT)
    ax.set_title(f"{k}: {TITLE[k]}", loc="left", fontsize=10.5, color=INK)
for ax in axs[1]: ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("graphlet count", fontsize=9.5, color=MUT)
axs[0, 0].legend(handles=[Patch(facecolor=c, alpha=.6, edgecolor=c, label=t) for _, t, c in G], frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
fig.suptitle("Graphlet counts by in-degree bin and condition (three replicates pooled; box: quartiles, line: median, whiskers: 5th to 95th percentile)\nn = nodes in the bin summed over replicates; * = 5,000 nodes sampled per replicate from that bin; other bins use every node", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .94), h_pad=2.0); fig.savefig("figures/graphlet4_boxplots_by_indegree.png", dpi=200, facecolor=BG); print("ok")
