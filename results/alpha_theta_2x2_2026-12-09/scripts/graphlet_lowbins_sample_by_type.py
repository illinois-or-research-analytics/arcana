"""Directed 3-node graphlet counts for a random sample of nodes in the low in-degree bins 0-10 and 11-100 of one network, sampled separately for seed
and agent nodes (column `type` of the nodelist). Usage: graphlet_lowbins_sample_by_type.py edgelist.csv nodelist.csv out_prefix seed [sample_per_stratum=5000]
Writes out_prefix_sample.csv (node_id, in_degree, out_degree, bin, type, the four counts) and out_prefix_population.csv (nodes per bin and type).
Uses graphlet3_nodes.py (same directory). Strata with fewer nodes than the sample size are taken in full."""
import sys, time, numpy as np, pandas as pd
from graphlet3_nodes import load_adjacency, checks, graphlet_counts
edgelist, nodelist, prefix, seed = sys.argv[1:5]; per = int(sys.argv[5]) if len(sys.argv) > 5 else 5000
nl = pd.read_csv(nodelist, usecols=["node_id", "type", "in_degree", "out_degree"]); n = int(nl.node_id.max()) + 1
A = load_adjacency(edgelist, n); print("checks", checks(A), flush=True)
inn = np.diff(A.T.tocsr().indptr); assert (inn == nl.set_index("node_id").in_degree.reindex(range(n)).fillna(0).astype(int).values).all()
nl["bin"] = np.where(nl.in_degree <= 10, "0-10", np.where(nl.in_degree <= 100, "11-100", "high"))
rng = np.random.default_rng(int(seed)); FOUR = ["g_021D_cocitation", "g_021U_coupling", "g_021C_chain", "g_030T_transitive"]
pop = []; parts = []; t0 = time.time()
for lb in ("0-10", "11-100"):
    for ty in ("seed", "agent"):
        cand = np.sort(nl.node_id[(nl.bin == lb) & (nl.type == ty)].values.astype(np.int64)); k = min(per, len(cand))
        pop.append(dict(in_degree_bin=lb, type=ty, nodes=len(cand), sampled=k))
        df = graphlet_counts(A, np.sort(rng.choice(cand, size=k, replace=False))); df["bin"] = lb; df["type"] = ty
        parts.append(df[["node_id", "in_degree", "out_degree", "bin", "type"] + FOUR]); print(lb, ty, len(cand), "nodes,", k, "sampled,", f"{time.time() - t0:.0f}s", flush=True)
pd.concat(parts).to_csv(prefix + "_sample.csv", index=False); pd.DataFrame(pop).to_csv(prefix + "_population.csv", index=False); print("done", flush=True)
