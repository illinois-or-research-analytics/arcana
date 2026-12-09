"""Check graphlet3_nodes.py against a brute-force enumeration of all 3-node subsets on small random DAGs."""
import itertools, numpy as np, scipy.sparse as sp, pandas as pd
from graphlet3_nodes import graphlet_counts, ORBITS
def brute(E, n):
    cnt = {v: dict.fromkeys(ORBITS, 0) for v in range(n)}
    for tri in itertools.combinations(range(n), 3):
        ed = [(a, b) for a in tri for b in tri if a != b and (a, b) in E]
        adj = {frozenset(e) for e in ed}
        if len(adj) < 2: continue
        o = {v: sum(1 for e in ed if e[0] == v) for v in tri}; i = {v: sum(1 for e in ed if e[1] == v) for v in tri}
        if len(adj) == 2:
            for v in tri:
                if o[v] == 2: cnt[v]["cocit_centre"] += 1
                elif i[v] == 2: cnt[v]["coup_centre"] += 1
                elif o[v] == 1 and i[v] == 1: cnt[v]["chain_mid"] += 1
            if any(o[v] == 2 for v in tri):
                for v in tri:
                    if o[v] == 0: cnt[v]["cocit_leaf"] += 1
            elif any(i[v] == 2 for v in tri):
                for v in tri:
                    if i[v] == 0: cnt[v]["coup_leaf"] += 1
            else:
                for v in tri:
                    if i[v] == 0: cnt[v]["chain_start"] += 1
                    if o[v] == 0: cnt[v]["chain_end"] += 1
        else:
            for v in tri:
                if o[v] == 2: cnt[v]["trans_source"] += 1
                elif i[v] == 2: cnt[v]["trans_sink"] += 1
                else: cnt[v]["trans_mid"] += 1
    return pd.DataFrame(cnt).T
rng = np.random.default_rng(1)
for p in (0.1, 0.3, 0.6):
    n = 45; E = {(i, j) for i in range(n) for j in range(i) if rng.random() < p}
    A = sp.csr_matrix((np.ones(len(E)), ([a for a, b in E], [b for a, b in E])), shape=(n, n))
    got = graphlet_counts(A, range(n)).set_index("node_id")[ORBITS]; ref = brute(E, n)[ORBITS]
    assert (got.values == ref.values).all(), (p, (got - ref).abs().sum())
    print("p", p, "edges", len(E), "all", n * len(ORBITS), "orbit counts match; total triads", int(ref.values.sum() // 3))
