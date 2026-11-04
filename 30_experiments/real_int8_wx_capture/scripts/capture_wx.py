#!/usr/bin/env python3
"""Capture actual healthy SmoothQuant W8A8 operands, never derived/fake INT8."""
import argparse
from datetime import datetime, timezone
import gc
import hashlib
import importlib
import json
import os
from pathlib import Path
import random
import re
import sys
import time
import traceback

import numpy as np

from capture_helpers import (array_record, file_record, git_value, json_save,
                             jsonl_save, raw_sha, sha_file, source_provenance,
                             write_reference)


MODEL_COMMIT = "21daf5a055136f5a86c8a8e03bb28ba9ecb3a953"
SMOOTHQUANT_COMMIT = "c61476d728e42ae0d8a35e7e78494edcac3237b5"
TORCH_INT_COMMIT = "65266db1eadba5ca78941b789803929e6e6c6856"


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def parse_csv(value, convert=str):
    values = [convert(part.strip()) for part in value.split(",") if part.strip()]
    if not values or len(values) != len(set(values)):
        raise argparse.ArgumentTypeError("require nonempty distinct comma-separated values")
    return values


def resolve_revision(api, repo, revision, kind):
    info = api.model_info(repo, revision=revision) if kind == "model" else api.dataset_info(repo, revision=revision)
    if not re.fullmatch(r"[0-9a-f]{40}", info.sha):
        raise RuntimeError("unresolved %s revision for %s" % (kind, repo))
    return info.sha, info


def repository_license(info):
    """Record repository-card declarations without inferring missing rights."""
    card = getattr(info, "cardData", None) or getattr(info, "card_data", None) or {}
    if hasattr(card, "to_dict"):
        card = card.to_dict()
    if not hasattr(card, "get"):
        card = {}
    declared = card.get("license")
    return dict(license=declared if declared is not None else "unavailable",
                license_metadata=dict(source="HuggingFace repository card at resolved revision",
                                      license_name=card.get("license_name", "unavailable"),
                                      license_link=card.get("license_link", "unavailable"),
                                      interpretation="recorded declaration only; missing values are not inferred from related repositories"))


def load_corpus(args, api, hf_hub_download, load_dataset, revision):
    files = api.list_repo_files(args.dataset_id, repo_type="dataset", revision=revision)
    parquet = sorted(name for name in files
                     if name.startswith(args.dataset_config + "/" + args.split + "-")
                     and name.endswith(".parquet"))
    if parquet:
        local = [hf_hub_download(repo_id=args.dataset_id, repo_type="dataset",
                                filename=name, revision=revision,
                                cache_dir=args.dataset_cache_dir or args.cache_dir)
                 for name in parquet]
        dataset = load_dataset("parquet", data_files={args.split: local},
                               split=args.split, cache_dir=args.dataset_cache_dir)
        provenance = dict(loader="pinned_HF_parquet_files",
                          files=[dict(repo_file=name, local_cache=path,
                                      sha256=sha_file(path))
                                 for name, path in zip(parquet, local)])
    else:
        dataset = load_dataset(args.dataset_id, args.dataset_config,
                               split=args.split, revision=revision,
                               cache_dir=args.dataset_cache_dir)
        provenance = dict(loader="datasets.load_dataset", files=[])
    return dataset, provenance


