// Value-level direct Monte Carlo of a 4096x4096 INT8 PuM GEMV with group ABFT.
//
// One trial = one GEMV.  Every MAJ result fails independently with probability p.
// A failed MAJ flips one uniformly chosen bit of the result of the operation it
// belongs to (multiplication / multiplication segment / tree addition).  All later
// additions are exact.
//
// Default: only the failure probability is measured.  A check interval that ends with
// > t wrong lanes is a failed GEMV; the decoder does not run, so DUE and SDC are not
// told apart (n_due, n_sdc and the decoder counters are written as NA).
// --sdc: the integer decoder of H = [K | -I] runs on those intervals as well.
// GEMV = DUE if any check reports DUE, else SDC if any DATA output is wrong, else CE.
// 1 - CE/N is the same quantity in both modes.
//
// What is not computed (it cannot change the outcome of the trial):
//  * a check interval with <= t faulted lanes and no inherited error is always
//    corrected exactly, so only intervals with > t faulted lanes ("bad") are
//    generated, with their natural probability, plus the intervals above them while
//    a wrong correction is still alive;
//  * nothing after the first DUE (default mode: after the first failed interval).
// No event is forced and no trial carries a weight: every trial counts 1/N.
//
// usage: vlmc [--sdc] <config.txt> <W.bin> <x.bin> <out.csv> <N> <chunk> <threads> <seed>
//        vlmc --decode <config.txt> <code> < syndromes        (decoder cross-check)
//        vlmc --tables <config.txt>                          (class table dump)
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
using namespace std;
typedef int64_t i64; typedef uint64_t u64; typedef uint32_t u32; typedef __int128 i128;

static const int M = 4096, KT = 4096, LEV = 12, NX = 16, MAXN = 40;

// ---------------------------------------------------------------- RNG
struct Rng {                                   // xoshiro256++
  u64 s[4];
  static u64 sm(u64 &x) { u64 z = (x += 0x9E3779B97F4A7C15ULL); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return z ^ (z >> 31); }
  Rng(u64 a, u64 b, u64 c, u64 d) { u64 x = a; x = sm(x) ^ b; x = sm(x) ^ c; x = sm(x) ^ d; for (auto &v : s) v = sm(x); }
  static u64 rot(u64 x, int k) { return (x << k) | (x >> (64 - k)); }
  u64 next() { u64 r = rot(s[0] + s[3], 23) + s[0], t = s[1] << 17; s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2];
    s[0] ^= s[3]; s[2] ^= t; s[3] = rot(s[3], 45); return r; }
  double u() { return ((next() >> 11) + 0.5) * 0x1.0p-53; }          // (0,1)
  double ex() { return -log(u()); }
  u64 below(u64 n) { return (u64)(((unsigned __int128)next() * n) >> 64); }
};

// ---------------------------------------------------------------- codes / decoder
static i64 det(vector<vector<i64>> A) {
  int n = A.size(); i64 sg = 1, prev = 1;
  for (int k = 0; k < n - 1; k++) {
    if (!A[k][k]) { int i = k + 1; while (i < n && !A[i][k]) i++; if (i == n) return 0; swap(A[i], A[k]); sg = -sg; }
    for (int i = k + 1; i < n; i++) for (int j = k + 1; j < n; j++) A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev;
    prev = A[k][k];
  }
  return sg * A[n - 1][n - 1];
}
enum { ACCEPT = 0, CORRECT = 1, NOSOL = 2, AMBIG = 3 };

