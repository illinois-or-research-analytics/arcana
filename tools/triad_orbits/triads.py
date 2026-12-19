"""Network-wide numbers of open co-citation (021D), open coupling (021U) and closed (030T) triads, observed and null.
Each triad has three nodes, so the participation summed over all nodes is three times the number of triads."""
import glob, pandas as pd
A = pd.concat([pd.read_csv(f, keep_default_na=False) for f in glob.glob("*_r*/aggregate.csv")])  # "null" is a label
g = A.groupby(["condition", "rep", "kind", "seed"])[["p021D", "p021U", "p030T"]].sum()
assert (g % 3 == 0).all().all()
g = (g // 3).groupby(["condition", "rep", "kind"]).mean()            # mean over the five nulls
g.columns = ["open_cocitation", "open_coupling", "closed_triangle"]
L = g.rename_axis(columns="measure").stack().rename("count").reset_index()
w = L.pivot_table(index=["condition", "measure", "rep"], columns="kind", values="count")
w["ratio"] = w.observed / w["null"]
s = w.groupby(["condition", "measure"]).agg(["median", "min", "max"]); s.columns = ["_".join(c) for c in s.columns]; s = s.reset_index()
P = s.condition.str.split("_", expand=True)
s["alpha"] = P[0].map({"alphalo": "0.05", "alphar": "random", "alphahi": "0.95"}); s["theta"] = P[1].map({"thetalo": "theta 50", "thetahi": "theta 1e6"})
s.to_csv("triad_totals.csv", index=False)
def num(x): return f"{x/1e9:.2f}B" if x >= 1e9 else f"{x/1e6:.2f}M"
print("| alpha | theta | measure | observed | null | observed / null |\n|---|---|---|---|---|---|")
for m, label in [("open_cocitation", "open co-citation (021D)"), ("open_coupling", "open coupling (021U)"), ("closed_triangle", "closed triangle (030T)")]:
    for t in ["theta 50", "theta 1e6"]:
        for a in ["0.05", "random", "0.95"]:
            r = s[(s.measure == m) & (s.theta == t) & (s.alpha == a)].iloc[0]
            print(f"| {a} | {t.split()[1]} | {label} | {num(r.observed_median)} | {num(r.null_median)} | {r.ratio_median:.2f} |")
