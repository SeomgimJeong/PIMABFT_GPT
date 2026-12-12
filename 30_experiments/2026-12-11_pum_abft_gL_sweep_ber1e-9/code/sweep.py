"""Sweep driver for the low-BER extension of EXP-20261211-01
(2026-12-11_pum_abft_gL_sweep_ber1e-9): p_MAJ 1e-9 .. 1e-4 (16 values) and an
unprotected baseline.  Stages: G4, S0 (unprotected, new), S2 (+G5 pairs), S3, S4,
GEMV check.  Same seeds and code paths as EXP-20261211-01, so chunks of streams
that exist in both runs are identical; `--seed-cache` reuses them after
re-computing a random sample (`--verify-reuse`) and requiring exact equality.

Every Monte Carlo quantity is a sum over *chunks*; a chunk is a fixed number of
64-group batches whose RNG is SeedSequence(seed, crc32(config), L index,
p bits, estimator, class, chunk index).  Stopping rules are evaluated on the
chunk prefix in index order (chunks issued beyond the stopping index are
discarded), so results do not depend on the worker count or timing.

Stop rules (request §6):
  E1  : 200 wrong DATA outputs, or 4.2e6 DATA outputs
  E2  : per class >= 2e4 samples, then 200 wrong outputs or 2e5 samples
  G4  : 4,194,304 outputs (fixed)       GEMV: 1000 GEMVs (fixed)
  S0  : unprotected DATA-only x-outer GEMV outputs, same rule as E1
Saturation (§6.4): within (config, p, stage) in ascending L, once an E1 point
has P_out lo95 >= 0.99 the larger L are SATURATED_SKIPPED.
"""

import argparse
import csv
import json
import math
import multiprocessing as mp
import os
import signal
import struct
import subprocess
import sys
import time
import zlib
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STD = os.path.normpath(os.path.join(HERE, "../../../source_code/PUM/maj_error_mc"))
sys.path[:0] = [HERE, STD]

import numpy as np

import analytic as an
from engine import G, Sim, merge_stats, new_stats

SEED = 20261211
E1_STOP_WRONG = 200
E1_MAX_OUT = 4_200_000
E2_MIN = 20_000
E2_MAX = 200_000
E2_STOP_WRONG = 200
E2_LAMBDA_MAX = 0.05
E2_SKIP_FRAC = 0.01
G5_LAM = (0.005, 0.05)
G5_POUT = 3e-5
SAT_LO = 0.99
# request §6.3: always cross-check these (DEC_g8 L=8 1e-6 has lambda 0.0018 < 0.005)
G5_MUST = {("SEC_g8", 1, 1e-6), ("DEC_g8", 1, 1e-5), ("DEC_g8", 8, 1e-6), ("TEC_g12", 1, 2e-5),
           ("TEC_g4", 128, 1e-6), ("QEC_g4", 32, 5e-6), ("TEC_g8", 0.125, 1e-4), ("DEC_g16", 0.25, 1e-5)}
G4_OUT = 4_194_304
GEMV_N = 1000
EST_ID = {"E1": 1, "E2": 2, "G4xo": 3, "G4wo": 4, "GEMV": 5, "U1": 6}
EXP_NAME = "2026-12-11_pum_abft_gL_sweep_ber1e-9 (extends EXP-20261211-01)"
REUSE_N = 48
KST = timezone(timedelta(hours=9))

POINT_COLS = ["config", "t", "r", "g", "check_bits", "check_mul", "L", "p_maj", "stage", "estimator",
              "status", "n_data_outputs", "n_cond_samples", "wrong_outputs", "p_out", "p_out_lo95",
              "p_out_hi95", "p_out_flagged", "p_out_silent", "p_flag_correct", "p_group_ce",
              "p_group_due", "p_group_sdc", "p_gemv_ce", "p_gemv_due", "p_gemv_sdc", "p_kernel",
              "lambda_group_analytic", "p_out_count_analytic", "maj_data_per_output",
              "maj_check_per_lane", "maj_overhead", "checks_per_group", "partial_reads_per_output",
              "decode_calls_per_group", "masked_frac", "mean_wrong_per_event", "cpu_s", "seed",
              # extras (not in the request's list)
              "n_groups", "p_out_e2_skipped_analytic", "e2_classes_sampled", "e2_classes_skipped",
              "fastpath_checks_per_group", "sampled_decodes", "sampled_decodes_exact", "audits",
              "miscorrections", "undetected_accepts", "recovered_after_due", "err_pow2_frac",
              "chunks_used", "chunks_discarded", "note"]
CLASS_COLS = ["config", "check_mul", "L", "p_maj", "class", "n_c", "N_D", "N_C", "P_A", "samples",
              "E_wrong_given_A", "P_DUE_given_A", "P_SDC_given_A", "P_CE_given_A",
              # extras
              "status", "weight_nPA", "contrib_p_out", "contrib_p_out_count_analytic",
              "E_wrong_flagged_given_A", "E_correct_flagged_given_A", "P_anywrong_given_A",
              "masked_frac", "miscorrections", "undetected_accepts"]


# ---------------------------------------------------------------------------
# configs
# ---------------------------------------------------------------------------

_CODES = None


def code_of(label):
    global _CODES
    if _CODES is None:
        _CODES = an.load_codes()
    if label.endswith("_symmul"):
        return an.with_mul(_CODES[label[:-7]], "sym")
    return _CODES[label]


def p_entropy(p):
    b = struct.unpack("<Q", struct.pack("<d", float(p)))[0]
    return [b & 0xFFFFFFFF, b >> 32]


def lfmt(L):
    return f"{L:g}" if L >= 1 else f"1/{int(round(1 / L))}"


# ---------------------------------------------------------------------------
# worker
# ---------------------------------------------------------------------------

_DEC = {}
_TAB = {}


def _worker_init():
    signal.signal(signal.SIGINT, signal.SIG_IGN)


