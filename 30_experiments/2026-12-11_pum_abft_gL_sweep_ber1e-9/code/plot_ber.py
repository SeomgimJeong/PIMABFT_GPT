"""P_out vs MAJ BER (p_MAJ), one figure per check interval L, from results/points.csv.

Each figure: 2x2 panels = code family (SEC/DEC/TEC/QEC), one line per group
size g.  Primary estimator per point (E2 if analytic lambda <= 0.05, else E1),
as in report.py.  SATURATED_SKIPPED points (not run, inferred >= 0.99) are not
drawn.  Error bars = 95% interval.  Grey dashed = unprotected GEMV (stage S0,
direct MC; count model where S0 is missing).  Dotted = P_out 1e-6 reference.

The y axis is the same in every figure: [--ymin, 1].  Points below --ymin are
off-axis (the line runs off the bottom edge); each panel notes how many.

    python3 plot_ber.py [--results ../results] [--L 1/8,1,...] [--ymin 1e-12]
"""
import argparse
import csv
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
OUT_DIR = "fig_pout_vs_ber_by_L"


def fname(L):
    return f"fig_pout_vs_ber_L{L.replace('/', '-')}.png"


def plot_L(L, data, ps, unprot, ylo, out):
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), sharex=True, sharey=True)
    for k, (fam, t) in enumerate(FAMILIES):
        ax = axes[k // 2][k % 2]
        ax.axhline(1e-6, color="#bbbbbb", linestyle=":", linewidth=1, zorder=0)
        ax.plot(ps, unprot, color="#999999", linestyle="--", linewidth=1.2, zorder=1)
        below = 0
        for g, (col, mk) in G_STYLE.items():
            pts = sorted(data.get((t, g, L), []))
            if not pts:
                continue
            below += sum(q[1] < ylo for q in pts)
            x = [q[0] for q in pts]
            y = [q[1] for q in pts]
            ax.plot(x, y, color=col, linewidth=2, zorder=3)
            vis = [q for q in pts if q[3] >= ylo]
            ax.vlines([q[0] for q in vis], [max(q[2], ylo) for q in vis], [min(q[3], 1.0) for q in vis],
                      color=col, linewidth=1, alpha=0.6, zorder=2)
            for q in pts:
                if q[1] < ylo:
                    continue
                ax.scatter([q[0]], [q[1]], s=40, marker=mk, zorder=4, clip_on=False,
                           facecolors="white" if q[4] else col,
                           edgecolors=col if q[4] else "white", linewidths=1.0)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(ps[0] / 1.5, ps[-1] * 1.5)
        ax.set_ylim(ylo, 1.0)
        ax.grid(True, which="major", color="#e7e7e7", linewidth=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_title(f"{fam} (t={t})", fontsize=11, color="#191919")
        if below:
            ax.text(0.02, 0.97, f"{below} pts below {ylo:.0e} (off-axis)", transform=ax.transAxes,
                    ha="left", va="top", fontsize=8, color="#666666")
        if k % 2 == 0:
            ax.set_ylabel("P_out (GEMV output wrong)", fontsize=10, color="#191919")
        if k // 2 == 1:
            ax.set_xlabel("MAJ BER  p_MAJ", fontsize=10, color="#191919")
        ax.tick_params(colors="#666666", labelsize=9)

    handles = [Line2D([], [], color=c, marker=m, markersize=6, markeredgecolor="white", linewidth=2,
                      label=f"g = {g}") for g, (c, m) in G_STYLE.items()]
    handles.append(Line2D([], [], color="#999999", linestyle="--", linewidth=1.2, label="unprotected (MC)"))
    handles.append(Line2D([], [], color="#bbbbbb", linestyle=":", linewidth=1, label="P_out = 1e-6"))
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.965))
    fig.suptitle(f"L = {L}: output error probability vs MAJ BER (4K INT8 GEMV, group ABFT; MC, 95% bars)",
                 fontsize=12, color="#191919", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out, dpi=140)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(os.path.dirname(__file__), "..", "results"))
    ap.add_argument("--L", default=",".join(report.L_ORDER))
    ap.add_argument("--ymin", type=float, default=1e-12)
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
    od = os.path.join(a.results, OUT_DIR)
    os.makedirs(od, exist_ok=True)
    for L in Ls:
        out = os.path.join(od, fname(L))
        plot_L(L, data, ps, unprot, a.ymin, out)
        print("wrote", out)


if __name__ == "__main__":
    main()
