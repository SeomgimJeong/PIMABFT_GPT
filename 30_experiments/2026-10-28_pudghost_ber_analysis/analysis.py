#!/usr/bin/env python3
"""Reproduce an analytical *exposure* model, not functional fault injection.

Run: python analysis.py  (writes generated files under results/)
Python standard library only. No network, external data, or simulator required.

Every modeled fault is assumed to survive to its output symbol. All data and
checksum symbols have equal exposure and independent faults. These are explicit
model assumptions, not measured properties of MIMDRAM, C2M, or PuDGhost.
The C2M J=1001 count is audited at the host virtual-counter level only. Its
per-term windows use an uninterrupted virtual schedule; physical lowering and
checkpoint normalization are not validated or included.
"""

import argparse
import csv
import json
import math
from pathlib import Path
from functools import lru_cache

from c2m_virtual_count import audit as audit_c2m_virtual_counter


P_PRIMARY = 9.2e-5
P_CHECKS = (0.0, 1e-6, 1e-5, P_PRIMARY)
M, N = 256, 64
CHECKPOINT_LENGTHS = (1, 2, 4, 6, 7, 8, 16, 32, 64)
MODELS = ("MAJ_ONLY_COMMON_P", "ALL_ROWOPS_COMMON_P")
ENGINES = ("MIMDRAM_TEMPLATE", "C2M_J1001_ILLUSTRATIVE")
SCHEMES = {1: "SEC", 2: "DEC", 3: "TEC", 4: "QEC"}


def q_exposure(p, events):
    """P(at least one faulty event), used as q only under all-faults-survive."""
    if not 0 <= p <= 1 or events < 0:
        raise ValueError("p must be a probability and events nonnegative")
    if events == 0 or p == 0:
        return 0.0
    if p == 1:
        return 1.0
    return -math.expm1(events * math.log1p(-p))


def binomial_stats(n, t, q):
    """Stable lower CDF/log-CDF, upper tail, and success given E>=1.

    Conditional success means 1<=E<=t given E>=1, including checksum errors.
    It is undefined (None) if the modeled error probability is zero.
    """
    lower = math.fsum(math.comb(n, j) * q**j * (1-q)**(n-j)
                      for j in range(t+1))
    upper = math.fsum(math.comb(n, j) * q**j * (1-q)**(n-j)
                      for j in range(t+1, n+1))
    if lower == 0:
        log_s = -math.inf
    elif lower <= 0.5:
        log_s = math.log(lower)
    else:
        log_s = math.log1p(-upper)
    s = math.exp(log_s)
    error_probability = 1.0 if q == 1 else -math.expm1(n * math.log1p(-q))
    corrected_mass = math.fsum(math.comb(n, j) * q**j * (1-q)**(n-j)
                               for j in range(1, t+1))
    conditional = (None if error_probability == 0 else
                   max(0.0, min(1.0, corrected_mass/error_probability)))
    return s, log_s, upper, conditional


@lru_cache(maxsize=None)
def per_term_events(engine, model):
    if engine == "MIMDRAM_TEMPLATE":
        return tuple([232] + [298]*(N-1) if model == "MAJ_ONLY_COMMON_P"
                     else [663] + [840]*(N-1))
    if engine == "C2M_J1001_ILLUSTRATIVE":
        # Audited Algorithm 2 host virtual schedule, not a DRAM command trace.
        audit = audit_c2m_virtual_counter(terms=N, matrix_rows=M)
        assert audit["summary"]["virtual_calls_total"] == 1001
        updates = [x["virtual_calls_this_term"] for x in audit["term_prefixes"]]
        events_per_update = 17 if model == "MAJ_ONLY_COMMON_P" else 42
        return tuple(j*events_per_update for j in updates)
    raise ValueError(engine)


def checkpoint_stats(engine, model, p, g, t, length):
    counts = per_term_events(engine, model)
    segments = [sum(counts[k:k+length]) for k in range(0, N, length)]
    qs = [q_exposure(p, u) for u in segments]
    values = [binomial_stats(g+2*t, t, q) for q in qs]
    groups = M//g
    log_job = groups*math.fsum(x[1] for x in values)
    job_s = math.exp(log_job)
    worst = max(range(len(qs)), key=lambda j: qs[j])
    return {
        "engine": engine,
        "model": model,
        "p": p,
        "M": M,
        "N": N,
        "data_outputs_per_group": g,
        "scheme": SCHEMES[t],
        "t": t,
        "checksum_symbols": 2*t,
        "symbols_per_codeword": g+2*t,
        "terms_per_checkpoint": length,
        "checkpoint_count": len(segments),
        "group_count": groups,
        "max_interval_event_count": max(segments),
        "q_max": qs[worst],
        "min_checkpoint_success": values[worst][0],
        "max_checkpoint_beyond_radius": values[worst][2],
        "conditional_success_given_any_symbol_error_at_worst_checkpoint": values[worst][3],
        "whole_job_no_radius_exceedance": job_s,
        "whole_job_radius_exceedance": -math.expm1(log_job),
        "whole_job_log_success": log_job,
        "schedule_status": ("SOURCE_TEMPLATE_DERIVED"
                            if engine == "MIMDRAM_TEMPLATE" else
                            "VIRTUAL_IARM_COUNT_NOT_PHYSICAL_TRACE"),
        "code_status": "IDEAL_MDS_EQUAL_DATA_CHECK_EXPOSURE",
        "result_type": "ANALYTICAL_EXPOSURE_ONLY_NOT_FUNCTIONAL_SDC",
    }


