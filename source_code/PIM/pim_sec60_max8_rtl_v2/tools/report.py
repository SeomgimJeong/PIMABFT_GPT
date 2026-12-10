#!/usr/bin/env python3
"""Strict v2 campaign join and fixed-2ns selection; never relax a failed clock."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil

from simulate import CONFIGS, KEY_FIELDS, PARAM_DEFAULTS, TOP_PARAMETERS, WORKLOADS, config_key, legacy_configs, load_campaign, normalize_config

ROOT = Path(__file__).resolve().parents[1]
LATENCIES = {"snapshot_to_verdict": "verdict_cycles", "snapshot_to_first_data": "first_available_cycles",
             "snapshot_to_last_data": "last_available_cycles", "snapshot_to_first_handshake": "first_handshake_cycles",
             "snapshot_to_last_handshake": "last_handshake_cycles"}
AREAS = ("total_area_liberty_units", "combinational_area_liberty_units", "sequential_area_liberty_units",
         "cells", "flops", "latches", "register_bits", "generic_register_bits", "raw_snapshot_bits",
         "raw_data_bits", "raw_check_bits", "output_payload_bits", "output_words_per_cycle",
         "checker_fetch_words_per_beat", "wns_ns", "tns_ns", "critical_required_cycle_ns", "timing_met",
         "constraint_status", "max_transition_violations", "internal_capacitance_limit_violations",
         "internal_max_load_ff", "internal_max_load_fanout", "mapped_buffer_cells")


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    require(Path(path).is_file(), f"Missing required receipt: {path}")
    return json.loads(Path(path).read_text())


def normalized_key(row):
    return config_key(normalize_config({field: row[field] for field in KEY_FIELDS}))


def validate(output, campaign, selected, simulation, synthesis):
    require(simulation.get("schema_version") == 2 and simulation.get("status") == "PASS", "v2 simulation matrix is not PASS")
    require(synthesis.get("matrix") == "v2" and synthesis.get("status") == "DONE", "v2 synthesis matrix is not DONE")
    require(not simulation.get("source_snapshot_drift") and not synthesis.get("source_changed_since_staging"), "Source drift was reported")
    expected_configs = {config_key(row): row for row in legacy_configs() + selected}
    require({normalized_key(row) for row in simulation["executed_configs"]} == set(expected_configs), "Simulation configuration set differs from legacy40 + chosen campaign")
    require(set(simulation["workloads"]) == set(WORKLOADS), "All nine verification/performance workloads are required")
    require(simulation.get("stream_groups", 0) >= 64, "Healthy/classification streams must contain at least 64 groups")
    policy = campaign["selection"]
    require(policy["normal_ii_max"] == 8 and policy["normal_verdict_delta_max"] == 4 and policy.get("require_timing")
            and set(policy["allowed_slots"]) <= {2, 3}, "Selection must retain II/max8, LOCAL4+4, and the authorized slot counts")
    expected_runs = len(expected_configs) * len(WORKLOADS)
    require(simulation.get("expected_runs") == simulation.get("actual_runs") == len(simulation["runs"]) == expected_runs,
            "Simulation matrix is incomplete")
    sim_index = {}
    for row in simulation["runs"]:
        cfg = normalized_key(row)
        identity = (*cfg, row["workload"])
        require(identity not in sim_index and cfg in expected_configs and row["workload"] in WORKLOADS,
                f"Unknown or duplicate simulation row: {identity}")
        require(row.get("status") == "PASS", f"Simulation failed: {identity}")
        require(row["fetch_mode"] == CONFIGS[row["config"]], f"Simulation fetch mode differs: {identity}")
        manifest = simulation["vector_manifests"][str(row["mapping"])]
        require(manifest["count"] == 483 and manifest.get("legacy_fixture_count") == 471,
                "The unchanged 471-fixture prefix and twelve near-zero fixtures are required")
        count = 483 if row["workload"] == "functional" else simulation["stream_groups"] if row["workload"].startswith(("stream_", "axis_")) else 1
        require(row["groups"] == count, f"Incomplete group count: {identity}")
        require(row.get("reset_phase_tests") == row["share_tree"] + row["tree_pipe"]
                and row.get("candidate_reset_tests") == row["corr_pipe"], f"Required phase-reset coverage absent: {identity}")
        with (output / "simulation" / row["cycles"]).open() as handle:
            actual_rows = list(csv.DictReader(handle))
        require(len(actual_rows) == count, f"Retained cycle CSV has wrong length: {identity}")
        require(all(all(int(item[field]) == row[field] for field in ("fetch_mode", "slots", "mapping", "factoring", *PARAM_DEFAULTS)) for item in actual_rows),
                f"Retained cycle metadata differs from configuration: {identity}")
        sim_index[identity] = row
    require(set(sim_index) == {(*cfg, workload) for cfg in expected_configs for workload in WORKLOADS}, "Simulation workload Cartesian set is incomplete")

    planned = {config_key(row): row for row in selected}
    require(synthesis.get("expected_runs") == len(synthesis["runs"]) == len(planned), "Chosen PPA campaign is incomplete")
    require(float(synthesis["constraints"]["period_ns"]) == float(campaign["selection"]["clock_constraint_ns"]) == 2.0,
            "The unchanged common 2ns clock constraint is required")
    syn_index, ports = {}, None
    for row in synthesis["runs"]:
        cfg = normalized_key(row)
        require(cfg in planned and cfg not in syn_index and row.get("status") == "DONE", f"Unknown, duplicate, or failed PPA row: {cfg}")
        require(row["fetch_mode"] == CONFIGS[row["config"]], f"PPA fetch mode differs: {cfg}")
        require(row["output_words_per_cycle"] == 8 and row["output_payload_bits"] == 256, "Output width differs")
        require(row["raw_snapshot_bits"] == 2048 * row["slots"] and row["raw_data_bits"] == 1920 * row["slots"]
                and row["raw_check_bits"] == 128 * row["slots"], "Raw storage boundary differs")
        require(row.get("top_ports") and (ports is None or row["top_ports"] == ports), "Top port boundaries differ")
        ports = row["top_ports"]
        wns = float(row["wns_ns"])
        require(math.isfinite(wns) and row["timing_met"] == (wns >= 0), "WNS and timing verdict disagree")
        area, comb, seq = (float(row[name]) for name in AREAS[:3])
        require(all(math.isfinite(x) and x > 0 for x in (area, comb, seq)) and abs(area - comb - seq) < .001, "Area accounting differs")
        require(not row.get("residual_mul") and not row.get("residual_div") and not row.get("residual_internal_cells")
                and row.get("latches") == 0, "Unmapped arithmetic or latches remain")
        require(row["generic_register_bits"] == row["register_bits"], "Generic/mapped register counts differ")
        syn_index[cfg] = row
    require(set(syn_index) == set(planned), "PPA parameter set differs from campaign")
    require(simulation["base_commit"] == synthesis["base_commit"], "Simulation/PPA base commits differ")
    common = synthesis["source_sha256"]
    require({"rtl/sec60_top.sv", "rtl/sec60_bank.sv", "rtl/sec60_row_bank.sv", "rtl/sec60_corrector.sv",
             "rtl/sec60_reduce.sv", "generated/sec60_coeffs.vh", "coefficients.json"} <= set(common), "All v2 RTL/include/coefficient sources are required")
    for name, expected in common.items():
        require(simulation["source_sha256"].get(name) == expected, f"Simulation/PPA source mismatch: {name}")
        require(digest(output / "simulation/source_snapshot" / name) == expected
                and digest(output / "synthesis/staged_source" / name) == expected, f"Retained source snapshot changed: {name}")
    if (output / "FROZEN_RTL.json").is_file():
        require(all(common.get(name) == value for name, value in load(output / "FROZEN_RTL.json").items()), "Frozen source declaration differs")
    return sim_index, syn_index, common


def unit(path, common):
    receipt = load(path)
    require(receipt.get("status") == "PASS", f"Unit evidence is not PASS: {path}")
    require(not receipt.get("source_drift") and receipt.get("source_unchanged", True), f"Unit source drift was reported: {path}")
    if "rtl_sha256" in receipt:
        require(receipt["rtl_sha256"] == common["rtl/sec60_corrector.sv"], "Corrector elaboration source differs")
    for name, value in receipt.get("source_sha256", {}).items():
        candidates = [key for key in common if name == key or name.endswith("/" + key)]
        if candidates:
            require(len(candidates) == 1 and common[candidates[0]] == value, f"Unit source mismatch: {path}: {name}")
    return receipt


def make_rows(selected, sim_index, syn_index):
    rows = []
    for cfg in selected:
        identity = config_key(cfg)
        syn = syn_index[identity]
        row = {**{name: cfg[name] for name in KEY_FIELDS}, "label": cfg.get("label", cfg["name"]),
               "name": syn["name"], "artifact_directory": "synthesis/" + syn["name"], "clock_constraint_ns": 2.0}
        row.update({name: syn.get(name) for name in AREAS})
        for workload, prefix in (("single_full", "full"), ("single_tail", "tail"), ("single_corrected", "corrected"), ("single_due", "due")):
            sim = sim_index[(*identity, workload)]
            row.update({f"{prefix}_{field}": sim[name] for name, field in LATENCIES.items()})
        for workload, prefix in (("stream_full", "full"), ("stream_tail", "tail")):
            sim = sim_index[(*identity, workload)]
            fields = {"acceptance_ii": "steady_ii_cycles", "acceptance_ii_max": "max_interval_cycles",
                "acceptance_ii_all_intervals": "all_intervals_mean_ii_cycles", "snapshot_ii": "snapshot_steady_ii_cycles",
                "snapshot_ii_max": "snapshot_max_interval_cycles", "snapshot_ii_all_intervals": "snapshot_all_intervals_mean_ii_cycles",
                "input_stalls": "stream_input_stall_cycles", "output_stalls": "stream_output_stall_cycles",
                "shared_read_conflict_cycles": "stream_read_conflict_cycles", "candidate_wait_cycles": "stream_candidate_wait_cycles"}
            row.update({f"{prefix}_{field}": sim[name] for name, field in fields.items()})
            row.update({f"{prefix}_stream_mean_{field}": sim[name] for name, field in LATENCIES.items()})
        for workload in ("functional", "axis_stream", "axis_arrival"):
            sim = sim_index[(*identity, workload)]
            row.update({f"{workload}_{name}": sim[name] for name in ("groups", "input_stalls", "output_stalls",
                "shared_read_conflict_cycles", "candidate_wait_cycles", "reset_phase_tests", "candidate_reset_tests")})
        path = syn.get("paths", {}).get("all_paths") or {}
        for side in ("startpoint", "endpoint"):
            row["critical_" + side] = path.get(side, "")
            row["critical_" + side + "_signals"] = ";".join((path.get(side + "_register") or {}).get("q_signal_aliases", []))
        rows.append(row)
    return rows


def classify(rows, campaign):
    policy = campaign["selection"]
    found = [row for row in rows if row["label"] == policy["baseline_label"]]
    require(len(found) == 1, "Selection baseline label is missing or ambiguous")
    baseline = found[0]
    require(baseline["config"] == "LOCAL4" and baseline["slots"] == 2 and baseline["mapping"] == 0 and baseline["factoring"] == 0
            and not any(baseline[name] for name in PARAM_DEFAULTS), "Baseline must be sequential LOCAL4 S2 with all architecture switches zero")
    controls = {config_key(row): row for row in rows if not any(row[name] for name in PARAM_DEFAULTS)}
    for row in rows:
        row["is_baseline"] = row is baseline
        row["area_reduction_percent_vs_baseline"] = 100 * (1 - row["total_area_liberty_units"] / baseline["total_area_liberty_units"])
        row["verdict_delta_vs_baseline_cycles"] = row["full_verdict_cycles"] - baseline["full_verdict_cycles"]
        row["cycle_feasible"] = (row["slots"] in policy["allowed_slots"] and row["full_steady_ii_cycles"] <= policy["normal_ii_max"]
            and row["full_max_interval_cycles"] <= policy["normal_ii_max"] and row["verdict_delta_vs_baseline_cycles"] <= policy["normal_verdict_delta_max"])
        row["electrical_clean"] = row["max_transition_violations"] == row["internal_capacitance_limit_violations"] == 0
        row["selection_eligible"] = row["cycle_feasible"] and row["timing_met"] and row["wns_ns"] >= 0 and (row["electrical_clean"] or not policy.get("require_library_cap_slew", False))
        zero = dict(row); zero.update(PARAM_DEFAULTS)
        matched = controls.get(config_key(zero))
        row["matched_baseline_label"] = matched["label"] if matched else None
        row["matched_baseline_area_liberty_units"] = matched["total_area_liberty_units"] if matched else None
        row["area_reduction_percent_vs_matched_baseline"] = 100 * (1 - row["total_area_liberty_units"] / matched["total_area_liberty_units"]) if matched else None
        row["verdict_delta_vs_matched_baseline_cycles"] = row["full_verdict_cycles"] - matched["full_verdict_cycles"] if matched else None
        row["corrected_delta_vs_matched_baseline_cycles"] = row["corrected_verdict_cycles"] - matched["corrected_verdict_cycles"] if matched else None
    ordered = sorted(rows, key=lambda row: (row["total_area_liberty_units"], row["name"]))
    eligible = [row for row in ordered if row["selection_eligible"]]
    cycles = [row for row in ordered if row["cycle_feasible"]]
    clock_cycle = [row for row in cycles if row["timing_met"]]
    status = "TIMING_FEASIBLE_CANDIDATE_SELECTED" if eligible else "NO_TIMING_FEASIBLE_CANDIDATE" if not clock_cycle else "NO_ELECTRICALLY_FEASIBLE_CANDIDATE"
    return {"execution_status": "DONE", "status": status, "criteria": policy, "baseline": baseline,
        "winner": eligible[0] if eligible else None, "provisional_cycle_only_candidate": cycles[0] if cycles and not eligible else None,
        "cycle_feasible_candidates": [row["name"] for row in cycles], "timing_and_cycle_candidates": [row["name"] for row in clock_cycle],
        "eligible_candidates": [row["name"] for row in eligible], "timing_pass_count": sum(row["timing_met"] for row in rows),
        "electrical_clean_count": sum(row["electrical_clean"] for row in rows)}


def cycle_pair_audit(rows):
    indexed = {config_key(row): row for row in rows}
    results = []
    for row in rows:
        for switch in PARAM_DEFAULTS:
            if not row[switch] or (switch == "share_tree" and row["config"].startswith("POOL")):
                continue
            other = dict(row); other[switch] = 0
            previous = indexed.get(config_key(other))
            if previous is None:
                continue
            expected = {prefix: 0 for prefix in ("full", "tail", "corrected", "due")}
            if switch in ("share_tree", "tree_pipe"):
                expected = {prefix: 1 for prefix in expected}
            elif switch == "shift_error": expected["corrected"] = -2
            elif switch == "corr_pipe": expected["corrected"] = 1
            observed = {prefix: row[f"{prefix}_verdict_cycles"] - previous[f"{prefix}_verdict_cycles"] for prefix in expected}
            results.append({"switch": switch, "baseline": previous["label"], "variant": row["label"],
                "expected_verdict_cycle_delta": expected, "observed_verdict_cycle_delta": observed, "matches_expectation": expected == observed})
    return {"status": "PASS" if all(row["matches_expectation"] for row in results) else "UNEXPECTED_DELTA",
            "scope": "Available otherwise-identical PPA configuration pairs; measured deltas, not a mathematical timing proof", "comparisons": results}


def additional_evidence(output, rows, sim_index, simulation, synthesis):
    indexed = {row['name']: row for row in rows}
    result = {'mapped_functional': [], 'sta_graph_audits': []}
    for directory in sorted(output.glob('mapped_validation*')):
        if not directory.is_dir() or 'failed' in directory.name:
            continue
        receipt_path = directory / 'summary.json'
        receipt = load(receipt_path)
        require(receipt.get('status') == 'PASS' and not receipt.get('source_drift'), f'Mapped proof is incomplete: {directory}')
        require(receipt.get('config') in indexed, 'Mapped proof configuration is absent from the PPA campaign')
        row = indexed[receipt['config']]
        parameters = {'FETCH_MODE': CONFIGS[row['config']], **{parameter: row[name] for name, parameter in TOP_PARAMETERS.items()}}
        require(receipt.get('parameters') == parameters, 'Mapped proof parameter identity differs')
        require(receipt['mapped_cells'] == row['cells'] and sum(receipt['mapped_sequential_cell_counts'].values()) == row['flops'],
                'Mapped proof cell/register counts differ from selected PPA')
        require(receipt['toolchain']['liberty']['sha256'] == synthesis['toolchain']['liberty']['sha256']
                and receipt['toolchain']['tool_binary_sha256']['yosys'] == synthesis['toolchain']['tool_binary_sha256']['yosys'],
                'Mapped functional models use a different library/tool')
        for relative, value in receipt.get('staged_sha256', {}).items():
            require(digest(directory / relative) == value, f'Mapped staged source changed: {relative}')
        inputs = receipt['input_sha256']
        for artifact in ('mapped.json','mapped.v','metrics.json'):
            target = output / row['artifact_directory'] / artifact
            values = [value for name,value in inputs.items() if name.endswith(row['artifact_directory'] + '/' + artifact)]
            require(len(values) == 1 and digest(target) == values[0], f'Mapped input artifact differs: {target}')
        for name in ('tb_sec60.sv','reference.py','generate_vectors.py'):
            require(receipt['staged_sha256']['inputs/' + name] == simulation['source_sha256']['verification/' + name],
                    f'Mapped proof uses another testbench/model: {name}')
        adapter = receipt['testbench_adapter']
        original, adapted = directory/'inputs/tb_sec60.sv', directory/'tb_sec60_mapped.sv'
        require(digest(original) == adapter['original_sha256'] and digest(adapted) == adapter['adapted_sha256']
                and adapter.get('functional_assertions_preserved')
                and original.read_text().count('$fatal') == adapted.read_text().count('$fatal'), 'Mapped assertion/adapter source audit differs')
        require(receipt.get('async_cell_models_smoke') == 'PASS', 'Mapped asynchronous reset/preset cell model smoke failed')
        work = {item['workload']:item for item in receipt.get('workloads',[])}
        require(set(work) == {'functional','stream_full','axis_arrival'}, 'Mapped proof workload set is incomplete')
        for name, count in (('functional',483),('stream_full',simulation['stream_groups']),('axis_arrival',simulation['stream_groups'])):
            item = work[name]
            target = directory/f'{name}_cycles.csv'
            rtl = output/'simulation'/sim_index[(*config_key(row),name)]['cycles']
            require(item.get('status') == 'PASS' and item['groups'] == count
                    and digest(target) == item['metrics_sha256'] == digest(rtl)
                    and item.get('mapped_vs_rtl_cycle_csv_byte_equal'), f'Mapped/RTL cycle proof differs: {name}')
        require(receipt.get('total_groups') == 483+2*simulation['stream_groups'], 'Mapped total group count differs')
        result['mapped_functional'].append({'status':'PASS','label':row['label'],'name':row['name'],
            'scope':'one selected mapped graph; zero-delay functional simulation only, not SDF or physical timing',
            'groups':receipt['total_groups'],'mapped_cells':row['cells'],'flops':row['flops'],
            'workloads':{name:item['groups'] for name,item in work.items()},'cycle_csv_byte_equal':True,
            'functional_assertions_preserved':True,'candidate_wait_coverage':adapter.get('candidate_wait_coverage','NOT_RECORDED'),
            'receipt':os.path.relpath(receipt_path,output),'receipt_sha256':digest(receipt_path)})
    for path in sorted((output/'synthesis').glob('*/sta_graph_audit/summary.json')):
        receipt = load(path)
        require(receipt.get('status') == 'PASS' and receipt.get('config_name') in indexed, 'STA graph audit is incomplete or unknown')
        row = indexed[receipt['config_name']]
        require(receipt.get('top_source_sha256') == synthesis['source_sha256']['rtl/sec60_top.sv']
                and receipt['cells'] == row['cells'], 'STA graph source/cell identity differs')
        parent = path.parent.parent
        for artifact, field in (('mapped.json','mapped_json_sha256'),('sta_mapped.v','sta_netlist_sha256')):
            require(digest(parent/artifact) == receipt[field], f'STA graph input differs: {artifact}')
        require(digest(path.parent/'reimported.json') == receipt['reimported_json_sha256']
                and digest(path.parent/'compare_graphs.py') == receipt['comparator_sha256'], 'STA graph independent audit artifacts changed')
        result['sta_graph_audits'].append({'status':'PASS','label':row['label'],'cells':receipt['cells'],
            'cell_pin_bits':receipt['cell_pin_bits'],'port_bits':receipt['port_bits'],
            'receipt':os.path.relpath(path,output),'receipt_sha256':digest(path)})
    return result


def number(value, places=2):
    if value is None: return "—"
    if isinstance(value, float): return f"{value:.{places}f}".rstrip("0").rstrip(".")
    return str(value)


def table(headers, rows):
    return "| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n" + "".join("| " + " | ".join(number(x) for x in row) + " |\n" for row in rows)


def triple(row, prefix):
    return "/".join(number(row[f"{prefix}_{name}_cycles"]) for name in ("verdict", "first_available", "last_available"))


def handshakes(row, prefix):
    return "/".join(number(row[f"{prefix}_{name}_cycles"]) for name in ("first_handshake", "last_handshake"))


def markdown(output, chosen, rows, simulation, synthesis, units):
    baseline, winner, provisional = chosen["baseline"], chosen["winner"], chosen["provisional_cycle_only_candidate"]
    if winner:
        lead = f"**{winner['label']}**가 지정된 사이클·2 ns 타이밍·전기 제약을 모두 만족한 후보 중 전체 top 면적이 가장 작다."
    else:
        lead = f"**{chosen['status']}**. 최종 선정 후보는 없다."
    if provisional:
        lead += (f" 사이클 조건만 만족한 최소 면적 비교점은 **{provisional['label']}**, {provisional['total_area_liberty_units']:,.3f} Liberty 면적 단위"
                 f"(순차 LOCAL4 S2 기준 대비 {provisional['area_reduction_percent_vs_baseline']:.2f}% 감소), WNS {provisional['wns_ns']:.6f} ns다. 최종 승자로 취급하지 않는다.")
        if provisional.get("matched_baseline_label"):
            lead += (f" 같은 fetch/슬롯/M/F의 스위치0 기준 **{provisional['matched_baseline_label']}** "
                     f"{provisional['matched_baseline_area_liberty_units']:,.3f} 대비 추가 면적 감소는 "
                     f"**{provisional['area_reduction_percent_vs_matched_baseline']:.4f}%**다.")
    total = sum(row["groups"] for row in simulation["runs"])
    source_link = os.path.relpath(ROOT, output)
    lib, versions = synthesis["toolchain"]["liberty"], synthesis["toolchain"]["versions"]
    text = f"""# PIM 60+4 max-8 SEC RTL v2 결과

