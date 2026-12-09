"""Paired boxplots (seed nodes, agent nodes) of the four graphlet counts by in-degree bin; rows = graphlets, columns = conditions; three replicates pooled.
Seed = node_id <= 26686 (type `seed` in the nodelist), agent = type `agent`. Bins 101 and above use every node (in-degree >= 100 counts); bins 0-10 and
11-100 use random samples drawn separately for seed and agent nodes (up to 5000 per stratum per replicate, data/lowbins_sample_by_type).
Boxes: quartiles and median; whiskers: 5th and 95th percentiles; outliers not drawn; strata with fewer than 10 nodes are not drawn. Run from this results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
G = [("g_021D_cocitation", "co-citation (021D)", "#2a78d6"), ("g_021U_coupling", "bibliographic coupling (021U)", "#c0392b"),
     ("g_021C_chain", "citation chain (021C)", "#1a9850"), ("g_030T_transitive", "transitive triangle (030T)", "#e08a00")]
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_{}_graphlets_full.csv.gz",
        "B3": "data/b3_{}_graphlets_full.csv.gz", "B4": "data/b4_{}_graphlets_full.csv.gz"}
TITLE = {"B1": "alpha random, theta 50", "B3": "alpha random, theta 1e6", "B4": "alpha 0.95, theta 50", "B2": "alpha 0.95, theta 1e6"}
ORDER = ["B1", "B3", "B4", "B2"]
edges = [101, 1001, 10001, 10**9]; labels = ["0-10", "11-100", "101-1000", "1001-10000", "10001+"]
BG, INK, MUT, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"
def fmt(v): return f"{v / 1e6:.1f}M" if v >= 1e6 else (f"{v / 1e3:.0f}k" if v >= 1e4 else f"{v:,}")
D, N = {}, {}
for k in ORDER:
    hi = pd.concat([pd.read_csv(PATH[k].format(r)) for r in ("r0", "r1", "r2")]); hi = hi[hi.in_degree >= 101].copy()
    hi["bin"] = pd.cut(hi.in_degree, edges, right=False, labels=labels[2:]).astype(str); hi["type"] = np.where(hi.node_id <= 26686, "seed", "agent")
    lo = pd.concat([pd.read_csv(f"data/lowbins_sample_by_type/{k}_r{i}_sample.csv") for i in range(3)])
    pop = pd.concat([pd.read_csv(f"data/lowbins_sample_by_type/{k}_r{i}_population.csv") for i in range(3)]).groupby(["in_degree_bin", "type"]).nodes.sum()
    D[k] = pd.concat([lo[["in_degree", "bin", "type"] + [c for c, _, _ in G]], hi[["in_degree", "bin", "type"] + [c for c, _, _ in G]]])
    N[k] = {(lb, ty): (int(pop[(lb, ty)]) if (lb, ty) in pop.index else int(((hi.bin == lb) & (hi.type == ty)).sum())) for lb in labels for ty in ("seed", "agent")}
fig, axs = plt.subplots(4, 4, figsize=(17, 14), facecolor=BG, sharey="row")
rows = []
for r, (c, ttl, col) in enumerate(G):
    for cidx, k in enumerate(ORDER):
        ax = axs[r, cidx]; ax.set_facecolor(BG); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
        for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=8.5, labelleft=True)
        for j, ty in enumerate(("seed", "agent")):
            for b, lb in enumerate(labels):
                v = D[k].loc[(D[k].bin == lb) & (D[k].type == ty), c].clip(lower=1).values
                rows.append(dict(cell=k, graphlet=c, in_degree_bin=lb, type=ty, nodes_in_bin=N[k][(lb, ty)], nodes_in_plot=len(v),
                                 **(dict(zip(["p5", "q25", "median", "q75", "p95"], np.percentile(v, [5, 25, 50, 75, 95]))) if len(v) else {})))
                if len(v) < 10: continue
                bp = ax.boxplot([v], positions=[b + (j - .5) * 0.34], widths=0.28, whis=(5, 95), showfliers=False, patch_artist=True, manage_ticks=False)
                bp["boxes"][0].set(facecolor=col, alpha=.95 if ty == "seed" else .35, edgecolor=col, lw=1.1)
                for e in bp["whiskers"] + bp["caps"]: e.set(color=col, lw=1)
                bp["medians"][0].set(color=INK, lw=1.4)
        ax.set_yscale("log"); ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=8.5, color=MUT)
        if r == 0: ax.set_title(f"{k}: {TITLE[k]}", loc="left", fontsize=10.5, color=INK)
        if cidx == 0: ax.set_ylabel(ttl, fontsize=9.5, color=INK)
for ax in axs[3]: ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
axs[0, 0].legend(handles=[Patch(facecolor="#555", alpha=.95, label="seed nodes (dark)"), Patch(facecolor="#555", alpha=.35, label="agent nodes (light)")], frameon=False, fontsize=9, loc="upper left", labelcolor=INK)
fig.suptitle("Graphlet counts by in-degree bin for seed and agent nodes (three replicates pooled; box: quartiles, line: median, whiskers: 5th to 95th percentile)\nbins 0-10 and 11-100: up to 5,000 sampled nodes per stratum per replicate; other bins use all nodes; strata under 10 nodes not drawn", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95), h_pad=1.6); fig.savefig("figures/graphlet4_boxplots_seed_agent.png", dpi=170, facecolor=BG)
pd.DataFrame(rows).round(1).to_csv("data/boxplot_seed_agent_summary.csv", index=False); print("ok")
