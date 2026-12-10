#!/usr/bin/env python3
"""Join completed full-top PPA and independent cycle validation without reruns.

The selection keeps the original 2 ns constraint. A negative WNS is a failed
timing candidate; a slower clock inferred from that WNS never qualifies it.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
FETCH = ("LOCAL4", "LOCAL2", "POOL16", "POOL8", "POOL4")
WORKLOADS = ("functional", "single_full", "stream_full", "single_tail", "stream_tail",
             "single_corrected", "single_due")
COMMON_SOURCES = ("rtl/sec60_top.sv", "rtl/sec60_bank.sv", "rtl/sec60_corrector.sv",
                  "generated/sec60_coeffs.vh", "coefficients.json")
BASELINE = ("LOCAL4", 2, 0, 0)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    require(path.is_file(), f"Missing required receipt: {path}")
    return json.loads(path.read_text())


def mapping_number(value) -> int:
    if value in (0, "sequential"):
        return 0
    if value in (1, "factored"):
        return 1
    raise ValueError(f"Unknown mapping: {value!r}")


def key(row: dict) -> tuple:
    return row["config"], int(row["slots"]), mapping_number(row["mapping"]), int(row["factoring"])


def expected_synthesis_keys() -> set[tuple]:
    return ({(name, slots, 1, 1) for name in FETCH for slots in (1, 2)}
            | {("LOCAL2", slots, 1, 0) for slots in (1, 2)} | {BASELINE})


def expected_mapping_keys() -> set[tuple]:
    return {("LOCAL4", 2, 1, 0), ("LOCAL4", 2, 0, 1), ("LOCAL2", 2, 0, 0),
            ("LOCAL2", 2, 0, 1), ("POOL16", 2, 0, 1)}


def validate_full_top_row(row: dict, reference_ports=None):
    row_key = key(row)
    require(row.get("status") == "DONE", f"Synthesis did not complete: {row_key}")
    require(row.get("output_words_per_cycle") == 8 and row.get("output_payload_bits") == 256,
            f"Common 8-word output boundary violated: {row_key}")
    require(row.get("raw_snapshot_bits") == row["slots"] * 2048,
            f"Snapshot capacity differs from the common slot boundary: {row_key}")
    require(row.get("raw_data_bits") == row["slots"] * 1920
            and row.get("raw_check_bits") == row["slots"] * 128,
            f"DATA/CHECK storage boundary differs: {row_key}")
    areas = [float(row[name]) for name in ("total_area_liberty_units", "combinational_area_liberty_units",
                                           "sequential_area_liberty_units")]
    require(all(math.isfinite(value) and value > 0 for value in areas)
            and abs(areas[0] - areas[1] - areas[2]) < 0.001,
            f"Invalid complete-top area accounting: {row_key}")
    ports = row.get("top_ports")
    require(bool(ports), f"Missing full-top port audit: {row_key}")
    require(reference_ports is None or ports == reference_ports,
            f"Full-top port boundaries differ: {row_key}")
    require(isinstance(row.get("timing_met"), bool), f"Missing timing verdict: {row_key}")
    wns = float(row["wns_ns"])
    require(math.isfinite(wns) and row["timing_met"] == (wns >= 0),
            f"WNS/timing verdict mismatch: {row_key}")
    require(not row.get("residual_mul") and not row.get("residual_div")
            and not row.get("residual_internal_cells"), f"Unmapped arithmetic remains: {row_key}")
    return ports


def validate_receipts(output: Path, simulation: dict, synthesis: dict) -> tuple[dict, dict, dict]:
    require(simulation.get("status") == "PASS", "Simulation matrix is not PASS")
    require(synthesis.get("status") == "DONE", "Synthesis matrix is not DONE")
    require(synthesis.get("matrix") == "full", "A full synthesis matrix is required")
    require(not simulation.get("source_drift_after_run"), "Simulation source drift was reported")
    require(not synthesis.get("source_changed_since_staging"), "Synthesis source drift was reported")
    require(simulation.get("expected_runs") == 280 and simulation.get("actual_runs") == 280,
            "Simulation receipt must certify 280 expected and actual runs")
    expected_sim = {(name, slots, mapping, factoring, workload)
                    for name in FETCH for slots in (1, 2) for mapping in (0, 1)
                    for factoring in (0, 1) for workload in WORKLOADS}
    sim_rows = simulation.get("runs", [])
    require(len(sim_rows) == 280, f"Expected 280 simulation runs, found {len(sim_rows)}")
    sim_index = {}
    for row in sim_rows:
        row_key = (*key(row), row["workload"])
        require(row_key not in sim_index, f"Duplicate simulation configuration: {row_key}")
        require(row.get("status") == "PASS", f"Simulation did not pass: {row_key}")
        expected_groups = 471 if row["workload"] == "functional" else 24 if row["workload"].startswith("stream_") else 1
        require(row.get("groups") == expected_groups, f"Incomplete group count: {row_key}")
        require("acceptance_ii_max" in row and "snapshot_to_first_handshake" in row,
                f"Required latency/maximum-interval telemetry is absent: {row_key}")
        sim_index[row_key] = row
    require(set(sim_index) == expected_sim, "Simulation matrix configuration set differs from the required 280")

    syn_rows = synthesis.get("runs", [])
    require(len(syn_rows) == 13, f"Expected 13 synthesis configurations, found {len(syn_rows)}")
    syn_index = {}
    reference_ports = None
    for row in syn_rows:
        row_key = key(row)
        require(row_key not in syn_index, f"Duplicate synthesis configuration: {row_key}")
        reference_ports = validate_full_top_row(row, reference_ports)
        syn_index[row_key] = row
    require(set(syn_index) == expected_synthesis_keys(), "Synthesis configuration set differs from the required 13")
    require(float(synthesis["constraints"]["period_ns"]) == 2.0,
            "Selection requires the original common 2 ns clock constraint")
    require(simulation["base_commit"] == synthesis["base_commit"], "Simulation/synthesis base commits differ")
    common = {}
    sim_snapshot = output / "simulation" / simulation.get("source_snapshot", "source_snapshot")
    syn_snapshot = output / "synthesis/staged_source"
    for name in COMMON_SOURCES:
        a = simulation.get("source_sha256", {}).get(name)
        b = synthesis.get("source_sha256", {}).get(name)
        require(bool(a) and a == b, f"Simulation/synthesis source hashes differ: {name}")
        require((sim_snapshot / name).is_file() and digest(sim_snapshot / name) == a,
                f"Simulation source snapshot is missing or changed: {name}")
        require((syn_snapshot / name).is_file() and digest(syn_snapshot / name) == a,
                f"Synthesis source snapshot is missing or changed: {name}")
        common[name] = a
    return sim_index, syn_index, common


def validate_mapping_receipt(output: Path, synthesis: dict, supplement: dict,
                             syn_index: dict, common: dict) -> dict:
    require(supplement.get("status") == "DONE", "Required mapping-isolation matrix is not DONE")
    require(supplement.get("matrix") == "mapping", "Mapping-isolation matrix tag is missing")
    require(not supplement.get("source_changed_since_staging"), "Mapping-isolation source drift was reported")
    for field in ("base_commit", "constraints", "toolchain", "source_sha256"):
        require(supplement.get(field) == synthesis.get(field),
                f"Base and mapping-isolation matrices differ in {field}")
    for name, expected in common.items():
        path = output / "synthesis_mapping/staged_source" / name
        require(path.is_file() and digest(path) == expected,
                f"Mapping-isolation source snapshot is missing or changed: {name}")
    rows = supplement.get("runs", [])
    require(len(rows) == 5, f"Expected exactly 5 mapping-isolation runs, found {len(rows)}")
    reference_ports = next(iter(syn_index.values()))["top_ports"]
    added = {}
    for row in rows:
        row_key = key(row)
        require(row_key not in syn_index and row_key not in added,
                f"Duplicate mapping-isolation configuration: {row_key}")
        validate_full_top_row(row, reference_ports)
        added[row_key] = row
    require(set(added) == expected_mapping_keys(), "Mapping-isolation configuration set differs from the required 5")
    merged = {**syn_index, **added}
    require(len(merged) == 18, "Exactly 18 full-top PPA configurations are required")
    return merged


def unit_receipt(path: Path, common: dict) -> dict:
    receipt = load(path)
    require(receipt.get("status") == "PASS", f"Unit validation did not pass: {path}")
    require(receipt.get("source_unchanged", True), f"Unit source drift was reported: {path}")
    for name, value in receipt.get("source_sha256", {}).items():
        if name in common:
            require(value == common[name], f"Unit/common source mismatch: {path}: {name}")
    return receipt


def mapped_evidence(output: Path, rows: list[dict], simulation: dict) -> dict | None:
    path = output / "mapped_validation/summary.json"
    if not path.is_file():
        return None
    receipt = load(path)
    config = "LOCAL4_slots2_mapping1_factoring1"
    require(receipt.get("status") == "PASS" and receipt.get("config") == config
            and not receipt.get("source_drift"), "Optional mapped functional validation did not pass")
    require(receipt.get("total_groups") == 495, "Mapped functional proof has incomplete groups")
    unit = next(row for row in rows if row["name"] == config)
    require(receipt.get("mapped_cells") == unit["cells"], "Mapped proof cell count differs from PPA")
    require(sum(receipt.get("mapped_sequential_cell_counts", {}).values()) == unit["flops"],
            "Mapped proof sequential cell count differs from PPA")
    inputs = receipt.get("input_sha256", {})

    def expected(suffix: str) -> str:
        values = [value for name, value in inputs.items() if name.endswith(suffix)]
        require(len(values) == 1, f"Mapped proof input digest is missing or ambiguous: {suffix}")
        return values[0]

    for name in ("mapped.json", "mapped.v", "metrics.json"):
        relative = f"synthesis/{config}/{name}"
        require(digest(output / relative) == expected(relative), f"Mapped proof source differs: {name}")
    for name in ("verification/tb_sec60.sv", "verification/reference.py", "verification/generate_vectors.py"):
        require(expected("simulation/source_snapshot/" + name) == simulation["source_sha256"][name],
                f"Mapped proof does not use the completed independent fixture/TB: {name}")
    work = {row["workload"]: row for row in receipt.get("workloads", [])}
    require(set(work) == {"functional", "stream_full"}, "Mapped proof workload set is incomplete")
    equality = {}
    for name, groups in (("functional", 471), ("stream_full", 24)):
        row = work[name]
        mapped_csv = output / "mapped_validation" / f"{name}_cycles.csv"
        rtl_csv = output / "simulation/factored_LOCAL4_slots2_factoring1" / f"{name}_cycles.csv"
        require(row.get("status") == "PASS" and row.get("groups") == groups,
                f"Mapped proof workload did not complete: {name}")
        require(digest(mapped_csv) == row["metrics_sha256"] == digest(rtl_csv),
                f"Mapped/RTL cycle CSVs differ: {name}")
        equality[name] = True
    async_pass = receipt.get("async_cell_models_smoke") == "PASS" or (
        receipt.get("async_cell_model_smoke") == "PASS"
        and receipt.get("async_preset_cell_model_smoke") == "PASS")
    require(async_pass, "Mapped asynchronous reset/preset model smoke did not pass")
    evidence = {"status": "PASS", "config": config, "scope": "one mapped candidate, zero-delay functional simulation; no SDF or physical timing claim",
                "groups": 495, "functional_groups": 471, "stream_groups": 24,
                "mapped_cells": unit["cells"], "flops": unit["flops"],
                "functional_read_conflicts": work["functional"]["read_conflicts"],
                "mapped_vs_rtl_cycle_csv_byte_equal": equality,
                "asynchronous_reset_preset_cell_models": "PASS",
                "receipt": "mapped_validation/summary.json", "receipt_sha256": digest(path)}
    audit_path = output / "mapped_validation/postrun_hash_audit.json"
    if audit_path.is_file():
        audit = load(audit_path)
        require(audit.get("status") == "PASS" and audit.get("summary_sha256") == digest(path),
                "Mapped proof postrun hash audit is stale or failed")
        for field in ("input_digest_checks", "artifact_digest_checks", "mapped_vs_final_rtl_cycle_csv_byte_equal"):
            require(bool(audit.get(field)) and all(audit[field].values()), f"Mapped proof postrun audit failed: {field}")
        evidence["postrun_hash_audit"] = "mapped_validation/postrun_hash_audit.json"
        evidence["postrun_hash_audit_sha256"] = digest(audit_path)
    return evidence


def previous_cycle_evidence(output: Path, simulation: dict, common: dict) -> dict | None:
    path = output / "simulation/pipeline_equivalence_to_previous.json"
    if not path.is_file():
        return None
    audit = load(path)
    require(audit.get("status") == "PASS" and audit.get("all_cycle_csv_byte_equal")
            and audit.get("compared_csv_files") == 280 and audit.get("checked_output_groups") == 20920
            and not audit.get("differences"), "Previous-implementation cycle comparison did not pass")
    require(audit.get("new_top_sha256") == common["rtl/sec60_top.sv"], "Cycle comparison refers to a different new top")
    previous = (path.parent / audit["previous_run"]).resolve()
    previous_receipt = load(previous / "verification_summary.json")
    require(previous_receipt.get("status") == "PASS"
            and previous_receipt["source_sha256"]["rtl/sec60_top.sv"] == audit["previous_top_sha256"],
            "Cycle comparison previous source provenance differs")
    for row in simulation["runs"]:
        relative = row["log"][:-4] + "_cycles.csv"
        require((output / "simulation" / relative).read_bytes() == (previous / relative).read_bytes(),
                f"Previous/current cycle CSVs differ: {relative}")
    return {"status": "PASS", "scope": "280 fixed simulation cycle CSVs, not formal all-input equivalence",
            "compared_csv_files": 280, "groups": 20920,
            "previous_top_sha256": audit["previous_top_sha256"], "new_top_sha256": audit["new_top_sha256"],
            "receipt": "simulation/pipeline_equivalence_to_previous.json", "receipt_sha256": digest(path)}


def reorder_formal_evidence(output: Path, common: dict, synthesis: dict) -> dict | None:
    path = output / "reorder_equivalence/summary.json"
    if not path.is_file():
        return None
    receipt = load(path)
    require(receipt.get("status") == "PASS", "Optional reorder-window SAT proof is not complete")
    require(receipt.get("current_top_sha256") == common["rtl/sec60_top.sv"]
            and receipt.get("mapping_include_sha256") == common["generated/sec60_coeffs.vh"],
            "Reorder SAT proof uses different top/mapping inputs")
    require(receipt["toolchain"]["tool_binary_sha256"]["yosys"]
            == synthesis["toolchain"]["tool_binary_sha256"]["yosys"], "Reorder SAT proof uses a different Yosys binary")
    directory = path.parent
    for epoch in ("previous", "current"):
        top = (directory / f"sources/{epoch}_top.sv").read_bytes()
        block = (directory / f"sources/{epoch}_read_window.svfrag").read_bytes()
        require(hashlib.sha256(top).hexdigest() == receipt[f"{epoch}_top_sha256"]
                and hashlib.sha256(block).hexdigest() == receipt[f"{epoch}_block_sha256"]
                and top.count(block) == 1, f"Reorder SAT block is not the retained literal {epoch} source")
    require(digest(directory / "sources/sec60_coeffs.vh") == common["generated/sec60_coeffs.vh"],
            "Reorder SAT generated functions changed")
    require(digest(directory / "sources/invoked_prove.py") == receipt["runner_sha256"],
            "Reorder SAT invoked runner changed")
    cases = receipt.get("runs", [])
    require(len(cases) == 4 and {(row["slots"], row["mapping"]) for row in cases}
            == {(1, 0), (1, 1), (2, 0), (2, 1)}, "Reorder SAT configuration set is incomplete")
    for row in cases:
        case = directory / row["directory"]
        require(row.get("status") == "PASS" and row.get("returncode") == 0
                and row.get("raw_store_bits") == row["slots"] * 2048 and row.get("result_bits") == 256,
                "Reorder SAT proof case did not pass the complete data/output domain")
        for name, field in (("miter.sv", "miter_sha256"), ("proof.ys", "script_sha256"), ("proof.log", "log_sha256")):
            require(digest(case / name) == row[field], f"Reorder SAT artifact changed: {case / name}")
        script = (case / "proof.ys").read_text()
        log = (case / "proof.log").read_text()
        require("-prove ok 1" in script and "-set-def-inputs" in script
                and "-set read_beat" not in script and "SAT proof finished - no model found: SUCCESS!" in log,
                "Reorder SAT proof does not cover the recorded all-beat domain")
        require(("-set read_slot 0" in script) == (row["slots"] == 1), "Reorder SAT legal-slot domain differs")
    evidence = {"status": "PASS", "scope": "Only combinational read_window equivalence; not the decoder FSM, handshakes, sequential equivalence, or physical timing",
                "cases": 4, "slots": [1, 2], "mappings": [0, 1], "output_bits": 256,
                "raw_store_bits": [2048, 4096], "read_beats": "all 0..7", "legal_slots": "0 for one slot; 0/1 for two slots",
                "previous_top_sha256": receipt["previous_top_sha256"], "current_top_sha256": receipt["current_top_sha256"],
                "previous_block_sha256": receipt["previous_block_sha256"], "current_block_sha256": receipt["current_block_sha256"],
                "receipt": "reorder_equivalence/summary.json", "receipt_sha256": digest(path)}
    negative_path = output / "reorder_negative_control/expected_failure.json"
    if negative_path.is_file():
        negative = load(negative_path)
        negative_summary = load(negative_path.parent / "summary.json")
        negative_log = (negative_path.parent / "slots1_mapping0/proof.log").read_text()
        require(negative.get("status") == "PASS" and negative.get("sat_rejected_known_inequivalence")
                and negative_summary.get("status") == "FAILED" and "proof did fail" in negative_log,
                "Reorder SAT one-bit negative control did not reject inequivalence")
        mutated = (negative_path.parent / "sources/current_top.sv").read_bytes()
        fixed = mutated.replace(b"assign read_window=slot_windows[read_slot] ^ 256'd1;",
                                b"assign read_window=slot_windows[read_slot];", 1)
        require(hashlib.sha256(fixed).hexdigest() == common["rtl/sec60_top.sv"],
                "Reorder SAT negative control has changes beyond the staged one-bit flip")
        evidence["one_bit_negative_control"] = {"status": "PASS", "expected": "SAT rejects equivalence",
                                               "receipt": "reorder_negative_control/expected_failure.json",
                                               "receipt_sha256": digest(negative_path)}
    return evidence


def make_rows(simulation: dict, sim_index: dict, syn_index: dict, artifact_dirs: dict) -> list[dict]:
    rows = []
    area_keys = ("total_area_liberty_units", "combinational_area_liberty_units",
                 "sequential_area_liberty_units", "cells", "flops", "latches", "register_bits",
                 "generic_register_bits", "raw_snapshot_bits", "raw_data_bits", "raw_check_bits",
                 "output_payload_bits", "output_words_per_cycle", "checker_fetch_words_per_beat",
                 "wns_ns", "tns_ns", "critical_required_cycle_ns", "timing_met", "constraint_status",
                 "max_transition_violations", "internal_capacitance_limit_violations",
                 "internal_max_load_ff", "internal_max_load_fanout", "mapped_buffer_cells")
    for config_key, syn in sorted(syn_index.items(), key=lambda item: (
            FETCH.index(item[0][0]), item[0][1], item[0][2], item[0][3])):
        row = {"name": syn["name"], "config": config_key[0], "slots": config_key[1],
               "mapping": config_key[2], "mapping_name": "sequential" if config_key[2] == 0 else "factored",
               "factoring": config_key[3], "is_baseline": config_key == BASELINE,
               "clock_constraint_ns": 2.0,
               "artifact_directory": f"{artifact_dirs[config_key]}/{syn['name']}"}
        row.update({name: syn.get(name) for name in area_keys})
        for workload, prefix in (("single_full", "full"), ("single_tail", "tail"),
                                 ("single_corrected", "corrected"), ("single_due", "due")):
            sim = sim_index[(*config_key, workload)]
            for source, field in (("snapshot_to_verdict", "verdict_cycles"),
                                  ("snapshot_to_first_data", "first_available_cycles"),
                                  ("snapshot_to_last_data", "last_available_cycles"),
                                  ("snapshot_to_first_handshake", "first_handshake_cycles"),
                                  ("snapshot_to_last_handshake", "last_handshake_cycles"),
                                  ("input_stalls", "input_stall_cycles"),
                                  ("output_stalls", "output_stall_cycles"),
                                  ("shared_read_conflict_cycles", "shared_read_conflict_cycles")):
                row[f"{prefix}_{field}"] = sim[source]
        for workload, prefix in (("stream_full", "full"), ("stream_tail", "tail")):
            sim = sim_index[(*config_key, workload)]
            for source, field in (("acceptance_ii", "steady_ii_cycles"),
                                  ("acceptance_ii_max", "max_interval_cycles"),
                                  ("acceptance_ii_all_intervals", "all_intervals_mean_ii_cycles"),
                                  ("snapshot_ii", "snapshot_steady_ii_cycles"),
                                  ("snapshot_ii_max", "snapshot_max_interval_cycles"),
                                  ("snapshot_ii_all_intervals", "snapshot_all_intervals_mean_ii_cycles"),
                                  ("snapshot_to_verdict", "stream_mean_verdict_cycles"),
                                  ("snapshot_to_first_data", "stream_mean_first_available_cycles"),
                                  ("snapshot_to_last_data", "stream_mean_last_available_cycles"),
                                  ("snapshot_to_first_handshake", "stream_mean_first_handshake_cycles"),
                                  ("snapshot_to_last_handshake", "stream_mean_last_handshake_cycles"),
                                  ("input_stalls", "stream_input_stall_cycles"),
                                  ("output_stalls", "stream_output_stall_cycles"),
                                  ("shared_read_conflict_cycles", "stream_shared_read_conflict_cycles")):
                row[f"{prefix}_{field}"] = sim[source]
        functional = sim_index[(*config_key, "functional")]
        for source, field in (("groups", "groups"), ("input_stalls", "input_stall_cycles"),
                              ("output_stalls", "output_stall_cycles"),
                              ("shared_read_conflict_cycles", "shared_read_conflict_cycles")):
            row[f"functional_{field}"] = functional[source]
        path = syn.get("paths", {}).get("all_paths") or {}
        row["critical_startpoint"] = path.get("startpoint", "")
        row["critical_endpoint"] = path.get("endpoint", "")
        for side in ("startpoint", "endpoint"):
            description = path.get(side + "_register") or {}
            row["critical_" + side + "_signals"] = ";".join(description.get("q_signal_aliases", []))
        rows.append(row)
    baseline = next(row for row in rows if row["is_baseline"])
    for row in rows:
        row["area_change_percent_vs_baseline"] = 100 * (row["total_area_liberty_units"] / baseline["total_area_liberty_units"] - 1)
        row["area_reduction_percent_vs_baseline"] = -row["area_change_percent_vs_baseline"]
        row["verdict_delta_vs_baseline_cycles"] = row["full_verdict_cycles"] - baseline["full_verdict_cycles"]
        row["cycle_feasible"] = (row["slots"] == 2 and row["full_steady_ii_cycles"] <= 8
                                  and row["full_max_interval_cycles"] <= 8
                                  and row["full_verdict_cycles"] <= baseline["full_verdict_cycles"] + 4)
        row["selection_eligible"] = row["cycle_feasible"] and row["timing_met"] and row["wns_ns"] >= 0
    return rows


def selection(rows: list[dict], common: dict, input_hashes: dict) -> dict:
    baseline = next(row for row in rows if row["is_baseline"])
    cycles = sorted((row for row in rows if row["cycle_feasible"]), key=lambda row: (row["total_area_liberty_units"], row["name"]))
    feasible = [row for row in cycles if row["selection_eligible"]]
    winner = feasible[0] if feasible else None
    provisional = cycles[0] if cycles and winner is None else None
    # Pareto is diagnostic, independently of whether any row meets 2 ns.
    two_slot = [row for row in rows if row["slots"] == 2]
    fields = ("total_area_liberty_units", "full_verdict_cycles", "full_steady_ii_cycles")
    pareto = [row["name"] for row in two_slot if not any(
        all(other[f] <= row[f] for f in fields) and any(other[f] < row[f] for f in fields)
        for other in two_slot if other is not row)]
    return {"execution_status": "DONE", "status": "TIMING_FEASIBLE_CANDIDATE_SELECTED" if winner else "NO_TIMING_FEASIBLE_CANDIDATE",
            "simulation_runs": 280, "synthesis_runs": 18,
            "synthesis_base_runs": 13, "synthesis_mapping_runs": 5,
            "criteria": {"slots": 2, "full_steady_ii_cycles_max": 8, "full_max_interval_cycles_max": 8,
                         "normal_verdict_cycles_max": baseline["full_verdict_cycles"] + 4,
                         "baseline": baseline["name"], "clock_constraint_ns": 2.0,
                         "timing_required": "timing_met=true and WNS>=0 at the unchanged 2 ns constraint",
                         "rank": "minimum complete-top mapped cell area",
                         "ii_window": "final half of 24 groups; maximum interval also required",
                         "model": "L=64; eight products/lane/cycle; checker and MAC share a modeled clock"},
            "baseline": baseline, "winner": winner,
            "provisional_cycle_only_candidate": provisional,
            "provisional_qualification": "cycle criteria only; fails the required 2 ns timing; not a final selection" if provisional else None,
            "cycle_feasible_candidates": [row["name"] for row in cycles],
            "timing_feasible_candidates": [row["name"] for row in feasible],
            "two_slot_area_verdict_ii_pareto": pareto,
            "common_source_sha256": common, "input_receipt_sha256": input_hashes,
            "area_scope": "Nangate45 typical reference-cell Liberty units; complete pre-layout top; not a DRAM PDK area",
            "time_scope": "RTL cycle counts and reference-cell STA at 2 ns; not measured DRAM time"}


def number(value, digits=2) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "PASS" if value else "FAIL"
    if isinstance(value, (int, float)):
        return f"{value:.{digits}f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return str(value)


def table(headers: list[str], values: list[list]) -> str:
    return ("| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n"
            + "".join("| " + " | ".join(number(x) for x in row) + " |\n" for row in values))


def tag(row: dict) -> str:
    return f"{row['config']} S{row['slots']} M{row['mapping']} F{row['factoring']}"


def triple(row: dict, prefix: str) -> str:
    return "/".join(number(row[f"{prefix}_{name}_cycles"]) for name in ("verdict", "first_available", "last_available"))


def handshakes(row: dict, prefix: str) -> str:
    return "/".join(number(row[f"{prefix}_{name}_cycles"]) for name in ("first_handshake", "last_handshake"))


def results_markdown(output: Path, rows: list[dict], chosen: dict, simulation: dict,
                     synthesis: dict, bank: dict, core: dict, unit_paths: dict) -> str:
    winner, provisional, baseline = chosen["winner"], chosen["provisional_cycle_only_candidate"], chosen["baseline"]
    lead = (f"동일 2 ns 제약과 사이클 조건을 모두 만족한 후보 중 **{tag(winner)}**가 전체 디코더 면적이 가장 작다."
            if winner else "**NO_TIMING_FEASIBLE_CANDIDATE.** 2 ns 제약과 사이클 조건을 모두 만족한 최종 선정 후보는 없다.")
    if provisional:
        lead += (f" 사이클 조건만 만족한 최소 면적 후보는 **{tag(provisional)}**로, 전체 면적 {provisional['total_area_liberty_units']:,.3f} "
                 f"(기준 대비 {provisional['area_reduction_percent_vs_baseline']:.2f}% 감소)이며, WNS {provisional['wns_ns']:.6f} ns로 "
                 "타이밍 조건을 충족하지 못한 잠정 비교점이다.")
    lead += f" 2 ns timing PASS는 18개 중 {sum(row['timing_met'] for row in rows)}개다."
    total_groups = sum(row["groups"] for row in simulation["runs"])
    source_link = os.path.relpath(ROOT, output)
    unit_bank_link = os.path.relpath(unit_paths["bank"], output)
    unit_core_link = os.path.relpath(unit_paths["corrector"], output)
    lib = synthesis["toolchain"]["liberty"]
    versions = synthesis["toolchain"]["versions"]
    abc_version = versions.get("abc", "NA").strip().splitlines()[-1]
    resources = synthesis.get("resource_policy", {})
    text = f"""# PIM 60+4 max-8 SEC RTL 결과