struct Code {
  string name; int t, r, g, b; i64 K[8][32]; i64 off[8]; i64 H[8][MAXN];
  struct Sup { int c[4], R[4]; i64 adj[4][4], d; };
  struct Lv { int w; vector<Sup> sup; vector<vector<u32>> U; };
  vector<Lv> lv;
  void build() {
    int n = g + r;
    for (int j = 0; j < r; j++) { i64 neg = 0; for (int i = 0; i < g; i++) { H[j][i] = K[j][i]; if (K[j][i] < 0) neg -= K[j][i]; }
      for (int i = 0; i < r; i++) H[j][g + i] = i == j ? -1 : 0; off[j] = 255 * neg; }
    static const u32 mix[8] = {0x9E3779B1u, 0x85EBCA77u, 0xC2B2AE3Du, 0x27D4EB2Fu, 0x165667B1u, 0xD3A2646Du, 0xFD7046C5u, 0xB55A4F09u};
    for (int w = 1; w <= t; w++) {
      Lv L; L.w = w; vector<int> c(w); for (int i = 0; i < w; i++) c[i] = i;
      while (true) {
        Sup S; for (int i = 0; i < w; i++) S.c[i] = c[i];
        vector<int> R(w); for (int i = 0; i < w; i++) R[i] = i; bool ok = false;
        while (true) {
          vector<vector<i64>> A(w, vector<i64>(w)); for (int i = 0; i < w; i++) for (int j = 0; j < w; j++) A[i][j] = H[R[i]][c[j]];
          S.d = det(A);
          if (S.d) { for (int i = 0; i < w; i++) S.R[i] = R[i];
            for (int i = 0; i < w; i++) for (int j = 0; j < w; j++) {
              if (w == 1) { S.adj[0][0] = 1; continue; }
              vector<vector<i64>> B; for (int a = 0; a < w; a++) if (a != i) { vector<i64> row; for (int q = 0; q < w; q++) if (q != j) row.push_back(A[a][q]); B.push_back(row); }
              S.adj[j][i] = ((i + j) & 1 ? -1 : 1) * det(B);
            } ok = true; break; }
          int i = w - 1; while (i >= 0 && R[i] == r - w + i) i--; if (i < 0) break; R[i]++; for (int j = i + 1; j < w; j++) R[j] = R[j - 1] + 1;
        }
        if (!ok) { fprintf(stderr, "rank-deficient support\n"); exit(1); }
        L.sup.push_back(S);
        int i = w - 1; while (i >= 0 && c[i] == n - w + i) i--; if (i < 0) break; c[i]++; for (int j = i + 1; j < w; j++) c[j] = c[j - 1] + 1;
      }
      // one combined parity (mod 2^32) per support: necessary condition, checked exactly afterwards
      size_t m = L.sup.size(); L.U.assign(r, vector<u32>(m, 0));
      for (size_t k = 0; k < m; k++) { Sup &S = L.sup[k];
        for (int rho = 0; rho < r; rho++) { bool in = false; for (int i = 0; i < w; i++) in |= S.R[i] == rho; if (in) continue;
          L.U[rho][k] -= mix[rho] * (u32)S.d;
          for (int i = 0; i < w; i++) { i64 a = 0; for (int j = 0; j < w; j++) a += H[rho][S.c[j]] * S.adj[j][i]; L.U[S.R[i]][k] += mix[rho] * (u32)a; } } }
      lv.push_back(L);
    }
  }
  int decode(const i64 *s, i64 *e) const {                       // same rule as decoder.py
    int n = g + r; bool z = true; for (int j = 0; j < r; j++) z &= s[j] == 0;
    memset(e, 0, sizeof(i64) * n); if (z) return ACCEPT;
    for (auto &L : lv) {
      size_t m = L.sup.size(); int cnt = 0; i64 sol[4]; const Sup *best = nullptr; u32 acc[256];
      for (size_t k0 = 0; k0 < m; k0 += 256) {
        int B = (int)min<size_t>(256, m - k0); memset(acc, 0, sizeof acc);
        for (int j = 0; j < r; j++) { u32 sj = (u32)s[j]; const u32 *u = L.U[j].data() + k0; for (int k = 0; k < B; k++) acc[k] += u[k] * sj; }
        for (int k = 0; k < B; k++) if (!acc[k]) {
          const Sup &S = L.sup[k0 + k]; i64 x[4]; bool ok = true;
          for (int i = 0; i < L.w && ok; i++) { i128 a = 0; for (int j = 0; j < L.w; j++) a += (i128)S.adj[i][j] * s[S.R[j]]; ok = a != 0 && a % S.d == 0; if (ok) x[i] = (i64)(a / S.d); }
          for (int rho = 0; rho < r && ok; rho++) { i128 a = 0; for (int j = 0; j < L.w; j++) a += (i128)H[rho][S.c[j]] * x[j]; ok = a == s[rho]; }
          if (ok) { if (!cnt) { best = &S; memcpy(sol, x, sizeof x); } cnt++; }
        }
      }
      if (cnt == 1) { for (int i = 0; i < L.w; i++) e[best->c[i]] = sol[i]; return CORRECT; }
      if (cnt > 1) return AMBIG;
    }
    return NOSOL;
  }
};

