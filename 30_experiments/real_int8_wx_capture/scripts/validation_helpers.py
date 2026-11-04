"""NumPy-only validation for saved real W8A8 operands; never loads a model."""
from __future__ import print_function

import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import time

# Integer NumPy matmul is not a BLAS call. Keep linked numerical libraries from
# introducing an independent thread pool in every module-validation worker.
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_name] = "1"
import numpy as np


class ValidationError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def sha_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha_array(array):
    require(array.flags.c_contiguous, "raw hash requires a C-contiguous array")
    data = memoryview(array).cast("B")
    digest = hashlib.sha256()
    for start in range(0, len(data), 1024 * 1024):
        digest.update(data[start:start + 1024 * 1024])
    return digest.hexdigest()


def read_json(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream)


def read_jsonl(path):
    values = []
    with Path(path).open("r", encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            require(bool(line.strip()), "%s:%d: blank JSONL row" % (path, number))
            value = json.loads(line)
            require(isinstance(value, dict), "%s:%d: JSONL row must be an object" % (path, number))
            values.append(value)
    return values


def local_file(root, relative):
    require(isinstance(relative, str) and bool(relative), "missing relative artifact filename")
    require(not Path(relative).is_absolute(), "absolute artifact path is not portable: " + relative)
    root = Path(root).resolve()
    path = (root / relative).resolve()
    try:
        path.relative_to(root)
    except ValueError:
        raise ValidationError("artifact path escapes the run folder: " + relative)
    require(path.is_file(), "artifact is missing: " + relative)
    return path


def check_sha(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
            label + " must be a lowercase SHA256")


def check_revision(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40,64}", value) is not None,
            label + " must identify an actual resolved revision, rather than main/latest")


def integer(value, label):
    require(isinstance(value, int) and not isinstance(value, bool), label + " must be an integer")
    return value


def load_array(root, record, label, expected_dtype, expected_shape):
    require(isinstance(record, dict), label + " array record is missing")
    path = local_file(root, record.get("file"))
    check_sha(record.get("sha256"), label + " file hash")
    check_sha(record.get("raw_sha256"), label + " raw hash")
    require(sha_file(path) == record["sha256"], label + " file SHA256 mismatch")
    array = np.load(str(path), mmap_mode="r", allow_pickle=False)
    require(isinstance(array, np.ndarray), label + " is not an NPY array")
    require(array.dtype == np.dtype(expected_dtype), label + " dtype mismatch: " + str(array.dtype))
    require(tuple(array.shape) == tuple(expected_shape), label + " shape mismatch: " + str(array.shape))
    require(record.get("shape") == list(array.shape), label + " manifest shape mismatch")
    try:
        same_dtype = np.dtype(record.get("dtype")) == array.dtype
    except (TypeError, ValueError):
        same_dtype = False
    require(same_dtype, label + " manifest dtype mismatch")
    require(array.flags.c_contiguous, label + " must use C-contiguous row-major storage")
    require(record.get("layout") == "C_contiguous_row_major", label + " layout declaration mismatch")
    if array.dtype.itemsize > 1:
        require(array.dtype.str.startswith("<"), label + " must use little-endian integer storage")
        require(record.get("byteorder") in ("little", "<", "little_endian"), label + " byteorder declaration mismatch")
    else:
        require(record.get("byteorder") in ("little", "<", "little_endian", "not_applicable", "not_applicable_1byte", "|"),
                label + " one-byte integer sign/byteorder declaration missing")
    require(sha_array(array) == record["raw_sha256"], label + " raw payload SHA256 mismatch")
    if "bytes" in record:
        require(path.stat().st_size == record["bytes"], label + " byte count mismatch")
    return array