{lead}

실행 상태는 **DONE**이다. 독립 정수 기준과 대조한 280개 시뮬레이션, 40개 구성 빌드, {total_groups:,}개 출력 그룹과 전체 디코더 **18개 합성·STA(기본 13개 + 배치 분리 비교 5개)**가 모두 완료되었다. 타이밍 실패는 실행 실패와 구분한다. [선정 조건과 전체 판정](selection.json), [전체 수치 CSV](ppa_latency.csv).

## 공통 조건과 출처

M0은 순차 배치, M1은 제안 배치이며 LOCAL의 F0은 독립 계수 회로, F1은 공통 인수 공유 회로다. POOL에서는 F가 산술 경로를 바꾸지 않으며 표의 F1은 top 매개변수 기록이다. S는 그룹 슬롯 수다. 기준은 **{tag(baseline)}**이다. 모든 행은 동일한 8워드/cycle 출력, 슬롯당 DATA 240 B와 CHECK 16 B, 원본 보관·뱅크 선택·중앙 합산·공유 정정·출력 패치가 포함된 전체 top 경계다.

초기 13개 결과에서 LOCAL4 S2 M0 F0의 면적은 {baseline['total_area_liberty_units']:.3f}, LOCAL4 S2 M1 F1은 {next(row for row in rows if (row['config'],row['slots'],row['mapping'],row['factoring']) == ('LOCAL4',2,1,1))['total_area_liberty_units']:.3f}였다. 제안 배치·인수 공유가 전체 top에서도 최소라고 가정할 수 없어 두 슬롯의 L4 M1F0/M0F1, L2 M0F0/M0F1, POOL16 M0F1 다섯 구성을 같은 소스·도구·라이브러리·제약으로 추가했다. [원래 13개 영수증](synthesis/synthesis_summary.json)은 보존하고 [추가 5개 영수증](synthesis_mapping/synthesis_summary.json)을 별도로 결합했다. 18개 모두 기존 280개 기능·사이클 시뮬레이션의 정확한 배치/슬롯/F 구성과 대응한다.

