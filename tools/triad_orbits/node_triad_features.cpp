#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>
#include <array>
#include <cstdint>
#include <omp.h>

using namespace std;

struct DirectedCSR {
    uint32_t n = 0;
    uint64_t m_undir = 0;
    vector<uint64_t> row_ptr;
    vector<uint32_t> col_idx;
    vector<uint8_t>  dir_mask;
    vector<string>   id_to_label;
};

vector<string> parse_csv_line(const string& line, char delim = ',') {
    vector<string> cols;
    string cell;
    bool in_quotes = false;

    for (char c : line) {
        if (c == '"') {
            in_quotes = !in_quotes;
        } else if (c == delim && !in_quotes) {
            cols.push_back(cell);
            cell.clear();
        } else if (c != '\r' && c != '\n') {
            cell.push_back(c);
        }
    }
    cols.push_back(cell);

    for (auto& s : cols) {
        size_t first = s.find_first_not_of(" \t\"");
        if (first == string::npos) {
            s.clear();
            continue;
        }
        size_t last = s.find_last_not_of(" \t\"");
        s = s.substr(first, last - first + 1);
    }
    return cols;
}

DirectedCSR load_directed_csv(
    const string& nodelist_path,
    const string& edgelist_path,
    int node_id_col = 0,
    int src_col = 0,
    int dst_col = 1,
    bool has_header = true,
    char delim = ',')
{
    DirectedCSR g;
    unordered_map<string, uint32_t> label_to_id;
    label_to_id.reserve(2500000);

    ifstream nfile(nodelist_path);
    if (!nfile.is_open()) {
        cerr << "Error opening nodelist: " << nodelist_path << "\n";
        exit(1);
    }

    string line;
    if (has_header && getline(nfile, line)) {}

    while (getline(nfile, line)) {
        if (line.empty()) continue;
        auto cols = parse_csv_line(line, delim);
        if ((int)cols.size() <= node_id_col || cols[node_id_col].empty()) continue;

        const string& raw_id = cols[node_id_col];
        if (label_to_id.find(raw_id) == label_to_id.end()) {
            uint32_t id = static_cast<uint32_t>(g.id_to_label.size());
            label_to_id.emplace(raw_id, id);
            g.id_to_label.push_back(raw_id);
        }
    }
    g.n = static_cast<uint32_t>(g.id_to_label.size());

    ifstream efile(edgelist_path);
    if (!efile.is_open()) {
        cerr << "Error opening edgelist: " << edgelist_path << "\n";
        exit(1);
    }
    if (has_header && getline(efile, line)) {}

    struct RawEdge { uint32_t u, v; uint8_t dir; };
    vector<RawEdge> raw;
    raw.reserve(20000000);
    int max_col = max(src_col, dst_col);

    while (getline(efile, line)) {
        if (line.empty()) continue;
        auto cols = parse_csv_line(line, delim);
        if ((int)cols.size() <= max_col) continue;

        auto it_u = label_to_id.find(cols[src_col]);
        auto it_v = label_to_id.find(cols[dst_col]);
        if (it_u == label_to_id.end() || it_v == label_to_id.end()) continue;

        uint32_t u = it_u->second;
        uint32_t v = it_v->second;
        if (u == v) continue;

        raw.push_back({u, v, 1});
        raw.push_back({v, u, 2});
    }

    label_to_id.clear();
    unordered_map<string, uint32_t>().swap(label_to_id);

    sort(raw.begin(), raw.end(), [](const RawEdge& a, const RawEdge& b) {
        return (a.u != b.u) ? (a.u < b.u) : (a.v < b.v);
    });

    vector<RawEdge> merged;
    merged.reserve(raw.size());
    for (const auto& e : raw) {
        if (!merged.empty() && merged.back().u == e.u && merged.back().v == e.v) {
            merged.back().dir |= e.dir;
        } else {
            merged.push_back(e);
        }
    }
    vector<RawEdge>().swap(raw);

    g.m_undir = merged.size();
    g.row_ptr.assign(g.n + 1, 0);
    g.col_idx.resize(g.m_undir);
    g.dir_mask.resize(g.m_undir);

    for (uint64_t i = 0; i < g.m_undir; ++i) {
        g.row_ptr[merged[i].u + 1]++;
        g.col_idx[i] = merged[i].v;
        g.dir_mask[i] = merged[i].dir;
    }
    for (uint32_t i = 0; i < g.n; ++i) {
        g.row_ptr[i + 1] += g.row_ptr[i];
    }
    return g;
}

