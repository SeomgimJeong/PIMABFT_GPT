// Search an r x g integer matrix K with every square minor nonzero (superregular,
// so H = [K | -I_r] corrects t = r/2 symbols) and small row L1 norms.
// Greedy: per column, draw random candidates, try them in order of balanced L1 cost,
// take the first one that creates no zero minor.  Random restarts on all threads.
//   find_matrix <r> <g> <seconds> <threads> <seed>      -> best matrix (text)
//   find_matrix --verify <r> <g> < matrix               -> recompute every minor from scratch
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <random>
#include <thread>
#include <vector>
using namespace std; typedef int64_t i64; typedef __int128 i128;
static int R, G_; static vector<vector<int>> RS; static vector<int> idx;            // row subsets by size; mask -> index
struct Term { int src, row, sg; }; static vector<vector<vector<Term>>> EXP;          // expansion along the new (last) column
struct St { int n = 0; vector<vector<i64>> d; vector<i64> L; vector<vector<int>> K; };  // d[j]: minors of size j, [colset][rowset]
static void init() { RS.assign(R + 1, {}); idx.assign(1 << R, 0); for (int m = 0; m < 1 << R; m++) { int k = __builtin_popcount(m); idx[m] = RS[k].size(); RS[k].push_back(m); }
  EXP.assign(R + 1, {}); for (int j = 1; j <= R; j++) for (int m : RS[j]) { vector<Term> t; int pos = 0; for (int i = 0; i < R; i++) if (m >> i & 1) { t.push_back({idx[m ^ (1 << i)], i, ((pos + j - 1) & 1) ? -1 : 1}); pos++; } EXP[j].push_back(t); } }
static bool ok(const St &s, const int *c) { for (int j = 1; j <= R && j <= s.n + 1; j++) { size_t w = RS[j - 1].size(), m = s.d[j - 1].size() / w; const i64 *p = s.d[j - 1].data();
    for (size_t q = 0; q < m; q++, p += w) for (auto &t : EXP[j]) { i64 v = 0; for (auto &e : t) v += e.sg * c[e.row] * p[e.src]; if (!v) return false; } } return true; }
static void add(St &s, const int *c) { for (int j = min(R - 1, s.n + 1); j >= 1; j--) { size_t w = RS[j - 1].size(), m = s.d[j - 1].size() / w; vector<i64> o; o.reserve(m * EXP[j].size());
    const i64 *p = s.d[j - 1].data(); for (size_t q = 0; q < m; q++, p += w) for (auto &t : EXP[j]) { i64 v = 0; for (auto &e : t) v += e.sg * c[e.row] * p[e.src]; o.push_back(v); } s.d[j].insert(s.d[j].end(), o.begin(), o.end()); }
  s.n++; s.K.push_back(vector<int>(c, c + R)); for (int i = 0; i < R; i++) s.L[i] += abs(c[i]); }
static int width(i64 l) { int b = 0; i64 v = 255 * l; while (v) { b++; v >>= 1; } return b; }
static bool bareiss_nz(int k, i128 A[8][8]) { i128 prev = 1; for (int a = 0; a < k - 1; a++) { if (A[a][a] == 0) { int i = a + 1; while (i < k && A[i][a] == 0) i++; if (i == k) return false; for (int q = 0; q < k; q++) swap(A[a][q], A[i][q]); }
    for (int i = a + 1; i < k; i++) for (int q = a + 1; q < k; q++) A[i][q] = (A[i][q] * A[a][a] - A[i][a] * A[a][q]) / prev; prev = A[a][a]; } return A[k - 1][k - 1] != 0; }
int main(int ac, char **av) {
  if (ac == 4 && string(av[1]) == "--verify") { R = atoi(av[2]); G_ = atoi(av[3]); init(); vector<vector<int>> K(R, vector<int>(G_)); for (auto &r : K) for (auto &v : r) if (scanf("%d", &v) != 1) return 1;
    i64 n = 0, z = 0; for (int k = 1; k <= min(R, G_); k++) { vector<int> c(k); for (int i = 0; i < k; i++) c[i] = i; while (true) { for (int m : RS[k]) { i128 A[8][8]; int a = 0; for (int i = 0; i < R; i++) if (m >> i & 1) { for (int q = 0; q < k; q++) A[a][q] = K[i][c[q]]; a++; } n++; z += !bareiss_nz(k, A); }
        int i = k - 1; while (i >= 0 && c[i] == G_ - k + i) i--; if (i < 0) break; c[i]++; for (int q = i + 1; q < k; q++) c[q] = c[q - 1] + 1; } }
    printf("%ld %ld\n", (long)n, (long)z); return z != 0; }
  R = atoi(av[1]); G_ = atoi(av[2]); double T = atof(av[3]); int nt = atoi(av[4]); uint64_t seed = atoll(av[5]); init(); mutex mu; i64 best = 1LL << 60; vector<vector<int>> BK; i64 runs = 0, full = 0; auto t0 = chrono::steady_clock::now();
  auto el = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  auto work = [&](int id) { mt19937_64 g(seed * 1000 + id); while (el() < T) { St s; s.d.assign(R, {}); s.d[0] = {1}; s.L.assign(R, 0); int cm = 3 + g() % 4; bool dead = false;
      while (s.n < G_ && !dead) { bool got = false; for (int tr = 0; tr < 12 && !got; tr++) { if (tr) cm++; const int M = 60000; vector<pair<double, int>> o(M); vector<int8_t> C(M * R); double av = 1; for (auto l : s.L) av += l; av /= R;
            for (int q = 0; q < M; q++) { double w = 0; for (int i = 0; i < R; i++) { int a = 1 + g() % cm; C[q * R + i] = (i && (g() & 1)) ? -a : a; w += a * (s.L[i] + 1) / av; } o[q] = {w, q}; }
            sort(o.begin(), o.end()); for (auto &x : o) { int c[8]; for (int i = 0; i < R; i++) c[i] = C[x.second * R + i]; if (ok(s, c)) { add(s, c); got = true; break; } if (el() > T * 1.5) break; } }
        dead = !got || el() > T * 1.5; if (!dead) { i64 mx = *max_element(s.L.begin(), s.L.end()); lock_guard<mutex> lk(mu); if (mx >= best) dead = true; } }
      lock_guard<mutex> lk(mu); runs++; if (!dead) { full++; i64 mx = *max_element(s.L.begin(), s.L.end()); if (mx < best) { best = mx; BK = s.K; fprintf(stderr, "[%.0fs] max row L1 %ld -> %d bits\n", el(), (long)mx, width(mx)); } } } };
  vector<thread> th; for (int i = 0; i < nt; i++) th.emplace_back(work, i); for (auto &t : th) t.join(); fprintf(stderr, "restarts %ld, completed %ld\n", (long)runs, (long)full); if (BK.empty()) return 1;
  for (int i = 0; i < R; i++) { for (int q = 0; q < G_; q++) printf("%d ", BK[q][i]); puts(""); } }
