// L-aware analytic count model for PuM INT8 4096x4096 GEMV with group ABFT.
// Check points (definition used by the prior PuM L1/L2/L4 experiments):
//   first check after every L-term subtree (tree level m = log2 L),
//   then after every higher pairwise merge up to the root.
// Count model: every MAJ fault corrupts its lane-segment (no masking), decoder
// corrects <= t corrupted symbols exactly, > t leaves the outputs wrong.
// Usage: rel3.exe grid|frontier [asym|sym] CFG...   CFG = NAME:t:g:b
using System;
using System.Collections.Generic;
using System.Globalization;

class Rel3
{
    const int K = 4096, LV = 12;
    static bool asym = true;
    static double MulC(int b) { return asym ? 29.0 * b : 4.0 * b * b - 3.0 * b; }
    static double AddW(int prodBits, int l) { return 3.0 * (prodBits + l); }
    static double Expm1(double x) { return Math.Abs(x) < 1e-5 ? x + x * x / 2 + x * x * x / 6 : Math.Exp(x) - 1; }
    static double Log1m(double p) { return p < 1e-4 ? -p - p * p / 2 - p * p * p / 3 - p * p * p * p / 4 : Math.Log(1 - p); }
    static double Q(double n, double p) { return -Expm1(n * Log1m(p)); }

    // P(at least k of the Bernoulli set), set given as (count, prob) pairs
    static double AtLeast(int k, int n1, double q1, int n2, double q2)
    {
        int n = n1 + n2; double[] d = new double[n + 1]; d[0] = 1;
        int c = 0;
        for (int i = 0; i < n; i++)
        {
            double q = i < n1 ? q1 : q2; c++;
            for (int j = c; j >= 1; j--) d[j] = d[j] * (1 - q) + d[j - 1] * q;
            d[0] *= (1 - q);
        }
        double s = 0; for (int j = k; j <= n; j++) s += d[j]; return s;
    }

    class Res { public double pout, pker, evPerGemv, majOvh, readsPerOut; }

    static Res Eval(int t, int g, int b, double Lf, double p)
    {
        if (Lf < 1) return EvalSub(t, g, b, (int)Math.Round(8 * Lf), p);
        int L = (int)Lf;
        int r = 2 * t, m = 0; while ((1 << m) < L) m++;
        // leaf segment MAJ
        double nDL = L * 232.0, nCL = L * MulC(b);
        for (int l = 1; l <= m; l++) { nDL += (L >> l) * AddW(16, l); nCL += (L >> l) * AddW(b + 8, l); }
        // classes: leaf (count K/L), merge level l (count K>>l)
        List<double[]> cls = new List<double[]>(); // {count, nD, nC, ancD}
        double anc = 0; for (int l = m + 1; l <= LV; l++) anc += AddW(16, l);
        cls.Add(new double[] { K / L, nDL, nCL, anc });
        for (int l = m + 1; l <= LV; l++)
        {
            double a2 = 0; for (int l2 = l + 1; l2 <= LV; l2++) a2 += AddW(16, l2);
            cls.Add(new double[] { K >> l, AddW(16, l), AddW(b + 8, l), a2 });
        }
        double logOk = 0, ev = 0;
        foreach (double[] c in cls)
        {
            double qD = Q(c[1], p), qC = Q(c[2], p), qA = Q(c[3], p);
            double own = qD * AtLeast(t, g - 1, qD, r, qC) + (1 - qD) * AtLeast(t + 1, g - 1, qD, r, qC) * qA;
            logOk += c[0] * Math.Log(Math.Max(1e-300, 1 - Math.Min(own, 1 - 1e-16)));
            ev += c[0] * AtLeast(t + 1, g, qD, r, qC);
        }
        Res res = new Res();
        res.pout = -Expm1(logOk);
        double groups = (double)K / g;
        res.evPerGemv = groups * ev;
        res.pker = -Expm1(-res.evPerGemv);
        double nD = K * 232.0, nC = K * MulC(b);
        for (int l = 1; l <= LV; l++) { nD += (K >> l) * AddW(16, l); nC += (K >> l) * AddW(b + 8, l); }
        res.majOvh = (double)r / g * nC / nD;
        res.readsPerOut = (2.0 * K / L - 1) * (1 + (double)r / g);
        return res;
    }