// ---------------------------------------------------------------- check-interval classes
enum { LEAF, SEG, MERGE };
struct Lane { i64 N; double P0, q; };
struct JointCdf { vector<double> c; vector<pair<int,int>> ac; };
struct Cls {
  int kind, level, q, jend; i64 nc, ND, NC; int wD, wC;          // wD/wC: value width at the check
  Lane D, C; double PA[2], h[2]; JointCdf bad[2], good[2];       // [0] full group, [1] last partial group
};
static double binpmf(int n, int k, double q) { if (q >= 1) return k == n; double c = 1; for (int i = 0; i < k; i++) c = c * (n - i) / (i + 1); return c * pow(q, k) * exp((n - k) * log1p(-q)); }

struct Point { int code; double L; string Ls; double p; int ci, li, pi; vector<Cls> cls; int s; i64 Lw; int G, gl; double Lam[2], H; };

static void setup(Point &P, const Code *co) {
  const double lp = log1p(-P.p);
  if (!co) return;
  int g = co->g, b = co->b, t = co->t, r = co->r; i64 mulC = 29 * b;
  auto aD = [&](int l) { return (i64)3 * (16 + l); }; auto aC = [&](int l) { return (i64)3 * (b + 8 + l); };
  int first;
  if (P.L >= 1) { P.s = 0; P.Lw = (i64)P.L; int m = 0; while ((1LL << m) < P.Lw) m++;
    Cls c; c.kind = LEAF; c.level = m; c.q = 0; c.jend = 7; c.nc = KT / P.Lw; c.ND = 232 * P.Lw; c.NC = mulC * P.Lw;
    for (int l = 1; l <= m; l++) { c.ND += (P.Lw >> l) * aD(l); c.NC += (P.Lw >> l) * aC(l); } c.wD = 16 + m; c.wC = b + 8 + m; P.cls.push_back(c); first = m + 1;
  } else { P.s = (int)lround(8 * P.L); P.Lw = 1;
    for (int q = 0; q < 8 / P.s; q++) { Cls c; c.kind = SEG; c.level = 0; c.q = q; c.jend = q * P.s + P.s - 1; c.nc = KT;
      c.ND = q ? 32 * P.s : 8 + 32 * (P.s - 1); c.NC = q ? 4 * b * P.s : b + 4 * b * (P.s - 1); c.wD = 8 + c.jend + 1; c.wC = b + c.jend + 1; P.cls.push_back(c); } first = 1; }
  for (int l = first; l <= LEV; l++) { Cls c; c.kind = MERGE; c.level = l; c.q = 0; c.jend = 7; c.nc = KT >> l; c.ND = aD(l); c.NC = aC(l); c.wD = 16 + l; c.wC = b + 8 + l; P.cls.push_back(c); }
  P.G = M / g; P.gl = M % g; P.Lam[0] = P.Lam[1] = 0;
  for (auto &c : P.cls) {
    c.D = {c.ND, exp(c.ND * lp), -expm1(c.ND * lp)}; c.C = {c.NC, exp(c.NC * lp), -expm1(c.NC * lp)};
    for (int v = 0; v < 2; v++) { int ge = v ? P.gl : g; if (v && !P.gl) continue; double pb = 0, pg = 0;
      for (int a = 0; a <= ge; a++) for (int k = 0; k <= r; k++) { double w = binpmf(ge, a, c.D.q) * binpmf(r, k, c.C.q); bool bad = a + k > t; JointCdf &J = bad ? c.bad[v] : c.good[v]; double &S = bad ? pb : pg; S += w; J.c.push_back(S); J.ac.push_back({a, k}); }
      c.PA[v] = pb; c.h[v] = pb < 0.5 ? -log1p(-pb) : (pg > 0 ? -log(pg) : 700.0); P.Lam[v] += c.h[v] * c.nc; } }
  P.H = P.G * P.Lam[0] + (P.gl ? P.Lam[1] : 0);
}