// --- 30 Directed Triad Orbits (Node Roles across all 13 MAN Triads) ---
// Each 6-bit triad mask maps to the exact orbit ID (0..29) for vertex 0, vertex 1, and vertex 2.
enum TriadOrbit {
    // Open triads (14 orbits)
    O_021D_HUB = 0,  O_021D_LEAF,                 // 021D: hub (out=2), leaf (in=1)
    O_021U_HUB,      O_021U_LEAF,                 // 021U: hub (in=2), leaf (out=1)
    O_021C_MID,      O_021C_SRC,  O_021C_SINK,    // 021C: mid (in=1,out=1), src (out=1), sink (in=1)
    O_111D_MUT_IN,   O_111D_MUT,  O_111D_SRC,     // 111D: mut+in, mut-only, asymmetric src
    O_111U_MUT_OUT,  O_111U_MUT,  O_111U_SINK,    // 111U: mut+out, mut-only, asymmetric sink
    O_201_HUB,       O_201_LEAF,                  // 201:  mut=2 hub, mut=1 leaf
    // Closed triangles (15 orbits)
    O_030T_SRC,      O_030T_MID,  O_030T_SINK,    // 030T: out=2, in=1/out=1, in=2
    O_030C_CYCLE,                                 // 030C: all 3 nodes symmetric (in=1, out=1)
    O_120D_SINK,     O_120D_SRC,                  // 120D: mut+in (x2), out=2 (x1)
    O_120U_SRC,      O_120U_SINK,                 // 120U: mut+out (x2), in=2 (x1)
    O_120C_MUT_OUT,  O_120C_MUT_IN, O_120C_ASYM,  // 120C: mut+out, mut+in, in=1/out=1
    O_210_MUT2,      O_210_MUT_OUT, O_210_MUT_IN, // 210:  mut=2, mut+out, mut+in
    O_300_CLIQUE,                                 // 300:  all 3 nodes symmetric (mut=2)
    NUM_TRIAD_ORBITS = 30
};

vector<string> orbit_names = {
    "021D_hub", "021D_leaf",
    "021U_hub", "021U_leaf",
    "021C_mid", "021C_src", "021C_sink",
    "111D_mut_in", "111D_mut", "111D_src",
    "111U_mut_out", "111U_mut", "111U_sink",
    "201_hub", "201_leaf",
    "030T_src", "030T_mid", "030T_sink",
    "030C_cycle",
    "120D_sink", "120D_src",
    "120U_src", "120U_sink",
    "120C_mut_out", "120C_mut_in", "120C_asym",
    "210_mut2", "210_mut_out", "210_mut_in",
    "300_clique"
};

// For any 6-bit mask on {0, 1, 2}, stores {orbit(0), orbit(1), orbit(2)}
array<array<int, 3>, 64> triad_orbit_lut;

