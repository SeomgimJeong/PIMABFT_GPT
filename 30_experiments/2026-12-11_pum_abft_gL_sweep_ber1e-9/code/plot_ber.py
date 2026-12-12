"""P_out vs MAJ BER (p_MAJ) small multiples from results/points.csv.

Rows = check interval L, columns = code family (SEC/DEC/TEC/QEC), one line per
group size g.  Primary estimator per point (E2 if analytic lambda <= 0.05, else
E1), as in report.py.  SATURATED_SKIPPED points (not run, inferred >= 0.99) are
not drawn.  Error bars = 95% interval.  The grey curve is the unprotected
GEMV (stage S0, direct MC; count model where S0 is missing).

    python3 plot_ber.py [--results ../results] [--L 1/8,1,8,64]
"""
import argparse
import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import analytic as an
import report

FAMILIES = [("SEC", 1), ("DEC", 2), ("TEC", 3), ("QEC", 4)]
# fixed colour + marker per g (palette slots 1-5; marker = secondary encoding)
G_STYLE = {4: ("#257de0", "o"), 8: ("#f47230", "s"), 12: ("#ee7fac", "v"),
           16: ("#00b894", "^"), 32: ("#f2a600", "D")}
P_ORDER = [f"{p:g}" for p in an.P_LIST]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(os.path.dirname(__file__), "..", "results"))
    ap.add_argument("--L", default="1/8,1,8,64")
    ap.add_argument("--out", default="fig_pout_vs_ber.png")
    a = ap.parse_args()
    Ls = a.L.split(",")

    rows = list(csv.DictReader(open(os.path.join(a.results, "points.csv"))))
    prim = report.primary(rows)
    data = {}  # (t, g, L) -> list of (p, y, lo, hi, zero)
    for (stage, lab, L, p), r in prim.items():
        if stage not in ("S2", "S3") or r["status"] != "DONE" or L not in Ls:
            continue
        y, lo, hi = float(r["p_out"]), float(r["p_out_lo95"]), float(r["p_out_hi95"])
        zero = y <= 0
        data.setdefault((int(r["t"]), int(r["g"]), L), []).append(
            (float(p), hi if zero else y, lo, hi, zero))

    ps = [float(p) for p in P_ORDER]
    unprot = [report.unprot(prim, p)[0] for p in P_ORDER]
    ymin = min([q[1] for v in data.values() for q in v] + unprot)
    ylo = 10.0 ** (math.floor(math.log10(ymin)) - 1)

    fig, axes = plt.subplots(len(Ls), len(FAMILIES), figsize=(3.4 * len(FAMILIES), 2.9 * len(Ls)),
                             sharex=True, sharey=True)
    for i, L in enumerate(Ls):
        for j, (fam, t) in enumerate(FAMILIES):
            ax = axes[i][j]
            ax.plot(ps, unprot, color="#999999", linestyle="--", linewidth=1, zorder=1)
            for g, (col, mk) in G_STYLE.items():
                pts = sorted(data.get((t, g, L), []))
                if not pts:
                    continue
                x = [q[0] for q in pts]
                y = [q[1] for q in pts]
                ax.plot(x, y, color=col, linewidth=2, zorder=3)
                ax.vlines(x, [max(q[2], ylo) for q in pts], [q[3] for q in pts], color=col,
                          linewidth=1, alpha=0.6, zorder=2)
                for q in pts:
                    ax.scatter([q[0]], [q[1]], s=36, marker=mk, zorder=4,
                               facecolors="white" if q[4] else col, edgecolors="white" if not q[4] else col,
                               linewidths=1.0)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_ylim(ylo, 3)
            ax.grid(True, which="major", color="#e7e7e7", linewidth=0.6)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            if i == 0:
                ax.set_title(f"{fam} (t={t})", fontsize=11, color="#191919")
            if j == 0:
                ax.set_ylabel(f"L = {L}\nP_out", fontsize=10, color="#191919")
            if i == len(Ls) - 1:
                ax.set_xlabel("MAJ BER  p_MAJ", fontsize=10, color="#191919")
            ax.tick_params(colors="#666666", labelsize=8)

    handles = [Line2D([], [], color=c, marker=m, markersize=6, markeredgecolor="white", linewidth=2, label=f"g = {g}")
               for g, (c, m) in G_STYLE.items()]
    handles.append(Line2D([], [], color="#999999", linestyle="--", linewidth=1, label="unprotected (MC)"))
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False, fontsize=10,
               bbox_to_anchor=(0.5, 1.0))
    fig.suptitle("Output error probability vs MAJ BER (4K INT8 GEMV, group ABFT; MC, 95% interval bars)",
                 fontsize=12, color="#191919", y=1.03)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    out = os.path.join(a.results, a.out)
    fig.savefig(out, dpi=140, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main()
