"""One network: count observed and N degree-preserving null networks with node_triad_features, aggregate by node type and in-degree bin.
Usage: run_network.py <condition> <rep> <dir with nodelist.csv, edgelist.csv> <network index>. Rerun-safe."""
import os, subprocess, sys, numpy as np, pandas as pd
P = "/projects/illinois/eng/cs/chackoge/illinoiscomputes"
NM, COUNT = f"{P}/arcana/null_model", f"{P}/graphlet_orbits/node_triad_features"
cond, rep, d, idx = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
NNULL = 5
os.makedirs(f"{cond}_r{rep}", exist_ok=True); os.chdir(f"{cond}_r{rep}")
nl = pd.read_csv(f"{d}/nodelist.csv", usecols=["node_id", "type", "in_degree"])

def aggregate(features, kind, seed):
    f = pd.read_csv(features).merge(nl, on="node_id"); assert len(f) == len(nl)
    m = pd.DataFrame({"type": f.type,
        "bin": pd.cut(f.in_degree, [-1, 0, 10, 100, 1000, 10**9], labels=["0", "1-10", "11-100", "101-1000", "1001+"]).astype(str),
        "n": 1,
        "cocit_pairs": f["021D_leaf"] + f["030T_sink"] + f["030T_mid"], "cocit_closed": f["030T_sink"] + f["030T_mid"],
        "coup_pairs": f["021U_leaf"] + f["030T_src"] + f["030T_mid"], "coup_closed": f["030T_src"] + f["030T_mid"],
        "p021D": f["021D"], "p021U": f["021U"], "p021C": f["021C"], "p030T": f["030T"], "p030C": f["030C"]})
    mutual = int(f[["111D", "111U", "201", "120D", "120U", "120C", "210", "300"]].to_numpy().sum()); assert mutual == 0, mutual
    a = m.groupby(["type", "bin"]).sum().reset_index()
    a.insert(0, "seed", seed); a.insert(0, "kind", kind); a.insert(0, "rep", rep); a.insert(0, "condition", cond)
    return a

def count(edges, out):
    subprocess.run([COUNT, f"{d}/nodelist.csv", edges, out], check=True)

count(f"{d}/edgelist.csv", "node_features.csv")
rows = [aggregate("node_features.csv", "observed", 0)]
for k in range(NNULL):
    seed = 1001 + 100 * idx + k
    for attempt in range(20):  # a null that had to drop an unrepairable edge is redrawn with a new seed
        log = subprocess.run([f"{P}/graphlet_orbits/sys2x3/permute_citations", f"{d}/edgelist.csv", f"{d}/nodelist.csv", "null_edges.csv", str(seed)], check=True, capture_output=True, text=True)
        print(log.stdout, log.stderr, flush=True)
        if "dropped 0," in log.stdout + log.stderr: break
        seed += 10000
    else: raise SystemExit("no permutation without dropped edges in 20 seeds")
    ck = subprocess.run([sys.executable, f"{NM}/check_permutation.py", f"{d}/edgelist.csv", f"{d}/nodelist.csv", "null_edges.csv"], check=True, capture_output=True, text=True).stdout
    print(ck, flush=True)
    assert ck.count("nodes whose degree differs 0,") == 2 and "profile differs: 0" in ck and "self-citations 0 duplicate references 0 mutual pairs 0" in ck
    count("null_edges.csv", "null_features.csv")
    rows.append(aggregate("null_features.csv", "null", seed))
    os.remove("null_edges.csv"); os.remove("null_features.csv")
pd.concat(rows).to_csv("aggregate.csv", index=False)
print("done", cond, rep)
