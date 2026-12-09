"""ECDFs of the four directed 3-node graphlet counts over hub nodes (in-degree >= 100), three replicates overlaid. Run from the results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
cols = [("g_021D_cocitation", "co-citation (021D)\nnode cites two others, or is one of two co-cited"),
        ("g_021U_coupling", "bibliographic coupling (021U)\nnode is the shared reference, or one of two coupled citers"),
        ("g_021C_chain", "citation chain (021C)\nnode is start, middle or end"),
        ("g_030T_transitive", "transitive triangle (030T)\nnode is source, middle or sink")]
BG, INK, MUT, GRID, BLUE = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2", "#2a78d6"
fig, axs = plt.subplots(2, 2, figsize=(10, 7), facecolor=BG, sharex=True)
for ax, (c, title) in zip(axs.ravel(), cols):
    ax.set_facecolor(BG)
    for r in ("r0", "r1", "r2"):
        x = np.sort(pd.read_csv(f"data/bench1_{r}_hub_graphlets4.csv")[c].clip(lower=1).values)
        ax.step(np.append(x, 1e9), np.append(np.arange(1, len(x) + 1) / len(x), 1.0), where="post", color=BLUE, lw=1.4, alpha=.8)
    ax.set_xscale("log"); ax.set_xlim(1, 1e9); ax.set_ylim(0, 1.0)
    for xv in (1e3, 1e5): ax.axvline(xv, color=INK, lw=1.0, ls=(0, (4, 3)), zorder=1)   # fixed reference lines
    ax.set_title(title, loc="left", fontsize=9.5, color=INK); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9)
for ax in axs.ravel(): ax.tick_params(labelbottom=True, labelsize=9)
for ax in axs[1]: ax.set_xlabel("graphlet count per node (same range in all panels)", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("fraction of hub nodes", fontsize=9.5, color=MUT)
fig.suptitle("Directed 3-node graphlet counts of hub nodes (in-degree at least 100), Benchmark 1, three replicates", x=0.01, ha="left", fontsize=11, color=INK)
fig.tight_layout(rect=(0, 0, 1, .95), h_pad=2.0); fig.savefig("figures/graphlet4_distributions.png", dpi=200, facecolor=BG); print("ok")
