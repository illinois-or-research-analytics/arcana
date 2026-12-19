"""Combine the per-network aggregates: observed over mean of the nulls per replicate, then median and range over replicates."""
import glob, numpy as np, pandas as pd
A = pd.concat([pd.read_csv(f, dtype={"bin": str}, keep_default_na=False) for f in glob.glob("*_r*/aggregate.csv")])  # "null" is a label here, not a missing value
assert A.groupby(["condition", "rep"]).ngroups == 18 and (A.groupby(["condition", "rep"]).seed.nunique() == 6).all()
SUM = ["n", "cocit_pairs", "cocit_closed", "coup_pairs", "coup_closed", "p021D", "p021U", "p021C", "p030T", "p030C"]
A = pd.concat([A, A.groupby(["condition", "rep", "kind", "seed", "type"])[SUM].sum().reset_index().assign(bin="all")])
K = ["condition", "rep", "type", "bin"]
obs = A[A.kind == "observed"].set_index(K)[SUM]
nul = A[A.kind == "null"].groupby(K)[SUM].mean().reindex(obs.index)
assert np.allclose(obs.n, nul.n)
R = pd.DataFrame({"n": obs.n})
for s in ["cocit", "coup"]:
    R[f"closed_{s}_obs"] = obs[f"{s}_closed"] / obs[f"{s}_pairs"]; R[f"closed_{s}_null"] = nul[f"{s}_closed"] / nul[f"{s}_pairs"]
for c in ["cocit_pairs", "coup_pairs", "p021D", "p021U", "p021C", "p030T"]:
    R["ratio_" + c] = obs[c] / nul[c]
# spread of 030T across the five nulls of one network, relative to their mean
x = A[A.kind == "null"].groupby(K).p030T; R["null_030T_cv"] = (x.std() / x.mean()).reindex(R.index)
R = R.reset_index(); R.to_csv("per_replicate.csv", index=False)
M = R[R.n >= 10].drop(columns="rep").groupby(["condition", "type", "bin"]).agg(["median", "min", "max"])
M.columns = ["_".join(c) for c in M.columns]; M = M.reset_index()
P = M.condition.str.split("_", expand=True); M["alpha"] = P[0].map({"alphalo": "0.05", "alphar": "random", "alphahi": "0.95"}); M["theta"] = P[1].map({"thetalo": "theta 50", "thetahi": "theta 1e6"})
M.to_csv("summary.csv", index=False)
pd.set_option("display.width", 250)
order = [f"{a}_{t}" for t in ["thetalo", "thetahi"] for a in ["alphalo", "alphar", "alphahi"]]
for t in ["agent", "seed"]:
    m = M[M.type == t].set_index(["condition", "bin"])
    for c in ["closed_cocit_obs", "closed_cocit_null", "closed_coup_obs", "closed_coup_null", "ratio_p030T", "ratio_cocit_pairs", "ratio_coup_pairs", "ratio_p021C", "n"]:
        print(f"\n== {t} {c} (median of 3)"); print(m[c + "_median"].unstack().reindex(index=order, columns=["0", "1-10", "11-100", "101-1000", "1001+", "all"]).round(4).to_string())
print("\nmax null CV of 030T:", R[R.n >= 10].null_030T_cv.max())
r = R[(R.type == "agent") & (R.n >= 10)]
print("\nagent 030T ratio, min/max over replicates"); print(r.groupby(["condition", "bin"]).ratio_p030T.agg(["min", "max"]).unstack().round(2).to_string())