{lead} 동일 2 ns timing PASS는 {len(rows)}개 중 {chosen['timing_pass_count']}개다.

실행 **DONE**: {len(simulation['executed_configs'])}개 RTL 구성 × 9개 workload = {len(simulation['runs'])}개 시뮬레이션, {total:,}개 출력 그룹, 명시적 campaign의 {len(rows)}개 전체 top 합성·STA가 완료되었다. 기능·실행 완료와 타이밍 합격을 구분한다. [전체 수치 CSV](ppa_latency.csv), [선정 판정](selection.json), [campaign](campaign.json).

## 비교 계약과 출처

동일한 60 DATA + 4 물리 CHECK limb, signed32 입력, 8워드/cycle 출력, full 60개/tail 16개 논리 반환, DUE raw 반환을 유지한다. tail도 활성 padding을 포함한 60개 DATA를 모두 검사한다. 원본 DATA/체크 슬롯, 뱅크 읽기 선택, 로컬 산술, 중앙 합산, 정정기, 출력 patch·ready/valid를 포함한 전체 top 면적이다. 슬롯당 raw 저장은 DATA 240 B + CHECK 16 B다. 슬롯 {chosen['criteria']['allowed_slots']}를 명시적으로 허용하며 실제 추가 저장 비용을 합성 수치에 포함했다.