void init_triad_orbit_lut() {
    // Classify each vertex v in {0,1,2} of a connected 3-node mask by its (in_deg, out_deg, mut_deg)
    // and the triad's total (M, A, N) signature—which uniquely identifies all 30 directed orbits!
    int pair_bit[3][3] = {{-1, 0, 2}, {1, -1, 4}, {3, 5, -1}};

    for (int mask = 0; mask < 64; ++mask) {
        int m_cnt = 0, a_cnt = 0;
        int in_d[3] = {0, 0, 0}, out_d[3] = {0, 0, 0}, mut_d[3] = {0, 0, 0};

        for (int i = 0; i < 3; ++i) {
            for (int j = i + 1; j < 3; ++j) {
                bool ij = mask & (1 << pair_bit[i][j]);
                bool ji = mask & (1 << pair_bit[j][i]);
                if (ij && ji) {
                    m_cnt++;
                    mut_d[i]++; mut_d[j]++;
                } else if (ij) {
                    a_cnt++;
                    out_d[i]++; in_d[j]++;
                } else if (ji) {
                    a_cnt++;
                    out_d[j]++; in_d[i]++;
                }
            }
        }

        for (int v = 0; v < 3; ++v) {
            int orb = -1;
            int id = in_d[v], od = out_d[v], md = mut_d[v];
            if (m_cnt == 0 && a_cnt == 2) {
                if (od == 2) orb = O_021D_HUB;
                else if (id == 2) orb = O_021U_HUB;
                else if (id == 1 && od == 1) orb = O_021C_MID;
                else if (od == 1) {
                    // Distinguish 021D leaf vs 021C src by checking neighbor's degree
                    int nbr = (mask & (1 << pair_bit[v][(v+1)%3])) ? (v+1)%3 : (v+2)%3;
                    orb = (out_d[nbr] == 1) ? O_021C_SRC : O_021D_LEAF;
                } else if (id == 1) {
                    int nbr = (mask & (1 << pair_bit[(v+1)%3][v])) ? (v+1)%3 : (v+2)%3;
                    orb = (in_d[nbr] == 1) ? O_021C_SINK : O_021U_LEAF;
                }
            } else if (m_cnt == 1 && a_cnt == 1) {
                if (md == 1 && id == 1) orb = O_111D_MUT_IN;
                else if (md == 1 && od == 1) orb = O_111U_MUT_OUT;
                else if (od == 1) orb = O_111D_SRC;
                else if (id == 1) orb = O_111U_SINK;
                else if (md == 1) {
                    int nbr = ((mask & (1 << pair_bit[v][(v+1)%3])) && (mask & (1 << pair_bit[(v+1)%3][v]))) ? (v+1)%3 : (v+2)%3;
                    orb = (in_d[nbr] == 1) ? O_111D_MUT : O_111U_MUT;
                }
            } else if (m_cnt == 2 && a_cnt == 0) {
                orb = (md == 2) ? O_201_HUB : O_201_LEAF;
            } else if (m_cnt == 0 && a_cnt == 3) {
                if (od == 2) orb = O_030T_SRC;
                else if (id == 2) orb = O_030T_SINK;
                else {
                    // Either 030T_mid or 030C_cycle: check if anyone has od==2
                    bool has_src = (out_d[0] == 2 || out_d[1] == 2 || out_d[2] == 2);
                    orb = has_src ? O_030T_MID : O_030C_CYCLE;
                }
            } else if (m_cnt == 1 && a_cnt == 2) {
                if (od == 2) orb = O_120D_SRC;
                else if (id == 2) orb = O_120U_SINK;
                else if (md == 1 && id == 1) {
                    bool is_120D = (out_d[0] == 2 || out_d[1] == 2 || out_d[2] == 2);
                    orb = is_120D ? O_120D_SINK : O_120C_MUT_IN;
                } else if (md == 1 && od == 1) {
                    bool is_120U = (in_d[0] == 2 || in_d[1] == 2 || in_d[2] == 2);
                    orb = is_120U ? O_120U_SRC : O_120C_MUT_OUT;
                } else {
                    orb = O_120C_ASYM;
                }
            } else if (m_cnt == 2 && a_cnt == 1) {
                if (md == 2) orb = O_210_MUT2;
                else if (od == 1) orb = O_210_MUT_OUT;
                else orb = O_210_MUT_IN;
            } else if (m_cnt == 3 && a_cnt == 0) {
                orb = O_300_CLIQUE;
            }
            triad_orbit_lut[mask][v] = orb;
        }
    }
}

