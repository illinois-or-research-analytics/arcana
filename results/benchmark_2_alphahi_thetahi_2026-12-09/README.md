# Benchmark 2 `alphahi_thetahi`: alpha 0.95, theta 1,000,000 (2026-12-09)

One run of the model with the settings of [Benchmark 1](../benchmark_1_2026-12-09/README.md) except `alpha=0.95` (was -1, random per agent) and
`theta=1000000` (was 50: cluster-aware citing switched off). Seed `mf_seed_v4`, random generator selection, growth rate 0.1, 40 cycles,
`unbinned_age_sampling=true`, ARCANA v1.1-frozen. The network has 1,208,027 nodes and 22,673,235 edges. Slurm job 13111164; graphlet job 13111165
(`graphlet3_nodes.py`, same method as Benchmark 1). The network is kept on the cluster in
`/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/benchmark_2_alphahi_thetahi/run/output/`.

**Single run.** There is no replicate noise floor for this condition; the Benchmark 1 replicate spread is used as a stand-in, which assumes the
run-to-run spread is similar here.

## Result

21,536 nodes have in-degree at least 100 (Benchmark 1: 28,724 to 28,921); the largest in-degree is 30,641 (Benchmark 1: 35,676 to 43,262). None touches
a mutual edge. Quantiles of the four graphlet counts (Benchmark 2 | Benchmark 1 replicates r0 / r1 / r2):

| graphlet | median | 90th percentile | 99th percentile |
|---|---|---|---|
| 021D co-citation | 3,905 &#124; 4,388 / 4,414 / 4,400 | 9,287 &#124; 14,858 / 14,989 / 14,914 | 43,206 &#124; 101,174 / 101,323 / 105,265 |
| 021U coupling | 39,270 &#124; 64,674 / 67,358 / 64,040 | 101,120 &#124; 259,626 / 269,611 / 262,693 | 1.4M &#124; 10.1M / 9.9M / 10.6M |
| 021C chain | 10,906 &#124; 8,151 / 8,107 / 8,092 | 28,841 &#124; 33,118 / 33,307 / 32,891 | 137,005 &#124; 245,288 / 241,043 / 245,662 |
| 030T transitive | 640 &#124; 145 / 148 / 148 | 1,227 &#124; 533 / 537 / 542 | 5,782 &#124; 4,532 / 4,565 / 4,336 |

The log-log slopes of count on in-degree are 0.99 (co-citation), 1.39 (coupling), 1.06 (chain) and 0.80 (transitive), against 0.96, 1.34, 1.01 and
0.92 in Benchmark 1.

Per unit of in-degree, within in-degree bins (`data/compare_by_indegree_bin.csv`, ratio of Benchmark 2 to the mean of the Benchmark 1 replicate medians):

| graphlet | ratio across the bins | Benchmark 1 noise floor |
|---|---|---|
| 021D co-citation | 1.04 to 1.14 | 0.2% |
| 021U coupling | 0.72 (lowest bin), 0.89 to 0.97 above | 1 to 5% |
| 021C chain | 1.5 to 1.9 | 3% |
| 030T transitive | 4.2 to 5.8 | 4% |

- The transitive-triangle count per citation is 4 to 6 times that of Benchmark 1 in every bin, far outside the noise: much more triadic closure.
- The chain count per citation is 1.5 to 1.9 times higher.
- Co-citation is 4 to 14% higher per citation, small but well above its noise.
- Coupling is lower at low in-degree (0.72 in the lowest bin) and about equal at high in-degree.
- The in-degree tail is lighter (fewer and smaller nodes above 100), which is why the unconditioned distributions of co-citation and coupling sit
  below Benchmark 1 while transitive sits above it.

Figures: `figures/graphlet4_compare_distributions.png`, `figures/graphlet4_compare_by_indegree.png`. Scripts: `scripts/plot_compare.py`,
`scripts/graphlet3_nodes.py` (copy of the counting script). Data: `data/bench2_graphlets4.csv`, `data/bench2_graphlet_summary.csv`,
`data/bench2_graphlets_full.csv.gz`.