기준은 **{baseline['label']} = LOCAL4 / 슬롯 2 / 순차 M0 / F0 / 새 스위치 전부 0**이다. M0/M1은 순차/제안 배치, F0/F1은 LOCAL 독립/공통 인수 계수 회로다. 표의 스위치 순서는 **ST/SE/NB/TP/BF/CP/PB** = SHARE_TREE / SHIFT_ERROR / NARROW_BANKS / TREE_PIPE / BANK_FOLD / CORR_PIPE / POOL_BALANCED다. POOL의 F는 top 매개변수 기록이며 LOCAL 계수 인수 공유와 혼동하지 않는다.

ST는 S0/S1 중앙 경로를 공유하고, BF는 LOCAL4 뱅크에서도 두 행을 순서대로 계산한다. POOL ST는 별도 ablation이며 LOCAL 15노드 트리 절감 주장을 그대로 적용하지 않는다. SE는 일치 후보의 오류 복원을 정확한 부호 조정 shift로 바꾸며 기준 정수 모델은 이 연산 순서를 사용하지 않는다. NB는 임의 손상 signed32 입력의 정확한 범위에 근거해 LOCAL 뱅크·중앙 레지스터를 줄인다. TP는 판정 전 syndrome register, CP는 기존 출력 DATA 레지스터를 재사용한 후보 읽기 단계, PB는 POOL batch의 균형 합산이다. 이 스위치들의 실측 지연은 별도로 비교한다.

