# Benchmark 1: directed 3-node graphlets of nodes with in-degree at least 100 (2026-12-09)

**Benchmark 1** is three replicates of the baseline model: `alpha=-1` (random per agent), random generator selection
(`non_random_generator_probability=0`), growth rate 0.1, 40 cycles, the `mf_seed_v4` seed network
(`inputs/mf_seed_v4`: the v3 seed with one edge removed from each of its 55 mutual pairs, so it is acyclic; Leiden labels recomputed on v4), `unbinned_age_sampling=true`, `theta=50` with Leiden CPM 0.01 labels, all four scoring weights 0.25.
Code: ARCANA v1.1-frozen. Each network has 1,208,027 nodes and 22.66 to 22.67 million edges.

## What was computed

For every node with in-degree at least 100 (28,752, 28,724 and 28,921 nodes in the three replicates) the number of
**induced** directed 3-node graphlets it takes part in. An edge s -> t means s cites t. A citation graph has no cycles,
so four connected 3-node graphlets occur:

| column | code | pattern | meaning |
|---|---|---|---|
| `g_021D_cocitation` | 021D | c -> a, c -> b | co-citation: a and b are co-cited by c |
| `g_021U_coupling` | 021U | a -> x, b -> x | bibliographic coupling: a and b share the reference x |
| `g_021C_chain` | 021C | a -> b -> c | citation chain |
| `g_030T_transitive` | 030T | a -> b, b -> c, a -> c | transitive triangle (a cites both b and c, and b cites c) |

The column names are `g_` + the standard MAN code (Mutual, Asymmetric, Null edge counts, plus a letter for the orientation: D = down, two edges
leave the centre; U = up, two edges enter the centre; C = chain; T = transitive) + a short name. The node counted can be any of the nodes in the pattern.

Each node therefore has a feature vector of length 4 (`data/bench1_r*_graphlets4.csv`). A count is the number of
triples containing the node in which the other two nodes are **not** linked to each other (induced). This is the graphlet convention; it is not
the usual definition of co-citation, in which a co-cited pair is any pair cited together and triadic closure is the subset of those pairs that are
also linked. A closed co-cited pair is a 030T, and so is a closed bibliographically coupled pair: a 030T (a -> b, b -> c, a -> c) is the pair (b, c)
co-cited by a with b citing c, and also the pair (a, b) coupled through c with a citing b. The non-induced pair counts (`cocitation_pairs`,
`coupling_pairs`) in the full file give the usual totals; see `../alpha_theta_2x2_2026-12-09/README.md` for closure fractions. A node can appear in a graphlet in different positions (orbits); the 10 orbit counts and
the usual non-induced co-citation and coupling pair counts and distinct-partner counts are in
`data/bench1_r*_graphlets_full.csv.gz`. The 021D and 021U totals mix positions: for a typical node 97% of the 021D count is the node
being co-cited (leaf), while about a third of the 021U count is the node being the shared reference (centre) and the rest is the node
as one of two coupled citers; the centre position grows as the square of the in-degree and makes up essentially all of the 021U count
for the top 1% of nodes (maximum 5 x 10^8).

## Result (quantiles over nodes, replicates r0 / r1 / r2)

| graphlet | median | 90th percentile | 99th percentile | max |
|---|---|---|---|---|
| 021D co-citation | 4,388 / 4,414 / 4,400 | 14,858 / 14,989 / 14,914 | 101,174 / 101,323 / 105,265 | 766,466 / 907,482 / 870,462 |
| 021U coupling | 64,674 / 67,358 / 64,040 | 259,626 / 269,611 / 262,693 | 10.1M / 9.9M / 10.6M | 636M / 936M / 869M |
| 021C chain | 8,151 / 8,107 / 8,092 | 33,118 / 33,307 / 32,891 | 245,288 / 241,043 / 245,662 | 2.7M / 4.1M / 4.6M |
| 030T transitive | 145 / 148 / 148 | 533 / 537 / 542 | 4,532 / 4,565 / 4,336 | 228,208 / 229,462 / 227,652 |

The medians and 90th percentiles agree between replicates to within 1 to 4 percent; the 99th percentile and the maximum vary more.
All summary statistics: `data/bench1_r*_graphlet_summary.csv`. Figure: `figures/graphlet4_distributions.png`.

## Conditioning on in-degree