// ---------------------------------------------------------------- data (shared, read only)
static vector<uint8_t> WT;                    // WT[i*M + row]
static vector<uint8_t> X;                     // X[xi*KT + i]
static vector<u32> PS;                        // prefix sums PS[xi][i][row] = sum_{k<i} W[row][k] x[k]
static vector<i64> PX;

static bool MEASURE_SDC = false;               // --sdc

struct Stat { i64 n = 0, ce = 0, due = 0, sdc = 0, badtr = 0, win = 0, dec = 0, misc = 0, undet = 0, range = 0, ambig = 0, badok = 0;
  void add(const Stat &o) { n += o.n; ce += o.ce; due += o.due; sdc += o.sdc; badtr += o.badtr; win += o.win; dec += o.dec; misc += o.misc; undet += o.undet; range += o.range; ambig += o.ambig; badok += o.badok; } };
struct Res { i64 idx; i64 e[MAXN]; };

struct Sim {
  const Point &P; const Code *co; Rng rng; Stat st; int xi = 0; i64 row0 = 0; int ge = 0; vector<Res> R, Rn; vector<i64> pos;
  Sim(const Point &p, const Code *c, Rng r) : P(p), co(c), rng(r) {}

  i64 dataNode(int lane, int lv, i64 node) const {               // exact value of a DATA tree node
    if (lane >= ge) return 0; i64 row = row0 + lane;
    if (!lv) return (i64)WT[node * M + row] * X[xi * KT + node];
    size_t base = (size_t)xi * (KT + 1); return (i64)PS[(base + ((node + 1) << lv)) * M + row] - (i64)PS[(base + (node << lv)) * M + row];
  }
  i64 xNode(int lv, i64 node) const { size_t b = (size_t)xi * (KT + 1); return PX[b + ((node + 1) << lv)] - PX[b + (node << lv)]; }
  i64 gold(int lane, int lv, i64 node) const {
    if (!co || lane < co->g) return dataNode(lane, lv, node);
    int j = lane - co->g; i64 v = co->off[j] * xNode(lv, node); for (int i = 0; i < ge; i++) v += co->K[j][i] * dataNode(i, lv, node); return v;
  }
  i64 goldSeg(int lane, i64 i, int jend) const {                 // weight * (x mod 2^(jend+1))
    i64 x = X[xi * KT + i] & ((1 << (jend + 1)) - 1);
    if (lane < co->g) return lane < ge ? WT[i * M + row0 + lane] * x : 0;
    int j = lane - co->g; i64 w = co->off[j]; for (int q = 0; q < ge; q++) w += co->K[j][q] * WT[i * M + row0 + q]; return w * x;
  }
  i64 goldAt(const Cls &c, int lane, i64 idx) const { return c.kind == SEG ? goldSeg(lane, idx, c.jend) : gold(lane, c.level, idx); }
  static i64 flip(i64 v, int k) { return (v >> k) & 1 ? -((i64)1 << k) : (i64)1 << k; }