Nangate45 ({lib['corner']}), {lib['temperature_c']} °C, {lib['voltage_v']} V, 동일 **2 ns**와 입력/출력 지연 0.1 ns, 전이 0.02 ns, 출력 부하 2 fF다. 배선·클록은 ideal이고 배치/배선/기생 추출은 없다. **Liberty 참조 셀 면적과 STA이지 DRAM 공정 면적·실제 DRAM ns 측정이 아니다.** 실패한 클록을 느리게 바꿔 합격시키지 않았다. 도구: {versions['yosys']}, OpenSTA {versions['opensta']}; ABC·바이너리·라이브러리 해시와 명령은 [합성 영수증](synthesis/synthesis_summary.json)에 있다.

[시뮬레이션](simulation/verification_summary.json), [고정 top](simulation/source_snapshot/rtl/sec60_top.sv), [합성 소스 목록](synthesis/staged_source/manifest.json), [생성 코드]({chosen['report_generator_path']}), [재현법]({source_link}/README.md). 기준 commit `{simulation['base_commit']}`, top SHA256 `{chosen['common_source_sha256']['rtl/sec60_top.sv']}`. 모든 RTL/include 및 원본 계수 JSON의 시뮬레이션·합성 해시와 실제 사본 파일을 대조했다.

## 전체 top 면적과 고정 클록 결과