def plan_prompts(dataset, tokenizer, args, corpus_revision):
    order = list(range(len(dataset)))
    rng = random.Random(args.seed)
    rng.shuffle(order)
    remaining = args.vectors_per_module
    minimum = args.min_valid_tokens or min(args.max_vectors_per_prompt, args.vectors_per_module)
    prompts = []
    for row_id in order:
        value = dataset[row_id].get("text")
        if not isinstance(value, str):
            raise RuntimeError("corpus row has no string text field")
        text = value.strip()
        if not text or re.fullmatch(r"=+\s*[^\n]*?\s*=+", text):
            continue
        encoded = tokenizer(text, add_special_tokens=True, truncation=True,
                            max_length=args.max_input_tokens, padding=False,
                            return_attention_mask=True, return_special_tokens_mask=True)
        ids = list(encoded["input_ids"])
        mask = list(encoded["attention_mask"])
        specials = list(encoded["special_tokens_mask"])
        if not (len(ids) == len(mask) == len(specials)):
            raise RuntimeError("tokenizer mask alignment mismatch")
        special_ids = set(tokenizer.all_special_ids)
        eligible = [i for i, token in enumerate(ids)
                    if mask[i] == 1 and specials[i] == 0 and token not in special_ids]
        if len(eligible) < minimum:
            continue
        full_ids = tokenizer(text, add_special_tokens=True, truncation=False,
                             return_attention_mask=False)["input_ids"]
        if list(full_ids[:len(ids)]) != ids:
            raise RuntimeError("right-truncated token prefix does not match full document")
        positions = sorted(rng.sample(eligible, min(remaining, args.max_vectors_per_prompt, len(eligible))))
        prompt_id = "wiki_%07d" % row_id
        prompts.append(dict(prompt_id=prompt_id, dataset_row_id=row_id, text=text,
                            source_text=value, text_preprocessing="strip_leading_trailing_whitespace",
                            input_ids=ids, attention_mask=mask, special_tokens_mask=specials,
                            selected_positions=positions, eligible_positions=eligible,
                            original_valid_length=sum(mask), input_length=len(ids),
                            original_document_token_count=len(full_ids),
                            truncated_tail_tokens=max(0, len(full_ids) - len(ids)),
                            phase="PREFILL_FORWARD", forward_id=len(prompts) + 1,
                            corpus_revision=corpus_revision))
        remaining -= len(positions)
        if remaining == 0:
            break
    if not prompts:
        raise RuntimeError("No eligible real corpus prompts; no arrays will be fabricated")
    return prompts, remaining


def submodule(model, path):
    result = model
    for name in path.split("."):
        result = getattr(result, name)
    return result


def checkpoint_weight_audit(torch, checkpoint, modules, log):
    """Read the source checkpoint itself so random constructor buffers cannot pass."""
    log("checkpoint_audit_start", file=str(checkpoint))
    state = torch.load(str(checkpoint), map_location="cpu")
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    result = {}
    for key, path in modules.items():
        name = path + ".weight"
        if name not in state:
            raise RuntimeError("target checkpoint weight absent: " + name)
        weight = state[name]
        if not torch.is_tensor(weight) or weight.dtype != torch.int8 or tuple(weight.shape) != (4096, 4096):
            raise RuntimeError("source checkpoint target is not actual 4096x4096 INT8: " + name)
        array = weight.detach().cpu().contiguous().numpy()
        layer_path = path.rsplit(".self_attn.", 1)[0]
        related = [path + ".", layer_path + (".self_attn_layer_norm." if path.endswith("q_proj") else ".self_attn.pv_bmm.")]
        numeric = {}
        for state_name, tensor in state.items():
            if state_name == name or not any(state_name.startswith(prefix) for prefix in related):
                continue
            if not torch.is_tensor(tensor) or tensor.numel() > 65536:
                raise RuntimeError("unexpected related quantization state: " + state_name)
            values = tensor.detach().cpu().contiguous().numpy()
            if not np.isfinite(values).all():
                raise RuntimeError("nonfinite checkpoint quantization state: " + state_name)
            numeric[state_name] = dict(dtype=str(tensor.dtype), shape=list(tensor.shape),
                                       raw_sha256=raw_sha(values),
                                       value_sha256_float64=raw_sha(values.astype("<f8")))
        result[key] = dict(checkpoint_key=name, dtype=str(weight.dtype),
                           shape=list(weight.shape), raw_sha256=raw_sha(array),
                           related_quantization_state=numeric)
    del state
    gc.collect()
    log("checkpoint_audit_done", targets=result)
    return result


