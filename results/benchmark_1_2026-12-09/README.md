# Benchmark 1: directed 3-node graphlets of hub nodes (2026-12-09)

**Benchmark 1** is three replicates of the baseline model: `alpha=-1` (random per agent), random generator selection
(`non_random_generator_probability=0`), growth rate 0.1, 40 cycles, the `mf_seed_v3` seed network
(`inputs/mf_seed_v3`), `unbinned_age_sampling=true`, `theta=50` with Leiden CPM 0.01 labels, all four scoring weights 0.25.
Code: ARCANA v1.1-frozen. Each network has 1,208,027 nodes and 22.66 to 22.70 million edges.

## What was computed

For every node with in-degree at least 100 (28,265, 28,806 and 28,816 nodes in the three replicates) the number of
**induced** directed 3-node graphlets it takes part in. An edge s -> t means s cites t. A citation graph has no cycles,
so four connected 3-node graphlets occur:

| graphlet | pattern | meaning |
|---|---|---|
| 021D | c -> a, c -> b | co-citation: a and b are co-cited by c |
| 021U | a -> x, b -> x | bibliographic coupling: a and b share the reference x |
| 021C | a -> b -> c | citation chain |
| 030T | a -> b, b -> c, a -> c | transitive triangle |

Each node therefore has a feature vector of length 4 (`data/bench1_r*_hub_graphlets4.csv`). A count is the number of
triples containing the node in which the other two nodes are **not** linked to each other (induced); a co-citation pair that is
also linked is a 030T, not a 021D. A node can appear in a graphlet in different positions (orbits); the 10 orbit counts and
the usual non-induced co-citation and coupling pair counts and distinct-partner counts are in
`data/bench1_r*_hub_graphlets_full.csv.gz`. The 021D and 021U totals mix positions: for a typical hub 97% of the 021D count is the node
being co-cited (leaf), while about a third of the 021U count is the node being the shared reference (centre) and the rest is the node
as one of two coupled citers; the centre position grows as the square of the in-degree and makes up essentially all of the 021U count
for the top 1% of hubs (maximum 5 x 10^8).

## Result (quantiles over hub nodes, replicates r0 / r1 / r2)

| graphlet | median | 90th percentile | 99th percentile | max |
|---|---|---|---|---|
| 021D co-citation | 4,380 / 4,398 / 4,370 | 15,199 / 14,640 / 14,853 | 105,190 / 100,511 / 100,571 | 708,568 / 911,723 / 814,720 |
| 021U coupling | 63,824 / 64,871 / 63,278 | 268,575 / 261,044 / 259,746 | 10.9M / 10.0M / 9.8M | 522M / 904M / 706M |
| 021C chain | 8,237 / 8,131 / 8,082 | 33,950 / 33,519 / 33,016 | 247,615 / 230,709 / 238,633 | 3.7M / 5.0M / 2.7M |
| 030T transitive | 148 / 147 / 146 | 552 / 543 / 543 | 4,522 / 4,488 / 4,435 | 227,529 / 229,282 / 228,531 |

The medians and 90th percentiles agree between replicates to within 1 to 4 percent; the 99th percentile and the maximum vary more.
All summary statistics: `data/bench1_r*_hub_graphlet_summary.csv`. Figure: `figures/graphlet4_distributions.png`.

## Conditioning on in-degree

Because the counts track in-degree, the hubs were also grouped into doubling in-degree bins (`data/graphlet_by_indegree_bin.csv`,
`figures/graphlet4_by_indegree.png`; hubs touching a mutual edge excluded, replicates pooled; 16,000 to 16,600 hubs fall in the
lowest bin and about 420 in the highest, per replicate).

| graphlet | slope of log count on log in-degree | median count per unit of in-degree, lowest to highest bin | spread of log10 count: overall / within bins |
|---|---|---|---|
| 021D co-citation | 0.96 | 25 to 23 (flat) | 0.34 / 0.12 |
| 021U coupling | 1.34 | 320 to 2,700 (rising) | 0.55 / 0.25 |
| 021C chain | 1.01 | 42 to 50 (flat) | 0.42 / 0.25 |
| 030T transitive | 0.93 | 0.8 to 0.6 to 0.8 (flat) | 0.47 / 0.32 |

- Co-citation is proportional to in-degree (about 23 to 25 per citation received, the mean out-degree of a citer less one): once in-degree is fixed, 10th to 90th percentile differ by only a factor of 1.4. It carries almost nothing beyond in-degree.
- Chain is also proportional to in-degree (about 42 to 50 per citation).
- Coupling grows faster than in-degree (slope 1.34): the node-as-shared-reference term grows with the square of the in-degree.
- Transitive triangles are proportional to in-degree too, but keep the most spread within a bin (10th to 90th percentile differ by a factor of about 8): the most information beyond in-degree.

## Caveats

- **Mutual edges.** The formulas assume a citation DAG. Each seed-derived network contains 110 mutual edges (55 pairs), all between seed
  nodes (they come from the seed data). 1,073 of the 28,265 hubs in r0 are an endpoint of a mutual edge or adjacent to one; these are
  marked `touches_mutual_edge`. Triples containing a mutual pair are miscounted; for a hub adjacent to a mutual pair that is at most one
  triad per pair, for the few hubs that are themselves an endpoint it can be more. Exclude the flagged hubs for exact counts.
- **Missing id.** Node id 15722 does not exist: it is absent from the seed nodelist (26,686 seed rows, largest id 26,686) and from
  every edge. It is not an isolated node (the v3 seed has none: every seed node has at least one edge). It is most likely the one isolated node that was dropped when the v3 seed was cleaned, with the remaining ids not renumbered. Node ids are therefore
  0 to 1,208,027 with one gap, and the counting code sizes its arrays to the largest id, leaving an empty slot for the gap.
- **Validation.** The counts were checked against a brute-force enumeration of all 3-node subsets on three random citation-style
  graphs (`scripts/test_graphlet3.py`): all orbit counts matched.
- One benchmark, three replicates, one seed set.

## Contents

`scripts/graphlet3_hubs.py` (counting), `scripts/test_graphlet3.py` (brute-force check), `scripts/plot_graphlet4_distributions.py`
(figure). Networks (434 MB each) are kept on the cluster in `/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/benchmark_1/r{0,1,2}/output/`;
the run used job 13108521 and the files in `.../arcana/graphlet3/`.
