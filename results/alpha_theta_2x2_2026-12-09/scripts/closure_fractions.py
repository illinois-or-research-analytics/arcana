"""Triadic closure as a subset of co-cited pairs and of bibliographically coupled pairs, for the four alpha x theta cells.
For a node v, from the orbit counts (all non-induced pair counts are counted as (citer, other node) incidences, i.e. weighted by co-citation strength):
  co-cited pairs     cocitation_pairs = sum over citers c of v of (out-degree(c) - 1); a pair (v, b) is closed if v and b are linked
                     closed co-cited pairs  = trans_sink (b cites v) + trans_mid (v cites b)
  coupled pairs      coupling_pairs   = sum over references x of v of (in-degree(x) - 1); a pair (v, b) is closed if v and b are linked
                     closed coupled pairs   = trans_mid (b cites v) + trans_source (v cites b)
trans_mid appears in both: a transitive triangle is a closed co-cited pair and a closed coupled pair at once. Run from this results folder."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_{}_graphlets_full.csv.gz",
        "B3": "data/b3_{}_graphlets_full.csv.gz", "B4": "data/b4_{}_graphlets_full.csv.gz"}
NAME = {"B1": "alpha random, theta 50", "B2": "alpha 0.95, theta 1e6", "B3": "alpha random, theta 1e6", "B4": "alpha 0.95, theta 50"}
COL = {"B1": "#2a78d6", "B2": "#c0392b", "B3": "#1a9850", "B4": "#e08a00"}
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
rows = []; R = {}
for k, p in PATH.items():
    reps = []
    for r in ("r0", "r1", "r2"):
        d = pd.read_csv(p.format(r)); d["bin"] = pd.cut(d.in_degree, edges, right=False, labels=labels)
        d["f_cocit"] = (d.trans_sink + d.trans_mid) / d.cocitation_pairs
        d["f_coup"] = (d.trans_mid + d.trans_source) / d.coupling_pairs.replace(0, np.nan)
        d["cocit_link_is_citing"] = d.trans_mid / (d.trans_sink + d.trans_mid).replace(0, np.nan)   # share of closed co-cited pairs where v cites the partner
        g = d.groupby("bin", observed=True)
        reps.append(pd.DataFrame({"f_cocit": g.f_cocit.median(), "f_coup": g.f_coup.median(), "f_cocit_all": g.apply(lambda x: (x.trans_sink + x.trans_mid).sum() / x.cocitation_pairs.sum()),
                                  "f_coup_all": g.apply(lambda x: (x.trans_mid + x.trans_source).sum() / x.coupling_pairs.sum()),
                                  "mid_share_of_closed_cocit": g.apply(lambda x: x.trans_mid.sum() / (x.trans_sink + x.trans_mid).sum())}))
    R[k] = reps
    for lb in labels:
        row = dict(cell=k, in_degree_bin=lb)
        for c in reps[0].columns:
            v = np.array([x.loc[lb, c] for x in reps]); row[c + "_mean"] = v.mean(); row[c + "_min"] = v.min(); row[c + "_max"] = v.max()
        rows.append(row)
T = pd.DataFrame(rows); T.round(4).to_csv("data/closure_fractions_by_bin.csv", index=False)
print(T[["cell", "in_degree_bin", "f_cocit_mean", "f_cocit_min", "f_cocit_max", "f_coup_mean", "f_coup_min", "f_coup_max", "f_cocit_all_mean", "f_coup_all_mean", "mid_share_of_closed_cocit_mean"]].round(3).to_string())
BG, INK, MUT, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"; xs = np.arange(len(labels))
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), facecolor=BG, sharey=True)
for ax, (col, ttl) in zip(axs, [("f_cocit", "share of co-cited pairs that are linked"), ("f_coup", "share of bibliographically coupled pairs that are linked")]):
    ax.set_facecolor(BG); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUT, length=0, labelsize=9, labelleft=True)
    for k in R:
        m = np.array([x[col].values for x in R[k]]); ax.fill_between(xs, m.min(0), m.max(0), color=COL[k], alpha=.25, lw=0)
        ax.plot(xs, m.mean(0), color=COL[k], lw=1.7, marker="o", ms=4, label=NAME[k])
    ax.set_yscale("log"); ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=8.5, color=MUT); ax.set_title(ttl, loc="left", fontsize=10, color=INK)
    ax.set_xlabel("in-degree of the node", fontsize=9.5, color=MUT)
axs[0].set_ylabel("median over nodes of the closed fraction", fontsize=9.5, color=MUT); axs[1].legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
fig.suptitle("Triadic closure within co-citation and within bibliographic coupling (line: mean of 3 replicate medians; band: range)", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig("figures/closure_fractions.png", dpi=200, facecolor=BG)
