# Leiden CPM clusterings of the mf_seed_v4 seed network (node_id,cluster_id)

Created 2026-12-09. Community labels to use with [`mf_seed_v4`](../README.md). Undirected graph from `../seed_edgelist_v4.csv`
(26,686 nodes, 273,435 edges), leidenalg 0.12.0 `CPMVertexPartition` (igraph 1.0.0), `seed=1`: the same procedure as the v3 labels
(`../../mf_seed_v3/leiden_cpm`). Script: `make_seed_labels_v4.py` (usage: `make_seed_labels_v4.py OUTDIR 0.1 0.01 0.001`); running it again
gives byte-identical files. Each file labels exactly the 26,686 nodes of `../seed_nodelist_v4.csv`.

| file | resolution | clusters | singletons | clusters >= 10 | clusters >= 50 | nodes in clusters >= 50 | largest | v3 clusters / >= 50 / largest |
|---|---|---|---|---|---|---|---|---|
| `seed_comm_cpm0.1_v4.csv` | 0.1 | 7,475 | 4,180 | 506 | 29 | 2,297 | 194 | 7,454 / 27 / 194 |
| `seed_comm_cpm0.01_v4.csv` | 0.01 | 5,645 | 4,549 | 467 | 56 | 11,970 | 1,317 | 5,602 / 57 / 1,314 |
| `seed_comm_cpm0.001_v4.csv` | 0.001 | 4,780 | 4,172 | 43 | 14 | 20,282 | 6,026 | 4,842 / 15 / 6,024 |

**Compared with the v3 labels.** The cluster-size profile is almost the same, but the partitions are not: the adjusted Rand index between the
v3 and v4 labels is 0.883 at resolutions 0.1 and 0.01 and 0.975 at 0.001 (the graphs differ by 55 edges; Leiden is sensitive to this). Results
obtained with v3 labels and with v4 labels are therefore similar in kind but not identical. `MD5SUMS` lists the checksums.
