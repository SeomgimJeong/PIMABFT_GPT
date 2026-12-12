"""Build results/validation.csv (G0-G5, GEMV), results/diagnostics.csv,
results/summary.md and figures from the sweep outputs."""

import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
STD = os.path.normpath(os.path.join(HERE, "../../../source_code/PUM/maj_error_mc"))
sys.path[:0] = [HERE, STD]

import numpy as np

import analytic as an

VCOLS = ["gate", "item", "expected", "observed", "passed", "note"]
FAMILY = {1: "SEC", 2: "DEC", 3: "TEC", 4: "QEC"}
# categorical slots 1-4 of the reference palette (dataviz/references/palette.md)
COLORS = {"SEC": "#257de0", "DEC": "#f47230", "TEC": "#00b894", "QEC": "#f2a600"}
MARKERS = {"SEC": "o", "DEC": "s", "TEC": "^", "QEC": "D"}
L_ORDER = ["1/8", "1/4", "1/2"] + [str(x) for x in an.L_MAIN]
P_ORDER = [f"{p:g}" for p in an.P_LIST]
ACTIVE = os.path.normpath(os.path.join(HERE, "../../../10_workspace/active/2026-12-11_pum_checksum_config"))


def rd(path):
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path)))


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def label(r):
    return r["config"] + ("_symmul" if r["check_mul"] == "sym" else "")


def lval(s):
    return 1 / float(s[2:]) if s.startswith("1/") else float(s)


# ---------------------------------------------------------------------------

def analytic_port_check():
    """Python count model vs the C# CSVs.  rel3.cs evaluates log(1 - own) and
    expm1 in plain double, so values below ~1e-9 lose relative precision there
    (1 - own rounds); there the tolerance is 1e-2 relative (or both < 1e-10)."""
    worst = 0.0
    n = small = 0
    for fn, mul in (("analytic_prediction.csv", "asym"), ("analytic_prediction_sym.csv", "sym")):
        path = os.path.join(ACTIVE, fn)
        if not os.path.exists(path):
            return None
        codes = an.load_codes()
        for r in csv.DictReader(open(path)):
            c = an.with_mul(codes[r["config"]], mul)
            m = an.count_model(c, float(r["L"]), float(r["p_maj"]))
            for k, col in (("lambda_group", "lambda_group"), ("p_out", "p_out_count_analytic"),
                           ("p_kernel", "p_kernel_count_analytic")):
                ref, v = float(r[col]), m[k]
                if ref < 1e-8:
                    small += 1
                    if not (abs(v - ref) <= 1e-2 * ref or max(v, ref) < 1e-10):
                        worst = max(worst, 1.0)
                    continue
                worst = max(worst, abs(v - ref) / ref)
            n += 1
    return dict(gate="ANALYTIC", item="count model port (Python) vs rel3.cs CSVs (lambda, P_out, P_kernel)",
                expected="relative diff <= 6e-4 for values >= 1e-8 (CSV has 4 significant digits); 1e-2 below",
                observed=f"{n} rows, worst relative diff {worst:.2e}; {small} values < 1e-8 compared at 1e-2 (or both < 1e-10)",
                passed="PASS" if worst <= 6e-4 else "FAIL",
                note="C# double cancellation below ~1e-8")