def validate_context(root, manifest, allow_control=False):
    require(manifest.get("schema_version") == "real_int8_wx_capture_v1", "unsupported capture schema")
    require(manifest.get("phase") == "PREFILL_FORWARD", "capture must explicitly identify PREFILL_FORWARD")
    kind = manifest.get("capture_kind")
    require(kind == "REAL_W8A8_OPERANDS" or (allow_control and kind == "CONTROL_ONLY_NOT_REAL"),
            "this validator requires actual REAL_W8A8_OPERANDS")
    require(manifest.get("status") in ("CAPTURED_PENDING_VALIDATION", "PARTIAL_CAPTURED_PENDING_VALIDATION"),
            "capture has not closed successfully; validator will not inspect an active/incomplete writer")
    require(isinstance(manifest.get("modules"), dict) and bool(manifest["modules"]), "no captured modules")
    requested = manifest.get("requested_module_keys")
    require(isinstance(requested, list) and requested and len(set(requested)) == len(requested), "invalid requested_module_keys")
    require(not (set(manifest["modules"]) - set(requested)), "captured modules were not requested")
    target = integer(manifest.get("requested_vectors_per_module"), "requested vectors per module")
    require(target > 0, "requested vectors per module must be positive")
    if not allow_control:
        for name in ("model", "tokenizer"):
            record = manifest.get(name, {})
            require(isinstance(record, dict) and bool(record.get("id")), "missing " + name + " identifier")
            revision = record.get("resolved_revision", record.get("revision"))
            check_revision(revision, name + " revision")
        require(manifest["model"].get("related_quantization_values_preserved") is True and
                manifest["model"].get("related_quantization_values_preserved_after_forward") is True,
                "calibrated quantization state was not preserved through loading and capture")
        corpus = manifest.get("corpus", {})
        require(isinstance(corpus, dict) and all(corpus.get(key) for key in ("id", "config", "split")), "missing corpus identity")
        require(bool(corpus.get("revision") or corpus.get("fingerprint")), "corpus revision/fingerprint missing")
        require("license" in corpus, "corpus license or explicit unavailable record missing")
        software = manifest.get("software", {})
        for name in ("smoothquant", "torch_int"):
            record = software.get(name, {})
            require(isinstance(record, dict), "software provenance missing for " + name)
            check_revision(record.get("commit", record.get("revision")), name + " commit")
            patch = local_file(root, record.get("local_diff"))
            check_sha(record.get("local_diff_sha256"), name + " local diff hash")
            require(sha_file(patch) == record["local_diff_sha256"], name + " local compatibility diff SHA mismatch")
        check_sha(software["torch_int"].get("loaded_extension_sha256"), "torch_int native extension hash")
        require(manifest.get("batch_size") == 1, "current capture contract requires batch size 1")
        require(bool(manifest.get("run_id")), "run_id is missing")
    for relative, record in manifest.get("artifacts", {}).items():
        if not isinstance(record, dict):
            raise ValidationError("artifact hash record must be an object: " + relative)
        path = local_file(root, record.get("file", relative))
        check_sha(record.get("sha256"), "artifact hash for " + relative)
        require(sha_file(path) == record["sha256"], "artifact SHA mismatch: " + relative)
        if "bytes" in record:
            require(path.stat().st_size == record["bytes"], "artifact byte count mismatch: " + relative)
    prompts = read_jsonl(local_file(root, manifest.get("prompts_file", "prompts.jsonl")))
    require(prompts, "no real prompts were recorded")
    by_id, by_forward, seen_dataset = {}, {}, set()
    max_tokens = manifest.get("max_input_tokens", 128)
    per_prompt = manifest.get("max_vectors_per_prompt", 32)
    excluded_token_ids = set(manifest.get("tokenizer", {}).get("special_token_ids_excluded", []))
    for prompt in prompts:
        pid = str(prompt.get("prompt_id"))
        require(prompt.get("prompt_id") is not None and pid not in by_id, "duplicate/missing prompt_id")
        forward = str(prompt.get("forward_id"))
        require(prompt.get("forward_id") is not None and forward not in by_forward, "duplicate/missing prompt forward_id")
        dataset_row = prompt.get("dataset_row_id")
        require(dataset_row is not None and str(dataset_row) not in seen_dataset, "input corpus row repeated/missing")
        seen_dataset.add(str(dataset_row))
        ids, mask, special = (prompt.get(name) for name in ("input_ids", "attention_mask", "special_tokens_mask"))
        require(all(isinstance(value, list) for value in (ids, mask, special)), "prompt must contain one-dimensional token/mask lists")
        require(len(ids) == len(mask) == len(special) == prompt.get("input_length"), "prompt token and mask lengths disagree")
        require(0 < len(ids) <= max_tokens, "prompt exceeds input token contract")
        require(all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in ids), "invalid token IDs")
        require(all(x in (0, 1) for x in mask + special), "attention/special mask is not binary")
        require(sum(mask) == prompt.get("original_valid_length"), "original valid token count differs from attention mask")
        positions = prompt.get("selected_positions")
        require(isinstance(positions, list) and len(positions) <= per_prompt and len(set(positions)) == len(positions), "invalid selected positions")
        for position in positions:
            integer(position, "selected token position")
            require(0 <= position < len(ids) and mask[position] == 1 and special[position] == 0,
                    "padding/special token selected as a real activation")
            require(ids[position] not in excluded_token_ids, "explicitly excluded special token ID selected")
        require(prompt.get("phase") == "PREFILL_FORWARD", "prompt phase mismatch")
        corpus_revision = manifest.get("corpus", {}).get("revision")
        if not allow_control and corpus_revision:
            require(prompt.get("corpus_revision") == corpus_revision, "prompt corpus revision differs from the capture manifest")
        by_id[pid] = prompt
        by_forward[forward] = prompt
    environment_path = local_file(root, manifest.get("environment_file", "environment.json"))
    require(isinstance(read_json(environment_path), dict), "environment record is not an object")
    log_path = local_file(root, manifest.get("capture_log_file", "capture.log"))
    log = log_path.read_text(encoding="utf-8", errors="replace")
    require(bool(log.strip()), "capture log is empty")
    if not allow_control:
        require("torch.int8" in log, "capture log contains no actual INT8 dtype evidence")
    hook_log = {}
    checkpoint_targets = manifest.get("checkpoint", {}).get("checkpoint_target_weights", {})
    if not allow_control:
        events = read_jsonl(log_path)
        require(events[-1].get("event") == "capture_complete_pending_independent_validation", "capture log has no final successful capture boundary")
        require(not any(event.get("event") == "capture_failed" for event in events), "capture log records a failed capture")
        for event in events:
            if event.get("event") != "hook_capture":
                continue
            identity = (event.get("module_key"), str(event.get("forward_id")))
            require(identity not in hook_log, "capture log repeats a module forward")
            hook_log[identity] = event
        require(isinstance(checkpoint_targets, dict) and set(manifest["modules"]).issubset(checkpoint_targets),
                "actual checkpoint target-weight audit missing")
    return {"prompts": by_id, "forwards": by_forward, "requested_vectors": target,
            "requested_modules": requested, "capture_kind": kind, "prompt_count": len(prompts),
            "hook_log": hook_log, "checkpoint_targets": checkpoint_targets}