def invert_q(n, t, success):
    lo, hi = 0.0, 1.0
    target_log = math.log(success)
    for _ in range(90):
        mid = (lo+hi)/2
        if binomial_stats(n, t, mid)[1] >= target_log:
            lo = mid
        else:
            hi = mid
    return lo


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def validate():
    assert sum(per_term_events(ENGINES[0], MODELS[0])) == 19006
    assert sum(per_term_events(ENGINES[0], MODELS[1])) == 53583
    assert sum(per_term_events(ENGINES[1], MODELS[0])) == 17017
    assert sum(per_term_events(ENGINES[1], MODELS[1])) == 42042
    assert q_exposure(0, 100000) == 0
    assert q_exposure(1, 3) == 1
    for n in (10, 12, 14, 16, 22, 24, 38, 40):
        for t in range(1, min(4, n)+1):
            prev = 1.0
            for q in (0, 1e-7, .001, .01, .1, .5, .9, 1):
                s, log_s, upper, conditional = binomial_stats(n, t, q)
                direct = sum(math.comb(n, j)*q**j*(1-q)**(n-j)
                             for j in range(t+1))
                assert math.isclose(s, direct, rel_tol=3e-13, abs_tol=3e-15)
                assert math.isclose(s+upper, 1, abs_tol=5e-14)
                assert s <= prev+1e-14
                prev = s
                if q == 0:
                    assert conditional is None
                else:
                    assert 0 <= conditional <= 1
    for engine in ENGINES:
        for model in MODELS:
            zero = checkpoint_stats(engine, model, 0, 8, 4, 6)
            assert zero["whole_job_no_radius_exceedance"] == 1
            assert zero["conditional_success_given_any_symbol_error_at_worst_checkpoint"] is None
    # Known example from the prior discussion, evaluated independently here.
    assert math.isclose(binomial_stats(14, 3, .05)[0], .9958267615530118,
                        rel_tol=1e-10)
    for t in (1, 2, 3, 4):
        q = invert_q(8+2*t, t, .999)
        assert math.isclose(binomial_stats(8+2*t, t, q)[0], .999,
                            abs_tol=1e-13)
    return {"status": "PASS", "scope": "analytical_arithmetic_only",
            "checks": ["source_template_totals", "zero_probability",
                       "CDF_vs_direct_sum", "CDF_and_tail_partition",
                       "monotonic_CDF", "undefined_zero_error_conditional",
                       "known_example", "inverse_CDF_roundtrip"],
            "does_not_validate": ["native_C2M_J1001", "native_simulator",
                                  "physical_BER_transfer", "fault_propagation",
                                  "decoder_or_SDC", "checksum_precision"]}