  int truncBin(const Lane &l) {                                  // Binomial(N,p) | >= 1
    double u = rng.u() * l.q, pk = l.P0, odds = P.p / (1 - P.p), cum = 0; i64 k = 0;
    while (true) { pk *= (double)(l.N - k) / (double)(k + 1) * odds; k++; cum += pk; if (cum >= u || k >= l.N) return (int)k; if (k > l.N * P.p && pk < 1e-19 * l.q) return (int)k; }
  }
  void positions(int F, i64 N) {                                 // F distinct MAJ sites, sorted (= execution order by level)
    pos.clear(); while ((int)pos.size() < F) { i64 x = rng.below(N); auto it = lower_bound(pos.begin(), pos.end(), x); if (it != pos.end() && *it == x) continue; pos.insert(it, x); }
  }
  // subtree of Lw terms: products, then level 1, 2, ... adders.  Returns the error at the subtree root.
  i64 leafLane(int lane, i64 idx, int m, i64 Lw) {
    bool ck = co && lane >= co->g; int wp = ck ? co->b + 8 : 16; i64 mul = ck ? 29 * co->b : 232, start = idx * Lw;
    static thread_local vector<pair<i64,i64>> act; act.clear(); int cur = 0; size_t ptr = 0;
    for (i64 x : pos) {
      int lv = 0; i64 node;
      if (x < mul * Lw) node = x / mul; else { x -= mul * Lw; lv = 1; while (true) { i64 sz = (Lw >> lv) * 3 * (wp + lv); if (x < sz) break; x -= sz; lv++; } node = x / (3 * (wp + lv)); }
      node += start >> lv;
      if (lv > cur) { size_t o = 0; for (auto &a : act) { i64 id = a.first >> (lv - cur); if (o && act[o - 1].first == id) act[o - 1].second += a.second; else act[o++] = {id, a.second}; } act.resize(o); cur = lv; ptr = 0; }
      while (ptr < act.size() && act[ptr].first < node) ptr++;
      if (ptr == act.size() || act[ptr].first != node) act.insert(act.begin() + ptr, {node, 0});
      act[ptr].second += flip(gold(lane, lv, node) + act[ptr].second, (int)rng.below(wp + lv));
    }
    i64 e = 0; for (auto &a : act) e += a.second; return e;
  }
  void faultLane(const Cls &c, int lane, i64 idx, i64 *e) {
    const Lane &l = lane < co->g ? c.D : c.C; int F = truncBin(l);
    if (c.kind == LEAF) { positions(F, l.N); e[lane] += leafLane(lane, idx, c.level, P.Lw); return; }
    int w = lane < co->g ? c.wD : c.wC; i64 v = goldAt(c, lane, idx); while (F--) e[lane] += flip(v + e[lane], (int)rng.below(w));
  }
  // returns true on DUE (without --sdc: on any failure); otherwise a surviving error is appended to Rn
  bool window(const Cls &c, i64 idx, bool bad, i64 *e, int v) {
    st.win++; const int g = co->g, r = co->r, n = g + r; const JointCdf &J = bad ? c.bad[v] : c.good[v];
    double u = rng.u() * J.c.back(); size_t k = lower_bound(J.c.begin(), J.c.end(), u) - J.c.begin(); int a = J.ac[k].first, b = J.ac[k].second;
    int ln[32]; for (int i = 0; i < ge; i++) ln[i] = i; for (int i = 0; i < a; i++) { int j = i + rng.below(ge - i); swap(ln[i], ln[j]); faultLane(c, ln[i], idx, e); }
    for (int i = 0; i < r; i++) ln[i] = g + i; for (int i = 0; i < b; i++) { int j = i + rng.below(r - i); swap(ln[i], ln[j]); faultLane(c, ln[i], idx, e); }
    int w = 0; for (int i = 0; i < n; i++) w += e[i] != 0;
    if (w <= co->t) return false;                                // corrected exactly (code property, selftest 2)
    if (!MEASURE_SDC) return true;                               // > t wrong lanes = failure, no decoding
    i64 s[8], eh[MAXN]; for (int j = 0; j < r; j++) { s[j] = 0; for (int i = 0; i < n; i++) s[j] += co->H[j][i] * e[i]; }
    int d = co->decode(s, eh); st.dec++;
    if (d == NOSOL) return true; if (d == AMBIG) { st.ambig++; return true; }
    if (d == CORRECT) {
      i64 hi = c.kind == SEG ? 255LL * ((1 << (c.jend + 1)) - 1) : (255LL * 255) << c.level, hc = (i64)1 << c.wC;
      for (int i = 0; i < n; i++) { i64 y = goldAt(c, i, idx) + e[i] - eh[i]; if (y < 0 || (i < g ? y > hi : y >= hc)) { st.range++; return true; } }
      st.misc++; for (int i = 0; i < n; i++) e[i] -= eh[i];
    } else st.undet++;
    Res q; q.idx = idx; memcpy(q.e, e, sizeof(i64) * n); Rn.push_back(q); return false;
  }
  // 0 = all outputs right, 1 = DUE, 2 = wrong outputs delivered.  E = remaining exponential hazard.
  int group(i64 gi, int v, double &E) {
    row0 = gi * co->g; ge = v ? P.gl : co->g; R.clear(); i64 e[MAXN]; const int n = co->g + co->r;
    for (size_t ci = 0; ci < P.cls.size(); ci++) {
      const Cls &c = P.cls[ci]; if (c.kind == MERGE) for (auto &q : R) q.idx >>= 1;
      Rn.clear(); i64 ps = 0; double h = c.h[v];
      auto inherit = [&](i64 idx) { memset(e, 0, sizeof e); for (auto &q : R) if (q.idx == idx) { for (int i = 0; i < n; i++) e[i] += q.e[i]; q.idx = -1; } };
      while (true) { double rem = (double)(c.nc - ps), j = floor(E / h); if (!(j < rem)) { E = max(0.0, E - rem * h); break; }
        ps += (i64)j; inherit(ps); if (window(c, ps, true, e, v)) return 1; E = rng.ex(); ps++; }
      for (size_t i = 0; i < R.size(); i++) if (R[i].idx >= 0) { i64 id = R[i].idx; inherit(id); if (window(c, id, false, e, v)) return 1; }
      swap(R, Rn);
    }
    for (auto &q : R) for (int i = 0; i < ge; i++) if (q.e[i]) return 2; return 0;
  }
  void trial() {
    st.n++; double E = rng.ex(); if (E >= P.H) { st.ce++; return; }
    st.badtr++; xi = rng.below(NX); bool sdc = false; double gi = 0;
    while (gi < P.G) { double k = floor(E / P.Lam[0]); if (!(gi + k < P.G)) { E = max(0.0, E - (P.G - gi) * P.Lam[0]); break; }
      gi += k; E -= k * P.Lam[0]; int o = group((i64)gi, 0, E); if (o == 1) { st.due++; return; } sdc |= o == 2; gi++; }
    if (P.gl && E < P.Lam[1]) { int o = group(P.G, 1, E); if (o == 1) { st.due++; return; } sdc |= o == 2; }
    if (sdc) st.sdc++; else { st.ce++; st.badok++; }
  }
  void trialUnprot() {                                           // no CHECK lanes, no checks
    static const i64 N = 1171366; st.n++; double h = -N * log1p(-P.p); Lane l{N, exp(-h), -expm1(-h)}; i64 lane = 0; xi = rng.below(NX);
    while (true) { double k = floor(rng.ex() / h); if (!(lane + k < M)) { st.ce++; return; } lane += (i64)k; row0 = lane; ge = 1; positions(truncBin(l), N);
      if (leafLane(0, 0, LEV, KT)) { st.sdc++; return; } lane++; }
  }
};

