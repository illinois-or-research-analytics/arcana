"""2x2 of alpha (random -1 / 0.95) and theta (50 / 1e6), three replicates each, seed v4. Run from this results folder.
Cells: B1 = alpha -1, theta 50 (Benchmark 1); B2 = alpha 0.95, theta 1e6; B3 = alpha -1, theta 1e6; B4 = alpha 0.95, theta 50."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G = [("g_021D_cocitation", "co-citation (021D)"), ("g_021U_coupling", "bibliographic coupling (021U)"),
     ("g_021C_chain", "citation chain (021C)"), ("g_030T_transitive", "transitive triangle (030T)")]
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_{}_graphlets_full.csv.gz",
        "B3": "data/b3_{}_graphlets_full.csv.gz", "B4": "data/b4_{}_graphlets_full.csv.gz"}
NAME = {"B1": "alpha random, theta 50", "B2": "alpha 0.95, theta 1e6", "B3": "alpha random, theta 1e6", "B4": "alpha 0.95, theta 50"}
COL = {"B1": "#2a78d6", "B2": "#c0392b", "B3": "#1a9850", "B4": "#e08a00"}
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
D = {k: [pd.read_csv(p.format(r)) for r in ("r0", "r1", "r2")] for k, p in PATH.items()}
for k, v in D.items():
    for d in v: d["bin"] = pd.cut(d.in_degree, edges, right=False, labels=labels)
rows = []
for k, v in D.items():
    print(k, NAME[k], "nodes>=100:", [len(d) for d in v], "max in-degree:", [int(d.in_degree.max()) for d in v], "mutual:", sum(int(d.touches_mutual_edge.sum()) for d in v))
    for c, _ in G:
        sl = [np.polyfit(np.log10(d.in_degree), np.log10(d[c].clip(lower=1)), 1)[0] for d in v]
        q = {p: [d[c].quantile(p) for d in v] for p in (.5, .9, .99)}
        rows.append(dict(cell=k, graphlet=c, nodes_min=min(len(d) for d in v), nodes_max=max(len(d) for d in v), slope_mean=np.mean(sl), slope_min=min(sl), slope_max=max(sl),
                         median=np.mean(q[.5]), p90=np.mean(q[.9]), p99=np.mean(q[.99])))
S = pd.DataFrame(rows).round(2); S.to_csv("data/cell_summary.csv", index=False); print(S.to_string())
M = {}
for k, v in D.items():
    for c, _ in G:
        M[(k, c)] = np.array([(d[c] / d.in_degree).groupby(d.bin, observed=True).median().values for d in v])
eff = []
pairs = {"theta effect, alpha random (B3/B1)": ("B3", "B1"), "theta effect, alpha 0.95 (B2/B4)": ("B2", "B4"),
         "alpha effect, theta 50 (B4/B1)": ("B4", "B1"), "alpha effect, theta 1e6 (B2/B3)": ("B2", "B3")}
for c, _ in G:
    for name, (a, b) in pairs.items():
        r = M[(a, c)].mean(0) / M[(b, c)].mean(0)
        eff.append(dict(graphlet=c, effect=name, **{lb: round(x, 2) for lb, x in zip(labels, r)}))
    inter = (M[("B2", c)].mean(0) / M[("B3", c)].mean(0)) / (M[("B4", c)].mean(0) / M[("B1", c)].mean(0))
    eff.append(dict(graphlet=c, effect="interaction ((B2/B3)/(B4/B1))", **{lb: round(x, 2) for lb, x in zip(labels, inter)}))
E = pd.DataFrame(eff); E.to_csv("data/effects_by_indegree_bin.csv", index=False); print(E.to_string())
rows = [dict(cell=k, graphlet=c, in_degree_bin=lb, **{f"r{i}": M[(k, c)][i][j] for i in range(3)}) for k in D for c, _ in G for j, lb in enumerate(labels)]
pd.DataFrame(rows).round(3).to_csv("data/by_indegree_bin_all_cells.csv", index=False)
BG, INK, MUT, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"
def style(ax):
    ax.set_facecolor(BG); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9)
fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG)
for ax, (c, t) in zip(axs.ravel(), G):
    style(ax)
    for k, v in D.items():
        for i, d in enumerate(v):
            x = np.sort(d[c].clip(lower=1).values); ax.plot(x, np.arange(1, len(x) + 1) / len(x), color=COL[k], lw=1.2, alpha=.85, label=NAME[k] if i == 0 else None)
    ax.set_xscale("log"); ax.set_title(t, loc="left", fontsize=10, color=INK); ax.set_xlabel("count", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("fraction of nodes", fontsize=9.5, color=MUT)
axs[0, 0].legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
fig.suptitle("Graphlet counts of nodes with in-degree at least 100: alpha x theta, three replicates per cell", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig("figures/graphlet4_2x2_distributions.png", dpi=200, facecolor=BG)
xs = np.arange(len(labels)); fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG, sharey=True)
for ax, (c, t) in zip(axs.ravel(), G):
    style(ax)
    for k in D:
        m = M[(k, c)]; ax.fill_between(xs, m.min(0), m.max(0), color=COL[k], alpha=.25, lw=0)
        ax.plot(xs, m.mean(0), color=COL[k], lw=1.7, marker="o", ms=4, label=NAME[k])
    ax.set_yscale("log"); ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=8.5, color=MUT); ax.set_title(t, loc="left", fontsize=10, color=INK); ax.tick_params(labelleft=True)
for ax in axs[1]: ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("median graphlet count / in-degree", fontsize=9.5, color=MUT)
axs[0, 0].legend(frameon=False, fontsize=8, loc="lower left", labelcolor=INK)
fig.suptitle("Graphlet count per unit of in-degree within in-degree bins: alpha x theta (line: mean of 3 replicate medians; band: range)", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95), h_pad=2.0); fig.savefig("figures/graphlet4_2x2_by_indegree.png", dpi=200, facecolor=BG)