def run_chunk(task):
    """task = dict(kind, label, L, p, n_batches, entropy, cls, mode)."""
    t0 = time.process_time()
    rng = np.random.default_rng(np.random.SeedSequence(task["entropy"]))
    kind = task["kind"]
    if kind in ("G4xo", "G4wo", "U1"):
        sim = Sim(None, 4096, task["p"], rng, data_only=True, x_outer=(kind != "G4wo"), g_data=8)
        for _ in range(task["n_batches"]):
            sim.e1_batch()
    else:
        code = code_of(task["label"])
        dec = _DEC.get(task["label"])
        sim = Sim(code, task["L"], task["p"], rng, decoder=dec)
        _DEC[task["label"]] = sim.dec
        if kind == "E1":
            for _ in range(task["n_batches"]):
                sim.e1_batch()
        elif kind == "GEMV":
            xs = rng.integers(0, 256, size=an.KT, dtype=np.uint8)
            for _ in range(task["n_batches"]):
                sim.e1_batch(x_shared=xs)
        elif kind == "E2":
            cls = [c for c in an.class_probs(code, task["L"], task["p"]) if c["name"] == task["cls"]][0]
            key = (task["label"], task["L"], task["p"], task["cls"])
            tab = _TAB.setdefault(key, {})
            for _ in range(task["n_batches"]):
                sim.e2_batch(cls, tab)
        else:
            raise ValueError(kind)
    st = sim.st
    out = {k: (v.tolist() if isinstance(v, np.ndarray) else int(v)) for k, v in st.items()}
    out["cpu_s"] = time.process_time() - t0
    return task["sid"], task["ci"], out


# ---------------------------------------------------------------------------
# streams (one estimator x one class of one point)
# ---------------------------------------------------------------------------

class Stream:
    def __init__(self, sid, kind, point, n_batches, per_chunk, cls=None, fixed=None, class_idx=0):
        self.sid, self.kind, self.pt, self.nb = sid, kind, point, n_batches
        self.per_chunk = per_chunk          # outputs (E1/G4/GEMV) or samples (E2) per chunk
        self.cls, self.fixed, self.class_idx = cls, fixed, class_idx
        self.res = {}                       # ci -> stats
        self.issued = 0
        self.inflight = set()
        self.stop_idx = None                # inclusive prefix end
        self.done = False

    def entropy(self, ci):
        pt = self.pt
        lid = an.L_ALL.index(pt["L"]) if pt["L"] in an.L_ALL else 99
        return [SEED, zlib.crc32(pt["label"].encode()), lid, *p_entropy(pt["p"]),
                EST_ID[self.kind], self.class_idx, ci]

    def task(self, ci):
        pt = self.pt
        return dict(sid=self.sid, ci=ci, kind=self.kind, label=pt["label"], L=pt["L"], p=pt["p"],
                    n_batches=self.nb, entropy=self.entropy(ci), cls=self.cls)

    def _stop_at(self, ci, cum):
        if self.fixed is not None:
            return ci + 1 >= self.fixed
        if self.kind in ("E1", "U1"):
            return cum["wrong"] >= E1_STOP_WRONG or cum["outputs"] >= E1_MAX_OUT
        if self.kind == "E2":
            n = cum["groups"]
            return n >= E2_MIN and (cum["wrong"] >= E2_STOP_WRONG or n >= E2_MAX)
        raise ValueError

    def update(self):
        """Recompute the stopping prefix from contiguous results."""
        cum = {"wrong": 0, "outputs": 0, "groups": 0}
        ci = 0
        while ci in self.res:
            r = self.res[ci]
            cum["wrong"] += r["wrong"]
            cum["outputs"] += r["outputs"]
            cum["groups"] += r["groups"]
            if self._stop_at(ci, cum):
                self.stop_idx = ci
                self.done = True
                return
            ci += 1

    def want(self):
        """Total chunks that should be issued by now."""
        if self.stop_idx is not None:
            return self.issued
        if self.fixed is not None:
            return self.fixed
        done = len(self.res)
        tot_w = sum(r["wrong"] for r in self.res.values())
        if self.kind in ("E1", "U1"):
            cap = math.ceil(E1_MAX_OUT / self.per_chunk)
            if tot_w > 0:
                out = sum(r["outputs"] for r in self.res.values())
                need = math.ceil(min(E1_MAX_OUT, E1_STOP_WRONG * out / tot_w) / self.per_chunk * 1.1) + 1
            else:
                need = 2 * done + 1
            return max(self.issued, min(cap, need))
        lo = math.ceil(E2_MIN / self.per_chunk)
        cap = math.ceil(E2_MAX / self.per_chunk)
        if done < lo:
            return lo
        n = sum(r["groups"] for r in self.res.values())
        if tot_w > 0:
            need = math.ceil(min(E2_MAX, E2_STOP_WRONG * n / tot_w) / self.per_chunk * 1.1) + 1
        else:
            need = 2 * done
        return max(self.issued, min(cap, max(lo, need)))

    def stats(self):
        st = new_stats()
        for ci in range(self.stop_idx + 1 if self.stop_idx is not None else 0):
            merge_stats(st, {k: (np.array(v) if isinstance(v, list) else v) for k, v in self.res[ci].items()})
        return st

    def prefix_stats(self):
        st = new_stats()
        ci = 0
        while ci in self.res:
            merge_stats(st, {k: (np.array(v) if isinstance(v, list) else v) for k, v in self.res[ci].items()})
            ci += 1
        return st, ci


# ---------------------------------------------------------------------------
# statistics -> rows
# ---------------------------------------------------------------------------

Z = 1.959963984540054