// ---------------------------------------------------------------- main
static void readConfig(const string &f, vector<Code> &codes, vector<Point> &pts) {
  ifstream in(f); string w; vector<string> Ls, ps;
  while (in >> w) {
    if (w == "code") { Code c; in >> c.name >> c.t >> c.r >> c.g >> c.b; for (int j = 0; j < c.r; j++) for (int i = 0; i < c.g; i++) in >> c.K[j][i]; codes.push_back(c); }
    else if (w == "point") { string c, L, p; in >> c >> L >> p; Point q; q.code = -1; for (size_t i = 0; i < codes.size(); i++) if (codes[i].name == c) q.code = i;
      if (q.code < 0 && c != "UNPROTECTED") { fprintf(stderr, "unknown code %s\n", c.c_str()); exit(1); }
      q.Ls = L; size_t sl = L.find('/'); q.L = sl == string::npos ? atof(L.c_str()) : atof(L.c_str()) / atof(L.c_str() + sl + 1); q.p = strtod(p.c_str(), 0); pts.push_back(q); }
  }
  for (auto &c : codes) c.build();
  for (auto &q : pts) setup(q, q.code < 0 ? nullptr : &codes[q.code]);
}
static u64 hstr(const string &s) { u64 h = 1469598103934665603ULL; for (unsigned char c : s) { h ^= c; h *= 1099511628211ULL; } return h; }

