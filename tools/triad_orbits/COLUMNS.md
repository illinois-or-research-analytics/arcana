# Columns of `node_features.csv`

One row per node. Edge s -> t means "s cites t". In the descriptions, **v** is the node of that row.

Every count is the number of distinct three-node sets that contain v in that position. The three nodes are taken as they are:
"open" means the third pair has no citation in either direction.

The file has 44 columns: `node_id`, 13 totals by triad type, and 30 counts by position. It has no in-degree or node type;
join `nodelist.csv` on `node_id` for those.

## The four types that occur in your networks

| Total | Position column | What v does |
|---|---|---|
| `021D` | `021D_hub` | v cites two papers that are not linked |
| | `021D_leaf` | v is co-cited with a paper it is not linked to |
| `021U` | `021U_hub` | v is cited by two papers that are not linked |
| | `021U_leaf` | v shares a reference with a paper it is not linked to |
| `021C` (chain) | `021C_src` | v -> x -> y: v is the citing end |
| | `021C_mid` | x -> v -> y: v is in the middle |
| | `021C_sink` | x -> y -> v: v is the cited end |
| `030T` (closed) | `030T_src` | v cites both others, and one of them cites the other |
| | `030T_mid` | v cites one and is cited by the other |
| | `030T_sink` | v is cited by both others |

Each total is the sum of its position columns.

Useful combinations:

- Open co-cited pairs involving v: `021D_leaf`
- Closed co-cited pairs involving v: `030T_sink + 030T_mid`
- Open coupled pairs involving v: `021U_leaf`
- Closed coupled pairs involving v: `030T_src + 030T_mid`

A pair is counted once for each paper that co-cites it, or for each reference it shares.

## Types that need reciprocal citations or a cycle (all zero in your observed networks)

"Mutual" means two papers cite each other.

| Total | Position column | Pattern and position of v |
|---|---|---|
| `111D` | `111D_mut_in` | v is in a mutual pair and is cited by a third paper |
| | `111D_mut` | v is the mutual partner of that cited paper |
| | `111D_src` | v is the third paper, citing one of the pair |
| `111U` | `111U_mut_out` | v is in a mutual pair and cites a third paper |
| | `111U_mut` | v is the mutual partner of that citing paper |
| | `111U_sink` | v is the third paper, cited by one of the pair |
| `201` | `201_hub` | v is mutual with both others, which are not linked |
| | `201_leaf` | v is one of those two others |
| `030C` | `030C_cycle` | three-paper cycle |
| `120D` | `120D_src` | v cites both members of a mutual pair |
| | `120D_sink` | v is in the mutual pair |
| `120U` | `120U_sink` | v is cited by both members of a mutual pair |
| | `120U_src` | v is in the mutual pair |
| `120C` | `120C_mut_out` | chain v -> x -> y, with v and y mutual |
| | `120C_asym` | chain x -> v -> y, with x and y mutual |
| | `120C_mut_in` | chain x -> y -> v, with x and v mutual |
| `210` | `210_mut2` | two mutual pairs and one one-way citation; v is in both mutual pairs |
| | `210_mut_out` | v is the citing end of the one-way citation |
| | `210_mut_in` | v is the cited end of the one-way citation |
| `300` | `300_clique` | all three pairs mutual |
