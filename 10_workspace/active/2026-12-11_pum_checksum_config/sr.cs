// Superregular integer checksum-matrix search (greedy column construction + restarts).
// K is r x g. H = [K | -I_r] is MDS (any r columns independent) iff every square
// submatrix of K is nonsingular (superregular). With r = 2t it corrects any t symbol errors.
// Objective: small, balanced row L1 norms (checksum weight width = ceil(log2(255*L1+1))).
// Usage: sr.exe r g M restarts seed [improvePasses]
using System;
using System.Collections.Generic;
using System.Text;

class SR
{
    static int r, g, M, Cap;
    static Random rng;
    static List<int[]> cands = new List<int[]>();

    // ---- exact small determinants (fraction-free Bareiss) ----
    static long Det(long[,] a0, int n)
    {
        if (n == 0) return 1;
        long[,] a = (long[,])a0.Clone();
        long prev = 1; int sign = 1;
        for (int k = 0; k < n - 1; k++)
        {
            if (a[k, k] == 0)
            {
                int p = -1;
                for (int i = k + 1; i < n; i++) if (a[i, k] != 0) { p = i; break; }
                if (p < 0) return 0;
                for (int j = 0; j < n; j++) { long t = a[k, j]; a[k, j] = a[p, j]; a[p, j] = t; }
                sign = -sign;
            }
            for (int i = k + 1; i < n; i++)
            {
                for (int j = k + 1; j < n; j++)
                    a[i, j] = (a[i, j] * a[k, k] - a[i, k] * a[k, j]) / prev;
                a[i, k] = 0;
            }
            prev = a[k, k];
        }
        return sign * a[n - 1, n - 1];
    }

    // ---- row subsets ----
    static List<int[]>[] rowSets; // rowSets[s] = list of row index arrays of size s

    static void BuildRowSets()
    {
        rowSets = new List<int[]>[r + 1];
        for (int s = 0; s <= r; s++) rowSets[s] = new List<int[]>();
        for (int mask = 1; mask < (1 << r); mask++)
        {
            int s = 0; for (int i = 0; i < r; i++) if (((mask >> i) & 1) != 0) s++;
            int[] R = new int[s]; int c = 0;
            for (int i = 0; i < r; i++) if (((mask >> i) & 1) != 0) R[c++] = i;
            rowSets[s].Add(R);
        }
    }

    // cofactor store: for each s>=2 and each R (index into rowSets[s]) a flat list of cofactor vectors (length s)
    static List<long>[][] cof;

    static void ResetCof()
    {
        cof = new List<long>[r + 1][];
        for (int s = 2; s <= r; s++)
        {
            cof[s] = new List<long>[rowSets[s].Count];
            for (int i = 0; i < rowSets[s].Count; i++) cof[s][i] = new List<long>();
        }
    }

    // add cofactor vectors for all (R,S) with S = S' u {u}, S' subset of cols, |S'| = s-2
    static void AddColumnCof(List<int[]> cols, int[] u)
    {
        int k = cols.Count;
        for (int s = 2; s <= r; s++)
        {
            int need = s - 2;
            if (need > k) break;
            int[] idx = new int[need];
            for (int i = 0; i < need; i++) idx[i] = i;
            while (true)
            {
                for (int ri = 0; ri < rowSets[s].Count; ri++)
                {
                    int[] R = rowSets[s][ri];
                    // matrix A (s x (s-1)): columns = cols[idx[..]], then u
                    for (int del = 0; del < s; del++)
                    {
                        long[,] m = new long[s - 1, s - 1];
                        int rr = 0;
                        for (int i = 0; i < s; i++)
                        {
                            if (i == del) continue;
                            for (int j = 0; j < need; j++) m[rr, j] = cols[idx[j]][R[i]];
                            m[rr, s - 2] = u[R[i]];
                            rr++;
                        }
                        long d = Det(m, s - 1);
                        if (((del + s - 1) & 1) != 0) d = -d;
                        cof[s][ri].Add(d);
                    }
                }
                // next combination
                int p = need - 1;
                while (p >= 0 && idx[p] == k - need + p) p--;
                if (p < 0) break;
                idx[p]++;
                for (int j = p + 1; j < need; j++) idx[j] = idx[j - 1] + 1;
            }
        }
    }

    static bool Valid(int[] v)
    {
        for (int s = 2; s <= r; s++)
        {
            for (int ri = 0; ri < rowSets[s].Count; ri++)
            {
                int[] R = rowSets[s][ri];
                List<long> L = cof[s][ri];
                int n = L.Count;
                for (int o = 0; o < n; o += s)
                {
                    long d = 0;
                    for (int i = 0; i < s; i++) d += L[o + i] * v[R[i]];
                    if (d == 0) return false;
                }
            }
        }
        return true;
    }