def g5_rows(points):
    by = defaultdict(dict)
    for r in points:
        if r["status"] == "DONE" and "G5" in r.get("note", ""):
            by[(label(r), r["L"], r["p_maj"])][r["estimator"]] = r
    rows = []
    n = bad = 0
    for k, d in sorted(by.items()):
        if "E1" not in d or "E2" not in d:
            continue
        e1, e2 = d["E1"], d["E2"]
        l1, h1, l2, h2 = (fnum(e1["p_out_lo95"]), fnum(e1["p_out_hi95"]), fnum(e2["p_out_lo95"]),
                          fnum(e2["p_out_hi95"]))
        ov = l1 <= h2 and l2 <= h1
        n += 1
        bad += not ov
        rows.append(dict(gate="G5", item=f"{k[0]} L={k[1]} p={k[2]}",
                         expected="E1 and E2 95% intervals overlap",
                         observed=f"E1 {fnum(e1['p_out']):.3g} [{l1:.3g}, {h1:.3g}] ({e1['wrong_outputs']} wrong / "
                                  f"{e1['n_data_outputs']}); E2 {fnum(e2['p_out']):.3g} [{l2:.3g}, {h2:.3g}]; "
                                  f"ratio E2/E1 {fnum(e2['p_out']) / max(fnum(e1['p_out']), 1e-300):.3f}",
                         passed="PASS" if ov else "MISS", note=f"lambda={e2['lambda_group_analytic']}"))
    summ = dict(gate="G5", item="E1/E2 cross-check summary", expected="non-overlapping points <= 10%",
                observed=f"{bad}/{n} non-overlapping ({100 * bad / max(n, 1):.1f}%)",
                passed="PASS" if n and bad <= 0.10 * n else ("FAIL" if n else "N/A"),
                note="if FAIL, E2-only results are held (request §6.3)")
    return [summ] + rows, (n > 0 and bad <= 0.10 * n)


def primary(points):
    """One displayed estimate per point (request §6.3: E2 if lambda <= 0.05)."""
    by = defaultdict(dict)
    for r in points:
        by[(r["stage"], label(r), r["L"], r["p_maj"])][r["estimator"]] = r
    out = {}
    for k, d in by.items():
        if k[0] == "S0":
            out[k] = next(iter(d.values()))
            continue
        if any(r["status"] == "SATURATED_SKIPPED" for r in d.values()):
            out[k] = next(iter(d.values()))
            continue
        lam = fnum(next(iter(d.values()))["lambda_group_analytic"])
        pick = "E2" if (lam <= 0.05 and "E2" in d) else ("E1" if "E1" in d else "E2")
        out[k] = d[pick]
    return out


def cell(r, ci=True):
    if r is None:
        return ""
    if r["status"] == "SATURATED_SKIPPED":
        return "≥0.99*"
    if r["status"] not in ("DONE", "PARTIAL"):
        return r["status"]
    p, lo, hi = fnum(r["p_out"]), fnum(r["p_out_lo95"]), fnum(r["p_out_hi95"])
    mark = "" if r["estimator"] == "E2" else "†"
    if r["status"] == "PARTIAL":
        mark += "‡"
    if p == 0:
        return f"0 (<{hi:.1e}){mark}"
    if p >= 0.995:
        return f"{p:.3f}{mark}"
    e = math.floor(math.log10(p))
    m = p / 10 ** e
    if not ci:
        return f"{m:.2f}e{e}{mark}"
    return f"{m:.2f}e{e} ({lo / 10 ** e:.2f}–{hi / 10 ** e:.2f}){mark}"


def unprot(prim, p):
    """Unprotected P_out at p: S0 MC if present, else the count model."""
    r = prim.get(("S0", "UNPROTECTED", "", p))
    if r is not None and r["status"] == "DONE" and fnum(r["p_out"]) > 0:
        return fnum(r["p_out"]), "MC"
    return an.unprotected_p_out(float(p)), "count model"


