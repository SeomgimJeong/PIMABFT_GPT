// Analytical reliability/overhead model, configs from the command line.
// rel2.exe <table|sym|slice|perrow> NAME:g:t:w1,w2,... ...   (special: NONE, TMR)
// MAJ per output for weight width b, x 8 bit, kTerms terms, asym (b x 8) MUL + pairwise tree:
//   N(b) = kTerms*29*b + 3*sum_{l=1..log2 kTerms} (kTerms>>l)*(b+8+l);  N(8)=1,171,366 for 4096 terms
using System;
using System.Collections.Generic;

class Cfg { public string Name; public int G, T; public int[] W; }

class Rel2
{
    const int KT = 4096, MOUT = 4096;
    static double Expm1(double x) { return Math.Abs(x) < 1e-5 ? x + x * x / 2 + x * x * x / 6 : Math.Exp(x) - 1; }
    static double Log1m(double p) { return p < 1e-5 ? -p - p * p / 2 - p * p * p / 3 : Math.Log(1.0 - p); }
    static double NMaj(int b, int k, bool sym)
    {
        int lv = 0; while ((1 << lv) < k) lv++;
        double mul = sym ? (4.0 * b * b - 3.0 * b) : 29.0 * b, tree = 0;
        for (int l = 1; l <= lv; l++) tree += (double)(k >> l) * (b + 8 + l);
        return k * mul + 3.0 * tree;
    }
    static double Q(double n, double p) { return -Expm1(n * Log1m(p)); }
    static double Tail(double[] q, int t)
    {
        double[] dp = new double[t + 1]; dp[0] = 1; double tail = 0;
        foreach (double qi in q) { tail += dp[t] * qi; for (int k = t; k >= 1; k--) dp[k] = dp[k] * (1 - qi) + dp[k - 1] * qi; dp[0] *= 1 - qi; }
        return tail;
    }
    static int BMax(Cfg c) { int m = 0; foreach (int w in c.W) m = Math.Max(m, w); return m; }

    static double F(Cfg c, double p, int S, bool sym, bool perRow)
    {
        int k = KT / S;
        double qd = Q(NMaj(8, k, false), p), pg, groups;
        if (c.Name == "TMR") { pg = 1 - (Math.Pow(1 - qd, 3) + 3 * qd * Math.Pow(1 - qd, 2)); groups = MOUT * S; }
        else if (c.W.Length == 0) { pg = -Expm1(c.G * Log1m(qd)); groups = (double)MOUT / c.G * S; }
        else
        {
            int r = c.W.Length; double[] q = new double[c.G + r];
            for (int i = 0; i < c.G; i++) q[i] = qd;
            for (int j = 0; j < r; j++) q[c.G + j] = Q(NMaj(perRow ? c.W[j] : BMax(c), k, sym), p);
            pg = Tail(q, c.T); groups = (double)MOUT / c.G * S;
        }
        if (!(pg < 1.0)) return 1.0;
        return -Expm1(groups * Log1m(pg));
    }
    static double Tol(Cfg c, double target, int S, bool sym, bool perRow)
    {
        double lo = Math.Log(1e-15), hi = Math.Log(1e-4);
        for (int it = 0; it < 120; it++) { double mid = 0.5 * (lo + hi); if (F(c, Math.Exp(mid), S, sym, perRow) > target) hi = mid; else lo = mid; }
        return Math.Exp(lo);
    }
    static double Ovh(Cfg c, bool sym, bool perRow)
    {
        if (c.Name == "TMR") return 2.0;
        double nd = NMaj(8, KT, false), s = 0;
        foreach (int w in c.W) s += NMaj(perRow ? w : BMax(c), KT, sym);
        return s / nd / c.G;
    }
    static Cfg Parse(string a)
    {
        Cfg c = new Cfg();
        if (a == "TMR") { c.Name = "TMR"; c.G = 1; c.T = 1; c.W = new int[0]; return c; }
        if (a == "NONE") { c.Name = "NONE"; c.G = 4096; c.T = 0; c.W = new int[0]; return c; }
        string[] f = a.Split(':'); c.Name = f[0]; c.G = int.Parse(f[1]); c.T = int.Parse(f[2]);
        string[] ws = f[3].Split(','); c.W = new int[ws.Length]; for (int i = 0; i < ws.Length; i++) c.W[i] = int.Parse(ws[i]);
        return c;
    }
    static void Main(string[] args)
    {
        string mode = args[0]; bool sym = mode == "sym", perRow = mode == "perrow";
        List<Cfg> cs = new List<Cfg>(); for (int i = 1; i < args.Length; i++) cs.Add(Parse(args[i]));
        if (mode == "slice")
        {
            int[] Ss = { 1, 2, 4, 8, 16 };
            Console.WriteLine("tol p @F_GEMV=1e-2, host checks every K-slice of 4096/S terms   | CHECK acc bits = bmax+8+log2(4096/S)");
            Console.WriteLine("config        S=1       S=2       S=4       S=8       S=16    | acc@S=1 S=2 S=4 S=8 S=16");
            foreach (Cfg c in cs)
            {
                string line = string.Format("{0,-11}", c.Name);
                foreach (int S in Ss) line += string.Format(" {0,9:E2}", Tol(c, 1e-2, S, false, false));
                line += " |";
                if (c.W.Length > 0) foreach (int S in Ss) { int lg = 0; while ((1 << lg) < KT / S) lg++; line += string.Format(" {0,3}", BMax(c) + 8 + lg); }
                Console.WriteLine(line);
            }
            return;
        }
        double[] ps = { 1e-10, 1e-9, 3e-9, 1e-8, 3e-8 };
        Console.WriteLine("MODE={0}  (MAJovh = extra MAJ / DATA MAJ; lanes = CHECK outputs; batches of 2048 lanes)", mode);
        Console.WriteLine("config       r/g  MAJovh  lanes batch bmax acc | F_GEMV@ 1e-10    1e-9     3e-9     1e-8     3e-8 | tol@1e-2  tol@1e-3");
        foreach (Cfg c in cs)
        {
            int r = c.W.Length; int bm = BMax(c);
            double lanes = c.Name == "TMR" ? 2 * MOUT : (double)MOUT * r / c.G;
            string line = string.Format("{0,-11} {1,5:F3} {2,6:P0} {3,6:F0} {4,5:F2} {5,4} {6,3} |", c.Name, c.Name == "TMR" ? 2.0 : (double)r / c.G, Ovh(c, sym, perRow), lanes, lanes / 2048, r == 0 ? 8 : bm, r == 0 ? 28 : bm + 20);
            foreach (double p in ps) line += string.Format(" {0,8:E1}", F(c, p, 1, sym, perRow));
            line += string.Format(" | {0,8:E2} {1,8:E2}", Tol(c, 1e-2, 1, sym, perRow), Tol(c, 1e-3, 1, sym, perRow));
            Console.WriteLine(line);
        }
    }
}
