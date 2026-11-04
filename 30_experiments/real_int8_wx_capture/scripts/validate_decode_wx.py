#!/usr/bin/env python3
"""Validate actual autoregressive, cached, single-token W8A8 GEMV captures.

This NumPy-only program never imports PyTorch, loads a model, or executes on a
GPU. It validates the saved operands, exact integer results and recorded decode
provenance. It does not independently rerun the model's greedy token choices.
The prefill producer, validator and their artifacts are deliberately unchanged.
"""
from __future__ import print_function

import argparse
from datetime import datetime, timezone
import json
import multiprocessing as mp
import os
from pathlib import Path
import re
import tempfile
import time
import traceback

from validation_helpers import (ValidationError, require, integer, read_json,
                                read_jsonl, sha_file, sha_array, check_sha,
                                check_revision, local_file, load_array,
                                int8_statistics, wide_statistics)
import numpy as np


PHASE = "DECODE_AUTOREGRESSIVE"
REPORT_SCHEMA = "real_int8_decode_wx_validation_v1"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def atomic_json(path, value):
    path = Path(path)
    descriptor, temporary = tempfile.mkstemp(prefix="." + path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def positive_token(value, label):
    require(integer(value, label) >= 0, label + " must be nonnegative")
    return value


def check_cache(record, length, label, allow_control=False):
    """Check canonical, unpadded OPT KV tensors for every decoder layer."""
    require(isinstance(record, dict), label + " canonical KV evidence is missing")
    require(record.get("length") == length, label + " KV length differs")
    layers = 2 if allow_control else 32
    heads, width = (1, 3) if allow_control else (32, 128)
    require(record.get("layer_count") == layers, label + " KV layer count differs")
    require(record.get("key_dtype") == record.get("value_dtype") == "torch.int8" and
            record.get("canonical_unpadded") is True, label + " canonical INT8 KV dtype evidence missing")
    expected = [[1, heads, length, width] for _ in range(layers)]
    require(record.get("key_shapes") == expected, label + " keys are not canonical unpadded KV tensors")
    require(record.get("value_shapes") == expected, label + " values are not canonical unpadded KV tensors")


def check_file_record(root, record, label):
    require(isinstance(record, dict), label + " file record is missing")
    path = local_file(root, record.get("file"))
    check_sha(record.get("sha256"), label + " SHA256")
    require(sha_file(path) == record["sha256"], label + " SHA256 mismatch")
    if "bytes" in record:
        require(path.stat().st_size == record["bytes"], label + " byte count mismatch")
    return path


def check_native_control(root, compatibility, artifacts):
    relative = compatibility.get("native_control_file")
    require(relative in artifacts, "sealed native single-token control report missing")
    path = local_file(root, relative)
    require(sha_file(path) == compatibility.get("native_control_sha256"), "native single-token control hash mismatch")
    report = read_json(path)
    require(report.get("schema") == "decode_native_control_v1" and report.get("status") == "PASS",
            "native single-token control did not pass")
    require(report.get("capture_kind") == "SYNTHETIC_CONTROL_NOT_MODEL_DATA" and report.get("actual_model_forward") is False,
            "native synthetic control is not separated from real model data")
    check_sha(report.get("source_sha256"), "native control source SHA256")
    expected = {(cls, size) for cls in ("W8A8B8O8Linear", "W8A8BFP32OFP32Linear") for size in (64, 4096)}
    found = set()
    for case in report.get("linear_cases", []):
        shape = case.get("input_shape")
        require(isinstance(shape, list) and len(shape) == 3 and shape[:2] == [1, 1], "native control is not actual M=1")
        size, cls = shape[2], case.get("class_name")
        require((cls, size) in expected and (cls, size) not in found, "native single-token control case inventory differs")
        require(case.get("weight_shape") == [size, size] and case.get("output_shape") == [1, 1, size] and
                case.get("compared_values") == size and case.get("exact_match") is True, "native single-token arithmetic control failed")
        found.add((cls, size))
    require(found == expected, "native single-token controls do not cover both real projection classes/dimensions")
    attention = report.get("attention_alignment", {})
    require(attention.get("status") == "PASS_NATIVE_ATTENTION_ALIGNMENT_CONTROL" and
            attention.get("capture_kind") == "CONTROL_NATIVE_ALIGNMENT_ONLY" and
            attention.get("model_loaded") is False and attention.get("actual_decode_samples") == 0,
            "independent native attention alignment controls missing/failed")
    require(attention.get("adapter_source_sha256") == compatibility.get("adapter_sha256"),
            "native alignment controls used a different compatibility adapter")
    expected_attention = {(m, length) for m in (1, 7) for length in (1, 15, 16, 17, 31, 32, 127, 128, 129, 159)}
    seen_attention = set()
    for case in attention.get("records", []):
        identity = case.get("query_tokens"), case.get("real_cache_length")
        require(identity in expected_attention and identity not in seen_attention, "native attention control inventory differs")
        require(case.get("aligned_scratch_length") == ((identity[1] + 15) // 16) * 16 and
                case.get("qk") == "PASS_INT64_EXACT" and case.get("pv") == "PASS_INT64_SCALED_ROUNDED" and
                case.get("source_inputs_unchanged") is True, "native attention scratch alignment did not preserve arithmetic/source")
        seen_attention.add(identity)
    require(seen_attention == expected_attention, "native attention controls missing aligned/unaligned boundary cases")
    return {"status": "PASS", "case_count": len(found), "report_sha256": sha_file(path),
            "attention_alignment_case_count": len(seen_attention),
            "capture_kind": report["capture_kind"], "actual_model_forward": False}


def check_prefix_controls(controls, by_id, by_forward, modules):
    """Validate control identity; numerical equality is a reported observation."""
    require(controls.get("schema_version") == "real_int8_decode_prefix_controls_v1" and
            controls.get("status") == "RECORDED_MODEL_REFERENCE_CONTROLS", "unsupported full-prefix control report")
    require(controls.get("phase") == PHASE and controls.get("fault_injection") is False and
            controls.get("bitwise_equality_required") is False, "full-prefix control scope is inconsistent")
    requested = controls.get("requested_decode_step_numbers")
    unavailable = controls.get("unavailable_decode_step_numbers")
    require(isinstance(requested, list) and requested and all(type(v) is int and v > 0 for v in requested) and
            len(set(requested)) == len(requested), "invalid full-prefix control step request")
    require(isinstance(unavailable, list) and set(unavailable).issubset(requested) and
            len(set(unavailable)) == len(unavailable), "invalid unavailable full-prefix control list")
    seen, all_equal, selected_hashes, total_different = set(), True, {}, 0
    for control in controls.get("controls", []):
        number = control.get("decode_step_number")
        require(number in requested and number not in seen, "full-prefix control step repeated/unrequested")
        seen.add(number)
        pid, forward = str(control.get("prompt_id")), str(control.get("forward_id"))
        require(pid in by_id and forward in by_forward and by_forward[forward]["prompt_id"] == pid,
                "full-prefix control source identity missing")
        step, prompt = by_forward[forward]["step"], by_id[pid]
        require(control.get("decode_step_index") == step["step_index"] == number - 1,
                "full-prefix control step differs from decode step")
        prefix = prompt["prompt_input_ids"] + [item["input_token_id"] for item in prompt["decode_steps"][:number]]
        require(control.get("prefix_input_ids") == prefix and control.get("prefix_length") == len(prefix),
                "full-prefix control is not the exact already generated prefix")
        require(control.get("capture_kind") == "MODEL_REFERENCE_CONTROL_NOT_CAPTURED_OPERANDS" and
                control.get("full_prefix_use_cache") is False and control.get("selected_for_capture") is False,
                "full-prefix reference controls mixed with actual decode samples")
        require(control.get("decode_next_token_id") == step["next_token_id"], "full-prefix control compares wrong decode output")
        other = positive_token(control.get("full_prefix_next_token_id"), "full-prefix next token")
        equal = other == step["next_token_id"]
        require(control.get("greedy_next_token_equal") is equal, "reported greedy agreement differs from recorded tokens")
        difference = control.get("max_absolute_logit_difference")
        require(type(difference) in (float, int) and np.isfinite(difference) and difference >= 0,
                "invalid full-prefix logit difference")
        all_equal = all_equal and equal
        metrics = control.get("modules", {})
        require(set(metrics) == set(modules), "full-prefix control projection inventory differs")
        for key, metric in metrics.items():
            require(metric.get("compared_int8_values") == 4096, "full-prefix INT8 comparison has wrong dimension")
            count = integer(metric.get("differing_values"), "differing INT8 values")
            maximum = integer(metric.get("max_absolute_difference"), "maximum INT8 difference")
            require(0 <= count <= 4096 and 0 <= maximum <= 255 and (count == 0) == (maximum == 0),
                    "invalid full-prefix INT8 difference statistics")
            require(metric.get("exact_equal") is (count == 0), "full-prefix exact-equality flag is inconsistent")
            for field in ("cached_decode_raw_sha256", "full_prefix_raw_sha256"):
                check_sha(metric.get(field), "full-prefix control " + field)
            require((metric["cached_decode_raw_sha256"] == metric["full_prefix_raw_sha256"]) == (count == 0),
                    "full-prefix INT8 hash/equality evidence differs")
            selected_hashes[(key, forward)] = metric["cached_decode_raw_sha256"]
            total_different += count
    require(seen.isdisjoint(unavailable) and seen | set(unavailable) == set(requested), "full-prefix control accounting incomplete")
    require(controls.get("greedy_next_token_equal_all") is all_equal, "aggregate greedy control flag is inconsistent")
    return {"requested_step_numbers": requested, "recorded_step_numbers": sorted(seen),
            "unavailable_step_numbers": unavailable, "greedy_next_token_equal_all": all_equal,
            "differing_int8_values_total": total_different, "bitwise_equality_required": False}, selected_hashes


def validate_decode_context(root, manifest, allow_control=False):
    require(manifest.get("schema_version") in ("real_int8_wx_capture_v1", "real_int8_decode_wx_capture_v1"),
            "unsupported decode capture schema")
    require(manifest.get("phase") == PHASE, "capture is not explicitly DECODE_AUTOREGRESSIVE")
    kind = manifest.get("capture_kind")
    require(kind == "REAL_W8A8_OPERANDS" or (allow_control and kind == "CONTROL_ONLY_NOT_REAL"),
            "actual REAL_W8A8_OPERANDS required")
    require(manifest.get("status") in ("CAPTURED_PENDING_VALIDATION", "PARTIAL_CAPTURED_PENDING_VALIDATION"),
            "capture writer has not closed successfully")
    modules = manifest.get("modules")
    require(isinstance(modules, dict) and modules, "no captured modules")
    requested = manifest.get("requested_module_keys")
    require(isinstance(requested, list) and requested and all(isinstance(x, str) for x in requested) and
            len(set(requested)) == len(requested), "invalid requested modules")
    require(set(modules).issubset(requested), "capture contains unrequested modules")
    target = integer(manifest.get("requested_vectors_per_module"), "requested vector count")
    require(target > 0, "requested vector count must be positive")
    generation = manifest.get("generation", {})
    require(generation.get("strategy") == "greedy_argmax", "decode is not a recorded greedy argmax generation")
    require(generation.get("model_eval") is True and generation.get("use_cache") is True,
            "decode requires eval mode with use_cache=True")
    per_prompt = integer(generation.get("max_decode_steps_per_prompt"), "maximum decode steps")
    require(per_prompt > 0, "maximum decode steps must be positive")
    require(manifest.get("batch_size") == 1, "decode capture batch must be 1")
    require(manifest.get("prefill_included_in_samples") is False and manifest.get("warmup_included_in_samples") is False,
            "prefill/warmup exclusion is not explicit")
    require(bool(manifest.get("run_id")), "run ID missing")
    artifacts = manifest.get("artifacts")
    require(isinstance(artifacts, dict) and artifacts, "sealed artifact inventory missing")
    for relative, record in artifacts.items():
        require(record.get("file", relative) == relative, "artifact inventory key/file mismatch")
        check_file_record(root, dict(record, file=relative), "artifact " + relative)
    required_files = [manifest.get("prompts_file", "prompts.jsonl"),
                      manifest.get("environment_file", "environment.json"),
                      manifest.get("capture_log_file", "capture.log")]
    for info in modules.values():
        required_files.extend(info.get(name) for name in ("samples_file", "quant_metadata_file", "quant_buffers_file"))
    for relative in required_files:
        require(relative in artifacts, "unsealed provenance artifact: " + str(relative))
    prefix_controls, native_control = None, None
    if not allow_control:
        for name in ("model", "tokenizer"):
            record = manifest.get(name, {})
            require(isinstance(record, dict) and bool(record.get("id")), name + " identifier missing")
            check_revision(record.get("resolved_revision", record.get("revision")), name + " revision")
        model = manifest["model"]
        require(str(model.get("class_name", "")).split(".")[-1] == "Int8OPTForCausalLM", "official INT8 OPT model class missing")
        require(model.get("related_quantization_values_preserved") is True and
                model.get("related_quantization_values_preserved_after_forward") is True,
                "calibrated quantization values changed during loading/capture")
        loading = model.get("loading_info", {})
        require(loading.get("error_msgs") == [] and loading.get("mismatched_keys") == [], "model loading error/mismatch reported")
        corpus = manifest.get("corpus", {})
        require(all(corpus.get(name) for name in ("id", "config", "split")), "corpus identity missing")
        require(bool(corpus.get("revision") or corpus.get("fingerprint")) and "license" in corpus, "corpus provenance/license missing")
        software = manifest.get("software", {})
        for name in ("smoothquant", "torch_int"):
            record = software.get(name, {})
            check_revision(record.get("commit", record.get("revision")), name + " commit")
            patch = local_file(root, record.get("local_diff"))
            check_sha(record.get("local_diff_sha256"), name + " compatibility diff hash")
            require(sha_file(patch) == record["local_diff_sha256"], name + " compatibility diff hash mismatch")
        check_sha(software["torch_int"].get("loaded_extension_sha256"), "loaded native extension SHA256")
        sources = manifest.get("source_code", {})
        require(isinstance(sources, dict) and "capture_decode_wx.py" in sources and "decode_adapter.py" in sources,
                "decode producer and compatibility adapter source snapshots missing")
        for name, record in sources.items():
            check_file_record(root, record, "source snapshot " + name)
            require(record["file"] in artifacts, "source snapshot is absent from artifact inventory")
        compatibility = manifest.get("decode_compatibility", {})
        require(compatibility.get("applied") is True, "single-token compatibility implementation is not identified")
        adapter = local_file(root, compatibility.get("adapter_file"))
        require(sha_file(adapter) == compatibility.get("adapter_sha256") == sources["decode_adapter.py"]["sha256"],
                "executed adapter/source snapshot hash mismatch")
        control_path = local_file(root, compatibility.get("report_file"))
        require(sha_file(control_path) == compatibility.get("report_sha256"), "decode compatibility control hash mismatch")
        require(compatibility["report_file"] in artifacts, "decode compatibility report is unsealed")
        prefix_controls = read_json(control_path)
        native_control = check_native_control(root, compatibility, artifacts)
    prompts_path = local_file(root, manifest.get("prompts_file", "prompts.jsonl"))
    prompts = read_jsonl(prompts_path)
    require(prompts, "no decode prompts")
    by_id, by_forward, selected, seen_dataset, prefill_ids = {}, {}, {}, set(), set()
    excluded = manifest.get("tokenizer", {}).get("special_token_ids_excluded")
    require(isinstance(excluded, list) and excluded and all(isinstance(v, int) and not isinstance(v, bool) for v in excluded),
            "special token exclusion list missing")
    excluded = set(excluded)
    max_input = integer(manifest.get("max_input_tokens", 128), "maximum input tokens")
    for prompt in prompts:
        pid = prompt.get("prompt_id")
        require(isinstance(pid, str) and pid and pid not in by_id, "prompt ID missing/repeated")
        dataset_row = prompt.get("dataset_row_id")
        require(dataset_row is not None and str(dataset_row) not in seen_dataset, "corpus row missing/repeated")
        seen_dataset.add(str(dataset_row))
        ids, mask = prompt.get("prompt_input_ids"), prompt.get("prompt_attention_mask")
        require(isinstance(ids, list) and isinstance(mask, list) and 0 < len(ids) <= max_input,
                "invalid prompt token arrays")
        require(len(mask) == len(ids) and all(type(v) is int and v == 1 for v in mask), "padded/invalid prompt attention mask")
        for token in ids:
            positive_token(token, "prompt token ID")
        require(prompt.get("phase") == PHASE, "prompt phase mismatch")
        prefill = prompt.get("prefill_forward_id")
        require(isinstance(prefill, (int, str)) and str(prefill) not in prefill_ids, "prefill forward ID missing/repeated")
        prefill_ids.add(str(prefill))
        length = len(ids)
        require(prompt.get("prefill_cache_length") == length, "prefill cache contains padding or wrong prefix length")
        require(prompt.get("prefill_use_cache") is True and prompt.get("prefill_included_in_samples") is False,
                "prefill cache/exclusion evidence missing")
        check_cache(prompt.get("prefill_cache"), length, pid + " prefill", allow_control)
        next_token = positive_token(prompt.get("prefill_next_token_id"), "prefill argmax token")
        if not allow_control and manifest.get("corpus", {}).get("revision"):
            require(prompt.get("corpus_revision") == manifest["corpus"]["revision"], "prompt corpus revision mismatch")
        steps = prompt.get("decode_steps")
        require(isinstance(steps, list) and len(steps) <= per_prompt, "invalid decode step list")
        for index, step in enumerate(steps):
            require(isinstance(step, dict) and step.get("step_index") == index, "decode steps must be consecutive from zero")
            forward = step.get("forward_id")
            require(isinstance(forward, (str, int)) and str(forward) not in by_forward and str(forward) not in prefill_ids,
                    "decode forward ID missing/repeated/prefill")
            input_token = positive_token(step.get("input_token_id"), "decode input token ID")
            require(input_token == next_token, "decode input is not the preceding greedy output token")
            require(step.get("use_cache") is True and step.get("past_key_values_present") is True,
                    "decode step did not use existing past KV cache")
            require(step.get("input_shape") == [1, 1] and step.get("model_input_length") == 1 and
                    step.get("projection_sequence_length") == 1, "decode input/projection is not genuinely single token")
            require(step.get("cache_length_before") == length and step.get("cache_length_after") == length + 1,
                    "decode KV cache does not grow by exactly one")
            require(step.get("attention_mask_length") == length + 1, "decode attention mask differs from complete prefix")
            require(step.get("absolute_position") == length, "decode absolute position differs from canonical KV length")
            check_cache(step.get("cache_before"), length, pid + " step%d before" % index, allow_control)
            check_cache(step.get("cache_after"), length + 1, pid + " step%d after" % index, allow_control)
            eligible = input_token not in excluded
            require(step.get("token_eligible") is eligible, "decode special-token eligibility is inconsistent")
            captured = step.get("selected_for_capture")
            require(isinstance(captured, bool), "decode selection flag missing")
            if captured:
                require(eligible, "special/EOS/padding token captured")
                sid = step.get("sample_id")
                require(isinstance(sid, str) and sid and sid not in selected, "selected decode sample ID missing/repeated")
                selected[sid] = (pid, index, str(forward))
            next_token = positive_token(step.get("next_token_id"), "decode greedy output token ID")
            by_forward[str(forward)] = {"prompt_id": pid, "prompt": prompt, "step": step}
            length += 1
        by_id[pid] = prompt
    require(not (prefill_ids & set(by_forward)), "prefill and decode forward IDs overlap")
    require(selected, "no eligible actual decode samples selected")
    environment = read_json(local_file(root, manifest.get("environment_file", "environment.json")))
    require(isinstance(environment, dict), "environment metadata missing")
    if not allow_control:
        require(environment.get("phase") == PHASE, "executed environment phase differs")
        require(environment.get("source_sha256") == {name: record["sha256"] for name, record in manifest["source_code"].items()},
                "executed producer source hashes differ from snapshotted sources")
        require(environment.get("capture_source_sha256") == manifest["source_code"]["capture_decode_wx.py"]["sha256"],
                "executed producer differs from source snapshot")
    events = read_jsonl(local_file(root, manifest.get("capture_log_file", "capture.log")))
    require(events and events[-1].get("event") == "capture_complete_pending_independent_validation", "capture log final boundary missing")
    require(not any(event.get("event") == "capture_failed" for event in events), "capture log reports failure")
    hook_log, decode_log, prefill_log = {}, {}, {}
    for event in events:
        if event.get("event") == "hook_capture":
            identity = (event.get("module_key"), str(event.get("forward_id")))
            require(identity not in hook_log, "capture log repeats module decode forward")
            require(identity[0] in modules and identity[1] in by_forward, "capture log contains prefill/unknown hook")
            require(by_forward[identity[1]]["step"]["selected_for_capture"] is True, "unselected decode hook was published")
            hook_log[identity] = event
        elif event.get("event") == "decode_step_complete":
            forward = str(event.get("forward_id"))
            require(forward not in decode_log and forward in by_forward, "decode log step missing/repeated/unknown")
            step = by_forward[forward]["step"]
            for field in ("step_index", "input_token_id", "next_token_id", "cache_length_before", "cache_length_after",
                          "attention_mask_length", "use_cache", "past_key_values_present", "input_shape",
                          "cache_before", "cache_after", "selected_for_capture"):
                require(event.get(field) == step.get(field), "decode step/log mismatch: " + field)
            decode_log[forward] = event
        elif event.get("event") == "prefill_complete":
            pid = str(event.get("prompt_id"))
            require(pid in by_id and pid not in prefill_log, "prefill completion missing/repeated/unknown")
            prompt = by_id[pid]
            require(str(event.get("forward_id")) == str(prompt["prefill_forward_id"]) and
                    event.get("input_shape") == [1, len(prompt["prompt_input_ids"])] and
                    event.get("cache_length") == prompt["prefill_cache_length"] and
                    event.get("next_token_id") == prompt["prefill_next_token_id"] and
                    event.get("captured") is False and event.get("use_cache") is True,
                    "prefill completion log differs from generation prefix")
            prefill_log[pid] = event
    require(set(decode_log) == set(by_forward), "decode step completion log does not cover recorded generation chain")
    require(set(prefill_log) == set(by_id), "prefill completion log does not cover generation prompts")
    control_summary, control_hashes = None, {}
    if prefix_controls is not None:
        control_summary, control_hashes = check_prefix_controls(prefix_controls, by_id, by_forward, modules)
        adapter = manifest["decode_compatibility"].get("metadata", {})
        require(adapter == prefix_controls.get("adapter_metadata"), "adapter metadata differs between manifest and control report")
        require(adapter.get("schema_version") == "healthy_int8_decode_adapter_v1" and
                adapter.get("adapter_source_sha256") == manifest["decode_compatibility"]["adapter_sha256"],
                "runtime decode adapter identity differs from snapshotted source")
        require(adapter.get("official_source_files_modified") is False and
                adapter.get("projection_linear_forwards_modified") is False and
                adapter.get("decoder_whole_input_padding_bypassed") is True and
                adapter.get("runtime_state_dict_names_preserved") is True and adapter.get("alignment_elements") == 16,
                "runtime compatibility scope differs from unmodified Linear and unpadded canonical decode")
        counts = adapter.get("counts", {})
        for field in ("decoder_cached_calls", "decoder_prefill_calls", "qk_calls", "pv_calls", "canonical_cache_checks"):
            require(type(counts.get(field)) is int and counts[field] >= 0, "runtime adapter counter missing: " + field)
        require(counts["decoder_cached_calls"] >= len(by_forward) and counts["decoder_prefill_calls"] >= len(by_id),
                "runtime adapter counters do not cover saved decode/prefill calls")
        require(counts["qk_calls"] == counts["pv_calls"] ==
                32 * (counts["decoder_cached_calls"] + counts["decoder_prefill_calls"]),
                "runtime attention calls differ from all32 actual decoder layers")
        require(counts["canonical_cache_checks"] >= 2 * (len(by_forward) + len(by_id)),
                "runtime canonical cache checks do not cover actual before/after tensors")
        max_length = max(record["step"]["cache_length_after"] for record in by_forward.values())
        require(type(adapter.get("max_canonical_cache_length")) is int and adapter["max_canonical_cache_length"] >= max_length,
                "runtime maximum cache length does not cover recorded decode")
        for identity, raw_hash in control_hashes.items():
            require(hook_log.get(identity, {}).get("input_raw_sha256") == raw_hash,
                    "full-prefix comparison refers to different cached decode operand")
    checkpoint = manifest.get("checkpoint", {}).get("checkpoint_target_weights", {})
    if not allow_control:
        require(isinstance(checkpoint, dict) and set(modules).issubset(checkpoint), "checkpoint target weight audit missing")
    return {"prompts": by_id, "forwards": by_forward, "selected": selected, "requested_vectors": target,
            "requested_modules": requested, "hook_log": hook_log, "checkpoint_targets": checkpoint,
            "prompt_count": len(prompts), "decode_steps": len(by_forward), "capture_kind": kind,
            "prefix_control_summary": control_summary, "native_control_summary": native_control}


def validate_quantization(root, key, info, context, allow_control=False):
    metadata = read_json(local_file(root, info.get("quant_metadata_file")))
    require(isinstance(metadata, dict) and metadata, key + " quantization metadata missing")
    numeric_bytes = 0
    with np.load(str(local_file(root, info.get("quant_buffers_file"))), allow_pickle=False) as archive:
        require(archive.files, key + " numeric quantization archive is empty")
        records = metadata.get("stored_numeric_buffers", {})
        require(metadata.get("module_path") == info["model_module_path"], key + " quantization owner mismatch")
        require(set(records) == set(archive.files), key + " quantization numeric inventory mismatch")
        for name in archive.files:
            value = archive[name]
            require(value.dtype.kind in "biufc", key + " nonnumeric/object quantization buffer")
            if value.dtype.kind in "fc":
                require(bool(np.isfinite(value).all()), key + " nonfinite quantization value")
            numeric_bytes += int(value.nbytes)
            record = records[name]
            require(record.get("shape") == list(value.shape) and np.dtype(record.get("numpy_dtype")) == value.dtype,
                    key + " quantization numeric format mismatch: " + name)
            require(record.get("raw_sha256") == sha_array(np.ascontiguousarray(value)), key + " quantization raw hash mismatch")
            if not allow_control:
                label, suffix = name.split("__", 1)
                layer = info["model_module_path"].rsplit(".self_attn.", 1)[0]
                prefixes = {"linear": info["model_module_path"], "input_layernorm": layer + ".self_attn_layer_norm",
                            "input_pv_bmm": layer + ".self_attn.pv_bmm"}
                require(label in prefixes, key + " unknown quantization buffer owner")
                source_name = prefixes[label] + "." + suffix
                source = context["checkpoint_targets"][key].get("related_quantization_state", {}).get(source_name)
                require(source is not None and source.get("shape") == list(value.shape), key + " source quantization value missing")
                require(source.get("value_sha256_float64") == sha_array(np.ascontiguousarray(value.astype("<f8"))),
                        key + " calibrated quantization values differ from checkpoint")
    require(numeric_bytes <= 16 * 1024 * 1024, key + " unexpectedly large quantization archive")
    return numeric_bytes


def validate_decode_module(root, key, info, context, full, chunk_vectors=16,
                           expected_shape=(4096, 4096), allow_control=False):
    started = time.monotonic()
    require(info.get("module_key") == key, key + " manifest module owner mismatch")
    requested = integer(info.get("requested_vectors"), key + " requested count")
    n = integer(info.get("actual_vectors"), key + " actual count")
    require(requested == context["requested_vectors"] and 0 < n <= requested, key + " invalid sample count")
    outputs, inputs = expected_shape
    W = load_array(root, info.get("W"), key + "/W", "int8", (outputs, inputs))
    X = load_array(root, info.get("X"), key + "/X", "int8", (n, inputs))
    Y = load_array(root, info.get("Y_ref"), key + "/Y_ref", "<i8", (n, outputs))
    evidence = info.get("capture_evidence", {})
    require(evidence.get("weight_dtype") == evidence.get("input_dtype") == "torch.int8", key + " actual INT8 operand evidence missing")
    require(evidence.get("loaded_from_checkpoint") is True and evidence.get("weight_is_buffer") is True,
            key + " official INT8 checkpoint buffer loading not qualified")
    require(evidence.get("foreign_target_hooks_before_capture") == 0 and evidence.get("hook_mutates_input") is False,
            key + " unexpected/mutating capture hook")
    require(evidence.get("phase") == PHASE and evidence.get("genuine_single_token_projection") is True and
            evidence.get("projection_M") == 1 and evidence.get("selected_prefill_vectors") == 0 and
            evidence.get("selected_warmup_vectors") == 0, key + " genuine decode GEMV scope evidence missing")
    raw = info["W"]["raw_sha256"]
    require(evidence.get("source_weight_raw_sha256") == evidence.get("source_weight_raw_sha256_after") == raw,
            key + " source/saved W value or orientation changed")
    identity = re.fullmatch(r"layer([0-9]+)_(q_proj|out_proj)", key)
    require(identity is not None and 0 <= int(identity.group(1)) < 32, key + " invalid OPT module key")
    path = "model.decoder.layers.%d.self_attn.%s" % (int(identity.group(1)), identity.group(2))
    require(info.get("model_module_path") == path, key + " different layer/projection linked to saved W/X")
    cls = "W8A8B8O8Linear" if identity.group(2) == "q_proj" else "W8A8BFP32OFP32Linear"
    require(str(info.get("module_class", "")).split(".")[-1] == cls, key + " incorrect official W8A8 Linear class")
    if not allow_control:
        checkpoint = context["checkpoint_targets"].get(key, {})
        require(checkpoint.get("checkpoint_key") == path + ".weight", key + " source checkpoint tensor name mismatch")
        require(checkpoint.get("dtype") == "torch.int8" and checkpoint.get("shape") == [outputs, inputs], key + " source checkpoint format mismatch")
        require(checkpoint.get("raw_sha256") == raw, key + " stored W differs from pinned source checkpoint")
    samples = read_jsonl(local_file(root, info.get("samples_file")))
    require(len(samples) == n, key + " sample/X/Y row count mismatch")
    observations = {}
    observation_fields = ("input_shape", "input_dtype", "original_input_length", "selected_positions", "sample_count",
                          "input_raw_sha256", "cache_length_before", "cache_length_after")
    for observed in evidence.get("hook_observations", []):
        forward = str(observed.get("forward_id"))
        require(forward in context["forwards"] and forward not in observations, key + " duplicate/unknown decode hook")
        step = context["forwards"][forward]["step"]
        require(step["selected_for_capture"] is True, key + " hook captured an unselected decode step")
        require(observed.get("input_shape") == [1, 1, inputs], key + " hook is padded, prefill, or more than one token")
        require(observed.get("input_dtype") == "torch.int8" and observed.get("original_input_length") == 1,
                key + " actual decode hook is not one INT8 token")
        require(observed.get("selected_positions") == [0] and observed.get("sample_count") == 1, key + " hook is not single token GEMV")
        require(observed.get("internal_right_padding") == 0 and observed.get("padding_or_special_tokens_selected") is False,
                key + " padding/special exclusion evidence missing")
        for field in ("cache_length_before", "cache_length_after"):
            require(observed.get(field) == step[field], key + " hook/cache chain mismatch")
        logged = context["hook_log"].get((key, forward), {})
        for field in observation_fields:
            require(logged.get(field) == observed.get(field), key + " hook observation/log mismatch: " + field)
        observations[forward] = observed
    require(len(observations) == n, key + " actual decode hooks do not cover every saved X")
    require(evidence.get("input_shape") == [1, 1, inputs], key + " final input declaration is not a decode GEMV")
    require({f for owner, f in context["hook_log"] if owner == key} == set(observations), key + " logged hook inventory mismatch")
    seen_ids, seen_forwards, pairs = set(), set(), []
    for index, sample in enumerate(samples):
        require(sample.get("array_row") == index, key + " samples are not in exact X row order")
        require(sample.get("module_key") == key and sample.get("phase") == PHASE, key + " sample owner/phase mismatch")
        sid = sample.get("sample_id")
        require(isinstance(sid, str) and sid and sid not in seen_ids, key + " missing/repeated sample ID")
        seen_ids.add(sid)
        forward, pid = str(sample.get("forward_id")), str(sample.get("prompt_id"))
        require(forward in observations and forward not in seen_forwards and pid in context["prompts"], key + " sample repeats/mislinks decode forward")
        seen_forwards.add(forward)
        record = context["forwards"][forward]
        prompt, step = record["prompt"], record["step"]
        require(record["prompt_id"] == pid and context["selected"].get(sid) == (pid, step["step_index"], forward), key + " sample identity differs from generated step")
        require(sample.get("dataset_row_id") == prompt["dataset_row_id"], key + " sample corpus row mismatch")
        require(sample.get("decode_step_index") == step["step_index"], key + " sample decode step mismatch")
        require(sample.get("token_id") == sample.get("input_token_id") == step["input_token_id"], key + " input token differs from actual generation chain")
        require(sample.get("token_position") == step["absolute_position"] and sample.get("original_input_length") == 1,
                key + " sample position/length differs from actual decode input")
        require(sample.get("prompt_valid_length") == len(prompt["prompt_input_ids"]), key + " original prompt length mismatch")
        observed = observations[forward]
        check_sha(observed.get("input_raw_sha256"), key + " captured input SHA256")
        require(sha_array(X[index:index + 1]) == observed["input_raw_sha256"], key + " saved X differs from actual single-token hook input")
        pairs.append([sid, pid, step["step_index"]])
    require(seen_forwards == set(observations), key + " missing captured decode step")
    quant_bytes = validate_quantization(root, key, info, context, allow_control)
    recomputed = 0
    if full:
        W64 = np.asarray(W, dtype=np.int64)
        for start in range(0, n, chunk_vectors):
            stop = min(n, start + chunk_vectors)
            expected = np.asarray(X[start:stop], dtype=np.int64) @ W64.T
            mismatch = np.argwhere(expected != Y[start:stop])
            if mismatch.size:
                sample_row, output_row = map(int, mismatch[0])
                raise ValidationError("%s integer dot mismatch at sample=%d output=%d" % (key, start + sample_row, output_row))
            recomputed += int(expected.size)
    scalar_pairs = sorted(set((row, col) for row in (0, n // 2, n - 1) for col in (0, outputs // 2, outputs - 1)))
    for row, col in scalar_pairs:
        expected = sum(int(a) * int(b) for a, b in zip(W[col], X[row]))
        require(expected == int(Y[row, col]), "%s independent scalar dot mismatch at sample=%d output=%d" % (key, row, col))
    return {"module_key": key, "status": "PASS", "requested_vectors": requested, "actual_vectors": n,
            "W_shape": list(W.shape), "X_shape": list(X.shape), "Y_ref_shape": list(Y.shape),
            "phase": PHASE, "actual_single_token_hooks": len(observations), "all_outputs_recomputed": bool(full),
            "recomputed_output_values": recomputed, "independent_scalar_dots": len(scalar_pairs), "sample_pairs": pairs,
            "weight_orientation_raw_hash_equal": True, "quant_numeric_buffer_bytes": quant_bytes,
            "statistics": {"W": int8_statistics(W), "X": int8_statistics(X), "Y_ref": wide_statistics(Y)},
            "elapsed_seconds": time.monotonic() - started}


def cross_module_samples(modules, context):
    require(modules, "no validated decode modules")
    reference = modules[0]["sample_pairs"]
    expected_ids = set(context["selected"])
    require({row[0] for row in reference} == expected_ids, "saved X does not cover exactly the selected decode steps")
    for module in modules:
        require(module["sample_pairs"] == reference, "decode modules do not share exactly the same ordered sample IDs/source steps")
    return len(reference)


def worker_init(cpus):
    if hasattr(os, "sched_setaffinity") and cpus:
        identity = mp.current_process()._identity
        number = identity[-1] if identity else 1
        os.sched_setaffinity(0, {cpus[(number - 1) % len(cpus)]})


def worker(task):
    try:
        result = validate_decode_module(*task)
        print(json.dumps({"module_key": task[1], "validation": "PASS", "phase": PHASE,
                          "actual_vectors": result["actual_vectors"], "all_outputs_recomputed": result["all_outputs_recomputed"],
                          "elapsed_seconds": result["elapsed_seconds"]}), flush=True)
        return result
    except Exception as error:
        return {"module_key": task[1], "status": "FAIL", "error": "%s: %s" % (type(error).__name__, error), "traceback": traceback.format_exc()}


def write_reports(root, attempt, report, manifest_hash, manifest):
    atomic_json(attempt / "validation_report.json", report)
    atomic_json(root / "validation_report.json", report)
    if report["status"] == "FAILED":
        failed_summary = {"schema_version": "real_int8_decode_wx_summary_v1", "status": "FAILED", "validation_status": "FAILED",
                          "phase": manifest.get("phase", PHASE), "capture_kind": manifest.get("capture_kind"),
                          "manifest_sha256": manifest_hash, "full_integer_recomputation": False,
                          "decode_gemv_evidence_validated": False, "model_loaded": False,
                          "error": report.get("error"), "finished_at": report["finished_at"]}
        atomic_json(attempt / "summary.json", failed_summary)
        atomic_json(root / "summary.json", failed_summary)
    atomic_json(root / "completion.json", {"status": report["status"], "validation_status": report["validation_status"],
                "manifest_sha256": manifest_hash, "validation_report": str((attempt / "validation_report.json").relative_to(root)),
                "validation_report_sha256": sha_file(attempt / "validation_report.json"),
                "full_integer_recomputation": report.get("all_saved_integer_outputs_recomputed", False),
                "decode_gemv_evidence_validated": report.get("decode_gemv_evidence_validated", False),
                "capture_kind": manifest.get("capture_kind"), "phase": manifest.get("phase"),
                "finished_at": report["finished_at"], "model_loaded_for_validation": False})


def validate_run(root, full=False, workers=None, chunk_vectors=16):
    root = Path(root).resolve()
    require(root.is_dir(), "capture run directory does not exist")
    started = time.monotonic()
    attempt = root / "validation_runs" / (datetime.now(timezone.utc).strftime("decode_validation_%Y%m%dT%H%M%S_%fZ_") + str(os.getpid()))
    attempt.mkdir(parents=True, exist_ok=False)
    manifest, manifest_hash = {}, None
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))
    usable = affinity[:-1] if len(affinity) > 1 else affinity
    report = {"schema_version": REPORT_SCHEMA, "started_at": stamp(), "input": str(root), "phase": PHASE,
              "full_integer_recomputation_requested": bool(full), "model_loaded": False, "native_GPU_execution": False,
              "validation_scope": "Saved real decode operands, recorded greedy chain/canonical KV evidence and exact integer arithmetic; no model reexecution",
              "greedy_tokens_independently_regenerated": False,
              "resources": {"available_logical_cpus": affinity, "reserved_logical_cpus": affinity[-1:] if len(affinity) > 1 else [],
                            "worker_threads": 1, "maximum_workers": 63, "wall_seconds_cap": None, "RAM_cap_bytes": None},
              "source_sha256": {Path(__file__).name: sha_file(Path(__file__)),
                                "validation_helpers.py": sha_file(Path(__file__).with_name("validation_helpers.py"))}}
    rc = 1
    try:
        require(workers is None or (type(workers) is int and 1 <= workers <= 63), "workers must be 1 through 63")
        require(type(chunk_vectors) is int and chunk_vectors > 0, "chunk size must be positive")
        manifest_hash = sha_file(root / "manifest.json")
        report["manifest_sha256"] = manifest_hash
        loaded_manifest = read_json(root / "manifest.json")
        require(isinstance(loaded_manifest, dict), "producer manifest is not a JSON object")
        manifest = loaded_manifest
        if hasattr(os, "sched_setaffinity"):
            os.sched_setaffinity(0, set(usable))
        context = validate_decode_context(root, manifest)
        count = min(workers if workers is not None else 6, len(usable), 63, len(manifest["modules"]))
        require(count > 0, "no CPU validation workers available")
        report["resources"]["workers"] = count
        tasks = [(str(root), key, info, context, bool(full), chunk_vectors) for key, info in sorted(manifest["modules"].items())]
        if count == 1:
            worker_init(usable)
            modules = [worker(task) for task in tasks]
        else:
            with mp.get_context("spawn").Pool(count, initializer=worker_init, initargs=(usable,)) as pool:
                modules = list(pool.imap_unordered(worker, tasks))
        modules.sort(key=lambda row: row["module_key"])
        report["modules"] = modules
        failures = [row for row in modules if row["status"] != "PASS"]
        require(not failures, "module validation failed: " + "; ".join(row["module_key"] + ": " + row["error"] for row in failures))
        common = cross_module_samples(modules, context)
        missing = sorted(set(context["requested_modules"]) - set(manifest["modules"]))
        incomplete = bool(missing or any(row["actual_vectors"] != row["requested_vectors"] for row in modules) or
                          manifest["status"] == "PARTIAL_CAPTURED_PENDING_VALIDATION" or manifest.get("capture_errors") or
                          (context["prefix_control_summary"] or {}).get("unavailable_step_numbers"))
        all_recomputed = bool(full and all(row["all_outputs_recomputed"] for row in modules))
        report.update(capture_kind=manifest["capture_kind"], missing_requested_modules=missing,
                      requested_vectors_per_module=context["requested_vectors"], requested_module_count=len(context["requested_modules"]),
                      actual_module_count=len(modules), requested_total_vectors=len(context["requested_modules"]) * context["requested_vectors"],
                      actual_total_vectors=sum(row["actual_vectors"] for row in modules), prompt_count=context["prompt_count"],
                      actual_decode_forward_count=context["decode_steps"], common_ordered_sample_ids=common,
                      all_saved_integer_outputs_recomputed=all_recomputed, decode_gemv_evidence_validated=True,
                      recorded_greedy_token_chain_consistent=True, canonical_KV_grows_by_one=True,
                      prefix_reference_controls=context["prefix_control_summary"], native_single_token_controls=context["native_control_summary"],
                      completion_scope="the exact requested decode configuration; pilot and full remain separate", validation_status="PASS")
        if incomplete:
            report["status"], rc = "PARTIAL", 2
        elif not all_recomputed:
            report["status"], rc = "VALIDATED_METADATA_AND_SCALAR_NOT_FULL", 0
        else:
            report["status"], rc = "COMPLETE_REAL_W8A8_DECODE", 0
        statistics = {"schema_version": "real_int8_wx_statistics_v1", "manifest_sha256": manifest_hash,
                      "phase": PHASE, "capture_kind": manifest["capture_kind"],
                      "modules": {row["module_key"]: row["statistics"] for row in modules}}
        atomic_json(attempt / "statistics.json", statistics)
        atomic_json(root / "statistics.json", statistics)
        summary_modules = []
        for row in modules:
            info, arrays = manifest["modules"][row["module_key"]], {}
            for label in ("W", "X", "Y_ref"):
                descriptor = info[label]
                arrays[label] = {"shape": descriptor["shape"], "dtype": descriptor["dtype"],
                                 "file": descriptor["file"], "sha256": descriptor["sha256"],
                                 "file_bytes": local_file(root, descriptor["file"]).stat().st_size}
            summary_modules.append({"module_key": row["module_key"], "requested_vectors": row["requested_vectors"],
                                    "actual_vectors": row["actual_vectors"], "arrays": arrays})
        summary = {"schema_version": "real_int8_decode_wx_summary_v1", "status": report["status"],
                   "validation_status": report["status"], "phase": PHASE, "capture_kind": manifest["capture_kind"],
                   "run_id": manifest["run_id"], "manifest_sha256": manifest_hash,
                   "modules": summary_modules, "common_ordered_sample_ids": common,
                   "total_array_bytes": sum(array["file_bytes"] for row in summary_modules for array in row["arrays"].values()),
                   "full_integer_recomputation": all_recomputed, "decode_gemv_evidence_validated": True,
                   "prefix_reference_controls": context["prefix_control_summary"], "model_loaded": False}
        atomic_json(attempt / "summary.json", summary)
        atomic_json(root / "summary.json", summary)
        for row in modules:
            del row["sample_pairs"]
            del row["statistics"]
        require(sha_file(root / "manifest.json") == manifest_hash, "producer manifest changed during validation")
    except Exception as error:
        report.update(status="FAILED", validation_status="FAIL", error="%s: %s" % (type(error).__name__, error),
                      traceback=traceback.format_exc(), all_saved_integer_outputs_recomputed=False, decode_gemv_evidence_validated=False)
        rc = 1
    finally:
        if hasattr(os, "sched_setaffinity"):
            os.sched_setaffinity(0, set(affinity))
    report.update(finished_at=stamp(), elapsed_seconds=time.monotonic() - started, validation_attempt=str(attempt.relative_to(root)))
    write_reports(root, attempt, report, manifest_hash, manifest)
    print(json.dumps({name: report.get(name) for name in ("status", "validation_status", "phase", "decode_gemv_evidence_validated",
                     "all_saved_integer_outputs_recomputed", "elapsed_seconds", "error")}, indent=2), flush=True)
    return rc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--full", action="store_true", help="Recompute every saved output using INT64 multiplication and accumulation")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--chunk-vectors", type=int, default=16)
    args = parser.parse_args()
    if args.workers is not None and not 1 <= args.workers <= 63:
        parser.error("workers must be between 1 and 63")
    if args.chunk_vectors < 1:
        parser.error("chunk-vectors must be positive")
    try:
        return validate_run(args.input, args.full, args.workers, args.chunk_vectors)
    except Exception as error:
        print(json.dumps({"status": "FAILED", "validation_status": "FAIL", "phase": PHASE,
                          "error": "%s: %s" % (type(error).__name__, error)}, indent=2), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
