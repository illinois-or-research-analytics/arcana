# triad_orbits: per-node directed triad counts

`node_triad_features.cpp` counts, for every node, its participation in the 13 connected directed triads and the 30 node roles within them.
Edge s -> t means s cites t.

```bash
g++ -O3 -std=c++17 -fopenmp node_triad_features.cpp -o node_triad_features
./node_triad_features nodes.csv edges.csv node_features.csv [node_col=0] [src_col=0] [dst_col=1]
```

[COLUMNS.md](COLUMNS.md) explains every output column. Both input files need a header row. Edges whose endpoints are not in the node list are skipped without a warning.

`test_brute_force.py` compares the program (`./node_triad_features` in the current directory) with a brute-force count on random graphs, with and without reciprocal edges.

## Six-condition analysis (alpha x theta)

- `networks.txt`: condition, replicate and directory of each of the 18 observed networks
- `run_array.sbatch`, `run_network.py`: count each network and 5 nulls from `../permute_citations`, aggregate by node type and in-degree bin
- `report.sbatch`, `combine.py`, `plot.R`: observed over null tables and figures
- `triads.sbatch`, `triads.py`, `triads.R`: network-wide open co-citation, open coupling and closed triangles

The sbatch and Python files hold the paths and Slurm account of the Illinois Campus Cluster run; `run_network.py` expects the binaries under
`graphlet_orbits/` there (`node_triad_features`, `sys2x3/permute_citations`) and `check_permutation.py` in `arcana/null_model/`. Adjust these before running elsewhere.