    // sub-MUL schedule: x is the outer (multiplier) operand; check after every s multiplier bits, then every merge
    static Res EvalSub(int t, int g, int b, int s, double p)
    {
        int r = 2 * t; double ancAll = 0; for (int l = 1; l <= LV; l++) ancAll += AddW(16, l);
        List<double[]> cls = new List<double[]>();
        cls.Add(new double[] { K, 8 + 32.0 * (s - 1), b + 4.0 * b * (s - 1), ancAll });
        if (s < 8) cls.Add(new double[] { (double)K * (8 / s - 1), 32.0 * s, 4.0 * b * s, ancAll });
        for (int l = 1; l <= LV; l++) { double a2 = 0; for (int l2 = l + 1; l2 <= LV; l2++) a2 += AddW(16, l2); cls.Add(new double[] { K >> l, AddW(16, l), AddW(b + 8, l), a2 }); }
        double logOk = 0, ev = 0;
        foreach (double[] c in cls)
        {
            double qD = Q(c[1], p), qC = Q(c[2], p), qA = Q(c[3], p);
            double own = qD * AtLeast(t, g - 1, qD, r, qC) + (1 - qD) * AtLeast(t + 1, g - 1, qD, r, qC) * qA;
            logOk += c[0] * Math.Log(Math.Max(1e-300, 1 - Math.Min(own, 1 - 1e-16)));
            ev += c[0] * AtLeast(t + 1, g, qD, r, qC);
        }
        Res res = Eval(t, g, b, 4096, p);
        res.pout = -Expm1(logOk); res.evPerGemv = (double)K / g * ev; res.pker = -Expm1(-res.evPerGemv);
        res.readsPerOut = ((double)K * 8 / s + K - 1) * (1 + (double)r / g);
        return res;
    }

    static string E(double x) { if (x <= 0) return "0"; if (x >= 0.995) return "1"; return x.ToString(x >= 0.01 ? "0.00" : "0.0e+0", CultureInfo.InvariantCulture); }

    static void Main(string[] a)
    {
        string mode = a[0]; int ai = 1;
        if (a[ai] == "sym") { asym = false; ai++; } else if (a[ai] == "asym") ai++;
        double[] ps = { 1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4 };
        double[] Ls = { 0.125, 0.25, 0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096 };
        double nDtot = 1171366;
        Console.WriteLine("# unprotected P_out: " + string.Join(" ", Array.ConvertAll(ps, p => p.ToString("0e0", CultureInfo.InvariantCulture) + "=" + E(Q(nDtot, p)))));
        for (; ai < a.Length; ai++)
        {
            string[] f = a[ai].Split(':'); string name = f[0]; int t = int.Parse(f[1]), g = int.Parse(f[2]), b = int.Parse(f[3]);
            Res r0 = Eval(t, g, b, 4096, 1e-6);
            if (mode == "grid")
            {
                Console.WriteLine("## {0} t={1} g={2} b={3} MAJovh={4:0}%", name, t, g, b, 100 * r0.majOvh);
                Console.WriteLine("L     reads/out | P_out @ " + string.Join(" | ", Array.ConvertAll(ps, p => p.ToString("0e0", CultureInfo.InvariantCulture))));
                foreach (double L in Ls)
                {
                    List<string> cells = new List<string>();
                    foreach (double p in ps) cells.Add(E(Eval(t, g, b, L, p).pout));
                    Console.WriteLine("{0,-5} {1,9:0} | {2}", L, Eval(t, g, b, L, 1e-6).readsPerOut, string.Join(" | ", cells));
                }
            }
            else if (mode == "csv")
            {
                if (ai == 1 || (ai == 2 && !asym) || (ai == 2 && a[1] == "asym")) Console.WriteLine("config,t,r,g,check_bits,check_mul,L,p_maj,maj_overhead,partial_reads_per_output,lambda_group,p_out_count_analytic,p_kernel_count_analytic");
                foreach (double L in Ls) foreach (double p in ps)
                    {
                        Res r = Eval(t, g, b, L, p);
                        Console.WriteLine(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5},{6:0.###},{7:0e0},{8:0.000},{9:0},{10:0.000e+0},{11:0.000e+0},{12:0.000e+0}",
                            name, t, 2 * t, g, b, asym ? "asym_bx8" : "sym_bxb", L, p, r.majOvh, r.readsPerOut, r.evPerGemv * g / 4096.0, r.pout, r.pker));
                    }
            }
            else if (mode == "pker")
            {
                Console.WriteLine("## {0} P_kernel(any uncorrectable event)", name);
                foreach (double L in Ls)
                {
                    List<string> cells = new List<string>();
                    foreach (double p in ps) cells.Add(E(Eval(t, g, b, L, p).pker));
                    Console.WriteLine("{0,-5} | {1}", L, string.Join(" | ", cells));
                }
            }
        }
    }
}

