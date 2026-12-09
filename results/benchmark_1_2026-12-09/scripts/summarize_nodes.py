"""Quantile table and in-degree-conditioned summary for the node graphlet counts. Run from the results folder.
Writes data/graphlet_by_indegree_bin.csv and prints the numbers used in the README."""
import numpy as np, pandas as pd
G = ["g_021D_cocitation", "g_021U_coupling", "g_021C_chain", "g_030T_transitive"]
reps = ("r0", "r1", "r2")
full = {r: pd.read_csv(f"data/bench1_{r}_graphlets_full.csv.gz") for r in reps}
print("nodes:", {r: len(d) for r, d in full.items()}, "touching mutual:", {r: int(d.touches_mutual_edge.sum()) for r, d in full.items()})
for g in G:
    print(g)
    for q in (.5, .9, .99, 1.0):
        print(f"  q{q}:", " / ".join(f"{full[r][g].quantile(q):,.0f}" for r in reps))
d = pd.concat(full.values()); d = d[~d.touches_mutual_edge]
edges = [100, 200, 400, 800, 1600, 3200, 10**6]; labels = ["100-199", "200-399", "400-799", "800-1599", "1600-3199", "3200+"]
d["bin"] = pd.cut(d.in_degree, edges, right=False, labels=labels)
rows = []
for g in G:
    lg = np.log10(d[g].clip(lower=1)); sl = np.polyfit(np.log10(d.in_degree), lg, 1)[0]
    within = lg.groupby(d.bin, observed=True).std().mean()
    print(f"{g}: slope {sl:.2f}, sd overall {lg.std():.2f}, within bins {within:.2f}")
    for b, x in d.groupby("bin", observed=True):
        rows.append(dict(graphlet=g, in_degree_bin=b, nodes_all_replicates=len(x), p10=x[g].quantile(.1), median=x[g].median(), p90=x[g].quantile(.9),
                         median_per_in_degree=round((x[g] / x.in_degree).median(), 2), sd_log10=round(np.log10(x[g].clip(lower=1)).std(), 2)))
pd.DataFrame(rows).round(1).to_csv("data/graphlet_by_indegree_bin.csv", index=False)
print(pd.DataFrame(rows).groupby("in_degree_bin", observed=True).nodes_all_replicates.first())
for g in G:
    x = d[d.bin == "100-199"]; y = d[d.bin == "3200+"]
    r = lambda z: (z[g] / z.in_degree).median()
    ra = d[g] / d.in_degree
    print(g, "per-degree lowest->highest", round(r(x), 1), round(r(y), 1), "10-90 ratio within bin (mean):",
          round(np.mean([ (b[g]/b.in_degree).quantile(.9)/(b[g]/b.in_degree).quantile(.1) for _, b in d.groupby("bin", observed=True)]), 1))

# replicate noise floor: median count per unit of in-degree in each bin, per replicate
nf = []
dd = pd.concat([x.assign(rep=r) for r, x in full.items()]); dd = dd[~dd.touches_mutual_edge]
dd["bin"] = pd.cut(dd.in_degree, edges, right=False, labels=labels)
for g in G:
    for b in labels:
        m = [(x[g] / x.in_degree).median() for _, x in dd[dd.bin == b].groupby("rep")]
        nf.append(dict(graphlet=g, in_degree_bin=b, r0=m[0], r1=m[1], r2=m[2], max_over_min=max(m) / min(m), rel_range_pct=100 * (max(m) - min(m)) / np.mean(m)))
nf = pd.DataFrame(nf).round(3); nf.to_csv("data/graphlet_by_indegree_bin_replicates.csv", index=False)
print(nf.to_string())
print(nf.groupby("graphlet").rel_range_pct.agg(["median", "max"]).round(1))