셀 라이브러리는 Nangate45 ({lib.get('corner', 'typical')}), {lib.get('temperature_c', 25)} °C, {lib.get('voltage_v', 1.1)} V이며 동일한 **2 ns** 클록, 입력/출력 지연 0.1 ns, 입력 전이 0.02 ns, 출력 부하 2 fF를 사용했다. 배선·클록은 ideal이고 배치·배선·추출 기생 성분이 없다. 면적 단위는 해당 Liberty의 참조 셀 면적 단위이며 **DRAM 공정 면적이나 실제 DRAM 클록/ns 측정값이 아니다**. 실패한 설계의 클록을 늦춰 합격으로 바꾸지 않았다.

사용 도구는 {versions.get('yosys', 'NA')}, {abc_version}, OpenSTA {versions.get('opensta', 'NA')}다. 도구 바이너리·라이브러리의 해시와 실행 명령은 두 합성 영수증 및 후보별 로그에 있다. 기본 합성은 단일 스레드 작업 최대 {resources.get('max_workers', 3)}개, 실제 worker {resources.get('workers', 'NA')}개와 CPU affinity를 사용했고 최소 한 논리 CPU를 남겼다. 전체·단계 wall-time 상한은 두지 않았다.

RTL 사이클의 snapshot은 15개 DATA 뱅크와 두 CHECK 입력의 마지막 handshake다. verdict는 판정 레지스터 갱신 시점이다. DATA 가용 시점은 valid가 처음 설정된 시점이고, handshake는 ready/valid 소비 시점으로 별도 기록한다. 정상 단독 그룹과 연속 그룹 평균을 혼합하지 않는다. 지속 II는 24개 그룹의 마지막 절반에서 구하고, 최대 간격도 함께 검사한다. 초기 구간을 포함한 모든 간격 평균은 별도 열이다.