// Computes exact per-node orbit vectors [n][30] in O(m * sqrt(m)) time
vector<array<uint64_t, NUM_TRIAD_ORBITS>> compute_node_triad_features(const DirectedCSR& g) {
    vector<array<uint64_t, NUM_TRIAD_ORBITS>> features(g.n);
    for (uint32_t u = 0; u < g.n; ++u) features[u].fill(0);

    vector<uint64_t> deg_in(g.n, 0), deg_out(g.n, 0), deg_mut(g.n, 0);
    vector<uint32_t> rank(g.n), order(g.n);
    for (uint32_t i = 0; i < g.n; ++i) order[i] = i;

    sort(order.begin(), order.end(), [&](uint32_t a, uint32_t b) {
        uint64_t da = g.row_ptr[a + 1] - g.row_ptr[a];
        uint64_t db = g.row_ptr[b + 1] - g.row_ptr[b];
        return (da != db) ? (da < db) : (a < b);
    });
    for (uint32_t i = 0; i < g.n; ++i) rank[order[i]] = i;

    // Step 1: Enumerate all closed triangles and credit exact orbits to u, v, w
    #pragma omp parallel for schedule(dynamic, 1024)
    for (uint32_t u = 0; u < g.n; ++u) {
        uint64_t in_c = 0, out_c = 0, mut_c = 0;
        for (uint64_t i = g.row_ptr[u]; i < g.row_ptr[u + 1]; ++i) {
            uint8_t d = g.dir_mask[i];
            if (d == 1) out_c++;
            else if (d == 2) in_c++;
            else if (d == 3) mut_c++;
        }
        deg_in[u] = in_c;
        deg_out[u] = out_c;
        deg_mut[u] = mut_c;

        for (uint64_t i = g.row_ptr[u]; i < g.row_ptr[u + 1]; ++i) {
            uint32_t v = g.col_idx[i];
            if (rank[v] <= rank[u]) continue;
            uint8_t r_uv = g.dir_mask[i];

            uint64_t pu = g.row_ptr[u], pu_end = g.row_ptr[u + 1];
            uint64_t pv = g.row_ptr[v], pv_end = g.row_ptr[v + 1];
            while (pu < pu_end && pv < pv_end) {
                uint32_t wu = g.col_idx[pu], wv = g.col_idx[pv];
                if (wu < wv) {
                    ++pu;
                } else if (wv < wu) {
                    ++pv;
                } else {
                    if (rank[wu] > rank[v]) {
                        uint8_t r_uw = g.dir_mask[pu];
                        uint8_t r_vw = g.dir_mask[pv];
                        int mask = r_uv | (r_uw << 2) | (r_vw << 4);
                        const auto& orbs = triad_orbit_lut[mask];

                        #pragma omp atomic
                        features[u][orbs[0]]++;
                        #pragma omp atomic
                        features[v][orbs[1]]++;
                        #pragma omp atomic
                        features[wu][orbs[2]]++;
                    }
                    ++pu;
                    ++pv;
                }
            }
        }
    }

    // Step 2: Derive all 14 open-triad orbits in O(n + m) via exact local degree algebra!
    // First compute hub/center open orbits directly at each node u
    #pragma omp parallel for schedule(static)
    for (uint32_t u = 0; u < g.n; ++u) {
        auto& f = features[u];
        uint64_t d_out = deg_out[u], d_in = deg_in[u], d_mut = deg_mut[u];

        // Raw pairs centered at u minus closed triangles where u is in the corresponding role
        f[O_021D_HUB]     = (d_out * (d_out - 1) / 2) - f[O_030T_SRC]  - f[O_120D_SRC];
        f[O_021U_HUB]     = (d_in  * (d_in  - 1) / 2) - f[O_030T_SINK] - f[O_120U_SINK];
        f[O_021C_MID]     = (d_in  * d_out)           - f[O_030T_MID]  - f[O_030C_CYCLE] - f[O_120C_ASYM];
        f[O_111D_MUT_IN]  = (d_mut * d_in)            - f[O_120D_SINK] - f[O_120C_MUT_IN]  - f[O_210_MUT_IN];
        f[O_111U_MUT_OUT] = (d_mut * d_out)           - f[O_120U_SRC]  - f[O_120C_MUT_OUT] - f[O_210_MUT_OUT];
        f[O_201_HUB]      = (d_mut * (d_mut - 1) / 2) - f[O_210_MUT2]  - f[O_300_CLIQUE];
    }

    // Second, propagate leaf/endpoint open orbits from each neighbor v to u in O(m)
    #pragma omp parallel for schedule(dynamic, 1024)
    for (uint32_t u = 0; u < g.n; ++u) {
        auto& f = features[u];
        uint64_t sum_out_nbr_out = 0, sum_out_nbr_in = 0, sum_out_nbr_mut = 0;
        uint64_t sum_in_nbr_in   = 0, sum_in_nbr_out = 0, sum_in_nbr_mut  = 0;
        uint64_t sum_mut_nbr_in  = 0, sum_mut_nbr_out = 0, sum_mut_nbr_mut = 0;

        for (uint64_t i = g.row_ptr[u]; i < g.row_ptr[u + 1]; ++i) {
            uint32_t v = g.col_idx[i];
            uint8_t d = g.dir_mask[i];
            if (d == 1) { // u -> v
                sum_out_nbr_out += deg_out[v];
                sum_out_nbr_in  += (deg_in[v] - 1);
                sum_out_nbr_mut += deg_mut[v];
            } else if (d == 2) { // v -> u
                sum_in_nbr_in   += deg_in[v];
                sum_in_nbr_out  += (deg_out[v] - 1);
                sum_in_nbr_mut  += deg_mut[v];
            } else if (d == 3) { // u <-> v
                sum_mut_nbr_in  += deg_in[v];
                sum_mut_nbr_out += deg_out[v];
                sum_mut_nbr_mut += (deg_mut[v] - 1);
            }
        }

        // Subtract closed triangle overlaps to isolate exact open-triad endpoint orbits
        f[O_021D_LEAF] = sum_in_nbr_out  - f[O_030T_MID]  - f[O_030T_SINK] - f[O_120D_SINK];
        f[O_021U_LEAF] = sum_out_nbr_in  - f[O_030T_SRC]  - f[O_030T_MID]  - f[O_120U_SRC];
        f[O_021C_SRC]  = sum_out_nbr_out - f[O_030T_SRC]  - f[O_030C_CYCLE] - f[O_120C_MUT_OUT];
        f[O_021C_SINK] = sum_in_nbr_in   - f[O_030T_SINK] - f[O_030C_CYCLE] - f[O_120C_MUT_IN];
        f[O_111D_SRC] = sum_out_nbr_mut - 2 * f[O_120D_SRC] - f[O_120C_ASYM] - f[O_210_MUT_OUT];
        f[O_111D_MUT] = sum_mut_nbr_in  - f[O_120D_SINK] - f[O_120C_MUT_OUT] - f[O_210_MUT2];
        f[O_111U_SINK] = sum_in_nbr_mut  - 2 * f[O_120U_SINK] - f[O_120C_ASYM] - f[O_210_MUT_IN];
        f[O_111U_MUT] = sum_mut_nbr_out - f[O_120U_SRC]  - f[O_120C_MUT_IN] - f[O_210_MUT2];
        f[O_201_LEAF]  = sum_mut_nbr_mut - f[O_210_MUT_OUT] - f[O_210_MUT_IN] - 2 * f[O_300_CLIQUE];
    }

    return features;
}