슬롯 수·배치·F·새 스위치를 모두 정확히 일치시켜 기능/사이클과 PPA를 결합했다. WNS와 전이/부하 위반을 별개로 표시한다. 순차/조합 면적, 플롭·총 register bit, 원본 저장 bit, critical path, 상세 stall은 CSV와 후보별 `artifact_directory` 아래에 있다.

"""
    text += table(["label", "fetch/S/M/F", "ST SE NB TP BF CP PB", "전체 면적", "조합", "순차", "FF/bits", "WNS ns", "전이/부하"],
        [[row["label"], f"{row['config']}/{row['slots']}/{row['mapping']}/{row['factoring']}", " ".join(str(row[name]) for name in PARAM_DEFAULTS),
          round(row["total_area_liberty_units"],3), round(row["combinational_area_liberty_units"],3), round(row["sequential_area_liberty_units"],3),
          f"{row['flops']}/{row['register_bits']}", f"{row['wns_ns']:.6f}", f"{row['max_transition_violations']}/{row['internal_capacitance_limit_violations']}"] for row in rows])
    text += "\n## 같은 v2 구조의 matched control\n\n전체 후보를 LOCAL4와 비교한 면적 차이는 fetch 구조 차이를 포함한다. **새 스위치의 추가 효과는 같은 fetch/슬롯/배치/F에서 스위치가 모두 0인 v2 control과 비교한다.** 정확한 control PPA가 없는 M/F 또는 슬롯 3 행에는 추가 효과를 기재하지 않는다. v1 PPA는 RTL 계층·합성 맥락이 다른 이전 결과이므로 v1→v2 전체 차이를 스위치 효과로 합산하지 않는다. 슬롯 3도 주어진 선정 조건에 따라 전체 저장 비용을 지불한 후보로 평가하지만 인과 비교와 구분한다.\n\n"
    text += table(["label", "정확한 v2 control", "추가 면적 감소 %", "정상 verdict Δ", "정정 verdict Δ"],
        [[row['label'],row['matched_baseline_label'],row['area_reduction_percent_vs_matched_baseline'],
          row['verdict_delta_vs_matched_baseline_cycles'],row['corrected_delta_vs_matched_baseline_cycles']]for row in rows])
    text += "\n## 정상 경로·처리율\n\nV/F/L은 단독 그룹 snapshot→verdict/첫 DATA 가용/마지막 DATA 가용 사이클이다. H는 첫/마지막 handshake다. snapshot은 마지막 물리 입력 handshake, 가용은 valid 최초 설정, handshake는 소비 시점이다. 건강한 연속 그룹은 최소 64개이며 II는 마지막 절반, 최대 간격도 같은 창이다. 초기 구간을 포함한 전체 간격 평균을 별도로 남겼다.\n\n"
    text += table(["label", "full V/F/L", "full H", "tail V/F/L", "tail H", "full II/최대", "full 전체 평균", "tail II/최대", "tail 전체 평균"],
        [[row["label"], triple(row,"full"), handshakes(row,"full"), triple(row,"tail"), handshakes(row,"tail"),
          f"{number(row['full_steady_ii_cycles'])}/{number(row['full_max_interval_cycles'])}",row['full_all_intervals_mean_ii_cycles'],
          f"{number(row['tail_steady_ii_cycles'])}/{number(row['tail_max_interval_cycles'])}",row['tail_all_intervals_mean_ii_cycles']] for row in rows])
    text += "\n## 정정·DUE·stall\n\n정정/DUE는 고정 단독 fixture의 V/F/L이다. 모든 DATA/CHECK 위치의 기능 검사는 별도 전체 fixture에서 수행했다. 입력 stall은 헤더 또는 제시된 입력의 ready 대기이며 의도적인 도착 지연 공백과 구분한다. 공유 읽기 충돌, 후보 ready 대기, 출력 valid && !ready는 서로 다른 수치다.\n\n"
    text += table(["label", "정정 V/F/L", "DUE V/F/L", "기능 입력/출력 stall", "공유 읽기/후보 대기", "phase/candidate reset"],
        [[row["label"],triple(row,"corrected"),triple(row,"due"),f"{row['functional_input_stalls']}/{row['functional_output_stalls']}",
          f"{row['functional_shared_read_conflict_cycles']}/{row['functional_candidate_wait_cycles']}",
          f"{row['functional_reset_phase_tests']}/{row['functional_candidate_reset_tests']}"] for row in rows])
    text += f"""
