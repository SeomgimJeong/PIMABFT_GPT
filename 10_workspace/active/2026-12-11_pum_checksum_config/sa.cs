// Simulated annealing for a superregular integer r x g matrix with every row L1 <= cap.
// Usage: sa.exe r g Mx cap restarts steps seed
using System;
using System.Collections.Generic;
using System.Text;

class SA
{
    static int r, g, Mx, cap;
    static int[,] K;
    static List<int[]> mRows = new List<int[]>(), mCols = new List<int[]>();
    static List<int>[,] cellMinors;
    static bool[] sing;
    static Random rng;

    static long Det(long[,] a, int n)
    {
        if (n == 1) return a[0, 0];
        if (n == 2) return a[0, 0] * a[1, 1] - a[0, 1] * a[1, 0];
        long prev = 1; int sign = 1;
        for (int k = 0; k < n - 1; k++)
        {
            if (a[k, k] == 0)
            {
                int p = -1; for (int i = k + 1; i < n; i++) if (a[i, k] != 0) { p = i; break; }
                if (p < 0) return 0;
                for (int j = 0; j < n; j++) { long t = a[k, j]; a[k, j] = a[p, j]; a[p, j] = t; }
                sign = -sign;
            }
            for (int i = k + 1; i < n; i++) { for (int j = k + 1; j < n; j++) a[i, j] = (a[i, j] * a[k, k] - a[i, k] * a[k, j]) / prev; a[i, k] = 0; }
            prev = a[k, k];
        }
        return sign * a[n - 1, n - 1];
    }
    static bool Singular(int m)
    {
        int[] R = mRows[m], C = mCols[m]; int s = R.Length;
        long[,] a = new long[s, s];
        for (int i = 0; i < s; i++) for (int j = 0; j < s; j++) a[i, j] = K[R[i], C[j]];
        return Det(a, s) == 0;
    }
    static List<int[]> Combos(int n, int k)
    {
        List<int[]> res = new List<int[]>(); int[] c = new int[k]; for (int i = 0; i < k; i++) c[i] = i;
        if (k == 0) { res.Add(new int[0]); return res; }
        while (true)
        {
            res.Add((int[])c.Clone());
            int p = k - 1; while (p >= 0 && c[p] == n - k + p) p--;
            if (p < 0) break; c[p]++; for (int j = p + 1; j < k; j++) c[j] = c[j - 1] + 1;
        }
        return res;
    }
    static int RandVal() { int a = rng.Next(1, Mx + 1); return rng.Next(2) == 0 ? a : -a; }
    static int RowL1(int i) { int s = 0; for (int j = 0; j < g; j++) s += Math.Abs(K[i, j]); return s; }

    static void Main(string[] args)
    {
        r = int.Parse(args[0]); g = int.Parse(args[1]); Mx = int.Parse(args[2]); cap = int.Parse(args[3]);
        int restarts = int.Parse(args[4]); long steps = long.Parse(args[5]); rng = new Random(int.Parse(args[6]));
        cellMinors = new List<int>[r, g];
        for (int i = 0; i < r; i++) for (int j = 0; j < g; j++) cellMinors[i, j] = new List<int>();
        for (int s = 1; s <= Math.Min(r, g); s++)
            foreach (int[] R in Combos(r, s)) foreach (int[] C in Combos(g, s))
                { int id = mRows.Count; mRows.Add(R); mCols.Add(C); foreach (int i in R) foreach (int j in C) cellMinors[i, j].Add(id); }
        int nm = mRows.Count; sing = new bool[nm];
        K = new int[r, g];
        int bestE = int.MaxValue; int[,] bestK = null;
        for (int rs = 0; rs < restarts; rs++)
        {
            for (int i = 0; i < r; i++) { for (int j = 0; j < g; j++) K[i, j] = rng.Next(2) == 0 ? 1 : -1; }
            int E = 0; for (int m = 0; m < nm; m++) { sing[m] = Singular(m); if (sing[m]) E++; }
            double T0 = 2.0, T1 = 0.02;
            for (long st = 0; st < steps && E > 0; st++)
            {
                double T = T0 * Math.Pow(T1 / T0, (double)st / steps);
                int i = rng.Next(r), j = rng.Next(g); int old = K[i, j]; int nv = RandVal(); if (nv == old) continue;
                if (RowL1(i) - Math.Abs(old) + Math.Abs(nv) > cap) continue;
                K[i, j] = nv;
                int dE = 0; List<int> L = cellMinors[i, j];
                bool[] ns = new bool[L.Count];
                for (int t = 0; t < L.Count; t++) { ns[t] = Singular(L[t]); dE += (ns[t] ? 1 : 0) - (sing[L[t]] ? 1 : 0); }
                if (dE <= 0 || rng.NextDouble() < Math.Exp(-dE / T))
                { for (int t = 0; t < L.Count; t++) sing[L[t]] = ns[t]; E += dE; }
                else K[i, j] = old;
            }
            if (E < bestE) { bestE = E; bestK = (int[,])K.Clone(); }
            if (E == 0) break;
        }
        K = bestK; int chk = 0; for (int m = 0; m < nm; m++) if (Singular(m)) chk++;
        StringBuilder sb = new StringBuilder();
        sb.AppendFormat("SA r={0} g={1} Mx={2} cap={3}: singular minors={4} (recheck {5}) of {6}\n", r, g, Mx, cap, bestE, chk, nm);
        for (int i = 0; i < r; i++)
        {
            sb.Append("  row" + i + " ["); for (int j = 0; j < g; j++) { sb.Append(K[i, j]); if (j < g - 1) sb.Append(","); }
            int l1 = RowL1(i); long v = 255L * l1; int b = 0; while ((1L << b) <= v) b++;
            sb.AppendFormat("]  L1={0} width={1}\n", l1, b);
        }
        Console.Write(sb.ToString());
    }
}