int main(int argc, char* argv[]) {
    if (argc < 4) {
        cerr << "Usage: ./node_triad_features <nodes.csv> <edges.csv> <out_node_features.csv> [node_col=0] [src_col=0] [dst_col=1]\n";
        return 1;
    }

    string nodes_path = argv[1];
    string edges_path = argv[2];
    string out_path   = argv[3];
    int node_col      = (argc > 4) ? stoi(argv[4]) : 0;
    int src_col       = (argc > 5) ? stoi(argv[5]) : 0;
    int dst_col       = (argc > 6) ? stoi(argv[6]) : 1;

    init_triad_orbit_lut();
    DirectedCSR g = load_directed_csv(nodes_path, edges_path, node_col, src_col, dst_col);
    cout << "Loaded " << g.n << " nodes and " << g.m_undir / 2 << " dyads.\n";

    auto features = compute_node_triad_features(g);

    ofstream out(out_path);
    // Header: original node_id + 13 total MAN triad counts + 30 role-specific orbit counts
    out << "node_id,"
        << "021D,021U,021C,111D,111U,030T,030C,201,120D,120U,120C,210,300";
    for (const auto& name : orbit_names) {
        out << "," << name;
    }
    out << "\n";

    for (uint32_t u = 0; u < g.n; ++u) {
        const auto& f = features[u];

        // Total participation per MAN triad class (summing all roles for node u)
        uint64_t t_021D = f[O_021D_HUB] + f[O_021D_LEAF];
        uint64_t t_021U = f[O_021U_HUB] + f[O_021U_LEAF];
        uint64_t t_021C = f[O_021C_MID] + f[O_021C_SRC] + f[O_021C_SINK];
        uint64_t t_111D = f[O_111D_MUT_IN] + f[O_111D_MUT] + f[O_111D_SRC];
        uint64_t t_111U = f[O_111U_MUT_OUT] + f[O_111U_MUT] + f[O_111U_SINK];
        uint64_t t_030T = f[O_030T_SRC] + f[O_030T_MID] + f[O_030T_SINK];
        uint64_t t_030C = f[O_030C_CYCLE];
        uint64_t t_201  = f[O_201_HUB] + f[O_201_LEAF];
        uint64_t t_120D = f[O_120D_SINK] + f[O_120D_SRC];
        uint64_t t_120U = f[O_120U_SRC] + f[O_120U_SINK];
        uint64_t t_120C = f[O_120C_MUT_OUT] + f[O_120C_MUT_IN] + f[O_120C_ASYM];
        uint64_t t_210  = f[O_210_MUT2] + f[O_210_MUT_OUT] + f[O_210_MUT_IN];
        uint64_t t_300  = f[O_300_CLIQUE];

        // Quote node_id if it contains a comma
        if (g.id_to_label[u].find(',') != string::npos) {
            out << "\"" << g.id_to_label[u] << "\"";
        } else {
            out << g.id_to_label[u];
        }

        out << "," << t_021D << "," << t_021U << "," << t_021C
            << "," << t_111D << "," << t_111U << "," << t_030T
            << "," << t_030C << "," << t_201  << "," << t_120D
            << "," << t_120U << "," << t_120C << "," << t_210 << "," << t_300;

        for (int orb = 0; orb < NUM_TRIAD_ORBITS; ++orb) {
            out << "," << f[orb];
        }
        out << "\n";
    }

    out.close();
    cout << "Saved per-node feature vectors to " << out_path << "\n";
    return 0;
}
