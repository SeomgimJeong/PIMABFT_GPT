// Independent verifier: reads "NAME t r g" headers followed by r rows of g integers,
// checks every square minor (all sizes) is nonzero, computes row L1 and unsigned
// zero-point checksum-weight widths, and writes matrices.json.
// Usage: vf.exe input.txt output.json
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Numerics;

class VF
{
    static BigInteger Det(BigInteger[,] a, int n)
    {
        BigInteger prev = 1; int sign = 1;
        for (int k = 0; k < n - 1; k++)
        {
            if (a[k, k] == 0)
            {
                int p = -1; for (int i = k + 1; i < n; i++) if (a[i, k] != 0) { p = i; break; }
                if (p < 0) return 0;
                for (int j = 0; j < n; j++) { BigInteger tt = a[k, j]; a[k, j] = a[p, j]; a[p, j] = tt; }
                sign = -sign;
            }
            for (int i = k + 1; i < n; i++) { for (int j = k + 1; j < n; j++) a[i, j] = (a[i, j] * a[k, k] - a[i, k] * a[k, j]) / prev; a[i, k] = 0; }
            prev = a[k, k];
        }
        return sign * a[n - 1, n - 1];
    }
    static List<int[]> Combos(int n, int k)
    {
        List<int[]> res = new List<int[]>(); int[] c = new int[k]; for (int i = 0; i < k; i++) c[i] = i;
        while (true)
        {
            res.Add((int[])c.Clone());
            int p = k - 1; while (p >= 0 && c[p] == n - k + p) p--;
            if (p < 0) break; c[p]++; for (int j = p + 1; j < k; j++) c[j] = c[j - 1] + 1;
        }
        return res;
    }
    static int Width(long l1) { long v = 255L * l1; int b = 0; while ((1L << b) <= v) b++; return b; }

    static void Main(string[] args)
    {
        string[] lines = File.ReadAllLines(args[0]);
        StringBuilder js = new StringBuilder("{\n  \"_note\": \"Checksum coefficient matrices K (r x g), H=[K|-I_r]. superregular = every square minor nonzero (verified exhaustively). width_bits = ceil(log2(255*rowL1+1)) for UINT8 zero-point weights; acc_bits_4096 = width+8+12.\",\n  \"matrices\": [\n");
        int li = 0; bool first = true;
        while (li < lines.Length)
        {
            string h = lines[li++].Trim(); if (h.Length == 0 || h.StartsWith("#")) continue;
            string[] hf = h.Split(new char[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            string name = hf[0]; int t = int.Parse(hf[1]), r = int.Parse(hf[2]), g = int.Parse(hf[3]);
            long[,] K = new long[r, g];
            for (int i = 0; i < r; i++)
            {
                string[] f = lines[li++].Trim().Split(new char[] { ',', ' ' }, StringSplitOptions.RemoveEmptyEntries);
                if (f.Length != g) throw new Exception(name + ": row " + i + " has " + f.Length + " entries");
                for (int j = 0; j < g; j++) K[i, j] = long.Parse(f[j]);
            }
            long minors = 0, zero = 0;
            for (int s = 1; s <= Math.Min(r, g); s++)
                foreach (int[] R in Combos(r, s)) foreach (int[] C in Combos(g, s))
                    {
                        BigInteger[,] m = new BigInteger[s, s];
                        for (int a = 0; a < s; a++) for (int b = 0; b < s; b++) m[a, b] = K[R[a], C[b]];
                        minors++; if (Det(m, s).IsZero) zero++;
                    }
            long[] L1 = new long[r]; int[] W = new int[r]; int bmax = 0;
            for (int i = 0; i < r; i++) { for (int j = 0; j < g; j++) L1[i] += Math.Abs(K[i, j]); W[i] = Width(L1[i]); bmax = Math.Max(bmax, W[i]); }
            Console.WriteLine("{0,-16} t={1} r={2} g={3} minors={4} zero={5} superregular={6} L1=[{7}] width=[{8}] bmax={9} acc4096={10}",
                name, t, r, g, minors, zero, zero == 0, string.Join(",", Array.ConvertAll(L1, x => x.ToString())), string.Join(",", Array.ConvertAll(W, x => x.ToString())), bmax, bmax + 20);
            if (!first) js.Append(",\n"); first = false;
            js.AppendFormat("    {{\"name\": \"{0}\", \"t\": {1}, \"r\": {2}, \"g\": {3}, \"superregular\": {4}, \"minors_checked\": {5},\n", name, t, r, g, zero == 0 ? "true" : "false", minors);
            js.Append("     \"K\": [");
            for (int i = 0; i < r; i++)
            {
                js.Append(i == 0 ? "[" : ",\n           [");
                for (int j = 0; j < g; j++) { js.Append(K[i, j]); if (j < g - 1) js.Append(", "); }
                js.Append("]");
            }
            js.AppendFormat("],\n     \"row_L1\": [{0}], \"width_bits\": [{1}], \"batch_width_bits\": {2}, \"acc_bits_4096\": {3}}}",
                string.Join(", ", Array.ConvertAll(L1, x => x.ToString())), string.Join(", ", Array.ConvertAll(W, x => x.ToString())), bmax, bmax + 20);
        }
        js.Append("\n  ]\n}\n");
        File.WriteAllText(args[1], js.ToString());
    }
}
