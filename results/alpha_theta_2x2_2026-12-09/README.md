# alpha x theta, a 2x2 on seed v4 (2026-12-09)

Four conditions, three replicates each, all on `mf_seed_v4` with random generator selection, growth rate 0.1, 40 cycles,
`unbinned_age_sampling=true`, ARCANA v1.1-frozen. Only `alpha` (random = -1, or 0.95) and `theta` (50, or 1,000,000 = cluster-aware citing off) differ.

| cell | alpha | theta | results folder | networks on the cluster (`/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/`) |
|---|---|---|---|---|
| B1 | random | 50 | [benchmark_1_2026-12-09](../benchmark_1_2026-12-09/README.md) | `benchmark_1_v4/r{0,1,2}` |
| B2 | 0.95 | 1e6 | [benchmark_2_alphahi_thetahi_2026-12-09](../benchmark_2_alphahi_thetahi_2026-12-09/README.md) | `benchmark_2_alphahi_thetahi/{run,run_r1,run_r2}` |
| B3 | random | 1e6 | this folder, `data/b3_*` | `benchmark_3_alphar_thetahi/r{0,1,2}` |
| B4 | 0.95 | 50 | this folder, `data/b4_*` | `benchmark_4_alphahi_thetalo/r{0,1,2}` |

Method as in Benchmark 1: directed 3-node graphlet counts (`graphlet3_nodes.py`) for nodes with in-degree at least 100; no node touches a mutual edge.
Analysis: `scripts/analyse_2x2.py` (writes `data/cell_summary.csv`, `data/effects_by_indegree_bin.csv`, `data/by_indegree_bin_all_cells.csv` and the figures).
Slurm jobs: B3 simulations 13113658, 13113660, 13113662, B4 simulations 13113664, 13113666, 13113668 (graphlet jobs: the next id of each).

## The nodes with in-degree at least 100

| cell | nodes (three replicates) | largest in-degree |
|---|---|---|
| B1 alpha random, theta 50 | 28,724 to 28,921 | 35,676 to 43,262 |
| B2 alpha 0.95, theta 1e6 | 21,210 to 21,604 | 30,456 to 30,641 |
| B3 alpha random, theta 1e6 | 21,751 to 22,355 | 41,612 to 52,200 |
| B4 alpha 0.95, theta 50 | 33,373 to 33,736 | 23,985 to 24,303 |

Alpha 0.95 lowers the largest in-degree (to 24,000 with theta 50, 30,500 with theta 1e6); setting theta to 1e6 with random alpha raises it. Alpha 0.95
with theta 50 gives the most nodes above 100 citations and the lightest top tail.

## Counts per unit of in-degree, within in-degree bins

Ratios of the mean (over three replicates) of the bin medians (`data/effects_by_indegree_bin.csv`; columns are the six in-degree bins, lowest to highest).
The interaction is (B2/B3)/(B4/B1): 1 means the two effects multiply, above 1 they reinforce each other, below 1 they overlap.

| graphlet | theta effect, alpha random (B3/B1) | theta effect, alpha 0.95 (B2/B4) | alpha effect, theta 50 (B4/B1) | alpha effect, theta 1e6 (B2/B3) | interaction |
|---|---|---|---|---|---|
| 021D co-citation | 1.00 to 1.03 | 1.16 to 1.28 | 0.88 to 0.91 | 1.00 to 1.12 | 1.12 to 1.28 |
| 021U coupling | 1.56 (lowest bin) to 1.03 | 2.40 (lowest) to 0.90 | 0.31 (lowest) to 0.99 | 0.47 (lowest) to 0.98 | 1.54 (lowest) to 0.86 |
| 021C chain | 1.11 to 1.29 | 1.95 to 2.36 | 0.63 to 0.90 | 1.29 to 1.55 | 1.51 to 2.04 |
| 030T transitive | 1.70 to 1.87 | 0.94 to 1.33 | 3.99 to 5.17 | 2.34 to 3.33 | 0.50 to 0.77 |

