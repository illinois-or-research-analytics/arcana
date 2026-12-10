"""Graphlet counts, on a permuted (null) edge list, for a given set of node ids, so they can be compared node by node with the observed counts
(the permutation preserves every node's in- and out-degree, so the same nodes are comparable).
Usage: graphlet_null_nodes.py null_edgelist.csv nodelist.csv ids.txt out.csv.gz   (ids.txt: one node id per line)
Uses graphlet3_nodes.py (results/benchmark_1_2026-12-09/scripts) from the same directory or on PYTHONPATH."""
import sys, numpy as np, pandas as pd
from graphlet3_nodes import load_adjacency, checks, graphlet_counts
edgelist, nodelist, ids, out = sys.argv[1:5]
n = int(pd.read_csv(nodelist, usecols=["node_id"]).node_id.max()) + 1
A = load_adjacency(edgelist, n); print("checks", checks(A), flush=True)
nodes = np.unique(np.loadtxt(ids, dtype=np.int64)); print("nodes", len(nodes), flush=True)
df = graphlet_counts(A, nodes); df.to_csv(out, index=False); print("wrote", out, len(df), flush=True)