## 검증 범위와 해석

독립 Python 무한 정밀도 정수/Fraction 모델은 60개 계수 열을 전수 열거하며 RTL shift·Bézout·FSM 순서를 공유하지 않는다. 원래 471개 fixture를 내용 그대로 유지하고 ±1의 near-zero DATA와 CHECK 축을 12개 추가해 483개를 사용했다. 모든 60 DATA, 4 CHECK limb, INT32_MIN/MAX, 임의 손상 64워드, 두 CHECK 축, no-match/범위 초과 DUE, 다중 오류 CHECK alias/오정정, tail padding을 포함한다. 분류 stream은 16개 PASS/CHECK/near-zero/correction/DUE 문맥을 반복하며 두 CHECK 입력을 독립 시점·순서로 전달한다. shared late-S1 pending, TP syndrome valid, CP candidate pending에서 reset을 실제로 걸고, 재시작 후 그룹·위치·syndrome·patch·payload·출력 안정성을 대조했다. seed는 {simulation['seed']}다. 이는 결정적 기능 검증이지 물리 오류율 Monte Carlo가 아니다.

부분 capture reset과 막힌 출력에서의 reset은 모든 구성에서 수행했다. 표의 phase/candidate reset 수는 여기에 추가한 스위치별 내부 phase 검사의 수다.