def fig_scatter(prim, stage_rows, xkey, xlabel, fname, logx, outdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ps = ["1e-09", "1e-08", "1e-07", "1e-06", "1e-05", "0.0001"]
    fig, axes2 = plt.subplots(2, 3, figsize=(15, 9.2), sharey=True)
    axes = axes2.ravel()
    best_tab = {}
    for ax, p in zip(axes, ps):
        pts = []
        for (stage, lab, L, pp), r in prim.items():
            if stage not in ("S2", "S3") or pp != p or r["status"] != "DONE":
                continue
            y = fnum(r["p_out"])
            if not y > 0:
                y = fnum(r["p_out_hi95"])
            x = fnum(r[xkey])
            pts.append((x, max(y, 1e-300), FAMILY[int(r["t"])], f"{r['config']} L={L}"))
        for fam in ("SEC", "DEC", "TEC", "QEC"):
            q = [(x, y) for x, y, f, _ in pts if f == fam]
            if q:
                ax.scatter([a for a, _ in q], [b for _, b in q], s=22, c=COLORS[fam], marker=MARKERS[fam],
                           edgecolors="white", linewidths=0.6, label=fam, zorder=3)
        # Pareto front (lower cost and lower P_out)
        front = []
        for x, y, f, name in sorted(pts):
            if not front or y < front[-1][1]:
                front.append((x, y, f, name))
        best_tab[p] = front
        if front:
            ax.step([a for a, *_ in front], [b for _, b, *_ in front], where="post", color="#555555",
                    linewidth=1.2, zorder=2, label="Pareto front")
            # label unsaturated front points only, >= ~1.5 decades apart (plus the last one)
            span = max(1.0, -math.log10(max(front[-1][1], 1e-300)) / 6)
            lab, last_y = [], None
            for i, (x, y, f, name) in enumerate(front):
                if y >= 0.5:
                    continue
                if last_y is None or math.log10(last_y / y) >= span or i == len(front) - 1:
                    if lab and i == len(front) - 1 and math.log10(last_y / y) < 0.6 * span:
                        lab.pop()
                    lab.append((x, y, name))
                    last_y = y
            for x, y, name in lab:
                ax.annotate(name, (x, y), textcoords="offset points", xytext=(5, 3), fontsize=7, color="#333333")
        ax.axhline(unprot(prim, p)[0], color="#999999", linestyle="--", linewidth=1,
                   label="unprotected (MC)")
        ax.set_yscale("log")
        if logx:
            ax.set_xscale("log")
        ax.set_title(f"p_MAJ = {float(p):.0e}", fontsize=11)
        ax.set_xlabel(xlabel)
        ax.grid(True, which="major", color="#e7e7e7", linewidth=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    for ax in axes2[:, 0]:
        ax.set_ylabel("P_out (MC; 0 -> 95% upper bound)")
    axes[0].legend(fontsize=8, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, fname), dpi=130)
    plt.close(fig)
    return best_tab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--results", required=True)
    a = ap.parse_args()
    R = a.results
    points = rd(os.path.join(R, "points.csv"))
    classes = rd(os.path.join(R, "e2_classes.csv"))
    selftest = rd(os.path.join(a.run_dir, "validation_selftest.csv"))
    sweepv = rd(os.path.join(a.run_dir, "validation_sweep.csv"))
    meta = json.load(open(os.path.join(a.run_dir, "run_meta.json"))) if os.path.exists(
        os.path.join(a.run_dir, "run_meta.json")) else {}

    # ---- validation.csv ----------------------------------------------------
    vrows = list(selftest)
    vrows += [r for r in sweepv if r["gate"] == "REUSE"]
    ar = analytic_port_check()
    if ar:
        vrows.append(ar)
    vrows += [r for r in sweepv if r["gate"] == "G4"]
    g5, g5_ok = g5_rows(points)
    vrows += g5
    vrows += [r for r in sweepv if r["gate"] == "GEMV"]
    with open(os.path.join(R, "validation.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=VCOLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(vrows)

    # ---- diagnostics.csv -----------------------------------------------------
    dcols = ["point", "estimator", "groups", "wrong", "wrong_per_group_hist(0..g)", "decode_calls",
             "accept", "correct", "due_nosol", "due_ambig", "due_range", "miscorrect", "undetected",
             "masked_frac", "recovered_after_due", "err_syms", "err_pow2_frac", "err_neg_frac",
             "err_log2_median_D", "err_log2_median_C", "sampled", "sampled_exact", "audits", "audits_ok"]
    drows = []
    ps_path = os.path.join(a.run_dir, "point_stats.jsonl")
    if os.path.exists(ps_path):
        for line in open(ps_path):
            d = json.loads(line)
            for est, st in d["est"].items():
                eh = np.array(st["errhist"])
                med = []
                for ti in (0, 1):
                    h = eh[ti].sum(axis=0)
                    if h.sum():
                        c = np.cumsum(h)
                        med.append(int(np.searchsorted(c, c[-1] / 2)))
                    else:
                        med.append("")
                wh = st["wrong_hist"]
                last = max([i for i, v in enumerate(wh) if v] + [0])
                drows.append({"point": d["key"], "estimator": est, "groups": st["groups"], "wrong": st["wrong"],
                              "wrong_per_group_hist(0..g)": " ".join(str(v) for v in wh[:last + 1]),
                              "decode_calls": st["dec_calls"], "accept": st["st_accept"], "correct": st["st_correct"],
                              "due_nosol": st["st_due_nosol"], "due_ambig": st["st_due_ambig"],
                              "due_range": st["st_due_range"], "miscorrect": st["miscorrect"],
                              "undetected": st["undetected"],
                              "masked_frac": f"{st['masked_syms'] / st['fresh_syms_decoded']:.4g}" if st.get("fresh_syms_decoded") else "",
                              "recovered_after_due": st["recovered_after_due"], "err_syms": st["errsyms"],
                              "err_pow2_frac": f"{st['errpow2'] / st['errsyms']:.4g}" if st["errsyms"] else "",
                              "err_neg_frac": f"{eh[:, 1].sum() / max(1, eh.sum()):.4g}",
                              "err_log2_median_D": med[0], "err_log2_median_C": med[1],
                              "sampled": st["sampled"], "sampled_exact": st["sampled_ok"], "audits": st["audit"],
                              "audits_ok": st["audit_ok"]})
    with open(os.path.join(R, "diagnostics.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=dcols)
        w.writeheader()
        w.writerows(drows)

    # ---- summary.md ------------------------------------------------------------
    prim = primary(points)
    md = []
    md.append("# 2026-12-11 PuM ABFT $g\\times L$ sweep, $p_{\\mathrm{MAJ}}=10^{-9}$–$10^{-4}$ + 무보호 — 결과 요약 (자동 생성)\n")
    md.append(f"`code/report.py`가 `points.csv`, `e2_classes.csv`, `validation.csv`에서 만든 표다. "
              f"실행: {meta.get('started', '?')} → {meta.get('finished', '?')}, 상태 {meta.get('status', '?')}, "
              f"seed {meta.get('seed', '?')}.\n")
    md.append("표기: 셀 = $P_{\\mathrm{out}}$ (95% 구간, 같은 지수). † = E1(직접 MC), 표시 없음 = E2(조건부 MC), "
              "‡ = PARTIAL, `≥0.99*` = SATURATED_SKIPPED(같은 행에서 더 작은 $L$의 E1 하한이 0.99 이상이라 실행하지 "
              "않음, 추론값). 0이면 Wilson 95% 상한을 괄호에 적는다. 추정기 선택은 요청 §6.3(해석 $\\lambda\\le0.05$ → E2).\n")
    md.append("EXP-20261211-01을 $p_{\\mathrm{MAJ}}$ 16개($10^{-9}$–$10^{-4}$, decade당 1·2·5)로 넓히고 무보호(S0) MC를 더했다. "
              "무보호 = ABFT 없이 같은 x-outer 곱셈과 덧셈 트리로 계산한 4K GEMV 출력이다.\n")
    # gates
    md.append("## 1. Gate\n")
    md.append("| gate | 항목 | 결과 | 관측 |\n|---|---|---|---|")
    for r in vrows:
        if r["gate"] in ("G0", "G1", "G2", "G3", "G4", "ANALYTIC", "GEMV", "REUSE") or (r["gate"] == "G5" and "summary" in r["item"]):
            md.append(f"| {r['gate']} | {r['item']} | {r['passed']} | {r['observed'][:160]} |")
    md.append("")
    # tables per p
    md.append("## 2. 무보호 $P_{\\mathrm{out}}$ (S0, 직접 MC)\n")
    md.append("| $p$ | MC $P_{\\mathrm{out}}$ (95% 구간) | 틀린 출력 / 출력 | count model | MC/count |\n|---|---|---|---|---|")
    for p in P_ORDER:
        r = prim.get(("S0", "UNPROTECTED", "", p))
        if r is None:
            continue
        cm = fnum(r["p_out_count_analytic"])
        md.append(f"| {float(p):.0e} | {cell(r)} | {r.get('wrong_outputs', '')} / {r.get('n_data_outputs', '')} | "
                  f"{cm:.3g} | {fnum(r['p_out']) / cm:.3f} |")
    md.append("")
    md.append("## 3. $P_{\\mathrm{out}}$ 표 (행 = 행렬, 열 = $L$)\n")
    cfgs = an.MAIN_CODES
    for p in P_ORDER:
        md.append(f"### $p_{{\\mathrm{{MAJ}}}}={float(p):.0e}$\n")
        u, src = unprot(prim, p)
        md.append(f"무보호: {u:.3g} ({src})\n")
        md.append("| 행렬 | ovh | " + " | ".join(L_ORDER) + " |")
        md.append("|---|---|" + "---|" * len(L_ORDER))
        for c in cfgs:
            cells = []
            ovh = ""
            for L in L_ORDER:
                st = "S3" if L.startswith("1/") else "S2"
                r = prim.get((st, c, L, p))
                if r is not None and not ovh:
                    ovh = f"{100 * fnum(r['maj_overhead']):.0f}%"
                cells.append(cell(r))
            md.append(f"| {c} | {ovh} | " + " | ".join(cells) + " |")
        md.append("")
    # scatter + pareto
    md.append("## 4. 비용 대비 $P_{\\mathrm{out}}$\n")
    try:
        f1 = fig_scatter(prim, points, "maj_overhead", "MAJ overhead (CHECK MAJ / DATA MAJ)",
                         "fig_pout_vs_overhead.png", False, R)
        f2 = fig_scatter(prim, points, "partial_reads_per_output", "partial-sum reads per output",
                         "fig_pout_vs_reads.png", True, R)
        md.append("![P_out vs MAJ overhead](fig_pout_vs_overhead.png)\n")
        md.append("![P_out vs reads per output](fig_pout_vs_reads.png)\n")
        md.append("회색 계단선 = Pareto front(비용이 더 작고 $P_{\\mathrm{out}}$이 더 낮은 구성이 없는 점). "
                  "점선 = 무보호(S0 MC). 0건 점은 95% 상한으로 찍었다. 색과 모양이 코드 종류(SEC/DEC/TEC/QEC)다.\n")
        for name, tab in (("MAJ 오버헤드", f1), ("출력당 부분합 읽기", f2)):
            md.append(f"**Pareto front — {name}**\n")
            md.append("| $p$ | 구성(비용 오름차순): 비용 → $P_{\\mathrm{out}}$ |\n|---|---|")
            for p, front in tab.items():
                md.append(f"| {float(p):.0e} | " + "; ".join(
                    f"{nm} {x:.3g}→{y:.2g}" for x, y, f_, nm in front) + " |")
            md.append("")
    except Exception as e:  # pragma: no cover
        md.append(f"(그림 생성 실패: {e})\n")
    # MC vs analytic
    md.append("## 5. 해석 count model 대비 MC 비율\n")
    md.append("$P_{\\mathrm{out}}$(MC) / $P_{\\mathrm{out}}$(count model), 95% 구간 상대폭 < 30%이고 MC < 0.5인 DONE 포인트. "
              "1보다 작으면 마스킹·오류 상쇄가 count model보다 유리하게 작용한 것이다.\n")
    md.append("| 코드 | 포인트 수 | 중앙값 | 10% | 90% |\n|---|---|---|---|---|")
    rat = defaultdict(list)
    for k, r in prim.items():
        if k[0] not in ("S2", "S3") or r["status"] != "DONE":
            continue
        p, lo, hi, cm = fnum(r["p_out"]), fnum(r["p_out_lo95"]), fnum(r["p_out_hi95"]), fnum(r["p_out_count_analytic"])
        if p > 0 and cm > 0 and p < 0.5 and (hi - lo) / p < 0.3:
            rat[FAMILY[int(r["t"])]].append(p / cm)
    for fam in ("SEC", "DEC", "TEC", "QEC"):
        v = np.array(rat[fam])
        if v.size:
            md.append(f"| {fam} | {v.size} | {np.median(v):.3f} | {np.percentile(v, 10):.3f} | {np.percentile(v, 90):.3f} |")
    md.append("")
    # ablations
    md.append("## 6. Ablation\n")
    md.append("### 6.1 CHECK 곱셈 방식 (asym $8\\times b$ vs 기존 $b\\times b$)\n")
    md.append("| 행렬 | $L$ | $p$ | asym | sym | sym/asym | ovh asym → sym |\n|---|---|---|---|---|---|---|")
    for c in ("DEC_g8", "TEC_g12"):
        for L in ("1", "4", "16"):
            for p in P_ORDER:
                ra, rs = prim.get(("S2", c, L, p)), prim.get(("S4", c + "_symmul", L, p))
                if ra and rs:
                    pa, psm = fnum(ra.get("p_out")), fnum(rs.get("p_out"))
                    ratio = f"{psm / pa:.2f}" if pa > 0 and psm > 0 else ""
                    md.append(f"| {c} | {L} | {float(p):.0e} | {cell(ra, False)} | {cell(rs, False)} | {ratio} | "
                              f"{100 * fnum(ra['maj_overhead']):.0f}% → {100 * fnum(rs['maj_overhead']):.0f}% |")
    md.append("")
    md.append("### 6.2 체크섬 계수 폭 (DEC g8: 12 / 13 / 19비트)\n")
    md.append("| $L$ | $p$ | DEC_g8 (12b) | compact_prior (13b) | positive_moment (19b) | 19b/12b |\n|---|---|---|---|---|---|")
    for L in ("1", "4"):
        for p in P_ORDER:
            r12 = prim.get(("S2", "DEC_g8", L, p))
            r13 = prim.get(("S4", "REF_DEC_g8_compact_prior", L, p))
            r19 = prim.get(("S4", "REF_DEC_g8_positive_moment", L, p))
            if r12 and r13 and r19:
                a12, a19 = fnum(r12.get("p_out")), fnum(r19.get("p_out"))
                ratio = f"{a19 / a12:.2f}" if a12 > 0 and a19 > 0 else ""
                md.append(f"| {L} | {float(p):.0e} | {cell(r12, False)} | {cell(r13, False)} | {cell(r19, False)} | {ratio} |")
    md.append("")
    # SDC
    md.append("## 7. SDC 비율\n")
    md.append("틀린 출력 중 플래그가 없는(조용한) 비율 = p_out_silent / p_out, 그룹 단위 SDC/(DUE+SDC). "
              "포인트별 값을 코드 종류로 묶어 중앙값을 보인다($P_{\\mathrm{out}}$ < 0.5인 DONE 포인트).\n")
    md.append("| 코드 | 포인트 수 | 출력 기준 silent 비율 중앙값 | 최대 | 그룹 SDC/(DUE+SDC) 중앙값 |\n|---|---|---|---|---|")
    sd = defaultdict(list)
    for k, r in prim.items():
        if r["status"] != "DONE" or k[0] not in ("S2", "S3"):
            continue
        p = fnum(r["p_out"])
        if 0 < p < 0.5:
            due, sdc = fnum(r["p_group_due"]), fnum(r["p_group_sdc"])
            sd[FAMILY[int(r["t"])]].append((fnum(r["p_out_silent"]) / p,
                                            sdc / (due + sdc) if due + sdc > 0 else float("nan")))
    for fam in ("SEC", "DEC", "TEC", "QEC"):
        v = np.array(sd[fam])
        if v.size:
            md.append(f"| {fam} | {len(v)} | {np.nanmedian(v[:, 0]):.3g} | {np.nanmax(v[:, 0]):.3g} | {np.nanmedian(v[:, 1]):.3g} |")
    md.append("")
    md.append("## 8. 파일\n")
    md.append("- `points.csv`: 포인트 × 추정기 1행(요청 §7.4 열 + 추가 열). `e2_classes.csv`: E2 class별 조건부 결과.\n"
              "- `validation.csv`: G0–G5, GEMV 직접 실행 대조. `diagnostics.csv`: 사건당 틀린 출력 분포, 복호 결과, 오류값 분포.\n")
    open(os.path.join(R, "summary.md"), "w").write("\n".join(md) + "\n")
    print(f"[report] {len(points)} point rows, {len(vrows)} validation rows, G5 ok={g5_ok}")


if __name__ == "__main__":
    main()
