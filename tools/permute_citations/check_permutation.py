"""Check a permuted edge list against the original: same nodes' in- and out-degree, same cited-year profile for every citing paper, no self-citation,
duplicate reference or mutual pair. Usage: check_permutation.py original_edgelist.csv nodelist.csv permuted_edgelist.csv"""
import sys, numpy as np, pandas as pd
o = pd.read_csv(sys.argv[1]); nl = pd.read_csv(sys.argv[2], usecols=["node_id", "year"]); p = pd.read_csv(sys.argv[3])
yr = nl.set_index("node_id").year
n = int(nl.node_id.max()) + 1
print("edges original", len(o), "permuted", len(p))
for name, col in (("out-degree", "source"), ("in-degree", "target")):
    a = np.bincount(o[col], minlength=n); b = np.bincount(p[col], minlength=n); d = int(np.abs(a - b).sum())
    print(f"{name}: nodes whose degree differs {int((a != b).sum())}, total absolute difference {d}")
def profile(e): return e.assign(y=yr.reindex(e.target).values).groupby(["source", "y"]).size()
po, pp = profile(o), profile(p); df = pd.concat([po, pp], axis=1).fillna(0); print("citing papers whose cited-year profile differs:", int((df[0] != df[1]).groupby(level=0).any().sum()))
print("self-citations", int((p.source == p.target).sum()), "duplicate references", int(p.duplicated().sum()),
      "mutual pairs", int(p.merge(p.rename(columns={"source": "target", "target": "source"}), on=["source", "target"]).shape[0]))
same = o.merge(p, on=["source", "target"]).shape[0]; print(f"edges kept identical (source, target pair also in the original): {same / len(o):.3f}")
