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

Alpha 0.95 lowers the largest in-degree (to 24,000 with theta 50, 30,500 with theta 1e6); switching theta off with random alpha raises it. Alpha 0.95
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

- **Transitive triangles are mostly an alpha effect.** Alpha 0.95 multiplies the per-citation count by 4 to 5 with theta 50 and by 2.3 to 3.3 with theta
  1e6. Theta alone adds a factor 1.7 to 1.9 when alpha is random, and almost nothing (0.94 to 1.33) when alpha is already 0.95. The two effects overlap:
  together they give less than the product (interaction 0.5 to 0.77). The 4 to 6 times seen in Benchmark 2 against Benchmark 1 therefore comes mainly
  from alpha, with theta contributing only when alpha is random.
- **The chain boost needs both settings.** Alpha alone lowers the chain count per citation (0.63 to 0.90 of baseline), theta alone raises it slightly
  (1.11 to 1.29), and the two together raise it by 1.5 to 1.9: the interaction is 1.5 to 2.0, so neither setting explains it alone.
- **Coupling changes only at low in-degree.** Alpha 0.95 with theta 50 cuts the coupling per citation to 0.31 of baseline in the lowest bin, theta 1e6 raises it
  (1.56 with random alpha). From in-degree 800 up, all four cells lie within about 10% of each other (0.85 to 1.05).
- **Co-citation is nearly constant** (within about 13% of baseline in all four cells): it carries little beyond in-degree under any of these settings.

Caveats: three replicates per cell and one seed set; the in-degree bins pool nodes whose in-degree is determined by the same settings that change the
graphlets, so a difference in a bin can partly reflect a difference in how in-degree is distributed inside the bin.

Figures: `figures/graphlet4_2x2_distributions.png`, `figures/graphlet4_2x2_by_indegree.png` (bands are the range of the three replicate medians).