def generate(out):
    out.mkdir(parents=True, exist_ok=True)
    validation = validate()
    raw = []
    for engine in ENGINES:
        for model in MODELS:
            events = sum(per_term_events(engine, model))
            for p in P_CHECKS:
                q = q_exposure(p, events)
                log_clean = events*M*math.log1p(-p)
                raw.append({"engine": engine, "model": model, "p": p,
                            "events_per_output": events,
                            "q_output_exposure": q,
                            "expected_affected_outputs": M*q,
                            "whole_vector_any_fault_exposure": -math.expm1(log_clean),
                            "whole_vector_zero_fault_probability": math.exp(log_clean),
                            "whole_vector_log_zero_fault_probability": log_clean,
                            "result_type": "EXPOSURE_PROXY_NOT_MEASURED_OUTPUT_FAILURE"})
    checkpoints = [checkpoint_stats(engine, model, P_PRIMARY, g, t, length)
                   for engine in ENGINES for model in MODELS
                   for g in (4, 8, 16, 32) for t in (1, 2, 3, 4)
                   if g != 4 or t in (3, 4)
                   for length in CHECKPOINT_LENGTHS]
    cadence = []
    for engine in ENGINES:
        for model in MODELS:
            for g in (4, 8):
                for t in (3, 4):
                    for target in (.99, .999, .9999):
                        rows = [checkpoint_stats(engine, model, P_PRIMARY, g, t, length)
                                for length in range(1, N+1)]
                        passing = [row for row in rows
                                   if row["whole_job_log_success"] >= math.log(target)]
                        best = max(passing, key=lambda row: row["terms_per_checkpoint"]) if passing else None
                        cadence.append({"engine": engine, "model": model, "p": P_PRIMARY,
                                        "scheme": SCHEMES[t], "g": g, "r": 2*t,
                                        "whole_job_target": target,
                                        "max_passing_terms_per_checkpoint":
                                            best["terms_per_checkpoint"] if best else None,
                                        "best_passing_job_success":
                                            best["whole_job_no_radius_exceedance"] if best else None,
                                        "no_feasible_whole_term_interval": best is None,
                                        "schedule_status": rows[0]["schedule_status"]})
    budgets = []
    for g in (8, 16, 32):
        for t in (1, 2, 3, 4):
            for target in (.99, .999, .9999):
                q = invert_q(g+2*t, t, target)
                budget = math.log1p(-q)/math.log1p(-P_PRIMARY)
                budgets.append({"g": g, "scheme": SCHEMES[t], "r": 2*t,
                                "per_checkpoint_target": target,
                                "q_max": q, "p": P_PRIMARY,
                                "event_budget_real": budget,
                                "event_budget_integer_floor": math.floor(budget),
                                "assumption": "INDEPENDENT_EQUAL_SYMBOL_EXPOSURE_IDEAL_MDS"})
    write_csv(out/"raw_exposure.csv", raw)
    write_csv(out/"checkpoint_predictions.csv", checkpoints)
    write_csv(out/"whole_job_cadence_search.csv", cadence)
    write_csv(out/"per_checkpoint_budgets.csv", budgets)
    result = {
        "primary_p": P_PRIMARY, "M": M, "N": N,
        "result_type": "ANALYTICAL_MODEL_NOT_FUNCTIONAL_EXPERIMENT",
        "assumptions": [
            "Independent faults at each declared per-bitline event.",
            "Every fault survives as a corrupt output symbol; q is exposure proxy.",
            "Independent output symbols; no shared input/control/correlated faults.",
            "Data and checksum symbols have identical event exposure.",
            "Ideal systematic MDS code with r=2t; correct all <=t symbol errors.",
            "Every successful checkpoint restores all relevant state to clean.",
            "No decoder/verifier/writeback faults, retry, or hidden-state overhead.",
            "P(E>t) is radius exceedance, not an SDC prediction.",
        ],
        "definitions": {
            "MAJ_ONLY_COMMON_P": "p assigned only to true MAJ sensing events; copy/MOV excluded.",
            "ALL_ROWOPS_COMMON_P": "p assigned to every counted AAP/AP macro result per bitline; not every ACT/PRE.",
            "C2M_J1001": "Algorithm 2 virtual IARM count audited by c2m_virtual_count.py; physical lowering unvalidated.",
            "C2M_checkpoint_schedule": "Windows of uninterrupted virtual IARM schedule; excludes normalization/carry flush cost and any schedule changes from checkpoint resetting.",
            "conditional_success": "P(1<=E<=t | E>=1), where E includes data and checksum symbols.",
            "whole_job_success": "Probability no codeword ever exceeds correction radius; ideal clean checkpoint state, no retry.",
        },
        "validation": validation,
        "primary_raw_rows": [row for row in raw if row["p"] == P_PRIMARY],
        "g8_TEC_QEC_key_checkpoints": [row for row in checkpoints
            if row["data_outputs_per_group"] == 8 and row["t"] in (3,4)
            and row["terms_per_checkpoint"] in (1,2,4,6,8,64)],
        "g4_g8_TEC_QEC_cadence": cadence,
        "generated_csv_rows": {"raw_exposure.csv": len(raw),
                               "checkpoint_predictions.csv": len(checkpoints),
                               "whole_job_cadence_search.csv": len(cadence),
                               "per_checkpoint_budgets.csv": len(budgets)},
    }
    (out/"analysis_results.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    (out/"validation.json").write_text(json.dumps(validation, indent=2)+"\n", encoding="utf-8")
    print("Analytical arithmetic checks: PASS (not native/functional validation)")
    for row in result["primary_raw_rows"]:
        print(row["engine"], row["model"], "U=", row["events_per_output"],
              "q=", format(row["q_output_exposure"], ".9g"),
              "E[outputs]=", format(row["expected_affected_outputs"], ".9g"))
    for row in cadence:
        if row["whole_job_target"] == .999:
            print("99.9% whole job:", row["engine"], row["model"], "g=", row["g"], row["scheme"],
                  "max L=", row["max_passing_terms_per_checkpoint"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    generate(args.output_dir)
