# permute_citations: a time-respecting null model for citation networks

C++ rewrite of `permute_script.R` (NETESOLUTIONS/ERNIE, `P2_studies/Permutation_Testing`, the group-and-shuffle version of the Uzzi-type reference switching).

**Algorithm.** The references (edges `source -> target`, source cites target) are grouped by the publication year of the **cited** paper. Within each year group the cited
papers are randomly permuted among the edges of the group. This is a single shuffle, not a sequence of pairwise swaps. Every node keeps its exact in-degree (the multi-set of
targets is unchanged) and out-degree (each edge keeps its source), and every citing paper keeps its profile of cited years, so nothing cites a newer paper than before.

**Difference from the R script.** The R script drops every citing paper that ends up with a duplicate reference. Here an invalid edge (self-citation, duplicate reference of
the same source, or a mutual pair a->b, b->a) is repaired by exchanging its target with the target of another random edge of the same year group when that makes both edges valid
(`max_tries` random partners, then every edge of the group, then a second pass); edges that still cannot be repaired are dropped and reported (none in the benchmark test). So almost all references are kept.

**Usage.**

```
g++ -O2 -std=c++17 -o permute_citations permute_citations.cpp
./permute_citations edgelist.csv nodelist.csv out_edgelist.csv SEED [max_tries=200]
python3 check_permutation.py edgelist.csv nodelist.csv out_edgelist.csv          # degrees, year profiles, no self/duplicate/mutual edges
python3 graphlet_null_nodes.py out_edgelist.csv nodelist.csv ids.txt out.csv.gz   # graphlet counts of the given nodes on the permuted network
```

The edge list needs columns `source,target`; the node list needs `node_id,year` (other columns are ignored). The run is reproducible from the seed.

**Test** (Benchmark 1, replicate r0 on seed v4: 1,208,027 nodes, 22,659,340 edges; job 13117485): 25 s for the permutation; 103,515 edges (0.46%) were invalid after the shuffle and all
were repaired; in- and out-degree of every node identical, cited-year profile of every citing paper identical, no self-citation, duplicate or mutual edge; 0.9% of the
edges are identical to the original. Graphlet counts of the same nodes on the permuted network: see `results/alpha_theta_2x2_2026-12-09/README.md`.