스위치 0의 legacy 40개 구성과 원래 7개 workload, 합계 280개 검증 범위를 포함한다. 새 stream은 64개로 늘렸다. [기존 baseline과의 별도 비교](simulation/legacy_baseline_comparison.json)가 있으면 그 문서의 비교 범위·출처를 따른다. 각 새 PPA 구성도 전체 9개 workload를 통과해야 DONE이 된다.

단위 검증: 뱅크 {units['bank'].get('total_checked_results',0):,}개 결과 PASS, 정확한 폭 {units['widths'].get('cases',0):,}개 PASS, 정정기 {units['corrector'].get('vectors',0):,}개 벡터를 SHIFT 0/1 및 stall 0/1로 대조했다. [뱅크](bank/summary.json), [폭](widths/summary.json), [정정기](corrector/summary.json), [정정기 elaboration](corrector_elaboration/summary.json). elaboration의 FF/산술 셀 감소를 mapped 전체 top 면적으로 대체하지 않는다.

선정은 campaign의 슬롯 {chosen['criteria']['allowed_slots']}, full II 및 최대 간격 ≤{chosen['criteria']['normal_ii_max']}, 정상 verdict가 기준 +{chosen['criteria']['normal_verdict_delta_max']}사이클 이하, 2 ns WNS≥0와 요청된 전이/부하 무위반 조건을 적용한다. L=64, lane당 8 products/cycle, MAC과 검사기의 동일 클록은 모델 조건이다. 실제 DRAM 읽기 포트·동시성, 외부 LPDDR I/O, MAC W fetch 또는 실제 공정 timing/energy를 입증하지 않는다. DUE의 최종 시스템 정책도 이 decoder의 raw 반환 이후 별도 과제다.
"""
    if chosen.get("cycle_pair_audit"):
        text += f"\n다른 매개변수가 같은 구성의 알려진 cycle 변화 비교: **{chosen['cycle_pair_audit']['status']}**. [관측/예상 차이](cycle_pair_audit.json). 관측 수치를 선정에 사용하며 기대값으로 대체하지 않는다.\n"
    evidence = chosen.get('additional_evidence',{})
    if evidence.get('mapped_functional'):
        text += '\n## 선택한 매핑 netlist의 추가 기능 검증\n\n'
        for item in evidence['mapped_functional']:
            text += (f"**{item['label']}** 한 구성의 {item['mapped_cells']:,}셀/{item['flops']:,}플롭 mapped graph에서 "
                     f"483개 기능 + {simulation['stream_groups']}개 건강한 연속 + {simulation['stream_groups']}개 axis-arrival, "
                     f"합계 {item['groups']}그룹 PASS이며 세 cycle CSV가 해당 RTL과 byte 단위로 동일하다. "
                     f"[영수증]({item['receipt']}).\n\n")
        text += ('선택한 구성만의 zero-delay 기능 증거이며 전체 34개 mapped netlist 또는 SDF/물리 timing 증거로 확장하지 않는다. '
                 'DUT 매개변수 override 제거와 합성된 generated-scope probe의 escaped 이름 변환 외에 입력·scoreboard·reset probe·모든 $fatal assertion을 유지했다. '
                 '**ABC가 최적화한 내부 raw_req_ready의 후보 대기 coverage counter는 UNAVAILABLE이며 mapped PASS 수치로 취급하지 않는다.** '
                 '이 대기는 원래 RTL 결과에서만 측정했다. 실패한 helper adapter 시도는 RTL/PPA 실패와 구분해 별도 보존했다.\n')
    if evidence.get('sta_graph_audits'):
        text += '\nSTA 호환용 scalar Verilog를 독립 Yosys로 재파싱한 정확한 cell/pin/net/port graph 비교도 다음 선택 구성에서 PASS했다.\n\n'
        for item in evidence['sta_graph_audits']:
            text += f"- {item['label']}: {item['cells']:,}셀, {item['cell_pin_bits']:,}pin bit, {item['port_bits']:,}port bit. [감사]({item['receipt']}).\n"
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--matrix",type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        matrix = args.matrix.resolve() if args.matrix else output / "campaign.json"
        campaign, selected = load_campaign(matrix)
        paths = {"simulation":output/"simulation/verification_summary.json","synthesis":output/"synthesis/synthesis_summary.json",
                 "bank":output/"bank/summary.json","widths":output/"widths/summary.json","corrector":output/"corrector/summary.json"}
        simulation,synthesis=load(paths['simulation']),load(paths['synthesis'])
        require(digest(matrix)==simulation.get('matrix_sha256')==synthesis.get('campaign_sha256'),"Simulation/PPA campaign JSON differs")
        sim_index,syn_index,common=validate(output,campaign,selected,simulation,synthesis)
        units={name:unit(path,common)for name,path in paths.items()if name not in('simulation','synthesis')}
        units['corrector_elaboration']=unit(output/'corrector_elaboration/summary.json',common)
        require(units['bank'].get('total_checked_results',0)>=795300 and units['widths'].get('cases',0)>=971
                and units['corrector'].get('vectors',0)>=24190,'Required bank/width/corrector unit coverage is incomplete')
        current_core=[row for row in units['corrector'].get('runs',[])if not row.get('name','').startswith('legacy')]
        require({(row['shift_error'],row['stalls'])for row in current_core}=={(0,0),(0,1),(1,0),(1,1)}
                and all(row['status']=='PASS'for row in current_core),'Both SHIFT modes and both core stall modes must pass')
        rows=make_rows(selected,sim_index,syn_index)
        chosen=classify(rows,campaign)
        input_hashes={name:digest(path)for name,path in paths.items()};input_hashes['campaign']=digest(matrix)
        if(output/'selection.json').is_file():require(load(output/'selection.json').get('input_receipt_sha256')==input_hashes,"Existing report uses different receipts; preserve it and use a new run")
        chosen.update(schema_version=2,simulation_runs=len(simulation['runs']),synthesis_runs=len(rows),common_source_sha256=common,
            input_receipt_sha256=input_hashes,input_receipt_paths={name:os.path.relpath(path,output)for name,path in paths.items()},
            parameter_keys=list(KEY_FIELDS),report_generator_sha256=digest(Path(__file__)))
        chosen['unit_evidence_sha256']={name:digest(path)for name,path in paths.items()if name not in('simulation','synthesis')}
        chosen['unit_evidence_sha256']['corrector_elaboration']=digest(output/'corrector_elaboration/summary.json')
        chosen['additional_evidence']=additional_evidence(output,rows,sim_index,simulation,synthesis)
        chosen['input_receipt_paths']['campaign']=os.path.relpath(matrix,output)
        chosen['report_generator_path']=f"report_sources/{chosen['report_generator_sha256']}.py"
        pair_audit=cycle_pair_audit(rows);chosen['cycle_pair_audit']=pair_audit
        baseline_audit=output/'simulation/legacy_baseline_comparison.json'
        if baseline_audit.is_file():
            receipt=load(baseline_audit);require(receipt['status']=='PASS'and receipt['new_top_sha256']==common['rtl/sec60_top.sv'],"Legacy baseline comparison failed or uses another top")
            chosen['legacy_baseline_comparison']={'receipt':'simulation/legacy_baseline_comparison.json','sha256':digest(baseline_audit),'status':'PASS'}
        text=markdown(output,chosen,rows,simulation,synthesis,units)
        code=output/chosen['report_generator_path'];code.parent.mkdir(exist_ok=True)
        if not code.exists():shutil.copy2(Path(__file__),code)
        require(digest(code)==chosen['report_generator_sha256'],'Report generator source changed during snapshot')
        with(output/'ppa_latency.csv').open('w',newline='')as handle:
            writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
        (output/'cycle_pair_audit.json').write_text(json.dumps(pair_audit,indent=2)+'\n')
        (output/'selection.json').write_text(json.dumps(chosen,indent=2,ensure_ascii=False)+'\n')
        (output/'RESULTS.md').write_text(text)
    except(ValueError,KeyError,TypeError,OSError)as error:parser.exit(1,f'REPORT_NOT_COMPLETE: {error}\n')
    print(json.dumps({'execution_status':'DONE','selection_status':chosen['status'],'simulation_runs':chosen['simulation_runs'],
        'ppa_rows':len(rows),'winner':chosen['winner']['label']if chosen['winner']else None,
        'provisional':chosen['provisional_cycle_only_candidate']['label']if chosen['provisional_cycle_only_candidate']else None}))


if __name__=='__main__':main()
