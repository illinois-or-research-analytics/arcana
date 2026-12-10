"""Observed / null ratios of the four graphlet counts and of the closed shares, by in-degree bin and node type (seed/agent), per condition, 3 replicates.
Ratio = sum over the nodes of the stratum of the observed count / sum of the null count (same nodes: the permutation keeps every node's degrees).
Low bins (0-10, 11-100) use the stratified samples (uniform within stratum, so the ratio of sums is unbiased); bins >=101 use every node."""
import glob, warnings, numpy as np, pandas as pd
PATH = {"B1": "../benchmark_1_2026-12-09/data/bench1_r{}_graphlets_full.csv.gz", "B2": "../benchmark_2_alphahi_thetahi_2026-12-09/data/bench2_r{}_graphlets_full.csv.gz",
        "B3": "data/b3_r{}_graphlets_full.csv.gz", "B4": "data/b4_r{}_graphlets_full.csv.gz"}
G = {"cocitation": "g_021D_cocitation", "coupling": "g_021U_coupling", "chain": "g_021C_chain", "transitive": "g_030T_transitive"}
EDGES = [0, 11, 101, 1001, 10001, 10**9]; LAB = ["0-10", "11-100", "101-1000", "1001-10000", "10001+"]
warnings.filterwarnings("ignore"); rows = []
for k in PATH:
    for r in range(3):
        nul = pd.read_csv(glob.glob(f"data/null/null_{k}_r{r}_s*_graphlets_full.csv.gz")[0]).set_index("node_id")
        hi = pd.read_csv(PATH[k].format(r)); hi = hi[hi.in_degree >= 101]
        lo = pd.read_csv(f"data/lowbins_sample_by_type/{k}_r{r}_sample.csv")
        obs = pd.concat([hi, lo]).drop_duplicates("node_id").set_index("node_id")
        obs = obs.loc[obs.index.intersection(nul.index)]; n = nul.loc[obs.index]
        keep = (obs.in_degree == n.in_degree).values   # one unrepairable edge was dropped in a few networks: its two end nodes differ by 1
        if not keep.all(): print(k, r, "nodes excluded (in-degree differs):", int((~keep).sum()))
        obs, n = obs[keep], n[keep]
        obs["type"] = np.where(obs.index <= 26686, "seed", "agent"); obs["bin"] = pd.cut(obs.in_degree, EDGES, right=False, labels=LAB)
        for (b, t), x in obs.groupby(["bin", "type"], observed=True):
            if len(x) < 10: continue
            y = n.loc[x.index]; d = {"cell": k, "rep": r, "bin": b, "type": t, "n": len(x)}
            for nm, c in G.items(): d["ratio_" + nm] = x[c].sum() / max(y[c].sum(), 1)
            d["closed_cocit_obs"] = (x.trans_sink + x.trans_mid).sum() / x.cocitation_pairs.sum(); d["closed_cocit_null"] = (y.trans_sink + y.trans_mid).sum() / y.cocitation_pairs.sum()
            d["closed_coup_obs"] = (x.trans_mid + x.trans_source).sum() / x.coupling_pairs.sum(); d["closed_coup_null"] = (y.trans_mid + y.trans_source).sum() / y.coupling_pairs.sum()
            rows.append(d)
df = pd.DataFrame(rows); df.to_csv("data/observed_vs_null_replicates.csv", index=False)
agg = df.groupby(["cell", "bin", "type"], observed=True).agg(n=("n", "sum"), **{c: (c, "median") for c in df.columns if c.startswith(("ratio", "closed"))}, tr_min=("ratio_transitive", "min"), tr_max=("ratio_transitive", "max")).reset_index()
agg["bin"] = pd.Categorical(agg.bin, LAB, ordered=True); agg = agg.sort_values(["cell", "type", "bin"]); agg.to_csv("data/observed_vs_null.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(agg.round(3).to_string(index=False))