[시뮬레이션 영수증](simulation/verification_summary.json), [합성 영수증](synthesis/synthesis_summary.json), [추가 합성](synthesis_mapping/synthesis_summary.json), [고정 RTL](simulation/source_snapshot/rtl/sec60_top.sv), [합성 입력 사본](synthesis/staged_source/manifest.json), [추가 합성 입력 사본](synthesis_mapping/staged_source/manifest.json), [재현 소스]({source_link}/README.md). 기준 commit: `{simulation['base_commit']}`. top SHA256: `{chosen['common_source_sha256']['rtl/sec60_top.sv']}`. 라이브러리 SHA256: `{lib['sha256']}`. 시뮬레이션과 두 합성의 세 RTL·계수 include·원본 계수 JSON 다섯 해시가 일치하고 세 사본의 실제 파일도 검증했다.

## 전체 디코더 면적과 고정 클록 STA

Δ면적은 {tag(baseline)} 대비 변화율이다. WNS가 음수이면 동일 2 ns에서 실패다. 전이/부하 위반은 클록 WNS와 별개로 표시한다. 세부 critical path와 신호 이름은 후보별 `synthesis/<name>/` 또는 `synthesis_mapping/<name>/`의 `timing.log`, `metrics.json`과 CSV의 `artifact_directory`에 있다.