def int8_statistics(array):
    histogram = np.zeros(256, dtype=np.int64)
    flat = array.reshape(-1)
    for start in range(0, flat.size, 1024 * 1024):
        block = np.asarray(flat[start:start + 1024 * 1024], dtype=np.int16) + 128
        histogram += np.bincount(block, minlength=256)
    count = int(histogram.sum())
    require(count > 0, "cannot summarize an empty integer array")
    total = sum((i - 128) * int(n) for i, n in enumerate(histogram))
    squared = sum((i - 128) ** 2 * int(n) for i, n in enumerate(histogram))
    nonzero_bins = np.flatnonzero(histogram)
    mean = total / float(count)
    return {"count": count, "min": int(nonzero_bins[0]) - 128, "max": int(nonzero_bins[-1]) - 128,
            "mean": mean, "std": math.sqrt(max(0.0, squared / float(count) - mean * mean)),
            "zero_fraction": int(histogram[128]) / float(count), "squared_l2_exact": str(squared),
            "histogram_values": list(range(-128, 128)), "histogram_counts": histogram.tolist()}


def wide_statistics(array):
    low, high = int(array.min()), int(array.max())
    bound = max(abs(low), abs(high))
    squared = 0
    flat = array.reshape(-1)
    if bound:
        safe = ((1 << 63) - 1) // (bound * bound)
        if safe:
            chunk = min(16384, safe)
            for start in range(0, flat.size, chunk):
                block = np.asarray(flat[start:start + chunk], dtype=np.int64)
                squared += int(np.dot(block, block))
        else:
            squared = sum(int(value) ** 2 for value in flat)
    floating = np.asarray(array, dtype=np.float64)
    return {"count": int(array.size), "min": low, "max": high,
            "mean": float(floating.mean()), "std": float(floating.std()),
            "zero_fraction": float(np.count_nonzero(array == 0)) / float(array.size),
            "squared_l2_exact": str(squared)}