Because the counts track in-degree, the nodes were also grouped into doubling in-degree bins (`data/graphlet_by_indegree_bin.csv`,
`figures/graphlet4_by_indegree.png`; replicates pooled; about 17,000 nodes fall in the lowest bin and about 450 in the
highest, per replicate. No node touches a mutual edge in these networks).

| graphlet | slope of log count on log in-degree | median count per unit of in-degree, lowest to highest bin | spread of log10 count: overall / within bins |
|---|---|---|---|
| 021D co-citation | 0.96 | 25 to 23 (falls 10%) | 0.34 / 0.12 |
| 021U coupling | 1.34 | 320 to 2,800 (rising) | 0.54 / 0.25 |
| 021C chain | 1.01 | 42 to 51 (rises 20%) | 0.42 / 0.25 |
| 030T transitive | 0.92 | 0.78, dips to 0.56, back to 0.85 | 0.48 / 0.35 |

- `figures/graphlet4_loglog_indegree.png` plots count against in-degree on log-log axes with the fitted slope and a slope-1 reference. Co-citation
  and chain follow the reference closely; coupling is not a straight line (nearly flat below in-degree about 300, then steeper than the
  fitted 1.34 above 1,000 and tightly clustered), so its single slope is only a summary; transitive triangles scatter widely around the line at low in-degree.
- The per-citation rates are not exactly constant. Compared with the replicate noise floor (next paragraph) the drift is real but modest:
  co-citation falls 10% across the bins (noise 0.2%), chain rises 20% (noise 3%), transitive triangles dip by about 30% in the middle bins
  and recover (noise 4%), coupling rises about 9-fold.
- Co-citation is proportional to in-degree (about 23 to 25 per citation received, the mean out-degree of a citer less one): once in-degree is fixed, 10th to 90th percentile differ by only a factor of about 1.2 (averaged over the bins). It carries almost nothing beyond in-degree.
- Chain is also proportional to in-degree (about 42 to 51 per citation).
- Coupling grows faster than in-degree (slope 1.34): the node-as-shared-reference term grows with the square of the in-degree.
- Transitive triangles are proportional to in-degree too, but keep the most spread within a bin (10th to 90th percentile differ by a factor of about 6, averaged over the bins): the most information beyond in-degree.

**Replicate noise floor.** `data/graphlet_by_indegree_bin_replicates.csv` gives the median count per unit of in-degree in each bin for each
replicate. The relative range between replicates (max minus min over the mean) is a median of 0.2% (max 0.5%) for co-citation, 3.1% (7.4%)
for chain, 3.8% (5.2%) for coupling and 4.1% (12.3%) for transitive triangles; the largest transitive value is in the 3200+ bin, which holds
only about 450 nodes per replicate. Differences between conditions smaller than these are not distinguishable from replicate noise.

## Caveats

- **Mutual edges.** The formulas assume a citation DAG. The v3 seed contained 110 mutual edges (55 same-year pairs); `mf_seed_v4` removes one
  edge of each pair, and the networks grown from v4 contain none, so no node is flagged (`touches_mutual_edge` is false for all) and the counts
  are exact. An earlier run on v3 networks had about 1,000 nodes per replicate adjacent to a mutual pair; those results were replaced by this run.
- **Missing id.** Node id 15722 does not exist: it is absent from the seed nodelist (26,686 seed rows, largest id 26,686) and from
  every edge. It is not an isolated node (the seed has none: every seed node has at least one edge). It is most likely the one isolated node that was dropped when the seed was cleaned, with the remaining ids not renumbered. Node ids are therefore
  0 to 1,208,027 with one gap, and the counting code sizes its arrays to the largest id, leaving an empty slot for the gap.
- **Validation.** The counts were checked against a brute-force enumeration of all 3-node subsets on three random citation-style
  graphs (`scripts/test_graphlet3.py`): all orbit counts matched.
- One benchmark, three replicates, one seed set.

## Contents

`scripts/graphlet3_nodes.py` (counting), `scripts/test_graphlet3.py` (brute-force check), `scripts/summarize_nodes.py` (quantile table and in-degree-conditioned summary), `scripts/plot_graphlet4_distributions.py` and
`scripts/plot_graphlet4_by_indegree.py` and `scripts/plot_graphlet4_loglog.py` (figures). Networks (434 MB each) are kept on the cluster in `/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/benchmark_1_v4/r{0,1,2}/output/` (jobs 13108820 to 13108822); the graphlet run was job 13110699, files `bench1v4_*` in `.../arcana/graphlet3/`.