"""
    text += table(["구성", "전체 면적", "조합", "순차", "셀", "플롭/레지스터 bit", "WNS ns", "Δ면적 %", "전이/부하 위반"],
                  [[tag(row), round(row["total_area_liberty_units"], 3), round(row["combinational_area_liberty_units"], 3),
                    round(row["sequential_area_liberty_units"], 3), row["cells"], f"{row['flops']}/{row['register_bits']}",
                    f"{row['wns_ns']:.6f}", round(row["area_change_percent_vs_baseline"], 2),
                    f"{row.get('max_transition_violations', 'NA')}/{row.get('internal_capacitance_limit_violations', 'NA')}"
                    ] for row in rows])
    text += "\n## 정상 경로와 지속 처리율\n\nV/F/L은 단독 그룹의 snapshot→verdict/첫 DATA 가용/마지막 DATA 가용 사이클이다. H는 첫/마지막 DATA handshake다. full/tail 모두 물리 DATA 60개를 검사하고 tail은 논리 index 0–15만 반환한다.\n\n"
    text += table(["구성", "full V/F/L", "full H", "tail V/F/L", "tail H", "full II/최대", "full 전체간격 평균", "tail II/최대", "tail 전체간격 평균"],
                  [[tag(row), triple(row, "full"), handshakes(row, "full"), triple(row, "tail"), handshakes(row, "tail"),
                    f"{number(row['full_steady_ii_cycles'])}/{number(row['full_max_interval_cycles'])}",
                    row["full_all_intervals_mean_ii_cycles"],
                    f"{number(row['tail_steady_ii_cycles'])}/{number(row['tail_max_interval_cycles'])}",
                    row["tail_all_intervals_mean_ii_cycles"]] for row in rows])
    text += "\n## 정정·DUE와 stall\n\n정정 및 DUE 열은 고정된 단독 fixture의 V/F/L이다. 전체 기능 fixture의 모든 상태·payload는 별도로 대조했다. 입력 stall은 헤더 수용 대기 또는 이미 제시된 입력의 ready 대기 사이클이며, 뱅크 도착을 의도적으로 늦춘 공백과 구분한다. 출력 stall은 valid && !ready다. 공유 포트 충돌은 후보 DATA 읽기가 출력 prefetch를 선점한 사이클이며 이미 제시된 출력 beat를 변경하지 않는다.\n\n"
    text += table(["구성", "정정 V/F/L", "DUE V/F/L", "기능 입력 stall", "기능 출력 stall", "기능 공유 읽기 충돌", "정상 full 입력/출력 stall"],
                  [[tag(row), triple(row, "corrected"), triple(row, "due"), row["functional_input_stall_cycles"],
                    row["functional_output_stall_cycles"], row["functional_shared_read_conflict_cycles"],
                    f"{row['full_stream_input_stall_cycles']}/{row['full_stream_output_stall_cycles']}"
                    ] for row in rows])
    text += f"""
