"""Cost of every configuration, computed from the code definitions (no simulation).

Writes results/overhead_tables.md: weight storage (code x g), MAJ count (code x g),
number of checks (L x g).  Only the variables a quantity depends on are shown; that
the others do not matter is asserted below.
"""
import os

import analytic as an
import common as cm

M = 4096                                             # outputs of the GEMV
FAMS = ("DEC", "TEC", "QEC")


def groups(g):
    return -(-M // g)                                # g = 12: the last group has 4 outputs


def main():
    K = an.load_codes()
    data_maj = M * an.maj_totals(K["DEC_g8"])[0]
    data_bits = M * an.KT * an.DATA_BITS
    store, maj, checks = {}, {}, {}
    for f in FAMS:
        for g in cm.G_LIST:
            c = K[f"{f}_g{g}"]
            cols = groups(g) * c.r
            store[f, g] = (cols * an.KT * c.b, c.b)
            nD, nC = an.maj_totals(c)
            maj[f, g] = cols * nC
            for L in cm.L_ORDER:
                cl = an.classes(c, cm.lval(L))
                assert (sum(x["n_c"] * x["N_D"] for x in cl), sum(x["n_c"] * x["N_C"] for x in cl)) == (nD, nC)
                n = sum(x["n_c"] for x in cl)
                assert n == an.checks_per_group(cm.lval(L))
                assert checks.setdefault((L, g), n * groups(g)) == n * groups(g)     # same for DEC, TEC, QEC

    head = "| " + " | ".join(f"g={g}" for g in cm.G_LIST) + " |"
    rule = "---|" * len(cm.G_LIST)
    r_of = {f: K[f"{f}_g8"].r for f in FAMS}
    md = ["# 구성별 비용: 저장 오버헤드, MAJ 횟수, 검사 횟수", "",
          "4096 × 4096 INT8 GEMV 한 번 기준이다. 시뮬레이션 결과가 아니라 구성에서 바로 계산한 값이며, `code/cost_tables.py`가 만든다.", "",
          "| 비용 | 정정 강도 | g | L |", "|---|---|---|---|",
          "| 저장 오버헤드 (표 1) | 영향 있음 | 영향 있음 | 무관 |",
          "| MAJ 횟수 (표 2) | 영향 있음 | 영향 있음 | 무관 |",
          "| 검사 횟수 (표 3) | 무관 | 영향 있음 | 영향 있음 |", ""]
    md += ["## 표 1. 저장 오버헤드 (정정 강도 × g)", "",
           f"원래 가중치({data_bits / 8 / 2**20:.0f} MiB) 대비 늘어나는 체크섬 가중치의 비율. 괄호 안은 체크섬 가중치 하나의 비트 폭 b다.", "",
           "| 코드 (그룹당 체크섬 수) " + head, "|---|" + rule]
    md += [f"| {f} ({r_of[f]}개) | " + " | ".join(f"+{100 * store[f, g][0] / data_bits:.1f}% ({store[f, g][1]}비트)" for g in cm.G_LIST) + " |" for f in FAMS]
    md += ["", "계산: 그룹 수 × 그룹당 체크섬 수 × b ÷ (4096 × 8). 비트 수만 센 값이며, 계산 중에 쓰는 임시 행은 넣지 않았다.", "",
           "## 표 2. MAJ 횟수 (정정 강도 × g)", "",
           f"GEMV 한 번의 총 MAJ 횟수(데이터 + 체크섬). 무보호는 {data_maj / 1e8:.2f}억 회이고, 괄호 안은 무보호 대비 증가율이다.", "",
           "| 코드 (그룹당 체크섬 수) " + head, "|---|" + rule]
    md += [f"| {f} ({r_of[f]}개) | " + " | ".join(f"{(data_maj + maj[f, g]) / 1e8:.2f}억 (+{100 * maj[f, g] / data_maj:.1f}%)" for g in cm.G_LIST) + " |" for f in FAMS]
    md += ["", "계산: 데이터 4096열 × 1,171,366 + 체크섬 열 수 × (131,069 × b + 122,814). 복사와 NOT 연산은 넣지 않았다.", "",
           "## 표 3. 검사 횟수 (L × g)", "",
           "GEMV 한 번에 그룹 단위로 체크섬을 검사하는 횟수. 검사마다 신드롬을 계산하고, 0이 아닐 때만 디코더가 정정을 시도한다.", "",
           "| L " + head, "|---|" + rule]
    md += [f"| {L} | " + " | ".join(f"{checks[L, g]:,}" for g in cm.G_LIST) + " |" for L in cm.L_ORDER]
    md += ["", "계산: 그룹 수 × 그룹당 검사 횟수. 그룹당 검사 횟수는 L ≥ 1이면 2 × 4096/L − 1, L < 1이면 4096/L + 4095다.",
           "", "- 그룹 수는 g = " + ", ".join(map(str, cm.G_LIST)) + "에서 각각 " + ", ".join(f"{groups(g):,}" for g in cm.G_LIST) + "개다. g=12는 4096이 나누어떨어지지 않아 마지막 그룹의 출력이 4개다.",
           "- 횟수는 정정 강도와 무관하지만, 검사 한 번에 읽는 값의 수는 g + 체크섬 수라서 DEC, TEC, QEC 순으로 많다.", ""]
    out = os.path.join(cm.RES_DIR, "overhead_tables.md")
    open(out, "w").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