The replicate ranges of the bin medians are at most 2.2% (co-citation), 8.0% (coupling), 12.5% (chain) and 12.2% (transitive), and about 0.4%, 3.5%, 2.6% and
2.6% typically; effects well above these are real.

**What this says.**

- **Transitive triangles are mostly an alpha effect** (a 030T is a closed co-cited pair and a closed coupled pair at once; see the closure section below). Alpha 0.95 multiplies the per-citation count by 4 to 5 with theta 50 and by 2.3 to 3.3 with theta
  1e6. Theta alone adds a factor 1.7 to 1.9 when alpha is random, and almost nothing (0.94 to 1.33) when alpha is already 0.95. The two effects overlap:
  together they give less than the product (interaction 0.5 to 0.77). The 4 to 6 times seen in Benchmark 2 against Benchmark 1 therefore comes mainly
  from alpha, with theta contributing only when alpha is random.
- **The chain boost needs both settings.** Alpha alone lowers the chain count per citation (0.63 to 0.90 of baseline), theta alone raises it slightly
  (1.11 to 1.29), and the two together raise it by 1.5 to 1.9: the interaction is 1.5 to 2.0, so neither setting explains it alone.
- **Coupling changes only at low in-degree.** Alpha 0.95 with theta 50 cuts the coupling per citation to 0.31 of baseline in the lowest bin, theta 1e6 raises it
  (1.56 with random alpha). From in-degree 800 up, all four cells lie within about 10% of each other (0.85 to 1.05).
- **Co-citation is nearly constant** (within about 13% of baseline in all four cells): it carries little beyond in-degree under any of these settings.

## Triadic closure as a subset of co-cited and of coupled pairs

In the usual (non-induced) sense a co-cited pair of v is any node b cited together with v by some paper, and a coupled pair is any b that shares a
reference with v; triadic closure is the subset of these pairs where v and b are also linked (either direction). Pairs are counted as (citer, other
node) incidences, so they are weighted by co-citation strength. From the orbit counts, per node:

- closed co-cited pairs = `trans_sink` (b cites v) + `trans_mid` (v cites b); all co-cited pairs = `cocitation_pairs`;
- closed coupled pairs = `trans_mid` (b cites v) + `trans_source` (v cites b); all coupled pairs = `coupling_pairs`.

`trans_mid` is in both: a transitive triangle (030T) is at once a closed co-cited pair and a closed coupled pair, so the 030T count cannot be attributed
to co-citation or to coupling alone. The induced counts 021D and 021U are the unclosed parts. The total number of co-cited pairs per citation is the
same in the random-alpha and alpha 0.95 cells (24.4 against 24.2 in the 200-399 bin at theta 50).

Median over nodes of the closed fraction, mean of three replicate medians (`data/closure_fractions_by_bin.csv`, `figures/closure_fractions.png`, `figures/graphlet4_boxplots_by_indegree.png` (boxplots of the four counts by in-degree bin 0-10, 11-100, 101-1000, 1001-10000, 10001+, one panel per condition, replicates pooled; whiskers 5th to 95th percentile; `scripts/plot_boxplots.py`));
range over bins, lowest to highest in-degree bin:

| cell | closed share of co-cited pairs | closed share of coupled pairs |
|---|---|---|
| B1 alpha random, theta 50 | 2.3% to 3.5% | 0.1% to 1.9% |
| B3 alpha random, theta 1e6 | 3.9% to 6.3% | 0.2% to 2.2% |
| B2 alpha 0.95, theta 1e6 | 9.2% to 15.4% | 1.2% to 4.5% |
| B4 alpha 0.95, theta 50 | 10.6% to 14.2% | 4.5% to 16.6% |

