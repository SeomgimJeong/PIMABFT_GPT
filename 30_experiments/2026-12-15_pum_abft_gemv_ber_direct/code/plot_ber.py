"""P(GEMV fails) vs MAJ BER, one figure per check interval L, from results/points.csv.

3 panels = DEC/TEC/QEC, one colour + marker per group size g.  Markers =
direct MC (N = 1e7 GEMVs), lines connect them, bars = Clopper-Pearson 95%.
The y axis starts at 1e-6 = 10 failures in 1e7, so every point drawn rests on
>= 10 failures; points below it (0-9 failures) are not shown.  The closed form of
the same model is compared in report.py / summary.md, not drawn.  Near P = 1 the
markers of all g overlap.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import common as cm
import report

FAM = [("DEC", 2), ("TEC", 3), ("QEC", 4)]
G_STYLE = {4: ("#257de0", "o"), 8: ("#f47230", "s"), 12: ("#ee7fac", "v"), 16: ("#00b894", "^"), 32: ("#f2a600", "D")}
YLO = 1e-6          # = 10 failures in 1e7: every drawn point has >= 10 failures
INK, MUTED = "#191919", "#666666"


def panel(ax, D, L, fam, gs):
    ps = [float(p) for p in cm.P_STR]
    ax.plot(ps, [D[("UNPROTECTED", "-", p)]["p_fail"] for p in cm.P_STR], color="#8a8a8a", ls="--", lw=1.6, zorder=2, clip_on=False)
    for z, g in enumerate(gs):
        col, mk = G_STYLE[g]
        d = [D[(f"{fam}_g{g}", L, p)] for p in cm.P_STR]
        # line through consecutive MC points that are on the axis (>= 10 failures)
        seg = []
        for p, r in zip(ps + [None], d + [None]):
            if r is not None and r["p_fail"] >= YLO:
                seg.append((p, r["p_fail"]))
                continue
            if len(seg) > 1:
                ax.plot(*zip(*seg), color=col, lw=1.8, zorder=3 + z, clip_on=False)
            seg = []
        # markers and 95% bars (near P = 1 the markers of all g overlap)
        for p, r in zip(ps, d):
            if r["p_fail"] >= YLO:
                ax.vlines(p, max(r["p_fail_lo95"], YLO), r["p_fail_hi95"], color=col, lw=1.2, zorder=3 + z)
                ax.plot([p], [r["p_fail"]], mk, color=col, ms=6.5, mec="white", mew=0.8, zorder=10 + z, clip_on=False)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(ps[0] / 1.4, ps[-1] * 1.4)
    ax.set_ylim(YLO, 1)
    ax.set_xticks([10.0 ** k for k in range(-11, -3)])
    ax.tick_params(labelbottom=True)
    ax.grid(True, which="major", color="#e7e7e7", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)


def main():
    D = report.load()
    out = os.path.join(cm.RES_DIR, "fig_gemv_fail_vs_ber_by_L")
    os.makedirs(out, exist_ok=True)
    for L in cm.L_ORDER:
        fig, axes = plt.subplots(1, 3, figsize=(15, 5.6), sharex=True, sharey=True)
        for k, (fam, t) in enumerate(FAM):
            ax = axes[k]
            panel(ax, D, L, fam, cm.G_LIST)
            ax.set_title(f"{fam} (corrects t = {t})", fontsize=11, color=INK, pad=10)
            if k == 0:
                ax.set_ylabel("P(GEMV fails) = 1 − CE", fontsize=10, color=INK)
            ax.set_xlabel("MAJ BER  p_MAJ", fontsize=10, color=INK)
        h = [Line2D([], [], color=c, marker=m, ms=6.5, mec="white", lw=1.8, label=f"g = {g}") for g, (c, m) in G_STYLE.items()]
        h += [Line2D([], [], color="#8a8a8a", ls="--", lw=1.6, label="unprotected")]
        fig.suptitle(f"L = {L}:  GEMV failure probability vs MAJ BER", fontsize=13, color=INK, y=0.98)
        fig.text(0.5, 0.905, "4K × 4K INT8 GEMV, group ABFT. Direct MC, 10⁷ GEMVs per point (bars: 95%). "
                 "Below 10⁻⁶ (< 10 failures): not shown.",
                 ha="center", fontsize=9, color=MUTED)
        fig.legend(handles=h, loc="upper center", ncol=len(h), frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.9), columnspacing=1.4)
        fig.tight_layout()
        fig.subplots_adjust(top=0.79)
        fig.savefig(os.path.join(out, f"fig_gemv_fail_L{L.replace('/', '-')}.png"), dpi=140)
        plt.close(fig)
    print("wrote", len(cm.L_ORDER), "figures to", out)


if __name__ == "__main__":
    main()
