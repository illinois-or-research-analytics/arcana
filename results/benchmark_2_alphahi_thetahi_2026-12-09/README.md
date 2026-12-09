# Benchmark 2 `alphahi_thetahi`: alpha 0.95, theta 1,000,000 (2026-12-09)

Three replicates of the model with the settings of [Benchmark 1](../benchmark_1_2026-12-09/README.md) except `alpha=0.95` (was -1, random per agent) and
`theta=1000000` (was 50: cluster-aware citing switched off). Seed `mf_seed_v4`, random generator selection, growth rate 0.1, 40 cycles,
`unbinned_age_sampling=true`, ARCANA v1.1-frozen. Each network has 1,208,027 nodes and 22.67 million edges (22,673,235 / 22,673,182 / 22,669,828).
Slurm jobs 13111164, 13111302, 13111304 (r0 to r2); graphlet jobs 13111165, 13111303, 13111305 (`graphlet3_nodes.py`, same method as Benchmark 1).
The networks are kept on the cluster in `/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/benchmark_2_alphahi_thetahi/{run,run_r1,run_r2}/output/`
(`run` is r0).

## Result

21,536 / 21,210 / 21,604 nodes have in-degree at least 100 (Benchmark 1: 28,724 to 28,921); the largest in-degree is about 30,500 to 30,600
(Benchmark 1: 35,676 to 43,262). No node touches a mutual edge. Quantiles of the four graphlet counts (replicates r0 / r1 / r2):

| graphlet | median | 90th percentile | 99th percentile |
|---|---|---|---|
| 021D co-citation | 3,905 / 3,898 / 3,895 | 9,287 / 9,319 / 9,181 | 43,206 / 45,286 / 42,311 |
| 021U coupling | 39,270 / 41,355 / 39,542 | 101,120 / 107,713 / 100,390 | 1.44M / 1.63M / 1.48M |
| 021C chain | 10,906 / 10,868 / 10,794 | 28,841 / 28,841 / 28,508 | 137,005 / 148,435 / 129,380 |
| 030T transitive | 640 / 643 / 637 | 1,227 / 1,225 / 1,219 | 5,782 / 6,349 / 5,797 |

Benchmark 1 medians for comparison: 4,388 to 4,414 (co-citation), 64,040 to 67,358 (coupling), 8,092 to 8,151 (chain), 145 to 148 (transitive).
The log-log slopes of count on in-degree are 0.99, 1.38 to 1.39, 1.05 to 1.06 and 0.80 in all three replicates (co-citation, coupling, chain,
transitive), against 0.96, 1.33 to 1.34, 1.01 to 1.02 and 0.91 to 0.93 in Benchmark 1.

Per unit of in-degree, within in-degree bins (`data/compare_by_indegree_bin.csv`): ratio of the Benchmark 2 mean of the three replicate medians to the
Benchmark 1 mean, and the Benchmark 2 relative range between replicates:

| graphlet | ratio across the bins | Benchmark 2 replicate range, median over bins (max) |
|---|---|---|
| 021D co-citation | 1.04 to 1.13 | 0.6% (1.4%) |
| 021U coupling | 0.74 (lowest bin), 0.89 to 1.01 above | 4.6% (8.0%) |
| 021C chain | 1.5 to 1.9 | 1.8% (7.6%) |
| 030T transitive | 4.3 to 5.8 | 1.7% (4.2%) |

- Transitive triangles per citation are 4 to 6 times those of Benchmark 1 in every bin, with replicate ranges of 1 to 3%: much more triadic closure.
- Chain counts per citation are 1.5 to 1.9 times higher, outside the replicate ranges of both conditions.
- Co-citation per citation is 4 to 13% higher; the replicate ranges are well under 2%, so the difference is real although small.
- Coupling is lower at low in-degree (ratio 0.74 in the lowest bin, against replicate ranges of up to 8%) and closer to Benchmark 1 above (0.89 to 1.01).
- The in-degree tail is lighter (fewer nodes above 100, smaller maxima), which is why the unconditioned co-citation and coupling distributions sit
  below Benchmark 1 while the transitive distribution sits above it.

Figures: `figures/graphlet4_compare_distributions.png`, `figures/graphlet4_compare_by_indegree.png` (the replicate bands are narrower than the lines).
Scripts: `scripts/plot_compare.py`, `scripts/graphlet3_nodes.py` (copy of the counting script). Data: `data/bench2_r{0,1,2}_graphlets4.csv`,
`..._graphlet_summary.csv`, `..._graphlets_full.csv.gz`.
