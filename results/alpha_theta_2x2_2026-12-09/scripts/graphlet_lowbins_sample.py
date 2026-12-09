"""Directed 3-node graphlet counts for a random sample of nodes in the low in-degree bins 0-10 and 11-100 of one network.
Usage: graphlet_lowbins_sample.py edgelist.csv nodelist.csv out_prefix seed [sample_per_bin=5000]
Writes out_prefix_sample.csv (node_id, in_degree, out_degree, bin, the four graphlet counts) and out_prefix_population.csv (nodes per bin).
Uses graphlet3_nodes.py (same directory). Node ids absent from the nodelist (a gap in the ids) are not nodes and are never sampled."""
import sys, time, numpy as np, pandas as pd
from graphlet3_nodes import load_adjacency, checks, graphlet_counts
edgelist, nodelist, prefix, seed = sys.argv[1:5]; per = int(sys.argv[5]) if len(sys.argv) > 5 else 5000
nl = pd.read_csv(nodelist, usecols=["node_id", "in_degree", "out_degree"]); n = int(nl.node_id.max()) + 1
A = load_adjacency(edgelist, n); print("checks", checks(A), flush=True)
inn = np.diff(A.T.tocsr().indptr); assert (inn == nl.set_index("node_id").in_degree.reindex(range(n)).fillna(0).astype(int).values).all()
ids = nl.node_id.values.astype(np.int64); indeg = inn[ids]
bins = {"0-10": (indeg <= 10), "11-100": (indeg >= 11) & (indeg <= 100)}
rng = np.random.default_rng(int(seed)); FOUR = ["g_021D_cocitation", "g_021U_coupling", "g_021C_chain", "g_030T_transitive"]
pop = []; parts = []; t0 = time.time()
for lb, m in bins.items():
    cand = np.sort(ids[m]); pop.append(dict(in_degree_bin=lb, nodes=len(cand), sampled=min(per, len(cand))))
    pick = np.sort(rng.choice(cand, size=min(per, len(cand)), replace=False))
    df = graphlet_counts(A, pick); df["bin"] = lb; parts.append(df[["node_id", "in_degree", "out_degree", "bin"] + FOUR])
    print(lb, len(cand), "nodes,", len(pick), "sampled,", f"{time.time() - t0:.0f}s", flush=True)
pd.concat(parts).to_csv(prefix + "_sample.csv", index=False); pd.DataFrame(pop).to_csv(prefix + "_population.csv", index=False); print("done", flush=True)