    static int Gcd(int a, int b) { a = Math.Abs(a); b = Math.Abs(b); while (b != 0) { int t = a % b; a = b; b = t; } return a; }

    static void BuildCands()
    {
        int[] v = new int[r];
        int vals = 2 * M;
        long total = 1; for (int i = 0; i < r; i++) total *= vals;
        for (long code = 0; code < total; code++)
        {
            long c = code;
            for (int i = 0; i < r; i++)
            {
                int d = (int)(c % vals); c /= vals;
                v[i] = d < M ? d - M : d - M + 1; // -M..-1, 1..M
            }
            if (v[0] < 0) continue; // sign normalization (column sign flip keeps superregularity)
            int gg = 0; for (int i = 0; i < r; i++) gg = Gcd(gg, v[i]);
            if (gg != 1) continue; // non-primitive columns are never better
            int l1 = 0; for (int i = 0; i < r; i++) l1 += Math.Abs(v[i]);
            if (Cap > 0 && l1 > Cap) continue;
            cands.Add((int[])v.Clone());
        }
    }

    static int Width(long l1)
    {
        long v = 255L * l1; int b = 0; while ((1L << b) <= v) b++; return b;
    }

    static double ScoreOf(long[] rs)
    {
        // primary: sum of widths after batching at max width, i.e. r*maxWidth; secondary: sum widths; tertiary: max L1
        int mw = 0, sw = 0; long ml = 0, sl = 0;
        for (int j = 0; j < r; j++) { int w = Width(rs[j]); mw = Math.Max(mw, w); sw += w; ml = Math.Max(ml, rs[j]); sl += rs[j]; }
        return mw * 1e9 + sw * 1e6 + ml * 1e3 + sl;
    }

    static List<int[]> Greedy(double noise, out long[] rowSum)
    {
        ResetCof();
        List<int[]> cols = new List<int[]>();
        long[] rs = new long[r];
        for (int step = 0; step < g; step++)
        {
            int n = cands.Count;
            double[] key = new double[n];
            int[] order = new int[n];
            for (int c = 0; c < n; c++)
            {
                int[] v = cands[c];
                long mx = 0, sm = 0;
                for (int j = 0; j < r; j++) { long t = rs[j] + Math.Abs(v[j]); if (t > mx) mx = t; sm += t; }
                key[c] = mx * 1000.0 + sm + noise * rng.NextDouble() * 1000.0;
                order[c] = c;
            }
            Array.Sort(key, order);
            int chosen = -1;
            for (int oi = 0; oi < n; oi++)
            {
                int c = order[oi];
                bool dup = false;
                foreach (int[] w in cols) { bool same = true; for (int j = 0; j < r; j++) if (w[j] != cands[c][j]) { same = false; break; } if (same) { dup = true; break; } }
                if (dup) continue;
                if (Valid(cands[c])) { chosen = c; break; }
            }
            int[] u = null;
            if (chosen >= 0) u = cands[chosen];
            for (int M2 = M + 1; u == null && M2 <= 4 * M + 8; M2 += 1)
            {
                int ns = 60000; List<int[]> pool = new List<int[]>(); List<double> pk = new List<double>();
                for (int s2 = 0; s2 < ns; s2++)
                {
                    int[] v = new int[r]; int gg = 0;
                    for (int j = 0; j < r; j++) { int a = rng.Next(1, M2 + 1); v[j] = (j == 0 || rng.Next(2) == 0) ? a : -a; gg = Gcd(gg, a); }
                    if (gg != 1) continue;
                    long mx = 0, sm = 0;
                    for (int j = 0; j < r; j++) { long t = rs[j] + Math.Abs(v[j]); if (t > mx) mx = t; sm += t; }
                    pool.Add(v); pk.Add(mx * 1000.0 + sm);
                }
                double[] ka = pk.ToArray(); int[] oa = new int[ka.Length]; for (int i = 0; i < oa.Length; i++) oa[i] = i;
                Array.Sort(ka, oa);
                for (int oi = 0; oi < oa.Length && u == null; oi++) if (Valid(pool[oa[oi]])) u = pool[oa[oi]];
            }
            if (u == null) { Console.Error.WriteLine("stuck at column " + step); rowSum = null; return null; }
            if (Environment.GetEnvironmentVariable("SRDBG") != null) Console.Error.WriteLine("col " + step + " -> [" + string.Join(",", Array.ConvertAll(u, x => x.ToString())) + "] pool=" + (chosen >= 0));
            AddColumnCof(cols, u);
            cols.Add(u);
            for (int j = 0; j < r; j++) rs[j] += Math.Abs(u[j]);
        }
        rowSum = rs;
        return cols;
    }