## 검증 범위와 해석

독립 기준은 Python 무한 정밀도 정수와 60개 계수 열의 Fraction 해를 전수 열거한다. RTL의 이진 탐색 순서, Bézout 복원 순서, FSM을 공유하지 않는다. 구성당 471개 기능 fixture에는 모든 60 DATA 및 4 CHECK limb의 단독 오류, signed32 양 극단 교체, 임의의 손상된 물리 64워드, 두 CHECK 축, no-match와 범위 초과 DUE, padding index 16–59 오류, 두 오류의 CHECK 축 alias와 단일 후보 오정정이 포함된다. 랜덤 도착 지연과 backpressure seed는 {simulation['seed']}다. 두 CHECK는 서로 다른 시점에 번갈아 도착하며, 부분 capture reset과 출력 stall 중 reset, 그룹 ID/순서, syndrome/위치/patch, full/tail payload 및 출력 안정성을 검증했다. 이는 결정적 기능 검증이며 오류율·물리 신뢰도 Monte Carlo 결과가 아니다.

뱅크 단위 검증은 {bank.get('total_checked_results', 'NA'):,}개 결과 PASS이며 [영수증]({unit_bank_link})에 극단 입력과 LOCAL2 위상 간격 검사가 있다. 공유 정정기 단위 검증은 {core.get('vectors', 'NA'):,}개 벡터 PASS이며 [영수증]({unit_core_link})에 별도 원시 DATA 응답 지연·응답 stall·reset 검사가 있다. 독립 뱅크/정정기 면적을 전체 top 면적으로 대체하거나 다른 generic 셀 도구의 수치를 합산하지 않았다. 폭 근거는 [뱅크 계수 감사]({source_link}/tools/generate_coefficients.py)와 [정정기 폭 증명]({source_link}/verification/corrector/PROOF.md)에 있다.

