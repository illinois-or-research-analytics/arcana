"""Build mf_seed_v4 from mf_seed_v3: delete one randomly chosen edge from every mutual pair (A->B and B->A).

The v3 seed has 55 mutual pairs, all between nodes of the same year, and four small groups of nodes with extra cycles.
Choosing the deleted direction at random for each pair leaves a cycle in most draws, so the random draw (numpy-free,
random.Random(seed)) is repeated for seed = 0, 1, 2, ... and the first draw that leaves the whole network acyclic is used.
Usage: python3 make_seed_v4.py ../mf_seed_v3 .
"""
import sys, os, random, collections, pandas as pd
sys.setrecursionlimit(100000)
src, dst = sys.argv[1], sys.argv[2]
e = pd.read_csv(os.path.join(src, "seed_edgelist_v3.csv")); E = set(zip(e.source.tolist(), e.target.tolist()))
pairs = sorted({(min(a, b), max(a, b)) for a, b in E if (b, a) in E})

def has_cycle(edges):
    g = collections.defaultdict(list)
    for a, b in edges: g[a].append(b)
    idx, low, st, on, c, found = {}, {}, [], set(), [0], [False]
    def sc(v):
        idx[v] = low[v] = c[0]; c[0] += 1; st.append(v); on.add(v)
        for w in g.get(v, ()):
            if w not in idx: sc(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            n = 0
            while True:
                w = st.pop(); on.discard(w); n += 1
                if w == v: break
            if n > 1: found[0] = True
    for v in list(g):
        if v not in idx: sc(v)
    return found[0]

for seed in range(10000):
    r = random.Random(seed); removed = [(a, b) if r.random() < 0.5 else (b, a) for a, b in pairs]
    F = E - set(removed)
    if not has_cycle(F): break
else: raise SystemExit("no acyclic draw found")
print("mutual pairs", len(pairs), "| random seed used", seed, "| edges removed", len(removed), "| edges kept", len(F))
rem = set(removed)
keep = [(a, b) not in rem for a, b in zip(e.source.tolist(), e.target.tolist())]   # keep the v3 row order
e[keep].to_csv(os.path.join(dst, "seed_edgelist_v4.csv"), index=False)
pd.DataFrame(sorted(removed), columns=["source", "target"]).to_csv(os.path.join(dst, "removed_edges_v3_to_v4.csv"), index=False)
pd.read_csv(os.path.join(src, "seed_nodelist_v3.csv")).to_csv(os.path.join(dst, "seed_nodelist_v4.csv"), index=False)