    // improvement: remove one column, re-add best valid candidate under the global score
    static List<int[]> Improve(List<int[]> cols, int passes)
    {
        for (int pass = 0; pass < passes; pass++)
        {
            bool changed = false;
            for (int c = 0; c < g; c++)
            {
                List<int[]> rest = new List<int[]>();
                for (int i = 0; i < g; i++) if (i != c) rest.Add(cols[i]);
                ResetCof();
                List<int[]> built = new List<int[]>();
                foreach (int[] u in rest) { AddColumnCof(built, u); built.Add(u); }
                long[] rs = new long[r];
                foreach (int[] u in rest) for (int j = 0; j < r; j++) rs[j] += Math.Abs(u[j]);
                long[] cur = (long[])rs.Clone();
                for (int j = 0; j < r; j++) cur[j] += Math.Abs(cols[c][j]);
                double best = ScoreOf(cur); int[] bestV = cols[c];
                // try candidates in order of score
                int n = cands.Count;
                double[] key = new double[n]; int[] order = new int[n];
                for (int k = 0; k < n; k++)
                {
                    long[] t = (long[])rs.Clone();
                    for (int j = 0; j < r; j++) t[j] += Math.Abs(cands[k][j]);
                    key[k] = ScoreOf(t) + rng.NextDouble() * 0.5; order[k] = k;
                }
                Array.Sort(key, order);
                for (int oi = 0; oi < n; oi++)
                {
                    if (key[oi] >= best) break;
                    int k = order[oi];
                    bool dup = false;
                    foreach (int[] w in rest) { bool same = true; for (int j = 0; j < r; j++) if (w[j] != cands[k][j]) { same = false; break; } if (same) { dup = true; break; } }
                    if (dup) continue;
                    if (Valid(cands[k])) { bestV = cands[k]; best = key[oi]; changed = true; break; }
                }
                cols[c] = bestV;
            }
            if (!changed) break;
        }
        return cols;
    }

    // independent full verification: every square submatrix nonsingular
    static bool VerifyAll(List<int[]> cols, out long minors)
    {
        minors = 0;
        for (int s = 1; s <= Math.Min(r, g); s++)
        {
            int[] ci = new int[s]; for (int i = 0; i < s; i++) ci[i] = i;
            while (true)
            {
                foreach (int[] R in rowSets[s])
                {
                    long[,] m = new long[s, s];
                    for (int i = 0; i < s; i++) for (int j = 0; j < s; j++) m[i, j] = cols[ci[j]][R[i]];
                    if (Det(m, s) == 0) return false;
                    minors++;
                }
                int p = s - 1;
                while (p >= 0 && ci[p] == g - s + p) p--;
                if (p < 0) break;
                ci[p]++;
                for (int j = p + 1; j < s; j++) ci[j] = ci[j - 1] + 1;
            }
        }
        return true;
    }

    static void Main(string[] args)
    {
        r = int.Parse(args[0]); g = int.Parse(args[1]); M = int.Parse(args[2]);
        int restarts = int.Parse(args[3]); rng = new Random(int.Parse(args[4]));
        int improvePasses = args.Length > 5 ? int.Parse(args[5]) : 0;
        Cap = args.Length > 6 ? int.Parse(args[6]) : 0;
        BuildRowSets(); BuildCands();
        List<int[]> best = null; double bestScore = double.MaxValue;
        DateTime t0 = DateTime.Now;
        for (int it = 0; it < restarts; it++)
        {
            long[] rs;
            double noise = it == 0 ? 0.0 : (it % 3 == 0 ? 3.0 : 1.0);
            List<int[]> cols = Greedy(noise, out rs);
            if (cols == null) continue;
            if (improvePasses > 0) cols = Improve(cols, improvePasses);
            long[] r2 = new long[r];
            foreach (int[] u in cols) for (int j = 0; j < r; j++) r2[j] += Math.Abs(u[j]);
            double sc = ScoreOf(r2);
            if (sc < bestScore) { bestScore = sc; best = new List<int[]>(); foreach (int[] u in cols) best.Add((int[])u.Clone()); }
        }
        if (best == null) { Console.WriteLine("r={0} g={1} M={2}: NO MATRIX FOUND", r, g, M); return; }
        long minors; bool ok = VerifyAll(best, out minors);
        long[] L1 = new long[r];
        foreach (int[] u in best) for (int j = 0; j < r; j++) L1[j] += Math.Abs(u[j]);
        StringBuilder sb = new StringBuilder();
        sb.AppendFormat("r={0} g={1} M={2} restarts={3} verified={4} minors={5} time={6:F1}s\n", r, g, M, restarts, ok, minors, (DateTime.Now - t0).TotalSeconds);
        for (int j = 0; j < r; j++)
        {
            sb.Append("  row" + j + " [");
            for (int c = 0; c < g; c++) { sb.Append(best[c][j]); if (c < g - 1) sb.Append(","); }
            sb.AppendFormat("]  L1={0} width={1}\n", L1[j], Width(L1[j]));
        }
        Console.Write(sb.ToString());
    }
}
