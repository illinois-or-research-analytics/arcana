# Seed network `mf_seed_v4`

The seed set for experiments from 2026-12 onward: [`mf_seed_v3`](../mf_seed_v3/README.md) with one edge removed from each mutual
citation pair, so that the network is acyclic (26,686 nodes, 273,435 citations).

| file | columns | rows |
|---|---|---|
| `seed_nodelist_v4.csv` | `node_id,year` | 26,686 (byte-identical to the v3 nodelist) |
| `seed_edgelist_v4.csv` | `source,target` (`source` cites `target`) | 273,435 (v3 has 273,490) |
| `removed_edges_v3_to_v4.csv` | `source,target` | the 55 edges deleted from v3 |
| `make_seed_v4.py` | script that built v4 from v3 | |

**What changed from v3.** v3 contained 55 mutual pairs (A cites B and B cites A), all between nodes published in the same year, and
four small groups of nodes (sizes 4, 3, 3 and 3) with further cycles, again all within one year. For every mutual pair one of the two
edges was deleted at random. Because a random choice per pair leaves a cycle in most draws (155 of 200 draws tried), the draw was repeated with
`random.Random(seed)` for seed = 0, 1, 2, ... and the first draw that leaves the whole network acyclic was used: seed 1. v4 has
no mutual edges and no cycles (checked with a strongly-connected-components search). 55 of 273,490 edges (0.02%) were removed; the
row order of the remaining edges is that of v3, and no node was removed.

**Node ids** are the same as in v3: 0 to 26,686 with id 15722 absent (see the v3 README). Provenance is as for v3: derived from Dimensions
data, integer ids only, no identifiers; the id map is not released.

**Other input files.** The Leiden community labels were recomputed on v4 (`leiden_cpm/`, same procedure as v3, `seed=1`; see its README).
The recency table, out-degree bag and author-count bag used with v3 (`mf_seed_v3/` on the cluster) were computed on v3 and are unchanged;
they are distributions, and 55 removed edges change them negligibly, so they apply to v4 as they stand.

`MD5SUMS` holds the checksums (`md5sum -c MD5SUMS`). On the Illinois Campus Cluster v4 is in `/projects/illinois/eng/cs/chackoge/mf_seed_v4/`.
