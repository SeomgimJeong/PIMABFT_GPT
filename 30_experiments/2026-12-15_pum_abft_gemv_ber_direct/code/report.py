"""points_raw.csv -> results/points.csv (rates, Clopper-Pearson 95%, closed form) and results/summary.md."""
import csv
import os

import numpy as np
from scipy.stats import beta

import analytic as an
import common as cm


def cp(k, n):
    return (0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)),
            1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k)))


def load(path=None):
    """-> {(config, L, p_string): row with floats}"""
    out = {}
    for r in csv.DictReader(open(path or os.path.join(cm.RES_DIR, "points.csv"))):
        p = next(s for s in cm.P_STR if float(s) == float(r["p_maj"]))
        out[(r["config"], r["L"], p)] = {k: (v if k in ("config", "L", "p_maj", "g") else float("nan" if v == "NA" else v)) for k, v in r.items()}
    return out


def main():
    codes = an.load_codes()
    raw = {}
    for r in csv.DictReader(open(os.path.join(cm.RUN_DIR, "points_raw.csv"))):
        raw[(r["config"], r["L"], float(r["p_maj"]))] = r
    nmaj = an.maj_totals(codes["DEC_g8"])[0] * 4096
    cols = ["config", "t", "g", "L", "p_maj", "N", "n_ce", "n_due", "n_sdc", "p_fail", "p_fail_lo95", "p_fail_hi95", "p_due",
            "p_sdc", "p_fail_formula", "maj_overhead", "checks_per_group", "n_ce_with_bad", "n_decodes", "n_miscorrect",
            "n_accept_wrong", "n_due_range", "n_due_ambig", "cpu_s"]
    rows, zs, za, inside = [], [], [], []
    for c, L, p in cm.all_points():
        r, pf = raw[(c, L, float(p))], float(p)
        n, k = int(r["N"]), int(r["N"]) - int(r["n_ce"])
        sdc = r["n_sdc"] != "NA"                             # measured only by vlmc --sdc
        assert n == cm.N_TRIALS and (not sdc or int(r["n_ce"]) + int(r["n_due"]) + int(r["n_sdc"]) == n)
        lo, hi = cp(k, n)
        if c == "UNPROTECTED":
            f, t, g, ov, chk = -np.expm1(nmaj * np.log1p(-pf)), 0, "", 0.0, 0
        else:
            f, t, g = cm.gemv_fail_formula(codes[c], L, pf), codes[c].t, codes[c].g
            ov, chk = an.maj_overhead(codes[c]), an.checks_per_group(cm.lval(L))
        if n * f > 10 and n * (1 - f) > 10:
            sd = np.sqrt(f * (1 - f) / n)
            zs.append((k / n - f) / sd)
            # the closed form counts "> t faulted lanes" as a failure even if faults of a lane cancel
            za.append(((k + int(r["n_ce_with_bad"])) / n - f) / sd)
        if 1e-9 < f < 1 - 1e-9:
            inside.append(lo <= f <= hi)
        rows.append([c, t, g, L, p, n, r["n_ce"], r["n_due"], r["n_sdc"], k / n, lo, hi, int(r["n_due"]) / n if sdc else "NA", int(r["n_sdc"]) / n if sdc else "NA",
                     f, round(ov, 5), chk, r["n_ce_with_bad"], r["n_decodes"], r["n_miscorrect"], r["n_accept_wrong"],
                     r["n_due_range"], r["n_due_ambig"], r["cpu_s"]])
    with open(os.path.join(cm.RES_DIR, "points.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([f"{v:.6g}" if isinstance(v, float) else v for v in r])
    D = load()

    md = ["# 요약: GEMV당 실패 확률 (직접 MC, 점당 10⁷회)", "",
          "`report.py`가 자동으로 만든 표. 실패 확률 = 1 − CE/N. `<3.7e-7`은 실패 0건(95% 상한).", ""]
    nz = sum(1 for r in rows if r[9] == 0)
    n1 = sum(1 for r in rows if r[9] == 1)
    md += ["## 1. 점 수와 공식 대조", "",
           f"- 전체 {len(rows)}점. 실패 0건 {nz}점, 전부 실패 {n1}점.",
           f"- 공식과의 z값: {len(zs)}점, 평균 {np.mean(zs):+.3f}, 표준편차 {np.std(zs):.3f}, 최대 |z| {np.max(np.abs(zs)):.2f}.",
           f"- 공식 값이 95% 구간 안에 있는 점: {sum(inside)}/{len(inside)} ({100 * np.mean(inside):.1f}%).",
           f"- 틀린 lane이 t개를 넘은 구간이 있었는데도 CE로 끝난 trial: {sum(int(r[17]) for r in rows):,}회. 같은 lane의 오류가 서로 상쇄된 경우이며, 공식은 이를 실패로 센다.",
           f"- 이 trial을 실패로 바꿔 세면 z값 평균 {np.mean(za):+.3f}, 표준편차 {np.std(za):.3f}, 최대 |z| {np.max(np.abs(za)):.2f}.", ""]

    def fm(v):
        return "<3.7e-7" if v == 0 else ("1" if v == 1 else (f"{v:.3f}" if v >= 0.0995 else f"{v:.1e}"))
    md += ["## 2. 실패 확률 10⁻³ 이하를 만족하는 최소 MAJ 오버헤드 구성", "",
           "오버헤드가 같으면 검사 횟수가 적은(L이 큰) 구성을 골랐다.", "",
           "검사 횟수는 GEMV 한 번에 그룹 단위로 읽고 신드롬을 계산하는 횟수다. MAJ 오버헤드에는 들어 있지 않다.", "",
           "| p_MAJ | 구성 | L | 오버헤드 | 검사 횟수/GEMV | 실패 확률 |", "|---|---|---|---|---|---|"]
    for p in cm.P_STR:
        ok = [(D[(c, L, p)]["maj_overhead"], D[(c, L, p)]["checks_per_group"], c, L) for c in cm.CODES for L in cm.L_ORDER
              if D[(c, L, p)]["p_fail_hi95"] <= 1e-3]
        if ok:
            o, chk, c, L = min(ok)
            nchk = int(chk) * -(-4096 // int(D[(c, L, p)]["g"]))
            md.append(f"| {p} | {c} | {L} | {100 * o:.0f}% | {nchk:,} | {fm(D[(c, L, p)]['p_fail'])} |")
        else:
            md.append(f"| {p} | 없음 | | | | |")
    md += ["", "## 3. 실패 중 SDC 비율 (실패 1,000건 이상, 실패 확률 0.1 미만인 점의 중앙값)", "", "`vlmc --sdc`로 돌린 점만 센다.", "", "| 코드 | 점 수 | 중앙값 | 최소 | 최대 |", "|---|---|---|---|---|"]
    for c in cm.CODES:
        v = [d["n_sdc"] / (d["n_due"] + d["n_sdc"]) for (cc, L, p), d in D.items() if cc == c and d["n_due"] + d["n_sdc"] >= 1000 and d["p_fail"] < 0.1]
        md.append(f"| {c} | {len(v)} | {np.median(v):.2e} | {min(v):.2e} | {max(v):.2e} |" if v else f"| {c} | 0 | 측정 안 함 | | |")
    md += ["", "## 4. L별 실패 확률", "", f"무보호: " + ", ".join(f"{p}: {fm(D[('UNPROTECTED', '-', p)]['p_fail'])}" for p in cm.P_STR), ""]
    for L in cm.L_ORDER:
        md += [f"### L = {L}", "", "| 구성 | " + " | ".join(cm.P_STR) + " |", "|---|" + "---|" * len(cm.P_STR)]
        md += [f"| {c} | " + " | ".join(fm(D[(c, L, p)]["p_fail"]) for p in cm.P_STR) + " |" for c in cm.CODES] + [""]
    open(os.path.join(cm.RES_DIR, "summary.md"), "w").write("\n".join(md))
    print("\n".join(md[:36]))


if __name__ == "__main__":
    main()