def wilson(k, n):
    if n <= 0:
        return float("nan"), float("nan")
    ph = k / n
    den = 1 + Z * Z / n
    c = (ph + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(max(0.0, ph * (1 - ph) / n + Z * Z / (4 * n * n))) / den
    lo, hi = max(0.0, c - h), min(1.0, c + h)
    return (0.0 if k == 0 else lo), (1.0 if k == n else hi)


def cluster_ci(sumW, sumW2, ngr, g):
    """95% interval of P_out = sumW/(ngr g) with groups as iid clusters:
    Wilson with the effective sample size p(1-p)/Var(p_hat), bounded to
    [ngr, ngr g]; if the sample variance is 0, n_eff = ngr (conservative)."""
    n_out = ngr * g
    if n_out == 0:
        return float("nan"), float("nan")
    p = sumW / n_out
    if ngr > 1:
        mW = sumW / ngr
        s2 = max(0.0, (sumW2 - ngr * mW * mW) / (ngr - 1))
        var_p = s2 / (ngr * g * g)
    else:
        var_p = 0.0
    if var_p > 0 and 0 < p < 1:
        n_eff = min(n_out, max(ngr, p * (1 - p) / var_p))
    else:
        n_eff = ngr
    return wilson(p * n_eff, n_eff)


def gemv_level(pce, pdue, pany, g):
    n = an.KT / g
    pce = min(max(pce, 0.0), 1.0)
    pdue = min(max(pdue, 0.0), 1.0)
    g_ce = pce ** n
    g_due = 1 - (1 - pdue) ** n
    g_sdc = (1 - pdue) ** n - g_ce
    pk = 1 - (1 - min(max(pany, 0.0), 1.0)) ** n
    return g_ce, g_due, g_sdc, pk


def base_row(pt, est):
    code = pt["code"]
    am = pt["am"]
    nD, nC = an.maj_totals(code)
    return dict(config=code.name, t=code.t, r=code.r, g=code.g, check_bits=code.b,
                check_mul=code.check_mul, L=lfmt(pt["L"]), p_maj=f"{pt['p']:g}", stage=pt["stage"],
                estimator=est, lambda_group_analytic=f"{am['lambda_group']:.6g}",
                p_out_count_analytic=f"{am['p_out']:.6g}", maj_data_per_output=nD,
                maj_check_per_lane=nC, maj_overhead=f"{am['maj_overhead']:.4f}",
                checks_per_group=am["checks_per_group"],
                partial_reads_per_output=f"{am['partial_reads_per_output']:.1f}", seed=SEED)


def fmt(x):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    return f"{x:.6g}"


def e1_row(pt, s: Stream, status):
    st = s.stats() if status == "DONE" else s.prefix_stats()[0]
    used = (s.stop_idx + 1) if status == "DONE" else s.prefix_stats()[1]
    g = pt["code"].g
    ngr, nout, W = st["groups"], st["outputs"], st["wrong"]
    row = base_row(pt, "E1")
    if nout == 0:
        row.update(status=status)
        return row, None
    p = W / nout
    lo, hi = cluster_ci(W, st["sumW2"], ngr, g)
    pce, pdue, psdc = st["g_ce"] / ngr, st["g_due"] / ngr, st["g_sdc"] / ngr
    gce, gdue, gsdc, pk = gemv_level(pce, pdue, st["g_anywrong"] / ngr, g)
    row.update(status=status, n_data_outputs=nout, n_cond_samples="", wrong_outputs=W, p_out=fmt(p),
               p_out_lo95=fmt(lo), p_out_hi95=fmt(hi), p_out_flagged=fmt(st["wrong_flagged"] / nout),
               p_out_silent=fmt(st["wrong_silent"] / nout), p_flag_correct=fmt(st["correct_flagged"] / nout),
               p_group_ce=fmt(pce), p_group_due=fmt(pdue), p_group_sdc=fmt(psdc), p_gemv_ce=fmt(gce),
               p_gemv_due=fmt(gdue), p_gemv_sdc=fmt(gsdc), p_kernel=fmt(pk),
               decode_calls_per_group=fmt(st["dec_calls"] / ngr),
               masked_frac=fmt(st["masked_syms"] / st["fresh_syms_decoded"]) if st["fresh_syms_decoded"] else "",
               mean_wrong_per_event=fmt(W / st["g_anywrong"]) if st["g_anywrong"] else "",
               cpu_s=fmt(sum(s.res[ci]["cpu_s"] for ci in range(used))), n_groups=ngr,
               fastpath_checks_per_group=fmt((st["fast"] - st["sampled"]) / ngr),
               sampled_decodes=st["sampled"], sampled_decodes_exact=st["sampled_ok"], audits=st["audit"],
               miscorrections=st["miscorrect"], undetected_accepts=st["undetected"],
               recovered_after_due=st["recovered_after_due"],
               err_pow2_frac=fmt(st["errpow2"] / st["errsyms"]) if st["errsyms"] else "",
               chunks_used=used, chunks_discarded=len(s.res) - used)
    return row, dict(p=p, lo=lo, hi=hi, st=st)


def u_row(pt, s: Stream, status):
    """Unprotected (S0) point: DATA-only x-outer GEMV outputs, no checks."""
    st = s.stats() if status == "DONE" else s.prefix_stats()[0]
    used = (s.stop_idx + 1) if status == "DONE" else s.prefix_stats()[1]
    nD, _ = an.maj_totals(code_of("SEC_g4"))
    row = dict(config="UNPROTECTED", t=0, r=0, g="", check_bits="", check_mul="", L="", p_maj=f"{pt['p']:g}",
               stage="S0", estimator="E1", lambda_group_analytic="",
               p_out_count_analytic=f"{an.unprotected_p_out(pt['p']):.6g}", maj_data_per_output=nD,
               maj_check_per_lane=0, maj_overhead="0", checks_per_group=0, partial_reads_per_output="0",
               seed=SEED, status=status)
    ngr, nout, W = st["groups"], st["outputs"], st["wrong"]
    if nout == 0:
        return row
    lo, hi = cluster_ci(W, st["sumW2"], ngr, 8)
    row.update(n_data_outputs=nout, wrong_outputs=W, p_out=fmt(W / nout), p_out_lo95=fmt(lo), p_out_hi95=fmt(hi),
               p_out_flagged="0", p_out_silent=fmt(W / nout), p_flag_correct="0",
               mean_wrong_per_event=fmt(W / st["g_anywrong"]) if st["g_anywrong"] else "",
               cpu_s=fmt(sum(s.res[ci]["cpu_s"] for ci in range(used))), n_groups=ngr,
               chunks_used=used, chunks_discarded=len(s.res) - used,
               note="no ABFT; 8 independent DATA lanes per simulated group share x")
    return row


def e2_rows(pt, streams, status):
    """Combine per-class conditional estimates into the point estimate."""
    code = pt["code"]
    g = code.g
    am = pt["am"]
    lam = am["lambda_group"]
    crow = []
    E = Ef = Es = Ecf = Pdue = Psdc = Pany = 0.0
    var = 0.0
    hi_extra = 0.0
    skipped_pout = 0.0
    n_samp = n_wrong = 0
    cpu = 0.0
    sampled = skipped = 0
    masked = dirty = mis = und = 0
    used_tot = disc = 0
    for c in am["classes"]:
        w = c["n_c"] * c["P_A"]
        base = dict(config=code.name, check_mul=code.check_mul, L=lfmt(pt["L"]), p_maj=f"{pt['p']:g}",
                    **{"class": c["name"]}, n_c=c["n_c"], N_D=c["N_D"], N_C=c["N_C"], P_A=f"{c['P_A']:.6g}",
                    weight_nPA=f"{w:.6g}", contrib_p_out_count_analytic=f"{c['n_c'] * c['own']:.6g}")
        s = streams.get(c["name"])
        if s is None:
            skipped += 1
            skipped_pout += c["n_c"] * c["own"]
            base.update(status="SKIPPED_LT_1PCT_LAMBDA", samples=0)
            crow.append(base)
            continue
        sampled += 1
        if status == "DONE":
            st, used = s.stats(), s.stop_idx + 1
        else:
            st, used = s.prefix_stats()
        used_tot += used
        disc += len(s.res) - used
        n = st["groups"]
        if n == 0:
            base.update(status="PARTIAL", samples=0)
            crow.append(base)
            continue
        cpu += sum(s.res[ci]["cpu_s"] for ci in range(used))
        mW = st["wrong"] / n
        vW = max(0.0, (st["sumW2"] - n * mW * mW) / max(1, n - 1))
        E += w * mW
        var += w * w * vW / n
        if st["wrong"] == 0:
            hi_extra += w * 3.0 / n * g
        Ef += w * st["wrong_flagged"] / n
        Es += w * st["wrong_silent"] / n
        Ecf += w * st["correct_flagged"] / n
        Pdue += w * st["g_due"] / n
        Psdc += w * st["g_sdc"] / n
        Pany += w * st["g_anywrong"] / n
        n_samp += n
        n_wrong += st["wrong"]
        masked += st["masked_syms"]
        dirty += st["fresh_syms_decoded"]
        mis += st["miscorrect"]
        und += st["undetected"]
        base.update(status=status, samples=n, E_wrong_given_A=fmt(mW), P_DUE_given_A=fmt(st["g_due"] / n),
                    P_SDC_given_A=fmt(st["g_sdc"] / n), P_CE_given_A=fmt(st["g_ce"] / n),
                    contrib_p_out=fmt(w * mW / g), E_wrong_flagged_given_A=fmt(st["wrong_flagged"] / n),
                    E_correct_flagged_given_A=fmt(st["correct_flagged"] / n),
                    P_anywrong_given_A=fmt(st["g_anywrong"] / n),
                    masked_frac=fmt(st["masked_syms"] / st["fresh_syms_decoded"]) if st["fresh_syms_decoded"] else "",
                    miscorrections=st["miscorrect"], undetected_accepts=st["undetected"])
        crow.append(base)
    p = E / g + skipped_pout
    se = math.sqrt(var) / g
    lo = max(0.0, p - Z * se - skipped_pout)
    hi = min(1.0, p + Z * se + hi_extra / g)
    pce = 1 - Pdue - Psdc
    gce, gdue, gsdc, pk = gemv_level(pce, Pdue, Pany, g)
    row = base_row(pt, "E2")
    row.update(status=status, n_data_outputs="", n_cond_samples=n_samp, wrong_outputs=n_wrong, p_out=fmt(p),
               p_out_lo95=fmt(lo), p_out_hi95=fmt(hi), p_out_flagged=fmt(Ef / g), p_out_silent=fmt(Es / g),
               p_flag_correct=fmt(Ecf / g), p_group_ce=fmt(pce), p_group_due=fmt(Pdue), p_group_sdc=fmt(Psdc),
               p_gemv_ce=fmt(gce), p_gemv_due=fmt(gdue), p_gemv_sdc=fmt(gsdc), p_kernel=fmt(pk),
               decode_calls_per_group="", masked_frac=fmt(masked / dirty) if dirty else "",
               mean_wrong_per_event=fmt(E / Pany) if Pany > 0 else "", cpu_s=fmt(cpu),
               p_out_e2_skipped_analytic=fmt(skipped_pout), e2_classes_sampled=sampled,
               e2_classes_skipped=skipped, miscorrections=mis, undetected_accepts=und,
               chunks_used=used_tot, chunks_discarded=disc,
               note=f"lambda={lam:.3g}; multi-event terms neglected (rel. error ~lambda)")
    return row, crow, dict(p=p, lo=lo, hi=hi)


# ---------------------------------------------------------------------------
# plan
# ---------------------------------------------------------------------------

def make_point(label, L, p, stage):
    code = code_of(label)
    am = an.count_model(code, L, p)
    return dict(label=label, code=code, L=L, p=p, stage=stage, am=am,
                key=f"{stage}|{label}|{lfmt(L)}|{p:g}")


def plan(stages, only=None):
    pts = []
    if "S2" in stages:
        for c in an.MAIN_CODES:
            for p in an.P_LIST:
                for L in an.L_MAIN:
                    pts.append(make_point(c, L, p, "S2"))
    if "S3" in stages:
        for c in an.MAIN_CODES:
            for p in an.P_LIST:
                for L in an.L_SUB:
                    pts.append(make_point(c, L, p, "S3"))
    if "S4" in stages:
        for c in ("DEC_g8_symmul", "TEC_g12_symmul"):
            for p in an.P_LIST:
                for L in (1, 4, 16):
                    pts.append(make_point(c, L, p, "S4"))
        for c in ("REF_DEC_g8_compact_prior", "REF_DEC_g8_positive_moment"):
            for p in an.P_LIST:
                for L in (1, 4):
                    pts.append(make_point(c, L, p, "S4"))
    if only:
        pts = [pt for pt in pts if pt["label"] in only]
    for pt in pts:
        lam = pt["am"]["lambda_group"]
        pt["g5"] = (pt["stage"] in ("S2", "S3") and
                    ((G5_LAM[0] <= lam <= G5_LAM[1] and pt["am"]["p_out"] >= G5_POUT)
                     or (pt["label"], pt["L"], pt["p"]) in G5_MUST))
        if pt["g5"]:
            pt["est"] = ["E1", "E2"]
        else:
            pt["est"] = ["E2"] if lam <= E2_LAMBDA_MAX else ["E1"]
    return pts


def gemv_points(pts):
    """Two S2 points for the direct whole-GEMV check of the group-independence
    conversion: g in {8, 16}, analytic P_kernel closest to 0.6, t = 2 and 3."""
    out = []
    for t, gset in ((2, (8,)), (3, (16,))):
        cand = [pt for pt in pts if pt["stage"] == "S2" and pt["code"].t == t and pt["code"].g in gset]
        cand.sort(key=lambda pt: abs(pt["am"]["p_kernel"] - 0.6))
        if cand:
            out.append(cand[0])
    return out


def e1_chunking(g):
    nb = max(1, 4096 // (64 * g))
    return nb, nb * 64 * g


def e2_chunking(cls):
    if cls["name"] == "leaf" and cls["level"] >= 9:
        nb = 4
    elif cls["name"] == "leaf" and cls["level"] >= 6:
        nb = 16
    else:
        nb = 32
    return nb, nb * 64


def streams_for(pt):
    out = []
    code = pt["code"]
    for est in pt["est"]:
        if est == "E1":
            nb, pc = e1_chunking(code.g)
            out.append(Stream(pt["key"] + "|E1", "E1", pt, nb, pc))
        else:
            lam = pt["am"]["lambda_group"]
            for ci, c in enumerate(pt["am"]["classes"]):
                if c["n_c"] * c["P_A"] < E2_SKIP_FRAC * lam:
                    continue
                nb, pc = e2_chunking(c)
                out.append(Stream(pt["key"] + f"|E2|{c['name']}", "E2", pt, nb, pc, cls=c["name"], class_idx=ci + 1))
    return out


# ---------------------------------------------------------------------------
# main loop
# ---------------------------------------------------------------------------

def now():
    return datetime.now(KST)


def git_info():
    def g(*a):
        try:
            return subprocess.check_output(["git", *a], cwd=HERE, text=True).strip()
        except Exception:
            return ""
    return dict(head=g("rev-parse", "HEAD"), std_last_commit=g("log", "-1", "--format=%H", "--", STD),
                std_dirty=g("status", "--porcelain", "--", STD), exp_dirty=g("status", "--porcelain", "--", HERE))


def write_csv(path, cols, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threads", type=int, default=64)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--stages", default="G4,S0,S2,S3,S4,GEMV")
    ap.add_argument("--only", default="", help="comma list of config labels (development)")
    ap.add_argument("--p", default="", help="comma list of p values (development)")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--e1-max-out", type=int, default=None, help="development override")
    ap.add_argument("--seed-cache", default="", help="chunks.jsonl of an earlier run with the same seeds/code")
    ap.add_argument("--verify-reuse", type=int, default=REUSE_N,
                    help="re-compute this many randomly chosen reusable chunks and require identical results")
    a = ap.parse_args()
    global E1_MAX_OUT
    if a.e1_max_out:
        E1_MAX_OUT = a.e1_max_out
    stages = a.stages.split(",")
    os.makedirs(a.run_dir, exist_ok=True)
    os.makedirs(a.results, exist_ok=True)
    only = [x for x in a.only.split(",") if x]

    pts = plan(stages, only)
    p_sel = [float(x) for x in a.p.split(",") if x]
    if p_sel:
        pts = [pt for pt in pts if pt["p"] in p_sel]
    print(f"[plan] {len(pts)} points; by stage: " +
          ", ".join(f"{s}={sum(1 for p in pts if p['stage'] == s)}" for s in ("S2", "S3", "S4"))
          + (f", S0={len(p_sel or an.P_LIST)}" if "S0" in stages else ""))
    print(f"[plan] estimators: E1-only {sum(1 for p in pts if p['est'] == ['E1'])}, "
          f"E2-only {sum(1 for p in pts if p['est'] == ['E2'])}, both (G5) {sum(1 for p in pts if p['g5'])}")
    gpts = gemv_points(pts) if "GEMV" in stages else []
    for gp in gpts:
        print(f"[plan] GEMV check point: {gp['key']}  analytic P_kernel={gp['am']['p_kernel']:.3f}")

    # streams
    streams = {}
    point_streams = {}
    for pt in pts:
        ss = streams_for(pt)
        point_streams[pt["key"]] = ss
        for s in ss:
            streams[s.sid] = s
    g4 = []
    if "G4" in stages:
        for kind in ("G4xo", "G4wo"):
            for p in (1e-6, 2e-6):
                pt = dict(label="DATA_ONLY", L=4096, p=p, stage="G4", key=f"G4|{kind}|{p:g}")
                nb, pc = e1_chunking(8)
                s = Stream(pt["key"], kind, pt, nb, pc, fixed=math.ceil(G4_OUT / pc))
                streams[s.sid] = s
                g4.append(s)
    u0 = []
    u0_pts = {}
    if "S0" in stages:
        for p in (p_sel or an.P_LIST):
            pt = dict(label="UNPROTECTED", L=4096, p=p, stage="S0", key=f"S0|UNPROTECTED|-|{p:g}")
            nb, pc = e1_chunking(8)
            s = Stream(pt["key"] + "|U1", "U1", pt, nb, pc)
            streams[s.sid] = s
            u0.append(s)
            u0_pts[pt["key"]] = pt
    gemv = []
    for gp in gpts:
        pt = dict(gp, stage="GEMV", key="GEMV|" + gp["key"])
        g = gp["code"].g
        s = Stream(pt["key"], "GEMV", pt, 4096 // (64 * g), 4096, fixed=GEMV_N)
        streams[s.sid] = s
        gemv.append(s)
    n_e2 = sum(1 for s in streams.values() if s.kind == "E2")
    print(f"[plan] streams: {len(streams)} (E2 class streams {n_e2})")
    if a.dry_run:
        return 0

    # chains for saturation skipping
    chains = {}
    for pt in pts:
        chains.setdefault((pt["stage"], pt["label"], pt["p"]), []).append(pt)
    for ch in chains.values():
        ch.sort(key=lambda pt: pt["L"])
    released = set()
    skipped = {}

    # resume cache
    chunk_log = os.path.join(a.run_dir, "chunks.jsonl")
    cache = {}
    if a.resume and os.path.exists(chunk_log):
        with open(chunk_log) as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                cache[(d["sid"], d["ci"])] = d["res"]
        print(f"[resume] {len(cache)} cached chunks")
    seeded = set()
    if a.seed_cache:
        n_seed = 0
        with open(a.seed_cache) as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                k = (d["sid"], d["ci"])
                if d["sid"] in streams and k not in cache:
                    cache[k] = d["res"]
                    seeded.add(k)
                    n_seed += 1
        print(f"[seed-cache] {n_seed} chunks of matching streams from {a.seed_cache}")
    logf = open(chunk_log, "a")
    pstat = open(os.path.join(a.run_dir, "point_stats.jsonl"), "w")

    meta = dict(experiment=EXP_NAME, started=now().isoformat(), seed=SEED, threads=a.threads,
                seed_cache=a.seed_cache,
                stages=stages, argv=sys.argv, git=git_info(), python=sys.version, numpy=np.__version__,
                hostname=os.uname().nodename, cpu_count=os.cpu_count(),
                rules=dict(E1_STOP_WRONG=E1_STOP_WRONG, E1_MAX_OUT=E1_MAX_OUT, E2_MIN=E2_MIN, E2_MAX=E2_MAX,
                           E2_STOP_WRONG=E2_STOP_WRONG, E2_LAMBDA_MAX=E2_LAMBDA_MAX,
                           E2_SKIP_FRAC=E2_SKIP_FRAC, G5_LAM=G5_LAM, G5_POUT=G5_POUT, SAT_LO=SAT_LO,
                           G4_OUT=G4_OUT, GEMV_N=GEMV_N))
    json.dump(meta, open(os.path.join(a.run_dir, "run_meta.json"), "w"), indent=1, default=str)

    point_rows = {}
    class_rows = {}
    finished_pts = set()
    pts_by_key = {pt["key"]: pt for pt in pts}
    sort_info = dict(pts_by_key, **u0_pts)
    g4_ok = None if g4 else True
    stage_rank = {"G4": 0, "S0": 0, "S2": 1, "S3": 2, "S4": 3, "GEMV": 4}
    n_reused = 0

    def take_cached(s, ci):
        """Use a cached chunk; chunks from --seed-cache are copied into this run's log."""
        nonlocal n_reused
        k = (s.sid, ci)
        res = cache.pop(k)
        s.res[ci] = res
        if k in seeded:
            seeded.discard(k)
            n_reused += 1
            logf.write(json.dumps(dict(sid=s.sid, ci=ci, res=res, src="seed")) + "\n")

    def point_done(pt):
        return all(s.done for s in point_streams[pt["key"]])

    def finalize_point(pt, status="DONE"):
        rows = []
        crows = []
        res = {}
        ss = point_streams[pt["key"]]
        if "E1" in pt["est"]:
            s = [x for x in ss if x.kind == "E1"][0]
            r, info = e1_row(pt, s, status)
            if pt["g5"]:
                r["note"] = "G5 pair"
            rows.append(r)
            res["E1"] = info
        if "E2" in pt["est"]:
            e2s = {x.cls: x for x in ss if x.kind == "E2"}
            r, cr, info = e2_rows(pt, e2s, status)
            if pt["g5"]:
                r["note"] = "G5 pair; " + r["note"]
            rows.append(r)
            crows += cr
            res["E2"] = info
        point_rows[pt["key"]] = rows
        class_rows[pt["key"]] = crows
        if status == "DONE":
            dump = {"key": pt["key"], "est": {}}
            for s in ss:
                st = s.stats()
                dump["est"][s.kind + ("|" + s.cls if s.cls else "")] = {
                    k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in st.items()}
            pstat.write(json.dumps(dump) + "\n")
            pstat.flush()
        return res

    def write_outputs(final=False):
        order = sorted(point_rows, key=lambda k: (stage_rank[k.split("|")[0]],
                                                  sort_info[k]["label"] if k in sort_info else k,
                                                  sort_info[k]["p"] if k in sort_info else 0,
                                                  sort_info[k]["L"] if k in sort_info else 0))
        rows = [r for k in order for r in point_rows[k]]
        write_csv(os.path.join(a.results, "points.csv"), POINT_COLS, rows)
        crows = [r for k in order for r in class_rows.get(k, [])]
        write_csv(os.path.join(a.results, "e2_classes.csv"), CLASS_COLS, crows)

    def release():
        nonlocal g4_ok
        if g4_ok is None:
            if all(s.done for s in g4):
                g4_ok = check_g4()
                if not g4_ok:
                    print("[G4] FAILED - S2 and later stages are not started", flush=True)
            else:
                return
        if not g4_ok:
            return
        for key, ch in chains.items():
            for i, pt in enumerate(ch):
                if pt["key"] in released or pt["key"] in skipped:
                    continue
                blocked = False
                for prev in ch[:i]:
                    if "E1" not in prev["est"] or prev["key"] in skipped:
                        continue
                    if prev["key"] not in finished_pts:
                        blocked = True
                        break
                    if prev.get("saturated"):
                        skipped[pt["key"]] = prev["key"]
                        blocked = True
                        break
                if pt["key"] in skipped:
                    am = pt["am"]
                    rr = []
                    for est in pt["est"]:
                        r = base_row(pt, est)
                        r.update(status="SATURATED_SKIPPED",
                                 note=f"E1 P_out lo95 >= {SAT_LO} at L={lfmt(pts_by_key[skipped[pt['key']]]['L'])} "
                                      "(inferred, not measured)")
                        rr.append(r)
                    point_rows[pt["key"]] = rr
                    finished_pts.add(pt["key"])
                    for s in point_streams[pt["key"]]:
                        s.done = True
                        s.stop_idx = -1
                    continue
                if blocked:
                    break
                released.add(pt["key"])

    g4_rows = []

    def check_g4():
        ref = {1e-6: (0.655606, 0.655145, 0.656066), 2e-6: (0.876219, 0.8759, 0.876538)}
        ok = True
        for s in g4:
            st = s.stats()
            p = st["wrong"] / st["outputs"]
            lo, hi = wilson(st["wrong"], st["outputs"])
            rp, rlo, rhi = ref[s.pt["p"]]
            overlap = lo <= rhi and rlo <= hi
            if s.kind == "G4xo":
                ok &= overlap
            mf = 1 - st["wrong"] / max(1, st["outputs"])
            g4_rows.append(dict(gate="G4", item=f"unprotected gemv4k DATA only, {'x-outer (new)' if s.kind == 'G4xo' else 'W-outer (standard order)'}, p={s.pt['p']:g}",
                                expected=f"2026-12-09 functional {rp} [{rlo}, {rhi}]",
                                observed=f"{p:.6f} [{lo:.6f}, {hi:.6f}] ({st['wrong']}/{st['outputs']})",
                                passed=("PASS" if overlap else "FAIL") if s.kind == "G4xo" else ("PASS" if overlap else "DIFF"),
                                note="pass = 95% intervals overlap" + ("" if s.kind == "G4xo" else "; operand-order record")))
            print(f"[G4] {s.kind} p={s.pt['p']:g}: P_out={p:.6f} [{lo:.6f},{hi:.6f}] vs ref {rp} -> overlap={overlap}", flush=True)
        write_csv(os.path.join(a.run_dir, "validation_sweep.csv"),
                  ["gate", "item", "expected", "observed", "passed", "note"], g4_rows)
        return ok

    def finish_gemv():
        rows = []
        for s in gemv:
            # per-GEMV outcomes come from per-chunk results (1 chunk = 1 GEMV)
            ce = due = sdc = anyw = 0
            for ci in range(s.stop_idx + 1):
                r = s.res[ci]
                gd = r["g_due"] > 0
                due += gd
                anyw += r["g_anywrong"] > 0
                sdc += (not gd) and r["wrong"] > 0
                ce += (not gd) and r["wrong"] == 0
            N = s.stop_idx + 1
            pt = s.pt
            main = point_rows.get(pt["key"][5:], [])
            pred = next((r for r in main if r.get("status") == "DONE"), None)
            for name, k, col in (("CE", ce, "p_gemv_ce"), ("DUE", due, "p_gemv_due"), ("SDC", sdc, "p_gemv_sdc"),
                                 ("any wrong (P_kernel)", anyw, "p_kernel")):
                lo, hi = wilson(k, N)
                pv = float(pred[col]) if pred and pred.get(col) not in (None, "") else float("nan")
                ok = lo <= pv <= hi if not math.isnan(pv) else False
                rows.append(dict(gate="GEMV", item=f"{pt['key'][5:]} whole-GEMV {name}",
                                 expected=f"group-independence conversion {pv:.4g} ({pred['estimator'] if pred else '-'})",
                                 observed=f"{k/N:.4g} [{lo:.4g}, {hi:.4g}] ({k}/{N} GEMVs)",
                                 passed="PASS" if ok else "DIFF", note="shared x across groups; check of §7.2 approximation"))
        g4_rows.extend(rows)
        write_csv(os.path.join(a.run_dir, "validation_sweep.csv"),
                  ["gate", "item", "expected", "observed", "passed", "note"], g4_rows)
        for r in rows:
            print(f"[GEMV] {r['item']}: {r['observed']} vs {r['expected']} {r['passed']}", flush=True)

    # executor
    ctx = mp.get_context("fork")
    ex = ProcessPoolExecutor(max_workers=a.threads, mp_context=ctx, initializer=_worker_init)
    futs = {}
    max_inflight = 2 * a.threads
    t0 = time.time()
    last = 0
    n_chunks = 0
    status = "DONE"
    gemv_written = False
    stall = 0

    def active_streams():
        out = []
        for s in g4 + u0:
            if not s.done:
                out.append(s)
        for key in released:
            if key in finished_pts:
                continue
            for s in point_streams[key]:
                if not s.done:
                    out.append(s)
        if gemv and g4_ok:
            s2_done = all(pt["key"] in finished_pts for pt in pts if pt["stage"] == "S2")
            if s2_done:
                for s in gemv:
                    if not s.done:
                        out.append(s)
        return out

    # ---- reuse check: re-compute a random sample of seed-cache chunks --------
    reuse_file = os.path.join(a.run_dir, "reuse_verified.json")
    if seeded and os.path.exists(reuse_file):
        rv = json.load(open(reuse_file))
        g4_rows.extend(rv["rows"])
        print(f"[reuse] already verified: {rv['rows'][0]['observed']}", flush=True)
    elif seeded:
        bykind = {}
        for k in sorted(seeded):
            bykind.setdefault(streams[k[0]].kind, []).append(k)
        rs = np.random.default_rng(SEED)
        per = max(1, a.verify_reuse // len(bykind))
        pick = []
        for kind_ in sorted(bykind):
            ks = bykind[kind_]
            pick += [ks[i] for i in sorted(rs.choice(len(ks), size=min(per, len(ks)), replace=False))]
        print(f"[reuse] re-computing {len(pick)} of {len(seeded)} seed chunks "
              f"({', '.join(f'{k}:{min(per, len(v))}' for k, v in sorted(bykind.items()))})", flush=True)
        fs = {ex.submit(run_chunk, streams[k[0]].task(k[1])): k for k in pick}
        wait(list(fs))
        strip = lambda r: json.dumps({kk: vv for kk, vv in r.items() if kk != "cpu_s"}, sort_keys=True)
        bad = [fs[f] for f in fs if strip(f.result()[2]) != strip(cache[fs[f]])]
        rows = [dict(gate="REUSE", item=f"re-compute {len(pick)} randomly chosen chunks reused from {a.seed_cache}",
                     expected="identical chunk statistics (all fields except cpu_s)",
                     observed=f"{len(pick) - len(bad)}/{len(pick)} identical; {len(seeded)} chunks available for reuse",
                     passed="PASS" if not bad else "FAIL",
                     note="by kind: " + ", ".join(f"{k} {min(per, len(v))}" for k, v in sorted(bykind.items()))
                          + ("; mismatches: " + "; ".join(f"{k[0]}#{k[1]}" for k in bad[:5]) if bad else ""))]
        g4_rows.extend(rows)
        write_csv(os.path.join(a.run_dir, "validation_sweep.csv"),
                  ["gate", "item", "expected", "observed", "passed", "note"], g4_rows)
        print(f"[reuse] {rows[0]['observed']} -> {rows[0]['passed']}", flush=True)
        if bad:
            ex.shutdown(wait=False, cancel_futures=True)
            meta.update(finished=now().isoformat(), status="REUSE_MISMATCH")
            json.dump(meta, open(os.path.join(a.run_dir, "run_meta.json"), "w"), indent=1, default=str)
            print("[reuse] MISMATCH - not running; rerun without --seed-cache", flush=True)
            return 1
        json.dump(dict(rows=rows, picked=[list(k) for k in pick]), open(reuse_file, "w"), indent=1)

    try:
        while True:
            release()
            # absorb cached chunks / finished points
            progressed = True
            while progressed:
                progressed = False
                for s in active_streams():
                    while s.issued < s.want() and (s.sid, s.issued) in cache:
                        take_cached(s, s.issued)
                        s.issued += 1
                        progressed = True
                    s.update()
                for key in list(released):
                    if key not in finished_pts and point_done(pts_by_key[key]):
                        res = finalize_point(pts_by_key[key])
                        finished_pts.add(key)
                        pt = pts_by_key[key]
                        if "E1" in res and res["E1"] and res["E1"]["lo"] >= SAT_LO:
                            pt["saturated"] = True
                        progressed = True
                        write_outputs()
                for s in u0:
                    if s.done and s.pt["key"] not in point_rows:
                        point_rows[s.pt["key"]] = [u_row(s.pt, s, "DONE")]
                        st = s.stats()
                        pstat.write(json.dumps({"key": s.pt["key"], "est": {"E1": {
                            k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in st.items()}}}) + "\n")
                        pstat.flush()
                        progressed = True
                        write_outputs()
                release()
            if gemv and not gemv_written and all(s.done for s in gemv):
                finish_gemv()
                gemv_written = True
            # issue new chunks: short streams first, lower stage first
            act = active_streams()
            act.sort(key=lambda s: (stage_rank[s.pt["stage"]], s.want() - len(s.res)))
            for s in act:
                while len(futs) < max_inflight and s.issued < s.want():
                    ci = s.issued
                    if (s.sid, ci) in cache:
                        take_cached(s, ci)
                    else:
                        f = ex.submit(run_chunk, s.task(ci))
                        futs[f] = (s, ci)
                        s.inflight.add(ci)
                    s.issued += 1
                if len(futs) >= max_inflight:
                    break
            if not futs:
                finished = (all(pt["key"] in finished_pts for pt in pts) and all(s.done for s in g4)
                            and all(s.pt["key"] in point_rows for s in u0)
                            and all(s.done for s in gemv) and (not gemv or gemv_written))
                if finished or g4_ok is False:
                    break
                if not any(s.issued < s.want() for s in active_streams()):
                    stall += 1
                    if stall > 400:
                        print("[stall] nothing runnable but points unfinished", flush=True)
                        status = "STALLED"
                        break
                    time.sleep(0.05)
                continue
            stall = 0
            dn, _ = wait(list(futs), timeout=5, return_when=FIRST_COMPLETED)
            for f in dn:
                s, ci = futs.pop(f)
                sid, ci2, res = f.result()
                s.inflight.discard(ci)
                s.res[ci] = res
                logf.write(json.dumps(dict(sid=sid, ci=ci, res=res)) + "\n")
                n_chunks += 1
                s.update()
            if time.time() - last > 60:
                logf.flush()
                last = time.time()
                el = time.time() - t0
                by = {}
                if u0:
                    by["S0"] = [sum(s.pt["key"] in point_rows for s in u0), len(u0)]
                for pt in pts:
                    st = pt["stage"]
                    by.setdefault(st, [0, 0])
                    by[st][1] += 1
                    by[st][0] += pt["key"] in finished_pts
                print(f"[{now():%H:%M:%S}] {el / 60:6.1f} min  chunks {n_chunks}  inflight {len(futs)}  "
                      + "  ".join(f"{k} {v[0]}/{v[1]}" for k, v in by.items())
                      + (f"  G4 {'pending' if g4_ok is None else g4_ok}"), flush=True)
    except KeyboardInterrupt:
        status = "PARTIAL"
        print("\n[interrupt] writing partial results", flush=True)
        for f in futs:
            f.cancel()
        for key in released:
            if key not in finished_pts:
                finalize_point(pts_by_key[key], status="PARTIAL")
        for s in u0:
            if s.pt["key"] not in point_rows:
                point_rows[s.pt["key"]] = [u_row(s.pt, s, "PARTIAL")]
    finally:
        logf.flush()
        logf.close()
        pstat.close()
        ex.shutdown(wait=False, cancel_futures=True)
    write_outputs(final=True)
    meta["finished"] = now().isoformat()
    meta["status"] = status
    meta["g4_ok"] = g4_ok
    meta["wall_s"] = time.time() - t0
    meta["chunks_run"] = n_chunks
    meta["chunks_reused"] = n_reused
    json.dump(meta, open(os.path.join(a.run_dir, "run_meta.json"), "w"), indent=1, default=str)
    print(f"[end] status={status} wall={meta['wall_s'] / 60:.1f} min chunks={n_chunks} reused={n_reused}", flush=True)
    return 0 if status == "DONE" and g4_ok is not False else 1


if __name__ == "__main__":
    sys.exit(main())