def quant_metadata(torch, model, module, path, projection, folder):
    arrays = {}
    entries = {}
    related = {"linear": module}
    layer_path = path.rsplit(".self_attn.", 1)[0]
    if projection == "q_proj":
        related["input_layernorm"] = submodule(model, layer_path + ".self_attn_layer_norm")
    else:
        related["input_pv_bmm"] = submodule(model, layer_path + ".self_attn.pv_bmm")
    for label, item in related.items():
        for name, tensor in list(item.named_buffers(recurse=False)) + list(item.named_parameters(recurse=False)):
            if label == "linear" and name == "weight":
                continue
            if tensor.numel() > 65536:
                raise RuntimeError("unexpected large quantization buffer: " + label + "." + name)
            array = tensor.detach().cpu().contiguous().numpy()
            npz_key = label + "__" + name
            arrays[npz_key] = array
            entries[npz_key] = dict(torch_dtype=str(tensor.dtype), shape=list(tensor.shape),
                                    numpy_dtype=str(array.dtype), raw_sha256=raw_sha(array))
    if not arrays:
        raise RuntimeError("target exposes no quantization metadata buffers")
    np.savez(str(folder / "quant_buffers.npz"), **arrays)
    metadata = dict(module_path=path, module_class=module.__class__.__module__ + "." + module.__class__.__name__,
                    stored_numeric_buffers=entries,
                    raw_integer_reference="X_int64 @ W_int64.T, before bias/scales/rounding/saturation",
                    linear_postprocess="int8_epilogue(a*raw_accumulator+b*stored_bias)" if projection == "q_proj" else "a*raw_accumulator+stored_FP32_bias",
                    postprocess_not_compared_to_raw_reference=True,
                    individual_input_scale="unavailable: not serialized separately by this loaded checkpoint module",
                    individual_weight_scale="unavailable: not serialized separately by this loaded checkpoint module",
                    individual_output_scale="unavailable: not serialized separately by this loaded checkpoint module",
                    zero_point="unavailable as a separately serialized buffer; raw signed operands saved without affine reinterpretation",
                    extra_q_attention_scaling_applied=False,
                    related_module_classes={label: item.__class__.__module__ + "." + item.__class__.__name__ for label, item in related.items()},
                    layernorm_scale_note="LayerNormQ default input_scale=1.0 is not evidence of a calibration scale; effective normalization is in stored weight/bias")
    # Do preserve independently stored scales if a supported implementation
    # exposes them, but never synthesize them from combined a/b coefficients.
    attributes = {}
    for label, item in related.items():
        for name in ("input_scale", "weight_scale", "output_scale", "zero_point", "eps"):
            if hasattr(item, name):
                value = getattr(item, name)
                if torch.is_tensor(value) and value.numel() <= 65536:
                    attributes[label + "." + name] = dict(torch_dtype=str(value.dtype), value=value.detach().cpu().tolist())
                elif isinstance(value, (int, float)):
                    attributes[label + "." + name] = dict(value=value, interpretation="observed attribute; provenance/semantics must be read from source")
    metadata["observed_attributes"] = attributes
    json_save(folder / "quant_metadata.json", metadata)


