"""Graphlet count against in-degree on log-log axes, one panel per graphlet, replicates pooled. Run from the results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
G = [("g_021D_cocitation", "co-citation (021D)"), ("g_021U_coupling", "bibliographic coupling (021U)"),
     ("g_021C_chain", "citation chain (021C)"), ("g_030T_transitive", "transitive triangle (030T)")]
d = pd.concat([pd.read_csv(f"data/bench1_{r}_hub_graphlets4.csv") for r in ("r0", "r1", "r2")])
BG, INK, MUT, GRID, BLUE, RED = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2", "#2a78d6", "#c0392b"
x = np.log10(d.in_degree.values); xl = np.array([0.0, x.max()])  # lines extended to log10 = 0, the "origin" (in-degree 1, count 1)
fig, axs = plt.subplots(2, 2, figsize=(10, 7.5), facecolor=BG, sharex=True)
for ax, (c, title) in zip(axs.ravel(), G):
    ax.set_facecolor(BG)
    y = np.log10(d[c].clip(lower=1).values)
    ax.hist2d(x, y, bins=[np.linspace(0, x.max(), 80), np.linspace(0, y.max(), 80)], cmap="Blues", norm=LogNorm(), cmin=1)
    ax.set_xlim(0, np.log10(5e4)); ax.set_ylim(0, np.ceil(y.max()))
    ax.plot([0], [0], marker="o", ms=6, color=INK, zorder=5, clip_on=False)
    s, b = np.polyfit(x, y, 1)
    xe = np.array([0.0, 2.0]); xd = np.array([2.0, x.max()]); c1 = y.mean() - x.mean()
    ax.plot(xd, b + s * xd, color=RED, lw=1.8, label=f"fit: slope {s:.2f}"); ax.plot(xe, b + s * xe, color=RED, lw=1.2, ls=":")
    ax.plot(xd, c1 + xd, color=INK, lw=1.2, ls="--", label="slope 1 (reference, same centroid)"); ax.plot(xe, c1 + xe, color=INK, lw=1.0, ls=":")
    ax.set_title(title, loc="left", fontsize=10, color=INK); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9)
    ax.set_xticks([0, 1, 2, 3, 4]); ax.set_xticklabels(["$10^0$", "$10^1$", "$10^2$", "$10^3$", "$10^4$"])
    ax.set_yticks(range(0, int(np.ceil(y.max())) + 1, 2)); ax.set_yticklabels([f"$10^{{{t}}}$" for t in ax.get_yticks()])
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
for ax in axs[1]: ax.set_xlabel("in-degree of the hub node", fontsize=9.5, color=MUT)
for ax in axs[:, 0]: ax.set_ylabel("graphlet count", fontsize=9.5, color=MUT)
fig.suptitle("Graphlet count against in-degree, log-log (shading: hubs per cell; replicates pooled; hubs have in-degree 100 or more)\nblack dot: the origin (in-degree 1, count 1); dotted lines: extrapolation below the data", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .94), h_pad=2.0); fig.savefig("figures/graphlet4_loglog_indegree.png", dpi=200, facecolor=BG); print("ok")