- Closure within co-citation rises with alpha (from 2 to 4% to 9 to 15%), and theta = 1e6 adds a little when alpha is random (2.5% to 4%) but nothing when alpha is 0.95.
- Closure within coupling needs alpha **and** theta on: alpha 0.95 with theta 50 reaches 4.5% to 17%, alpha 0.95 with theta 1e6 only 1.2% to 4.5%, and
  random alpha stays below 2.2% whatever theta is. Closure of coupled pairs rises steeply with in-degree in all cells.
- So alpha closes triangles on both sides, but the coupling side is closed far more when the citing is also cluster-aware (theta 50). That is an
  observation; why the two settings reinforce each other on the coupling side has not been tested.

Caveats: three replicates per cell and one seed set; the in-degree bins pool nodes whose in-degree is determined by the same settings that change the
graphlets, so a difference in a bin can partly reflect a difference in how in-degree is distributed inside the bin.

Figures: `figures/graphlet4_2x2_distributions.png`, `figures/graphlet4_2x2_by_indegree.png`, `figures/closure_fractions.png` (bands are the range of the three replicate medians).

## Low in-degree bins (sampled)

The counts above are for nodes with in-degree at least 100. For the boxplots, nodes with in-degree up to 100 were added by random sampling: 5,000 nodes per bin
(0-10, 11-100) per replicate, seeds 1 to 12 (`scripts/graphlet_lowbins_sample.py`, jobs 13115242 to 13115266; samples and bin populations in
`data/lowbins_sample/`). The bins from 101 up use every node. A sample of 5,000 per replicate (15,000 pooled) estimates quartiles and the 5th and 95th percentiles
well. Counts of 0 occur only for transitive triangles (14% of the sample in the lowest bin of the baseline, 1% with theta 1e6, none or almost none
with alpha 0.95) and are drawn at 1. The 10001+ bin holds few nodes (254, 286, 71 and 14 summed over the three replicates in the four conditions), so its boxes are noisy.

Medians per node in the lowest bin (in-degree 0-10): coupling is about 23,000 and 28,000 with random alpha (theta 50, 1e6) and about 900 and 3,800 with alpha 0.95
(theta 1e6, 50), co-citation about 150 to 190 in all four; the baseline has median transitive 4, against 18 to 42 in the others. Coupling for
these nodes counts shared references, not citations received, so it reflects what the node cites, not how often it is cited.

## Seed and agent nodes (paired boxplots)

`figures/graphlet4_boxplots_seed_agent.png` (`scripts/plot_boxplots_seed_agent.py`; per-box numbers in `data/boxplot_seed_agent_summary.csv`) splits the nodes by the
`type` column of the nodelist: `seed` is exactly node_id 0 to 26,686 and `agent` is every later id (checked in four networks). Rows are the four graphlets, columns the
four conditions, the dark box is the seed nodes and the light box the agent nodes, replicates pooled. The low bins were sampled again separately for the two types
(`scripts/graphlet_lowbins_sample_by_type.py`, `data/lowbins_sample_by_type/`, jobs 13117125 to 13117136, up to 5,000 per stratum per replicate; seed nodes in the 0-10 bin
number 3,300 to 5,200 per replicate, so those are mostly complete). The 10001+ bin has only 6 to 8 seed nodes (pooled), too few to draw.

- **Co-citation** is the same for seed and agent nodes in every bin and condition.
- **Coupling at low in-degree separates the two types, and the separation depends on alpha.** The seed nodes have a median coupling of 18,000 to 30,000 at in-degree
  up to 10 in all four conditions: their reference lists come from the seed data and are the same in every run. The agent nodes depend on the condition: 23,000 to 28,000 with random alpha (about as
  high as the seed nodes, and higher at in-degree 11 and above) but 3,700 with alpha 0.95 and theta 50 and 900 with alpha 0.95 and theta 1e6, 6 to 33 times lower than the seed nodes.
- **Chain and transitive counts** are higher for seed nodes than for agent nodes from in-degree 101 up (about 1.5 to 2 times, in most conditions), and similar at low in-degree.

### Why coupling is the largest count in every panel