class Capture:
    def __init__(self, torch, key, path, module, folder, weight_audit, log):
        self.torch, self.key, self.path, self.module = torch, key, path, module
        self.folder, self.log = folder, log
        self.prompt = None
        self.chunks, self.samples, self.observations = [], [], []
        self.calls = {}
        weight = module.weight
        if weight.dtype != torch.int8 or tuple(weight.shape) != (4096, 4096):
            raise RuntimeError("loaded target weight dtype/shape mismatch: " + path)
        self.weight_is_buffer = "weight" in dict(module.named_buffers(recurse=False))
        if not self.weight_is_buffer:
            raise RuntimeError("official target weight is unexpectedly not a registered buffer: " + path)
        array = weight.detach().cpu().contiguous().numpy()
        self.weight_hash = raw_sha(array)
        if self.weight_hash != weight_audit["raw_sha256"]:
            raise RuntimeError("loaded weight differs from actual pinned INT8 checkpoint: " + path)
        if module._forward_pre_hooks or module._forward_hooks:
            raise RuntimeError("unexpected existing hooks on capture target: " + path)
        self.weight_record = None

    def hook(self, module, inputs):
        torch = self.torch
        if self.prompt is None:
            raise RuntimeError("hook invoked outside declared capture forward")
        if len(inputs) != 1 or not torch.is_tensor(inputs[0]):
            raise RuntimeError("expected official positional Linear input: " + self.path)
        value = inputs[0]
        prompt = self.prompt
        expected_length = ((prompt["input_length"] + 15) // 16) * 16
        if value.dtype != torch.int8 or value.ndim != 3 or tuple(value.shape) != (1, expected_length, 4096):
            raise RuntimeError("unexpected actual hook input, no reshape/cast permitted: %s dtype=%s shape=%s" % (self.path, value.dtype, tuple(value.shape)))
        forward = prompt["forward_id"]
        self.calls[forward] = self.calls.get(forward, 0) + 1
        if self.calls[forward] != 1:
            raise RuntimeError("target executed more than once in a single capture forward")
        positions = prompt["selected_positions"]
        index = torch.tensor(positions, dtype=torch.long, device=value.device)
        selected = value[0].index_select(0, index).detach().cpu().contiguous().numpy()
        if selected.dtype != np.int8 or selected.shape != (len(positions), 4096):
            raise RuntimeError("captured actual operand changed dtype or shape")
        self.chunks.append(selected.copy())
        first = len(self.samples)
        for offset, position in enumerate(positions):
            sample_identity = "%s:%s:%s:%s" % (prompt["corpus_revision"], prompt["dataset_row_id"], position, prompt["input_ids"][position])
            self.samples.append(dict(array_row=first + offset,
                                     sample_id=hashlib.sha256(sample_identity.encode("utf-8")).hexdigest(),
                                     prompt_id=prompt["prompt_id"], dataset_row_id=prompt["dataset_row_id"],
                                     token_position=position, token_id=prompt["input_ids"][position],
                                     original_valid_length=prompt["original_valid_length"], original_input_length=prompt["input_length"],
                                     phase="PREFILL_FORWARD", module_key=self.key, forward_id=forward))
        observation = dict(forward_id=forward, input_shape=list(value.shape), input_dtype=str(value.dtype),
                           original_input_length=prompt["input_length"], selected_positions=positions,
                           sample_count=len(positions), input_raw_sha256=raw_sha(selected),
                           internal_right_padding=expected_length - prompt["input_length"],
                           padding_or_special_tokens_selected=False)
        self.observations.append(observation)
        self.log("hook_capture", module_key=self.key, module_path=self.path, **observation)

    def save_operands(self, root, requested):
        weight = self.module.weight
        if weight.dtype != self.torch.int8:
            raise RuntimeError("target weight changed dtype during inference")
        array = weight.detach().cpu().contiguous().numpy()
        after = raw_sha(array)
        if after != self.weight_hash:
            raise RuntimeError("target weight changed during healthy capture")
        np.save(str(self.folder / "W_int8.npy"), array, allow_pickle=False)
        saved = np.load(str(self.folder / "W_int8.npy"), allow_pickle=False, mmap_mode="r")
        if raw_sha(saved) != self.weight_hash:
            raise RuntimeError("serialized W orientation/value differs from target.weight")
        x = np.ascontiguousarray(np.concatenate(self.chunks, axis=0))
        if x.dtype != np.int8 or len(x) != len(self.samples):
            raise RuntimeError("operand/sample alignment failed")
        np.save(str(self.folder / "X_int8.npy"), x, allow_pickle=False)
        jsonl_save(self.folder / "samples.jsonl", self.samples)
        info = dict(module_key=self.key, model_module_path=self.path,
                    module_class=self.module.__class__.__module__ + "." + self.module.__class__.__name__,
                    requested_vectors=requested, actual_vectors=len(x),
                    W=array_record(root, self.folder / "W_int8.npy", saved),
                    X=array_record(root, self.folder / "X_int8.npy", x),
                    samples_file=str((self.folder / "samples.jsonl").relative_to(root)),
                    quant_metadata_file=str((self.folder / "quant_metadata.json").relative_to(root)),
                    quant_buffers_file=str((self.folder / "quant_buffers.npz").relative_to(root)),
                    capture_evidence=dict(weight_dtype=str(weight.dtype), input_dtype="torch.int8",
                                          input_shape=self.observations[-1]["input_shape"],
                                          source_weight_raw_sha256=self.weight_hash,
                                          source_weight_raw_sha256_after=after,
                                          loaded_from_checkpoint=True, weight_is_buffer=self.weight_is_buffer,
                                          foreign_target_hooks_before_capture=0, hook_mutates_input=False,
                                          hook_observations=self.observations))
        self.chunks = []
        return info, x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-id", default="mit-han-lab/opt-6.7b-smoothquant")
    parser.add_argument("--model-revision", default=MODEL_COMMIT)
    parser.add_argument("--tokenizer-id", default="facebook/opt-6.7b")
    parser.add_argument("--tokenizer-revision", default="main")
    parser.add_argument("--dataset-id", default="Salesforce/wikitext")
    parser.add_argument("--dataset-config", default="wikitext-2-raw-v1")
    parser.add_argument("--dataset-revision", default="main")
    parser.add_argument("--split", default="test")
    parser.add_argument("--layers", default="15")
    parser.add_argument("--projections", default="q_proj")
    parser.add_argument("--vectors-per-module", type=int, default=32)
    parser.add_argument("--max-input-tokens", type=int, default=128)
    parser.add_argument("--max-vectors-per-prompt", type=int, default=32)
    parser.add_argument("--min-valid-tokens", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--phase", choices=("prefill",), default="prefill")
    parser.add_argument("--seed", type=int, default=20261104)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache-dir", default=os.environ.get("HF_HOME"))
    parser.add_argument("--dataset-cache-dir", default=os.environ.get("HF_DATASETS_CACHE"))
    parser.add_argument("--smoothquant-source", type=Path)
    parser.add_argument("--torch-int-source", type=Path)
    parser.add_argument("--smoothquant-commit", default=SMOOTHQUANT_COMMIT)
    parser.add_argument("--torch-int-commit", default=TORCH_INT_COMMIT)
    parser.add_argument("--floating-dtype", choices=("auto", "float16", "float32"), default="float32")
    parser.add_argument("--warmup-forwards", type=int, default=1)
    parser.add_argument("--reference-chunk-vectors", type=int, default=32)
    parser.add_argument("--reference-workers", type=int, default=1)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    layers, projections = parse_csv(args.layers, int), parse_csv(args.projections)
    if args.batch_size != 1 or any(p not in ("q_proj", "out_proj") for p in projections):
        parser.error("this exact capture contract requires batch1 and q_proj/out_proj")
    if min(args.vectors_per_module, args.max_input_tokens, args.max_vectors_per_prompt,
           args.reference_chunk_vectors, args.reference_workers) < 1 or args.warmup_forwards < 0:
        parser.error("positive counts and nonnegative warmup required")
    if any(layer < 0 or layer > 31 for layer in layers):
        parser.error("OPT6.7B layer indices must be0..31")
    data_root = os.environ.get("WX_DATA_ROOT")
    if args.out is None:
        if not data_root:
            parser.error("provide --out or WX_DATA_ROOT")
        args.out = Path(data_root) / ("capture_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ"))
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    log_stream = (output / "capture.log").open("w", encoding="utf-8")
    def log(event, **values):
        row = dict(event=event, at=utc_now(), **values)
        line = json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False)
        log_stream.write(line + "\n");log_stream.flush()
        print(line, flush=True)
    module_paths = {"layer%d_%s" % (layer, proj): "model.decoder.layers.%d.self_attn.%s" % (layer, proj)
                    for layer in layers for proj in projections}
    manifest = dict(schema_version="real_int8_wx_capture_v1", run_id=output.name,
                    status="CAPTURE_IN_PROGRESS", capture_kind="REAL_W8A8_OPERANDS",
                    phase="PREFILL_FORWARD", started_at=utc_now(), requested_module_keys=list(module_paths),
                    requested_vectors_per_module=args.vectors_per_module, seed=args.seed,
                    batch_size=1, max_input_tokens=args.max_input_tokens,
                    max_vectors_per_prompt=args.max_vectors_per_prompt,
                    warmup_forwards=args.warmup_forwards, warmup_included_in_samples=False,
                    selection_rule="seeded corpus permutation without replacement; valid non-special token positions sampled without replacement per document",
                    byte_encoding=dict(int8="signed two's complement", int64="signed little endian"),
                    prompts_file="prompts.jsonl", environment_file="environment.json",
                    capture_log_file="capture.log", modules={}, artifacts={})
    json_save(output / "manifest.json", manifest)
    handles = []
    try:
        import torch
        import smoothquant
        import torch_int
        import torch_int._CUDA as native_extension
        from smoothquant.opt import Int8OPTForCausalLM
        from transformers import AutoTokenizer
        from huggingface_hub import HfApi, hf_hub_download
        from datasets import load_dataset
        if not args.device.startswith("cuda") or not torch.cuda.is_available():
            raise RuntimeError("actual torch-int CUDA path requires an available CUDA GPU")
        random.seed(args.seed);np.random.seed(args.seed);torch.manual_seed(args.seed)
        torch.cuda.set_device(torch.device(args.device))
        torch.cuda.reset_peak_memory_stats(args.device)
        software = dict(smoothquant=source_provenance(smoothquant, args.smoothquant_source,
                        args.smoothquant_commit, output, "smoothquant"),
                        torch_int=source_provenance(torch_int, args.torch_int_source,
                        args.torch_int_commit, output, "torch_int"))
        software["torch_int"]["loaded_extension"] = str(Path(native_extension.__file__).resolve())
        software["torch_int"]["loaded_extension_sha256"] = sha_file(native_extension.__file__)
        # Bind actual imported layer implementations too, not just __init__.py.
        for name in ("smoothquant.opt", "torch_int.nn.linear", "torch_int.nn.fused", "torch_int.nn.bmm"):
            path = Path(importlib.import_module(name).__file__).resolve()
            software.setdefault("imported_sources", {})[name] = dict(file=str(path), sha256=sha_file(path))
            source_key = "smoothquant" if name.startswith("smoothquant.") else "torch_int"
            declared = Path(software[source_key]["source_root"]).joinpath(*name.split(".")).with_suffix(".py")
            if not declared.is_file() or sha_file(declared) != sha_file(path):
                raise RuntimeError("loaded module differs from declared healthy source: " + name)
        manifest["software"] = software
        api = HfApi()
        model_revision, model_info = resolve_revision(api, args.model_id, args.model_revision, "model")
        tokenizer_revision, tokenizer_info = resolve_revision(api, args.tokenizer_id, args.tokenizer_revision, "model")
        corpus_revision, corpus_info = resolve_revision(api, args.dataset_id, args.dataset_revision, "dataset")
        manifest["model"] = dict(id=args.model_id, revision=model_revision,
                                 class_name="smoothquant.opt.Int8OPTForCausalLM",
                                 **repository_license(model_info))
        manifest["tokenizer"] = dict(id=args.tokenizer_id, revision=tokenizer_revision,
                                     truncation_side="right", use_fast=True,
                                     **repository_license(tokenizer_info))
        tokenizer = AutoTokenizer.from_pretrained(args.tokenizer_id, revision=tokenizer_revision,
                                                  cache_dir=args.cache_dir, use_fast=True)
        tokenizer.truncation_side = "right"
        dataset, corpus_files = load_corpus(args, api, hf_hub_download, load_dataset, corpus_revision)
        card = getattr(corpus_info, "cardData", None) or {}
        if hasattr(card, "to_dict"):
            card = card.to_dict()
        license_value = card.get("license", "unavailable") if hasattr(card, "get") else "unavailable"
        manifest["corpus"] = dict(id=args.dataset_id, config=args.dataset_config, split=args.split,
                                  revision=corpus_revision, fingerprint=getattr(dataset, "_fingerprint", None),
                                  license=license_value, provenance=corpus_files)
        prompts, remaining = plan_prompts(dataset, tokenizer, args, corpus_revision)
        manifest["tokenizer"]["special_token_ids_excluded"] = list(tokenizer.all_special_ids)
        manifest["planned_vectors_per_module"] = args.vectors_per_module - remaining
        jsonl_save(output / "prompts.jsonl", prompts)
        checkpoint = hf_hub_download(args.model_id, filename="pytorch_model.bin", revision=model_revision,
                                      cache_dir=args.cache_dir)
        audit = checkpoint_weight_audit(torch, checkpoint, module_paths, log)
        manifest["checkpoint"] = dict(file="pytorch_model.bin", local_cache_path=str(checkpoint),
                                      bytes=Path(checkpoint).stat().st_size,
                                      checkpoint_target_weights=audit)
        load_dtype = args.floating_dtype if args.floating_dtype == "auto" else getattr(torch, args.floating_dtype)
        log("model_load_start", id=args.model_id, revision=model_revision, floating_dtype=args.floating_dtype)
        load_started = time.monotonic()
        model, loading_info = Int8OPTForCausalLM.from_pretrained(args.model_id, revision=model_revision,
                                                               cache_dir=args.cache_dir, torch_dtype=load_dtype,
                                                               output_loading_info=True)
        invalid_missing = [name for name in loading_info.get("missing_keys", [])
                           if name != "lm_head.weight"]
        if invalid_missing or loading_info.get("mismatched_keys"):
            raise RuntimeError("model has unloaded/random or mismatched computation state: "
                               + str(invalid_missing or loading_info["mismatched_keys"]))
        if "lm_head.weight" in loading_info.get("missing_keys", []):
            if model.lm_head.weight.data_ptr() != model.model.decoder.embed_tokens.weight.data_ptr():
                raise RuntimeError("missing lm_head is not genuinely tied to loaded embeddings")
        for name in ("missing_keys", "mismatched_keys", "error_msgs"):
            values = loading_info.get(name, [])
            if name == "error_msgs" and values:
                raise RuntimeError("model loading errors: " + str(values))
            for value in values:
                text = str(value)
                if any(path + "." in text for path in module_paths.values()):
                    raise RuntimeError("target module checkpoint loading failed: " + text)
        manifest["model"]["loading_info"] = loading_info
        manifest["model"]["load_elapsed_seconds"] = time.monotonic() - load_started
        if (model.config.hidden_size, model.config.num_hidden_layers) != (4096, 32):
            raise RuntimeError("actual model is not the requested4096-hidden32-layer OPT")
        loaded_state = model.state_dict()
        for target in audit.values():
            for name, witness in target["related_quantization_state"].items():
                if name not in loaded_state:
                    raise RuntimeError("related quantization state not loaded: " + name)
                values = loaded_state[name].detach().cpu().contiguous().numpy()
                if list(values.shape) != witness["shape"] or raw_sha(values.astype("<f8")) != witness["value_sha256_float64"]:
                    raise RuntimeError("loading changed calibrated quantization values: " + name)
        del loaded_state
        manifest["model"]["related_quantization_values_preserved"] = True
        captures = {}
        for key, path in module_paths.items():
            folder = output / "modules" / key;folder.mkdir(parents=True, exist_ok=False)
            module = submodule(model, path)
            expected = "W8A8B8O8Linear" if path.endswith("q_proj") else "W8A8BFP32OFP32Linear"
            if module.__class__.__name__ != expected or not module.__class__.__module__.startswith("torch_int."):
                raise RuntimeError("target does not use the expected actual INT8 implementation: " + path)
            captures[key] = Capture(torch, key, path, module, folder, audit[key], log)
        # Device movement only: no global dtype cast and no re-quantization.
        model.eval();model.to(device=torch.device(args.device))
        for capture in captures.values():
            if capture.module.weight.dtype != torch.int8:
                raise RuntimeError("INT8 weight buffer changed during device placement")
        environment = dict(python=sys.version, platform=sys.platform, argv=sys.argv,
                           torch_version=torch.__version__, torch_build_cuda=torch.version.cuda,
                           device=str(torch.device(args.device)),
                           gpu_name=torch.cuda.get_device_properties(args.device).name,
                           gpu_total_memory_bytes=torch.cuda.get_device_properties(args.device).total_memory,
                           gpu_compute_capability=list(torch.cuda.get_device_capability(args.device)),
                           process_gpu_visibility={key: os.environ.get(key) for key in
                               ("CUDA_VISIBLE_DEVICES", "NVIDIA_VISIBLE_DEVICES")},
                           capture_source_sha256=sha_file(Path(__file__)),
                           capture_helpers_sha256=sha_file(Path(__file__).with_name("capture_helpers.py")),
                           software=software, floating_dtype=args.floating_dtype,
                           model_execution="healthy evaluation forward, no fault injection, no training",
                           source_commit=git_value(Path(__file__).resolve().parent, "rev-parse", "HEAD"))
        json_save(output / "environment.json", environment)
        def run_prompt(prompt):
            ids = torch.tensor([prompt["input_ids"]], dtype=torch.long, device=args.device)
            mask = torch.tensor([prompt["attention_mask"]], dtype=torch.long, device=args.device)
            with torch.inference_mode():
                result = model(input_ids=ids, attention_mask=mask, use_cache=False,
                               output_attentions=False, output_hidden_states=False)
            del result
            torch.cuda.synchronize(args.device)
        for warmup in range(args.warmup_forwards):
            run_prompt(prompts[0]);log("warmup_complete", warmup_index=warmup, captured=False)
        for capture in captures.values():
            handles.append(capture.module.register_forward_pre_hook(capture.hook))
        for prompt in prompts:
            for capture in captures.values():capture.prompt = prompt
            forward_started = time.monotonic()
            run_prompt(prompt)
            for capture in captures.values():
                if capture.calls.get(prompt["forward_id"]) != 1:
                    raise RuntimeError("target was not executed exactly once: " + capture.path)
                capture.prompt = None
            log("capture_forward_complete", forward_id=prompt["forward_id"],
                selected_vectors=len(prompt["selected_positions"]),
                elapsed_seconds=time.monotonic() - forward_started)
        for handle in handles:handle.remove()
        handles = []
        after_state = model.state_dict()
        for target in audit.values():
            for name, witness in target["related_quantization_state"].items():
                values = after_state[name].detach().cpu().contiguous().numpy()
                if list(values.shape) != witness["shape"] or raw_sha(values.astype("<f8")) != witness["value_sha256_float64"]:
                    raise RuntimeError("healthy inference changed calibrated quantization values: " + name)
        del after_state
        manifest["model"]["related_quantization_values_preserved_after_forward"] = True
        saved_x = {}
        for key, capture in captures.items():
            quant_metadata(torch, model, capture.module, capture.path,
                           capture.path.rsplit(".", 1)[-1], capture.folder)
            manifest["modules"][key], saved_x[key] = capture.save_operands(output, args.vectors_per_module)
            capture.module = None
        environment["peak_gpu_allocated_bytes"] = torch.cuda.max_memory_allocated(args.device)
        json_save(output / "environment.json", environment)
        del model
        gc.collect();torch.cuda.empty_cache()
        for key, info in manifest["modules"].items():
            folder = output / "modules" / key
            log("reference_start", module_key=key, vectors=info["actual_vectors"])
            y, reference = write_reference(folder / "W_int8.npy", saved_x[key],
                                             folder / "Y_ref_int64.npy",
                                             args.reference_chunk_vectors, args.reference_workers)
            info["Y_ref"] = array_record(output, folder / "Y_ref_int64.npy", y)
            info["reference_computation"] = reference
            log("reference_complete", module_key=key, **reference)
            del y
            for name in ("samples.jsonl", "quant_metadata.json", "quant_buffers.npz"):
                record = file_record(output, folder / name)
                manifest["artifacts"][record["file"]] = record
        manifest["status"] = "PARTIAL_CAPTURED_PENDING_VALIDATION" if remaining else "CAPTURED_PENDING_VALIDATION"
        manifest["finished_at"] = utc_now()
        manifest["elapsed_seconds"] = time.monotonic() - started
        manifest["actual_vectors_per_module"] = {key: info["actual_vectors"] for key, info in manifest["modules"].items()}
        if remaining:
            manifest["partial_reason"] = "eligible real corpus exhausted; no repeated/fabricated vectors added"
        for name in ("prompts.jsonl", "environment.json"):
            record = file_record(output, output / name);manifest["artifacts"][name] = record
        log("capture_complete_pending_independent_validation", status=manifest["status"],
            counts=manifest["actual_vectors_per_module"], phase="PREFILL_FORWARD")
        log_stream.close()
        manifest["artifacts"]["capture.log"] = file_record(output, output / "capture.log")
        json_save(output / "manifest.json", manifest)
        return 0
    except BaseException as error:
        for handle in handles:
            handle.remove()
        manifest.update(status="FAILED", failed_at=utc_now(),
                        error=type(error).__name__ + ": " + str(error),
                        elapsed_seconds=time.monotonic() - started)
        if not log_stream.closed:
            log("capture_failed", error=manifest["error"]);log_stream.close()
        (output / "failure.txt").write_text(traceback.format_exc(), encoding="utf-8")
        json_save(output / "manifest.json", manifest)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
