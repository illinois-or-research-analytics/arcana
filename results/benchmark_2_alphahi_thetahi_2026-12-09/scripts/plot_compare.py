"""Benchmark 2 (alpha 0.95, theta 1e6) against Benchmark 1 (3 replicates): graphlet count distributions and counts per unit of
in-degree within in-degree bins. Run from this results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G = [("g_021D_cocitation", "co-citation (021D)"), ("g_021U_coupling", "bibliographic coupling (021U)"),
     ("g_021C_chain", "citation chain (021C)"), ("g_030T_transitive", "transitive triangle (030T)")]
P1 = "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz"
b1 = [pd.read_csv(P1.format(r)) for r in ("r0", "r1", "r2")]; b2 = [pd.read_csv(f"data/bench2_{r}_graphlets_full.csv.gz") for r in ("r0", "r1", "r2")]
BG, INK, MUT, GRID, BLUE, RED = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2", "#2a78d6", "#c0392b"
def style(ax):
    ax.set_facecolor(BG); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9)
# 1. ECDFs
fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG, sharex=False)
for ax, (c, t) in zip(axs.ravel(), G):
    style(ax)
    for i, d in enumerate(b1):
        x = np.sort(d[c].clip(lower=1).values); ax.plot(x, np.arange(1, len(x) + 1) / len(x), color=BLUE, lw=1.3, alpha=.8, label="Benchmark 1 (3 replicates)" if i == 0 else None)
    for i, d in enumerate(b2):
        x = np.sort(d[c].clip(lower=1).values); ax.plot(x, np.arange(1, len(x) + 1) / len(x), color=RED, lw=1.3, alpha=.85, label="Benchmark 2 (alpha 0.95, theta 1e6; 3 replicates)" if i == 0 else None)
    ax.set_xscale("log"); ax.set_title(t, loc="left", fontsize=10, color=INK); ax.set_xlabel("count", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("fraction of nodes", fontsize=9.5, color=MUT)
axs[0, 0].legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=INK)
fig.suptitle("Directed 3-node graphlet counts of nodes with in-degree at least 100: Benchmark 2 against Benchmark 1", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig("figures/graphlet4_compare_distributions.png", dpi=200, facecolor=BG)
# 2. per unit of in-degree, by bin
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
def binned(d):
    d = d.assign(bin=pd.cut(d.in_degree, edges, right=False, labels=labels)); return d
b1 = [binned(d) for d in b1]; b2 = [binned(d) for d in b2]; xs = np.arange(len(labels)); rows = []
fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG, sharey=True)
for ax, (c, t) in zip(axs.ravel(), G):
    style(ax)
    m1 = np.array([(d[c] / d.in_degree).groupby(d.bin, observed=True).median().values for d in b1])
    m2 = np.array([(d[c] / d.in_degree).groupby(d.bin, observed=True).median().values for d in b2])
    ax.fill_between(xs, m1.min(0), m1.max(0), color=BLUE, alpha=.25, lw=0, label="Benchmark 1: range of 3 replicate medians")
    ax.plot(xs, m1.mean(0), color=BLUE, lw=1.5, marker="o", ms=4, label="Benchmark 1: mean of medians")
    ax.fill_between(xs, m2.min(0), m2.max(0), color=RED, alpha=.25, lw=0, label="Benchmark 2: range of 3 replicate medians")
    ax.plot(xs, m2.mean(0), color=RED, lw=1.8, marker="o", ms=4, label="Benchmark 2: mean of medians")
    ax.set_yscale("log"); ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=8.5, color=MUT)
    ax.set_title(t, loc="left", fontsize=10, color=INK); ax.tick_params(labelleft=True)
    for i, lb in enumerate(labels):
        rows.append(dict(graphlet=c, in_degree_bin=lb, nodes_b2_per_rep=int(np.mean([(d.bin == lb).sum() for d in b2])), b1_min=m1.min(0)[i], b1_mean=m1.mean(0)[i], b1_max=m1.max(0)[i], b2_min=m2.min(0)[i], b2_mean=m2.mean(0)[i], b2_max=m2.max(0)[i], b2_over_b1_mean=m2.mean(0)[i] / m1.mean(0)[i]))
for ax in axs[1]: ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("median graphlet count / in-degree", fontsize=9.5, color=MUT)
axs[0, 0].legend(frameon=False, fontsize=7.5, loc="lower left", labelcolor=INK)
fig.suptitle("Graphlet count per unit of in-degree within in-degree bins: Benchmark 2 against Benchmark 1", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95), h_pad=2.0); fig.savefig("figures/graphlet4_compare_by_indegree.png", dpi=200, facecolor=BG)
pd.DataFrame(rows).round(3).to_csv("data/compare_by_indegree_bin.csv", index=False)
print(pd.DataFrame(rows).round(2).to_string())