def validate_module(root, key, info, context, full, chunk_vectors=16,
                    expected_shape=(4096, 4096), allow_control=False):
    started = time.monotonic()
    require(info.get("module_key") == key, "module key and manifest owner differ: " + key)
    requested = integer(info.get("requested_vectors"), key + " requested vectors")
    n = integer(info.get("actual_vectors"), key + " actual vectors")
    require(requested == context["requested_vectors"] and 0 < n <= requested, key + " invalid capture count")
    outputs, inputs = expected_shape
    W = load_array(root, info.get("W"), key + "/W", "int8", (outputs, inputs))
    X = load_array(root, info.get("X"), key + "/X", "int8", (n, inputs))
    Y = load_array(root, info.get("Y_ref"), key + "/Y_ref", "<i8", (n, outputs))
    evidence = info.get("capture_evidence", {})
    require(evidence.get("weight_dtype") == "torch.int8" and evidence.get("input_dtype") == "torch.int8", key + " has no actual INT8 operand evidence")
    require(evidence.get("loaded_from_checkpoint") is True, key + " checkpoint loading is not qualified")
    require(evidence.get("weight_is_buffer") is True, key + " does not identify the official INT8 weight buffer")
    raw = info["W"]["raw_sha256"]
    require(evidence.get("source_weight_raw_sha256") == evidence.get("source_weight_raw_sha256_after") == raw,
            key + " source/saved weight payload or orientation changed")
    class_name = str(info.get("module_class", info.get("class", ""))).split(".")[-1]
    require(class_name in ("W8A8B8O8Linear", "W8A8BFP32OFP32Linear"), key + " is not an official W8A8 Linear class")
    require(bool(info.get("model_module_path")), key + " model module path missing")
    identity = re.fullmatch(r"layer([0-9]+)_(q_proj|out_proj)", key)
    require(identity is not None and 0 <= int(identity.group(1)) < 32, key + " is not a requested OPT module key")
    expected_path = "model.decoder.layers.%d.self_attn.%s" % (int(identity.group(1)), identity.group(2))
    require(info["model_module_path"] == expected_path, key + " module key names a different layer/projection than the saved weight")
    expected_class = "W8A8B8O8Linear" if identity.group(2) == "q_proj" else "W8A8BFP32OFP32Linear"
    require(class_name == expected_class, key + " Linear class does not match the requested projection")
    if not allow_control:
        checkpoint = context["checkpoint_targets"].get(key, {})
        require(checkpoint.get("checkpoint_key") == info["model_module_path"] + ".weight", key + " checkpoint tensor name mismatch")
        require(checkpoint.get("dtype") == "torch.int8" and checkpoint.get("shape") == [outputs, inputs], key + " original checkpoint tensor format mismatch")
        require(checkpoint.get("raw_sha256") == raw, key + " saved W differs from source checkpoint weight")
    samples = read_jsonl(local_file(root, info.get("samples_file")))
    require(len(samples) == n, key + " sample row count differs from X/Y")
    sample_ids, pairs, observations = set(), [], {}
    for observation in evidence.get("hook_observations", []):
        forward = str(observation.get("forward_id"))
        require(forward in context["forwards"] and forward not in observations, key + " hook forward identity invalid/repeated")
        prompt = context["forwards"][forward]
        shape = observation.get("input_shape")
        padded_tokens = ((prompt["input_length"] + 15) // 16) * 16
        require(shape == [1, padded_tokens, inputs], key + " hook input dimensions/internal padding differ from source contract")
        require(observation.get("input_dtype") == "torch.int8", key + " hook input dtype is not INT8")
        require(observation.get("original_input_length") == prompt["input_length"], key + " hook original length mismatch")
        positions = observation.get("selected_positions")
        require(positions == prompt["selected_positions"], key + " hook/sample position selection mismatch")
        require(observation.get("sample_count") == len(positions), key + " hook sample count mismatch")
        if not allow_control:
            logged = context["hook_log"].get((key, forward), {})
            for field in ("input_shape", "input_dtype", "original_input_length", "selected_positions", "sample_count", "input_raw_sha256"):
                require(logged.get(field) == observation.get(field), key + " hook evidence differs from capture log: " + field)
            require(observation.get("internal_right_padding") == padded_tokens - prompt["input_length"], key + " internal padding declaration mismatch")
            require(observation.get("padding_or_special_tokens_selected") is False, key + " hook does not exclude padded/special tokens")
        observations[forward] = observation
    require(observations, key + " has no capture hook observations")
    if "input_shape" in evidence:
        require(evidence["input_shape"] == list(observations.values())[-1]["input_shape"], key + " final hook input shape declaration differs")
    require(sum(o["sample_count"] for o in observations.values()) == n, key + " hook observations do not cover saved samples")
    used_positions, forward_rows = {}, {}
    for index, sample in enumerate(samples):
        require(sample.get("array_row") == index, key + " sample array_row must be exact contiguous row order")
        require(sample.get("module_key") == key and sample.get("phase") == "PREFILL_FORWARD", key + " sample owner/phase mismatch")
        sid = sample.get("sample_id")
        require(isinstance(sid, str) and bool(sid) and sid not in sample_ids, key + " duplicate/missing sample_id")
        sample_ids.add(sid)
        pid, forward = str(sample.get("prompt_id")), str(sample.get("forward_id"))
        require(pid in context["prompts"] and forward in observations, key + " unknown prompt/hook forward")
        prompt = context["prompts"][pid]
        require(str(prompt["forward_id"]) == forward, key + " sample assigned to another forward")
        require(sample.get("dataset_row_id") == prompt["dataset_row_id"], key + " sample corpus row mismatch")
        position = integer(sample.get("token_position"), key + " sample token position")
        require(position in observations[forward]["selected_positions"], key + " sample position not captured")
        require(0 <= position < prompt["input_length"] and prompt["attention_mask"][position] == 1 and prompt["special_tokens_mask"][position] == 0,
                key + " padded/special activation was published")
        require(sample.get("token_id") == prompt["input_ids"][position], key + " source token identity mismatch")
        require(sample.get("original_valid_length") == prompt["original_valid_length"], key + " source valid length mismatch")
        unique = (pid, position)
        require(unique not in used_positions, key + " repeated source position used to fill quota")
        used_positions[unique] = sid
        forward_rows.setdefault(forward, []).append((index, position))
        pairs.append([sid, pid, position])
    require(len(used_positions) == sum(len(o["selected_positions"]) for o in observations.values()), key + " missing selected source positions")
    for forward, rows in forward_rows.items():
        observation = observations[forward]
        require([position for _, position in rows] == observation["selected_positions"], key + " X rows reorder the observed activation positions")
        require([index for index, _ in rows] == list(range(rows[0][0], rows[-1][0] + 1)), key + " one forward's X rows are not contiguous")
        if not allow_control or "input_raw_sha256" in observation:
            check_sha(observation.get("input_raw_sha256"), key + " hook input payload hash")
            require(sha_array(X[rows[0][0]:rows[-1][0] + 1]) == observation["input_raw_sha256"], key + " saved X payload differs from the actual hook capture")
    metadata = read_json(local_file(root, info.get("quant_metadata_file")))
    require(isinstance(metadata, dict) and bool(metadata), key + " quantization metadata missing")
    numeric_bytes = 0
    with np.load(str(local_file(root, info.get("quant_buffers_file"))), allow_pickle=False) as archive:
        require(bool(archive.files), key + " quantization numeric buffer archive is empty")
        records = metadata.get("stored_numeric_buffers", {})
        if not allow_control:
            require(metadata.get("module_path") == info["model_module_path"], key + " quantization metadata owner differs")
            require(set(records) == set(archive.files), key + " quantization numeric metadata inventory differs")
        for name in archive.files:
            value = archive[name]
            require(value.dtype.kind in "biufc", key + " nonnumeric/object quantization buffer: " + name)
            numeric_bytes += value.nbytes
            if value.dtype.kind in "fc":
                require(bool(np.isfinite(value).all()), key + " nonfinite quantization buffer: " + name)
            if name in records:
                record = records[name]
                require(record.get("shape") == list(value.shape) and np.dtype(record.get("numpy_dtype")) == value.dtype,
                        key + " quantization numeric metadata format differs: " + name)
                require(record.get("raw_sha256") == sha_array(np.ascontiguousarray(value)), key + " quantization numeric metadata hash differs: " + name)
            if not allow_control:
                label, suffix = name.split("__", 1)
                layer_path = info["model_module_path"].rsplit(".self_attn.", 1)[0]
                prefixes = {"linear": info["model_module_path"], "input_layernorm": layer_path + ".self_attn_layer_norm",
                            "input_pv_bmm": layer_path + ".self_attn.pv_bmm"}
                require(label in prefixes, key + " unknown related quantization buffer owner: " + name)
                source_name = prefixes[label] + "." + suffix
                source_record = context["checkpoint_targets"][key].get("related_quantization_state", {}).get(source_name)
                require(source_record is not None, key + " numeric quantization buffer absent from source checkpoint audit: " + source_name)
                require(source_record.get("shape") == list(value.shape) and
                        source_record.get("value_sha256_float64") == sha_array(np.ascontiguousarray(value.astype("<f8"))),
                        key + " numeric quantization values differ from the original calibrated checkpoint: " + source_name)
    require(numeric_bytes <= 16 * 1024 * 1024, key + " quantization archive includes unexpectedly large tensors")
    recomputed = 0
    if full:
        W64 = np.asarray(W, dtype=np.int64)
        for start in range(0, n, chunk_vectors):
            stop = min(n, start + chunk_vectors)
            X64 = np.asarray(X[start:stop], dtype=np.int64)
            expected = X64 @ W64.T
            mismatch = np.argwhere(expected != Y[start:stop])
            if mismatch.size:
                sample_row, output_row = map(int, mismatch[0])
                raise ValidationError("%s integer dot mismatch at sample=%d output=%d" % (key, start + sample_row, output_row))
            recomputed += expected.size
    # Python scalar integers provide an implementation independent of NumPy's
    # vectorized integer matmul and detect orientation/accumulation mistakes.
    scalar_pairs = sorted(set((row, col) for row in (0, n // 2, n - 1)
                              for col in (0, outputs // 2, outputs - 1)))
    for row, col in scalar_pairs:
        expected = sum(int(a) * int(b) for a, b in zip(W[col], X[row]))
        require(expected == int(Y[row, col]), "%s independent scalar dot mismatch at sample=%d output=%d" % (key, row, col))
    return {"module_key": key, "status": "PASS", "requested_vectors": requested, "actual_vectors": n,
            "W_shape": list(W.shape), "X_shape": list(X.shape), "Y_ref_shape": list(Y.shape),
            "all_outputs_recomputed": bool(full), "recomputed_output_values": int(recomputed),
            "independent_scalar_dots": len(scalar_pairs), "sample_pairs": pairs,
            "hook_forwards": len(observations), "weight_orientation_raw_hash_equal": True,
            "quant_numeric_buffer_bytes": numeric_bytes, "statistics": {"W": int8_statistics(W), "X": int8_statistics(X), "Y_ref": wide_statistics(Y)},
            "elapsed_seconds": time.monotonic() - started}