int main(int ac, char **av) {
  vector<Code> codes; vector<Point> pts;
  if (ac > 1 && string(av[1]) == "--sdc") { MEASURE_SDC = true; av++; ac--; }
  if (ac == 4 && string(av[1]) == "--decode") {
    readConfig(av[2], codes, pts); for (auto &c : codes) if (c.name == av[3]) { i64 s[8], e[MAXN]; while (true) { for (int j = 0; j < c.r; j++) if (!(cin >> s[j])) return 0; int d = c.decode(s, e); printf("%d", d); for (int i = 0; i < c.g + c.r; i++) printf(" %ld", (long)(d == CORRECT ? e[i] : 0)); puts(""); } } return 1; }
  if (ac == 3 && string(av[1]) == "--tables") {
    readConfig(av[2], codes, pts); for (auto &q : pts) if (q.code >= 0) for (auto &c : q.cls) printf("%s %s %.17g %d %d %d %ld %ld %ld %.17g %.17g\n", codes[q.code].name.c_str(), q.Ls.c_str(), q.p, c.kind, c.level, c.q, (long)c.nc, (long)c.ND, (long)c.NC, c.PA[0], q.H); return 0; }
  if (ac != 9) { fprintf(stderr, "usage: vlmc [--sdc] config W x out N chunk threads seed\n"); return 1; }
  readConfig(av[1], codes, pts); i64 N = atoll(av[5]), chunk = atoll(av[6]); int T = atoi(av[7]); u64 seed = strtoull(av[8], 0, 10);
  { vector<uint8_t> W((size_t)M * KT); ifstream f(av[2], ios::binary); f.read((char *)W.data(), W.size()); X.resize(NX * KT); ifstream fx(av[3], ios::binary); fx.read((char *)X.data(), X.size()); if (!f || !fx) { fprintf(stderr, "data read failed\n"); return 1; }
    WT.resize(W.size()); for (int r = 0; r < M; r++) for (int i = 0; i < KT; i++) WT[(size_t)i * M + r] = W[(size_t)r * KT + i]; }
  PS.resize((size_t)NX * (KT + 1) * M); PX.resize(NX * (KT + 1));
  { vector<thread> th; for (int x = 0; x < NX; x++) th.emplace_back([x] { size_t b = (size_t)x * (KT + 1); for (int i = 0; i < KT; i++) { u32 xv = X[x * KT + i]; PX[b + i + 1] = PX[b + i] + xv; u32 *d = &PS[(b + i + 1) * M], *s = &PS[(b + i) * M]; uint8_t *w = &WT[(size_t)i * M]; for (int r = 0; r < M; r++) d[r] = s[r] + w[r] * xv; } }); for (auto &t : th) t.join(); }
  // resume: skip points already in the output
  set<string> done; { ifstream f(av[4]); string l; while (getline(f, l)) { stringstream ss(l); string a, b, c; getline(ss, a, ','); getline(ss, b, ','); getline(ss, c, ','); done.insert(a + "," + b + "," + c); } }
  FILE *out = fopen(av[4], "a"); if (done.empty()) { fprintf(out, "config,L,p_maj,N,n_ce,n_due,n_sdc,n_bad_trials,n_windows,n_decodes,n_miscorrect,n_accept_wrong,n_due_range,n_due_ambig,n_ce_with_bad,cpu_s\n"); fflush(out); }
  vector<int> todo; for (size_t i = 0; i < pts.size(); i++) { char b[64]; snprintf(b, 64, "%g", pts[i].p); string k = (pts[i].code < 0 ? "UNPROTECTED" : codes[pts[i].code].name) + "," + pts[i].Ls + "," + b; if (!done.count(k)) todo.push_back(i); }
  { Rng sh(seed, 1, 2, 3); for (size_t i = todo.size(); i > 1; i--) swap(todo[i - 1], todo[sh.below(i)]); }        // random order -> usable ETA
  i64 nch = (N + chunk - 1) / chunk; atomic<i64> job{0}; i64 J = nch * (i64)todo.size(); vector<Stat> acc(pts.size()); vector<i64> left(pts.size(), nch); vector<double> cpu(pts.size(), 0); mutex mu; size_t fin = 0;
  auto t0 = chrono::steady_clock::now(); double lastp = 0; printf("points %zu (done before %zu), chunks %ld, threads %d\n", todo.size(), pts.size() - todo.size(), (long)J, T); fflush(stdout);
  auto work = [&] { while (true) { i64 j = job++; if (j >= J) return; int i = todo[j / nch]; i64 c = j % nch; const Point &P = pts[i]; const Code *co = P.code < 0 ? nullptr : &codes[P.code];
      timespec a, b; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &a); u64 pb; memcpy(&pb, &P.p, 8); Sim s(P, co, Rng(seed, hstr((co ? co->name : string("UNPROTECTED")) + "|" + P.Ls), pb, c));
      i64 n = min(chunk, N - c * chunk); for (i64 k = 0; k < n; k++) if (co) s.trial(); else s.trialUnprot();
      clock_gettime(CLOCK_THREAD_CPUTIME_ID, &b); lock_guard<mutex> lk(mu); acc[i].add(s.st); cpu[i] += (b.tv_sec - a.tv_sec) + 1e-9 * (b.tv_nsec - a.tv_nsec);
      if (--left[i] == 0 && !MEASURE_SDC) { const Stat &q = acc[i]; fprintf(out, "%s,%s,%g,%ld,%ld,NA,NA,%ld,%ld,NA,NA,NA,NA,NA,%ld,%.3f\n", co ? co->name.c_str() : "UNPROTECTED", P.Ls.c_str(), P.p, (long)q.n, (long)q.ce, (long)q.badtr, (long)q.win, (long)q.badok, cpu[i]); fflush(out); fin++; }
      else if (left[i] == 0) { const Stat &q = acc[i]; fprintf(out, "%s,%s,%g,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%.3f\n", co ? co->name.c_str() : "UNPROTECTED", P.Ls.c_str(), P.p, (long)q.n, (long)q.ce, (long)q.due, (long)q.sdc, (long)q.badtr, (long)q.win, (long)q.dec, (long)q.misc, (long)q.undet, (long)q.range, (long)q.ambig, (long)q.badok, cpu[i]); fflush(out); fin++; }
      double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count(); if (el - lastp > 30) { lastp = el; double fr = (double)min<i64>(job, J) / J; printf("[%.0fs] points %zu/%zu  chunks %.1f%%  ETA %.0f min\n", el, fin, todo.size(), 100 * fr, el * (1 - fr) / fr / 60); fflush(stdout); } } };
  vector<thread> th; for (int i = 0; i < T; i++) th.emplace_back(work); for (auto &t : th) t.join();
  printf("DONE %zu points, %.1f s\n", fin, chrono::duration<double>(chrono::steady_clock::now() - t0).count()); fclose(out); return 0;
}
