"""Directed 3-node graphlet counts for nodes with in-degree >= a threshold.

Edge s -> t means s cites t. In a citation network (no mutual edges, no cycles) four connected 3-node graphlets occur:
  021D  cites two      c->a, c->b           (co-citation pattern: a and b are co-cited by c)   orbits: citer (centre), cited (leaf)
  021U  cited by two   a->x, b->x           (bibliographic coupling: a and b share the reference x)  orbits: cited (centre), citing (leaf)
  021C  chain          a->b->c              orbits: start, middle, end
  030T  transitive     a->b, b->c, a->c     orbits: source, middle, sink
Counts are INDUCED (the other two nodes are not adjacent), as in the standard graphlet degree. The non-induced
co-citation and coupling pair counts, and the numbers of distinct partners, are reported too.
Usage: graphlet3_hubs.py edgelist.csv nodelist.csv out_prefix [min_in_degree=100]
"""
import sys, numpy as np, pandas as pd, scipy.sparse as sp

ORBITS = ["cocit_centre", "cocit_leaf", "coup_centre", "coup_leaf", "chain_start", "chain_mid", "chain_end",
          "trans_source", "trans_mid", "trans_sink"]

def load_adjacency(edgelist, n):
    e = pd.read_csv(edgelist, dtype=np.int64)
    A = sp.csr_matrix((np.ones(len(e), dtype=np.int32), (e.source.values, e.target.values)), shape=(n, n))
    A.sum_duplicates(); A.data[:] = 1
    return A

def checks(A):
    return dict(mutual_edges=int(A.multiply(A.T).nnz), self_loops=int(A.diagonal().sum()), edges=int(A.nnz))

def graphlet_counts(A, nodes):
    A = A.tocsr(); AT = A.T.tocsr(); n = A.shape[0]
    out = np.diff(A.indptr).astype(np.int64); inn = np.diff(AT.indptr).astype(np.int64)
    mI = np.zeros(n, bool); mO = np.zeros(n, bool)
    rows = []
    for v in nodes:
        I = AT.indices[AT.indptr[v]:AT.indptr[v + 1]]      # citers of v
        O = A.indices[A.indptr[v]:A.indptr[v + 1]]         # references of v
        dI, dO = len(I), len(O)
        mI[I] = True; mO[O] = True
        tI = A[I].indices                                   # targets of the citers' edges
        tO = A[O].indices                                   # targets of the references' edges
        sI = AT[O].indices                                  # citers of the references
        eII = int(mI[tI].sum()); eIO = int(mO[tI].sum()); eOO = int(mO[tO].sum())
        sum_out_I = len(tI); sum_out_O = len(tO); sum_in_O = len(sI); sum_in_I = int(inn[I].sum())
        c = dict(node_id=v, in_degree=dI, out_degree=dO)
        c["cocit_centre"] = dO * (dO - 1) // 2 - eOO
        c["cocit_leaf"] = sum_out_I - dI - eII - eIO
        c["coup_centre"] = dI * (dI - 1) // 2 - eII
        c["coup_leaf"] = sum_in_O - dO - eIO - eOO
        c["chain_start"] = sum_out_O - eOO
        c["chain_mid"] = dI * dO - eIO
        c["chain_end"] = sum_in_I - eII
        c["trans_source"] = eOO; c["trans_mid"] = eIO; c["trans_sink"] = eII
        c["cocitation_pairs"] = sum_out_I - dI              # non-induced: (citer c, other node b) with c->v, c->b
        c["coupling_pairs"] = sum_in_O - dO                 # non-induced: (reference x, other citer b) with v->x, b->x
        c["cocited_partners"] = max(len(np.unique(tI)) - 1, 0)      # distinct nodes co-cited with v at least once
        c["coupled_partners"] = max(len(np.unique(sI)) - 1, 0)      # distinct nodes sharing a reference with v
        rows.append(c)
        mI[I] = False; mO[O] = False
    df = pd.DataFrame(rows)
    df["g_021D_cocitation"] = df.cocit_centre + df.cocit_leaf
    df["g_021U_coupling"] = df.coup_centre + df.coup_leaf
    df["g_021C_chain"] = df.chain_start + df.chain_mid + df.chain_end
    df["g_030T_transitive"] = df.trans_source + df.trans_mid + df.trans_sink
    return df

if __name__ == "__main__":
    edgelist, nodelist, prefix = sys.argv[1:4]; thr = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    nl = pd.read_csv(nodelist, usecols=["node_id", "in_degree", "out_degree"]); n = int(nl.node_id.max()) + 1
    missing = sorted(set(range(n)) - set(nl.node_id))
    print("node ids absent from the nodelist (not nodes; they get an empty slot in the arrays):", missing[:10], flush=True)
    A = load_adjacency(edgelist, n); ck = checks(A); print("checks", ck, flush=True)
    inn = np.diff(A.T.tocsr().indptr); assert (inn == nl.set_index("node_id").in_degree.reindex(range(n)).fillna(0).astype(int).values).all(), "in-degree differs from nodelist"
    hubs = np.where(inn >= thr)[0]; print("hubs", len(hubs), "of", n, flush=True)
    df = graphlet_counts(A, hubs)
    # the formulas assume no mutual edges (a citation DAG); flag hubs that are, or are adjacent to, an end of a mutual edge
    M = A.multiply(A.T).tocoo(); ends = np.unique(np.concatenate([M.row, M.col]))
    touched = np.unique(np.concatenate([ends, (A + A.T).tocsr()[ends].indices])) if len(ends) else ends
    df["touches_mutual_edge"] = df.node_id.isin(touched)
    df.to_csv(prefix + "_hub_graphlets_full.csv", index=False)
    FOUR = ["g_021D_cocitation", "g_021U_coupling", "g_021C_chain", "g_030T_transitive"]
    df[["node_id", "in_degree", "out_degree"] + FOUR + ["touches_mutual_edge"]].to_csv(prefix + "_hub_graphlets4.csv", index=False)   # feature vector of length 4
    q = [0, .25, .5, .75, .9, .99, 1]
    cols = ORBITS + ["g_021D_cocitation", "g_021U_coupling", "g_021C_chain", "g_030T_transitive", "cocitation_pairs", "coupling_pairs", "cocited_partners", "coupled_partners"]
    s = df[cols].quantile(q).T; s.columns = ["min", "q25", "median", "q75", "q90", "q99", "max"]; s["mean"] = df[cols].mean()
    s.round(1).to_csv(prefix + "_hub_graphlet_summary.csv"); print(s.round(0).to_string())