For a node v, `coupling_pairs` is the sum, over the papers v cites, of the number of other papers citing the same paper, while `cocitation_pairs` is the sum, over the papers citing v,
of the number of other papers each of them cites. The first depends on the in-degrees of the cited papers, the second on the out-degrees of the citing papers.
Cited papers are not typical papers: the mean in-degree of the end point of a random edge (sum of in-degree squared over sum of in-degree) is 1,756 in the baseline, 2,277 with theta 1e6,
622 with alpha 0.95 and 295 with alpha 0.95 and theta 1e6, against a mean in-degree of 18.8. The corresponding mean out-degree of the start point of an edge is 25.2 in all four,
which gives the 24.2 co-cited pairs per citation. A node with about 19 references therefore gets thousands of coupled pairs and about 24 co-cited pairs per citation received. The ranking of
the conditions by the size-biased in-degree (theta 1e6, random alpha > baseline > alpha 0.95 theta 50 > alpha 0.95 theta 1e6) is the ranking of the coupling medians at low in-degree.

## Observed against a null model (degree-preserving, same-cited-year shuffle)

`scripts/observed_vs_null.py` -> `data/observed_vs_null.csv` (median of the 3 replicates) and `data/observed_vs_null_replicates.csv`. One null network per observed network
(12 jobs, seeds 201 to 212, `tools/permute_citations`; null graphlet counts in `data/null/`). The permutation keeps every node's in- and out-degree and every citing paper's profile of cited
years, so the counts of the same node can be compared. Ratio = sum of the observed counts over the nodes of the stratum / sum of the null counts. Invariants checked in all 12 networks;
in 3 networks one edge could not be repaired and was dropped (the 1 or 2 nodes involved are excluded). Closed shares of the low bins are not available (the low-bin samples hold only the four counts).

- **Co-citation, coupling and chain are what the degrees predict**: ratios 0.75 to 1.15 in every cell, bin and node type (co-citation 0.8 to 1.0, a little below 1 in all conditions). So the dependence of these counts on
  in-degree, and the coupling gap between seed and agent nodes, come from the degree sequences. They are not evidence of structure beyond them.
- **Transitive (030T) is far above the null, and this is where the conditions differ.** Median ratio at in-degree 101-1000, agent nodes: B1 (alpha random, theta 50) 8.2, B3 (random, theta 1e6) 7.9,
  B4 (alpha 0.95, theta 50) 98, B2 (alpha 0.95, theta 1e6) 44. At in-degree up to 10: 9, 21, 107, 597. Seed nodes: 3.5 to 12 in all conditions (about 6 to 9 at 101-1000), so the excess for agents under alpha 0.95 is created by the agents.
  The excess falls with in-degree in every cell (B1 agents 8.2 -> 3.9 -> 1.8) because the null count grows with degree.
- **Closed share of the co-cited pairs at in-degree 101-1000** (observed against null): agent nodes B1 0.029 / 0.003, B3 0.043 / 0.005, B4 0.126 / 0.001, B2 0.129 / 0.002; seed nodes 0.10 to 0.18 / 0.015 to 0.019.
  Closed share of coupled pairs, same bin: agents B1 0.002 / 0.000, B3 0.002 / 0.000, B4 0.025 / 0.000, B2 0.011 / 0.001.
- **The null is not the same across conditions**, which is why the ratio is a better comparison than the raw share: B4's null closed share of coupled pairs is 0.000 and its observed 0.025.

Method note: the repair step of the tool (an invalid edge after the shuffle, 0.46% of the edges, is swapped with a random same-year edge) differs from the original R script, which removed whole citing papers with a duplicate reference.

Figure `figures/observed_vs_null.png` (`scripts/plot_observed_vs_null.py`): observed over null per in-degree bin, dot = median of the 3 replicates, bar = replicate range (mostly smaller than the dot),
dots joined from the lowest to the highest bin; rows are seed and agent nodes, columns the four graphlets, colours the four conditions, dashed line = null.
