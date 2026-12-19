// permute_citations: null model for a citation network, a C++ rewrite of permute_script.R (NETESOLUTIONS/ERNIE, P2_studies/Permutation_Testing).
//
// The references (edges source -> target, "source cites target") are grouped by the publication year of the CITED paper, and within each
// year group the cited papers are randomly permuted among the edges of that group. Consequences:
//   * every paper keeps its in-degree (the multi-set of targets is unchanged) and its out-degree (each edge keeps its source);
//   * every citing paper keeps its profile of cited years, so no paper cites a paper that is newer than before and the network stays time-ordered.
// The R script then drops every citing paper that ended up with a duplicate reference (< 0.2% in its data). Here an invalid edge (self-citation,
// duplicate reference of the same source, or a mutual pair a->b, b->a) is repaired by exchanging its target with the target of another random edge of the same
// year group, when that makes both edges valid (max_tries random partners, then every edge of the group, then a second pass); edges that still
// cannot be repaired are dropped and reported.
//
// Usage: permute_citations edgelist.csv nodelist.csv out_edgelist.csv seed [max_tries=200]
//   edgelist.csv : header with columns `source` and `target`; nodelist.csv: header with columns `node_id` and `year` (other columns are ignored).
// Build:  g++ -O2 -std=c++17 -o permute_citations permute_citations.cpp
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

static vector<string> split(const string &line, char sep = ',') {
    vector<string> out; string cur; stringstream ss(line);
    while (getline(ss, cur, sep)) out.push_back(cur);
    return out;
}
static int col(const vector<string> &hdr, const string &name, const string &file) {
    for (size_t i = 0; i < hdr.size(); i++) { string h = hdr[i]; while (!h.empty() && (h.back() == '\r' || h.back() == ' ')) h.pop_back(); if (h == name) return (int)i; }
    cerr << "column '" << name << "' not found in " << file << endl; exit(1);
}

int main(int argc, char **argv) {
    if (argc < 5) { cerr << "usage: permute_citations edgelist.csv nodelist.csv out_edgelist.csv seed [max_tries=200]\n"; return 1; }
    const string fe = argv[1], fn = argv[2], fo = argv[3]; const uint64_t seed = strtoull(argv[4], nullptr, 10); const int max_tries = argc > 5 ? atoi(argv[5]) : 200;
    // nodelist: node_id -> year
    vector<int32_t> year; {
        ifstream in(fn); string line; getline(in, line); auto h = split(line); int ci = col(h, "node_id", fn), cy = col(h, "year", fn);
        while (getline(in, line)) { auto f = split(line); uint32_t id = stoul(f[ci]); if (id >= year.size()) year.resize(id + 1, -1); year[id] = stoi(f[cy]); }
    }
    const uint32_t N = year.size();
    // edgelist -> CSR by source
    vector<uint32_t> es, et; {
        ifstream in(fe); string line; getline(in, line); auto h = split(line); int cs = col(h, "source", fe), ct = col(h, "target", fe);
        while (getline(in, line)) { auto f = split(line); es.push_back(stoul(f[cs])); et.push_back(stoul(f[ct])); }
    }
    const size_t E = es.size();
    vector<uint64_t> off(N + 2, 0);
    for (size_t i = 0; i < E; i++) { if (es[i] >= N || et[i] >= N) { cerr << "edge endpoint beyond the nodelist\n"; return 1; } off[es[i] + 1]++; }
    for (uint32_t v = 0; v < N; v++) off[v + 1] += off[v];
    vector<uint32_t> sr(E), tg(E); { vector<uint64_t> pos(off.begin(), off.end() - 1); for (size_t i = 0; i < E; i++) { size_t p = pos[es[i]]++; sr[p] = es[i]; tg[p] = et[i]; } }
    vector<uint32_t>().swap(es); vector<uint32_t>().swap(et);
    // groups by year of the cited paper
    map<int32_t, vector<uint32_t>> groups;
    for (size_t p = 0; p < E; p++) { int32_t y = year[tg[p]]; if (y < 0) { cerr << "cited node " << tg[p] << " has no year\n"; return 1; } groups[y].push_back((uint32_t)p); }
    vector<uint32_t> gid(E); vector<const vector<uint32_t> *> gptr; { uint32_t g = 0; for (auto &kv : groups) { for (uint32_t p : kv.second) gid[p] = g; gptr.push_back(&kv.second); g++; } }
    auto valid = [&](size_t p) -> bool {           // is the reference in slot p valid in the current state?
        uint32_t s = sr[p], t = tg[p]; if (s == t) return false;
        for (uint64_t q = off[s]; q < off[s + 1]; q++) if (q != p && tg[q] == t) return false;       // duplicate reference of the same source
        for (uint64_t q = off[t]; q < off[t + 1]; q++) if (tg[q] == s) return false;                // mutual pair
        return true;
    };
    size_t bad0 = 0; for (size_t p = 0; p < E; p++) if (!valid(p)) bad0++;
    mt19937_64 rng(seed);
    for (auto &kv : groups) {                         // permute the targets within each cited-year group
        auto &S = kv.second; vector<uint32_t> T(S.size()); for (size_t k = 0; k < S.size(); k++) T[k] = tg[S[k]];
        shuffle(T.begin(), T.end(), rng); for (size_t k = 0; k < S.size(); k++) tg[S[k]] = T[k];
    }
    vector<uint32_t> badlist; for (size_t p = 0; p < E; p++) if (!valid(p)) badlist.push_back((uint32_t)p);
    size_t invalid = badlist.size(), repaired = 0; vector<char> drop(E, 0); size_t dropped = 0;
    // Repair one invalid edge: up to max_tries random partners first, then every edge of the year group (from a random start).
    auto repair = [&](uint32_t i) -> bool {
        const auto &S = *gptr[gid[i]];
        auto try_swap = [&](uint32_t j) -> bool {
            if (j == i || tg[j] == tg[i]) return false;
            swap(tg[i], tg[j]);
            if (valid(i) && valid(j)) return true;
            swap(tg[i], tg[j]); return false;
        };
        for (int tr = 0; tr < max_tries; tr++) if (try_swap(S[rng() % S.size()])) return true;
        const size_t first = rng() % S.size();
        for (size_t k = 0; k < S.size(); k++) if (try_swap(S[(first + k) % S.size()])) return true;
        return false;
    };
    vector<uint32_t> failed;
    for (uint32_t i : badlist) {
        if (valid(i) || repair(i)) repaired++;        // valid(i): an earlier repair fixed it
        else failed.push_back(i);
    }
    for (uint32_t i : failed) {                       // second pass: later repairs may have opened a partner
        if (valid(i) || repair(i)) repaired++; else { drop[i] = 1; dropped++; }
    }
    ofstream out(fo); out << "source,target\n"; size_t written = 0, changed = 0;
    for (size_t p = 0; p < E; p++) if (!drop[p]) { out << sr[p] << ',' << tg[p] << '\n'; written++; }
    cerr << "edges " << E << ", invalid in the input " << bad0 << ", invalid after the permutation " << invalid << ", repaired " << repaired
         << ", dropped " << dropped << ", written " << written << ", seed " << seed << endl;
    (void)changed; return 0;
}