선정의 사이클 조건은 `L=64`, lane당 8 products/cycle, MAC과 검사기가 같은 클록이라는 모델에만 적용한다. 슬롯 수와 fetch 폭의 효과를 분리하며, 한 슬롯 결과를 두 슬롯 후보와 같은 저장 비용으로 취급하지 않는다. 실제 DRAM의 읽기 포트·동시성은 확인된 물리 제약이 아니다. 구현은 뱅크 그룹 레지스터와 독립 checker 읽기 경로, 출력/정정 공유 읽기 경로를 합성에 포함한다. 외부 LPDDR I/O와 MAC의 W fetch는 측정 대상 밖이다. DUE는 정정 전 DATA와 상태를 반환하며 최종 시스템의 외부 DUE 정책은 별도 과제다.
"""
    if chosen["two_slot_area_verdict_ii_pareto"]:
        text += "\n두 슬롯의 면적/verdict/II Pareto 후보: " + ", ".join(f"`{name}`" for name in chosen["two_slot_area_verdict_ii_pareto"]) + ". 이 표시는 2 ns 합격을 의미하지 않는다.\n"
    if provisional:
        path = next(row for row in rows if row["name"] == provisional["name"])
        start = path.get("critical_startpoint_signals") or path.get("critical_startpoint")
        end = path.get("critical_endpoint_signals") or path.get("critical_endpoint")
        text += f"\n잠정 최소 면적 후보의 critical path: `{start}` → `{end}`. [STA 상세]({provisional['artifact_directory']}/timing.log).\n"
    audit = output / "synthesis/LOCAL4_slots2_mapping1_factoring1/sta_graph_audit/summary.json"
    if audit.is_file():
        value = load(audit)
        require(value.get("status") == "PASS", "Optional STA netlist graph audit did not pass")
        parent = audit.parent.parent
        require(digest(parent / "mapped.json") == value["mapped_json_sha256"]
                and digest(parent / "sta_mapped.v") == value["sta_netlist_sha256"],
                "STA graph audit source netlists differ from the retained mapped artifacts")
        audited_row = next(row for row in rows if (row["config"], row["slots"], row["mapping"], row["factoring"])
                           == ("LOCAL4", 2, 1, 1))
        require(audited_row["cells"] == value["cells"], "STA graph audit cell count differs from the PPA row")
        audit_link = os.path.relpath(audit, output)
        text += (f"\nSTA 호환용 scalar Verilog 변환은 별도 Yosys 재파싱으로 LOCAL4 S2 M1 F1의 셀 {value['cells']:,}개, "
                 f"셀 pin bit {value['cell_pin_bits']:,}개, top port bit {value['port_bits']:,}개의 정확한 그래프 일치를 확인했다. "
                 f"[변환 감사 영수증]({audit_link}).\n")
    if (output / "OPTIMIZATION_TRIALS.md").is_file():
        text += "\n[별도 최적화 시도와 채택 여부](OPTIMIZATION_TRIALS.md)는 이 18개 구성의 고정 소스·면적·타이밍과 구분한다.\n"
    if chosen.get("base13_report_archive"):
        text += "\n추가 비교 전 [13개 잠정 보고서와 해시](report_base13/README.md)는 내용 그대로 보존했다. 최종 선정 판정에는 이 문서의 18개 구성을 사용한다.\n"
    if chosen.get("report_generator_path"):
        text += f"\n이 집계에 사용한 [보고서 생성 코드 사본]({chosen['report_generator_path']})도 SHA256과 함께 보존했다.\n"
    previous_cycles = chosen.get("additional_evidence", {}).get("previous_implementation_cycles")
    if previous_cycles:
        text += ("\n읽기 MUX 순서 변경 전 구현과 비교한 280개 고정 시뮬레이션의 cycle CSV, 합계 20,920개 그룹은 "
                 "byte 단위로 동일하다. [비교 감사](simulation/pipeline_equivalence_to_previous.json). "
                 "이는 해당 fixture의 출력·stall·사이클 일치이며 모든 입력의 formal equivalence 주장은 아니다.\n")
    formal = chosen.get("additional_evidence", {}).get("reorder_window_formal")
    if formal:
        text += ("\n별도로, 이전 top과 새 top에서 **그대로 추출한 조합 read_window 블록만** Yosys SAT miter로 비교했다. "
                 "슬롯 1/2 × 배치 0/1의 네 구성을 모두 PASS했다. 저장 비트 2,048/4,096개를 임의의 값으로 두고 "
                 "모든 read_beat 0–7 및 합법 read_slot(한 슬롯은 0, 두 슬롯은 0/1)에 대해 256개 출력 bit가 "
                 "항상 같음을 증명했다. 입력 DATA를 샘플링한 검사가 아니다. **전체 decoder FSM, handshake, 순차 동작, "
                 "물리 타이밍의 formal proof는 아니다.** [정확한 추출 소스·블록 해시·명령·네 proof 로그](reorder_equivalence/summary.json).\n")
        if formal.get("one_bit_negative_control"):
            text += ("\ncanonical RTL을 바꾸지 않고 별도 사본의 출력 LSB만 뒤집은 "
                     "[negative control](reorder_negative_control/expected_failure.json)은 SAT가 예상대로 부등가를 검출했다.\n")
        if (output / "reorder_equivalence_initial_encoding/encoding_outcome.json").is_file():
            text += ("\n처음의 비효율적인 guarded-function SAT encoding 실행은 [별도 기록](reorder_equivalence_initial_encoding/encoding_outcome.json)에 보존했다. "
                     "최종 네 proof는 입력·원본 블록을 바꾸지 않고 표준 full constant folding 뒤 수행했다.\n")
    if (output / "unit_evidence_origin.json").is_file():
        text += "\n변경되지 않은 뱅크·정정기 RTL과 계수의 단위 검증 영수증은 [원래 실행과 재사용 출처](unit_evidence_origin.json)에 따라 보존한 결과다. 새 top의 기능·사이클 검증 및 18개 전체 디코더 PPA와 구분한다.\n"
    mapped = chosen.get("additional_evidence", {}).get("mapped_functional")
    if mapped:
        text += (f"\n추가로 **LOCAL4 S2 M1 F1 한 구성**의 매핑 netlist({mapped['mapped_cells']:,}셀, "
                 f"{mapped['flops']:,}플롭)를 zero-delay 셀 모델로 검증했다. 471개 기능 그룹과 24개 정상 연속 그룹, "
                 f"합계 495개 그룹 PASS이며 공유 읽기 충돌 {mapped['functional_read_conflicts']}회도 포함한다. "
                 "두 cycle CSV는 해당 RTL 결과와 byte 단위로 동일하다. 비동기 reset/preset 셀 모델 smoke도 PASS다. "
                 "이는 18개 전체의 매핑 netlist 기능 검증이나 SDF/물리 타이밍 증거로 확장하지 않는다. "
                 "[매핑 기능 검증 영수증](mapped_validation/summary.json).\n")
        if mapped.get("postrun_hash_audit"):
            text += "\n실행 종료 후 입력·산출물 해시 및 mapped/RTL cycle 일치 [별도 감사](mapped_validation/postrun_hash_audit.json)도 PASS다.\n"
    return text


def preserve_base13_report(output: Path, previous: dict, input_hashes: dict) -> None:
    require(previous.get("synthesis_runs") == 13, "Existing report has an incompatible configuration scope")
    require(all(input_hashes.get(name) == value for name, value in previous.get("input_receipt_sha256", {}).items()),
            "Original 13-row report receipts changed; refusing to replace its evidence")
    archive = output / "report_base13"
    archive.mkdir(exist_ok=True)
    file_hashes = {}
    for name in ("RESULTS.md", "selection.json", "ppa_latency.csv"):
        source, target = output / name, archive / name
        require(source.is_file(), f"Missing original report artifact: {source}")
        if target.exists():
            require(digest(target) == digest(source), f"Existing 13-row report archive differs: {target}")
        else:
            shutil.copy2(source, target)
        file_hashes[name] = digest(target)
    (archive / "receipt_manifest.json").write_text(json.dumps({
        "scope": "Original 13-row report before required 5-row mapping isolation; superseded, retained unchanged",
        "artifact_sha256": file_hashes,
        "input_receipt_sha256": previous["input_receipt_sha256"]}, indent=2) + "\n")
    (archive / "README.md").write_text(
        "# 기본 13개 잠정 보고서 보존\n\n"
        "원래 보고서 세 파일을 내용 그대로 보존했다. 본문의 상대 링크는 당시 상위 실행 루트를 기준으로 한다. "
        "최종 18개 결과는 [상위 RESULTS](../RESULTS.md)를 읽는다. "
        "기본 합성 영수증은 [보존된 13개](../synthesis/synthesis_summary.json), "
        "추가 비교는 [5개](../synthesis_mapping/synthesis_summary.json)다.\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="existing run containing simulation/, synthesis/ (13), and synthesis_mapping/ (5)")
    parser.add_argument("--bank-summary", type=Path)
    parser.add_argument("--corrector-summary", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    preferred_core = output / "corrector_with_provenance/summary.json"
    if not preferred_core.is_file():
        preferred_core = output / "corrector/summary.json"
    paths = {"simulation": output / "simulation/verification_summary.json",
             "synthesis": output / "synthesis/synthesis_summary.json",
             "synthesis_mapping": output / "synthesis_mapping/synthesis_summary.json",
             "bank": args.bank_summary.resolve() if args.bank_summary else output / "bank/summary.json",
             "corrector": args.corrector_summary.resolve() if args.corrector_summary else preferred_core}
    try:
        simulation, synthesis = load(paths["simulation"]), load(paths["synthesis"])
        sim_index, syn_index, common = validate_receipts(output, simulation, synthesis)
        artifact_dirs = {row_key: "synthesis" for row_key in syn_index}
        supplement = load(paths["synthesis_mapping"])
        syn_index = validate_mapping_receipt(output, synthesis, supplement, syn_index, common)
        artifact_dirs.update({row_key: "synthesis_mapping" for row_key in expected_mapping_keys()})
        bank, core = unit_receipt(paths["bank"], common), unit_receipt(paths["corrector"], common)
        input_hashes = {name: digest(path) for name, path in paths.items()}
        previous = None
        if (output / "selection.json").exists():
            previous = load(output / "selection.json")
            if previous.get("synthesis_runs") != 13:
                require(previous.get("input_receipt_sha256") == input_hashes,
                        "Existing report uses different receipts; preserve it and use a new combined run")
        rows = make_rows(simulation, sim_index, syn_index, artifact_dirs)
        chosen = selection(rows, common, input_hashes)
        chosen["input_receipt_paths"] = {name: os.path.relpath(path, output) for name, path in paths.items()}
        chosen["report_generator_sha256"] = digest(Path(__file__))
        chosen["report_generator_path"] = f"report_sources/{chosen['report_generator_sha256']}.py"
        mapped = mapped_evidence(output, rows, simulation)
        if mapped:
            chosen["additional_evidence"] = {"mapped_functional": mapped}
        previous_cycles = previous_cycle_evidence(output, simulation, common)
        if previous_cycles:
            chosen.setdefault("additional_evidence", {})["previous_implementation_cycles"] = previous_cycles
        formal = reorder_formal_evidence(output, common, synthesis)
        if formal:
            chosen.setdefault("additional_evidence", {})["reorder_window_formal"] = formal
        if (previous is not None and previous.get("synthesis_runs") == 13) or (output / "report_base13/README.md").is_file():
            chosen["base13_report_archive"] = "report_base13"
        markdown = results_markdown(output, rows, chosen, simulation, synthesis, bank, core, paths)
        if previous is not None and previous.get("synthesis_runs") == 13:
            preserve_base13_report(output, previous, input_hashes)
        report_snapshot = output / chosen["report_generator_path"]
        report_snapshot.parent.mkdir(exist_ok=True)
        if not report_snapshot.exists():
            shutil.copy2(Path(__file__), report_snapshot)
        require(digest(report_snapshot) == chosen["report_generator_sha256"],
                "Report generator changed while preserving its invoked source")
        fields = list(rows[0])
        with (output / "ppa_latency.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        (output / "selection.json").write_text(json.dumps(chosen, indent=2, ensure_ascii=False) + "\n")
        (output / "RESULTS.md").write_text(markdown)
    except (ValueError, KeyError, OSError, TypeError) as error:
        parser.exit(1, f"REPORT_NOT_COMPLETE: {error}\n")
    print(json.dumps({"execution_status": "DONE", "selection_status": chosen["status"],
                      "simulation_runs": 280, "synthesis_runs": 18,
                      "winner": chosen["winner"]["name"] if chosen["winner"] else None,
                      "provisional_cycle_only": chosen["provisional_cycle_only_candidate"]["name"]
                      if chosen["provisional_cycle_only_candidate"] else None}, ensure_ascii=False))


if __name__ == "__main__":
    main()
