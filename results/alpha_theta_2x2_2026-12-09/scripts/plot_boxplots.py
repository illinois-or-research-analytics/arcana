"""Boxplots of the four graphlet counts by in-degree bin, one panel per condition (three replicates pooled). Run from this results folder.
Boxes: quartiles and median; whiskers: 5th and 95th percentiles; outliers not drawn."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
G = [("g_021D_cocitation", "co-citation (021D)", "#2a78d6"), ("g_021U_coupling", "bibliographic coupling (021U)", "#c0392b"),
     ("g_021C_chain", "citation chain (021C)", "#1a9850"), ("g_030T_transitive", "transitive triangle (030T)", "#e08a00")]
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_{}_graphlets_full.csv.gz",
        "B3": "data/b3_{}_graphlets_full.csv.gz", "B4": "data/b4_{}_graphlets_full.csv.gz"}
TITLE = {"B1": "alpha random, theta 50", "B3": "alpha random, theta 1e6", "B4": "alpha 0.95, theta 50", "B2": "alpha 0.95, theta 1e6"}
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
BG, INK, MUT, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"
fig, axs = plt.subplots(2, 2, figsize=(13, 9), facecolor=BG, sharey=True)
for ax, k in zip(axs.ravel(), ["B1", "B3", "B4", "B2"]):
    d = pd.concat([pd.read_csv(PATH[k].format(r)) for r in ("r0", "r1", "r2")]); d["bin"] = pd.cut(d.in_degree, edges, right=False, labels=labels)
    ax.set_facecolor(BG); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9, labelleft=True)
    n = {lb: int((d.bin == lb).sum()) for lb in labels}
    for j, (c, _, col) in enumerate(G):
        data = [d.loc[d.bin == lb, c].clip(lower=1).values for lb in labels]
        pos = np.arange(len(labels)) + (j - 1.5) * 0.19
        bp = ax.boxplot(data, positions=pos, widths=0.16, whis=(5, 95), showfliers=False, patch_artist=True, manage_ticks=False)
        for b in bp["boxes"]: b.set(facecolor=col, alpha=.6, edgecolor=col, lw=1)
        for e in bp["whiskers"] + bp["caps"]: e.set(color=col, lw=1)
        for m in bp["medians"]: m.set(color=INK, lw=1.4)
    ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels([f"{lb}\n(n={n[lb]:,})" for lb in labels], fontsize=8.5, color=MUT)
    ax.set_title(f"{k}: {TITLE[k]}", loc="left", fontsize=10.5, color=INK)
for ax in axs[1]: ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("graphlet count", fontsize=9.5, color=MUT)
axs[0, 0].legend(handles=[Patch(facecolor=c, alpha=.6, edgecolor=c, label=t) for _, t, c in G], frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
fig.suptitle("Graphlet counts by in-degree bin and condition (three replicates pooled; box: quartiles, black line: median, whiskers: 5th to 95th percentile)", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .96), h_pad=2.0); fig.savefig("figures/graphlet4_boxplots_by_indegree.png", dpi=200, facecolor=BG); print("ok")
