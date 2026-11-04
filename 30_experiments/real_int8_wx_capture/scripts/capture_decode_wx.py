#!/usr/bin/env python3
"""Capture real batch-one, one-token autoregressive INT8 OPT operands.

The original prefill producer is imported for checkpoint/provenance and portable
serialization helpers only. No prefill operand is selected by this producer.
"""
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
import shutil
import sys
import time
import traceback

import numpy as np

from capture_helpers import (array_record, file_record, git_value, json_save,
                             jsonl_save, raw_sha, sha_file, source_provenance,
                             write_reference)
from capture_wx import (Capture, MODEL_COMMIT, SMOOTHQUANT_COMMIT,
                        TORCH_INT_COMMIT, checkpoint_weight_audit, load_corpus,
                        parse_csv, quant_metadata, repository_license,
                        resolve_revision, submodule, utc_now)


PHASE = "DECODE_AUTOREGRESSIVE"
TOKENIZER_COMMIT = "a45aa65bbeb77c1558bc99bedc6779195462dab0"
CORPUS_COMMIT = "b08601e04326c79dfdd32d625aee71d232d685c3"


def checked_cache(torch, past, expected_length=None):
    """Record the actual unpadded cache of every layer, never infer its length."""
    if not isinstance(past, (tuple, list)) or len(past) != 32:
        raise RuntimeError("decode requires actual canonical KV for all32 layers")
    keys, values, lengths = [], [], []
    for index, pair in enumerate(past):
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise RuntimeError("invalid key/value tuple at layer%d" % index)
        key, value = pair
        if (not torch.is_tensor(key) or not torch.is_tensor(value)
                or key.dtype != torch.int8 or value.dtype != torch.int8
                or key.ndim != 4 or tuple(key.shape) != tuple(value.shape)
                or tuple(key.shape[:2]) != (1, 32) or key.shape[3] != 128):
            raise RuntimeError("canonical cache must contain actual [1,32,L,128] INT8 K/V")
        keys.append(list(key.shape)); values.append(list(value.shape))
        lengths.append(int(key.shape[2]))
    if len(set(lengths)) != 1 or (expected_length is not None and lengths[0] != expected_length):
        raise RuntimeError("canonical KV lengths disagree or include unexpected padding: " + str(lengths))
    return dict(length=lengths[0], layer_count=32, key_dtype="torch.int8",
                value_dtype="torch.int8", key_shapes=keys, value_shapes=values,
                canonical_unpadded=True)


def prompt_candidates(dataset, tokenizer, args, revision):
    order = list(range(len(dataset)))
    random.Random(args.seed).shuffle(order)
    for row_id in order:
        source_text = dataset[row_id].get("text")
        if not isinstance(source_text, str):
            raise RuntimeError("corpus row lacks real string text")
        text = source_text.strip()
        if not text or re.fullmatch(r"=+\s*[^\n]*?\s*=+", text):
            continue
        encoded = tokenizer(text, add_special_tokens=True, truncation=True,
                            max_length=args.max_input_tokens, padding=False,
                            return_attention_mask=True, return_special_tokens_mask=True)
        ids, mask = list(encoded["input_ids"]), list(encoded["attention_mask"])
        if len(ids) != len(mask) or any(value != 1 for value in mask):
            raise RuntimeError("batch-one unpadded prompt mask is invalid")
        if sum(token not in set(tokenizer.all_special_ids) for token in ids) < args.min_valid_tokens:
            continue
        full_ids = tokenizer(text, add_special_tokens=True, truncation=False,
                             return_attention_mask=False)["input_ids"]
        if list(full_ids[:len(ids)]) != ids:
            raise RuntimeError("prompt is not an exact right-truncated document prefix")
        yield dict(prompt_id="wiki_%07d" % row_id, dataset_row_id=row_id,
                   text=text, source_text=source_text,
                   text_preprocessing="strip_leading_trailing_whitespace",
                   prompt_input_ids=ids, prompt_attention_mask=mask,
                   prompt_special_tokens_mask=list(encoded["special_tokens_mask"]),
                   original_document_token_count=len(full_ids),
                   truncated_tail_tokens=max(0, len(full_ids) - len(ids)),
                   corpus_revision=revision, phase=PHASE, decode_steps=[])


class DecodeCapture(Capture):
    """Retain exact W saving/audit; select only actual M=1 decode calls."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.step = None

    def hook(self, module, inputs):
        # Prompt prefill, warmup and full-prefix controls are deliberately
        # unselected. Their target activations never enter X_int8.npy.
        if self.step is None:
            return
        torch, step, prompt = self.torch, self.step, self.prompt
        if prompt is None or len(inputs) != 1 or not torch.is_tensor(inputs[0]):
            raise RuntimeError("decode hook outside declared real token step")
        value = inputs[0]
        if value.dtype != torch.int8 or tuple(value.shape) != (1, 1, 4096):
            raise RuntimeError("projection must execute actualM1 without tokenpadding: %s %s %s" %
                               (self.path, str(value.dtype), tuple(value.shape)))
        forward = step["forward_id"]
        self.calls[forward] = self.calls.get(forward, 0) + 1
        if self.calls[forward] != 1:
            raise RuntimeError("projection executed multiple times in one decode step")
        selected = value[0].detach().cpu().contiguous().numpy()
        if selected.dtype != np.int8 or selected.shape != (1, 4096):
            raise RuntimeError("actual decode operand changed dtype/shape")
        self.chunks.append(selected.copy())
        self.samples.append(dict(array_row=len(self.samples), sample_id=step["sample_id"],
                                 prompt_id=prompt["prompt_id"], dataset_row_id=prompt["dataset_row_id"],
                                 decode_step_index=step["step_index"], token_position=step["absolute_position"],
                                 input_token_id=step["input_token_id"], token_id=step["input_token_id"],
                                 original_valid_length=1, original_input_length=1,
                                 prompt_valid_length=len(prompt["prompt_input_ids"]),
                                 phase=PHASE, module_key=self.key, forward_id=forward))
        observation = dict(forward_id=forward, prompt_id=prompt["prompt_id"],
                           decode_step_index=step["step_index"], input_token_id=step["input_token_id"],
                           input_shape=list(value.shape), input_dtype=str(value.dtype),
                           original_input_length=1, selected_positions=[0], sample_count=1,
                           input_raw_sha256=raw_sha(selected), internal_right_padding=0,
                           padding_or_special_tokens_selected=False,
                           cache_length_before=step["cache_length_before"],
                           cache_length_after=step["cache_length_before"] + 1,
                           use_cache=True, past_key_values_present=True)
        self.observations.append(observation)
        self.log("hook_capture", module_key=self.key, module_path=self.path, **observation)


def compare_full_prefix(torch, model, captures, prompt, consumed, decode_logits, step, device):
    """Teacher-force exactly the already generated prefix; record differences.

    INT8 and floating-point kernels can depend on matrix shape. This control
    reports actual mismatches and greedy choices, never assumes bitwise equality.
    It is not a selected capture forward and does not alter the canonical cache.
    """
    reference_x, handles = {}, []
    ids = prompt["prompt_input_ids"] + consumed
    def hook_for(key):
        def hook(module, inputs):
            value = inputs[0]
            if value.dtype != torch.int8 or tuple(value.shape) != (1, len(ids), 4096):
                raise RuntimeError("full-prefix control observed wrong actual INT8 input")
            if key in reference_x:
                raise RuntimeError("duplicate projection in full-prefix control")
            reference_x[key] = value[0, -1:].detach().cpu().contiguous().numpy().copy()
        return hook
    for key, capture in captures.items():
        handles.append(capture.module.register_forward_pre_hook(hook_for(key)))
    try:
        tensor = torch.tensor([ids], dtype=torch.long, device=device)
        with torch.inference_mode():
            result = model(input_ids=tensor, attention_mask=torch.ones_like(tensor),
                           use_cache=False, output_attentions=False, output_hidden_states=False)
        logits = result.logits[:, -1, :].detach().float()
        if not torch.isfinite(logits).all():
            raise RuntimeError("nonfinite full-prefix control logits")
        metrics = {}
        for key, capture in captures.items():
            reference, actual = reference_x[key], capture.chunks[-1]
            difference = reference.astype(np.int16) - actual.astype(np.int16)
            metrics[key] = dict(compared_int8_values=int(difference.size),
                                differing_values=int(np.count_nonzero(difference)),
                                max_absolute_difference=int(np.max(np.abs(difference))),
                                exact_equal=bool(np.array_equal(reference, actual)),
                                cached_decode_raw_sha256=raw_sha(actual),
                                full_prefix_raw_sha256=raw_sha(reference))
        return dict(prompt_id=prompt["prompt_id"], decode_step_index=step["step_index"],
                    decode_step_number=step["step_index"] + 1, forward_id=step["forward_id"],
                    prefix_input_ids=ids, prefix_length=len(ids), capture_kind="MODEL_REFERENCE_CONTROL_NOT_CAPTURED_OPERANDS",
                    full_prefix_use_cache=False, selected_for_capture=False,
                    decode_next_token_id=int(decode_logits.argmax(dim=-1).item()),
                    full_prefix_next_token_id=int(logits.argmax(dim=-1).item()),
                    greedy_next_token_equal=bool(torch.equal(decode_logits.argmax(dim=-1), logits.argmax(dim=-1))),
                    max_absolute_logit_difference=float((decode_logits - logits).abs().max().item()),
                    modules=metrics)
    finally:
        for handle in handles:
            handle.remove()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-id", default="mit-han-lab/opt-6.7b-smoothquant")
    parser.add_argument("--model-revision", default=MODEL_COMMIT)
    parser.add_argument("--tokenizer-id", default="facebook/opt-6.7b")
    parser.add_argument("--tokenizer-revision", default=TOKENIZER_COMMIT)
    parser.add_argument("--dataset-id", default="Salesforce/wikitext")
    parser.add_argument("--dataset-config", default="wikitext-2-raw-v1")
    parser.add_argument("--dataset-revision", default=CORPUS_COMMIT)
    parser.add_argument("--split", default="test")
    parser.add_argument("--layers", default="15")
    parser.add_argument("--projections", default="q_proj")
    parser.add_argument("--vectors-per-module", type=int, default=32)
    parser.add_argument("--max-input-tokens", type=int, default=128)
    parser.add_argument("--max-decode-steps-per-prompt", type=int, default=32)
    parser.add_argument("--min-valid-tokens", type=int, default=16)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--phase", choices=("decode",), default="decode")
    parser.add_argument("--seed", type=int, default=20261104)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache-dir", default=os.environ.get("HF_HOME"))
    parser.add_argument("--dataset-cache-dir", default=os.environ.get("HF_DATASETS_CACHE"))
    parser.add_argument("--smoothquant-source", type=Path)
    parser.add_argument("--torch-int-source", type=Path)
    parser.add_argument("--smoothquant-commit", default=SMOOTHQUANT_COMMIT)
    parser.add_argument("--torch-int-commit", default=TORCH_INT_COMMIT)
    parser.add_argument("--warmup-forwards", type=int, default=1)
    parser.add_argument("--reference-chunk-vectors", type=int, default=32)
    parser.add_argument("--reference-workers", type=int, default=6)
    parser.add_argument("--prefix-control-steps", default="1,2,16,17")
    parser.add_argument("--native-control-report", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    layers, projections = parse_csv(args.layers, int), parse_csv(args.projections)
    control_steps = parse_csv(args.prefix_control_steps, int)
    if args.batch_size != 1 or any(p not in ("q_proj", "out_proj") for p in projections):
        parser.error("this decode contract requires batch1 and q_proj/out_proj")
    if any(layer < 0 or layer > 31 for layer in layers):
        parser.error("OPT6.7B layers must be0..31")
    if min(args.vectors_per_module, args.max_input_tokens, args.max_decode_steps_per_prompt,
           args.min_valid_tokens, args.reference_chunk_vectors, args.reference_workers, min(control_steps)) < 1 or args.warmup_forwards < 0:
        parser.error("positive counts and nonnegative warmup required")
    if args.max_input_tokens + args.max_decode_steps_per_prompt > 2048:
        parser.error("prompt+decode must fit the checkpoint2048-token context")
    output = args.out.resolve(); output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    log_stream = (output / "capture.log").open("w", encoding="utf-8")
    def log(event, **values):
        line = json.dumps(dict(event=event, at=utc_now(), **values), ensure_ascii=False,
                          sort_keys=True, allow_nan=False)
        log_stream.write(line + "\n"); log_stream.flush(); print(line, flush=True)
    paths = {"layer%d_%s" % (layer, proj): "model.decoder.layers.%d.self_attn.%s" % (layer, proj)
             for layer in layers for proj in projections}
    manifest = dict(schema_version="real_int8_wx_capture_v1", run_id=output.name,
                    status="CAPTURE_IN_PROGRESS", capture_kind="REAL_W8A8_OPERANDS", phase=PHASE,
                    started_at=utc_now(), requested_module_keys=list(paths),
                    requested_vectors_per_module=args.vectors_per_module, seed=args.seed, batch_size=1,
                    max_input_tokens=args.max_input_tokens,
                    max_decode_steps_per_prompt=args.max_decode_steps_per_prompt,
                    warmup_forwards=args.warmup_forwards, warmup_included_in_samples=False,
                    prefill_included_in_samples=False,
                    selection_rule="seeded real corpus permutation without replacement; sequential actual greedy generated non-special tokens; prompt prefill excluded",
                    byte_encoding=dict(int8="signed two's complement", int64="signed little endian"),
                    generation=dict(strategy="greedy_argmax", model_eval=True, use_cache=True,
                                    batch_size=1, decode_input_shape=[1, 1],
                                    max_decode_steps_per_prompt=args.max_decode_steps_per_prompt,
                                    canonical_cache_growth_per_step=1, capture_special_tokens=False),
                    prompts_file="prompts.jsonl", environment_file="environment.json",
                    capture_log_file="capture.log", modules={}, artifacts={}, source_code={})
    json_save(output / "manifest.json", manifest)
    handles = []
    try:
        import torch
        import smoothquant
        import torch_int
        import torch_int._CUDA as extension
        from smoothquant.opt import Int8OPTForCausalLM
        from transformers import AutoTokenizer
        from huggingface_hub import HfApi, hf_hub_download
        from datasets import load_dataset
        from decode_adapter import install_decode_adapter
        if not args.device.startswith("cuda") or not torch.cuda.is_available():
            raise RuntimeError("real torch-int decode requires actual CUDA")
        random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
        torch.cuda.set_device(torch.device(args.device)); torch.cuda.reset_peak_memory_stats(args.device)
        for name in ("capture_decode_wx.py", "decode_adapter.py", "capture_wx.py", "capture_helpers.py"):
            source = Path(__file__).with_name(name)
            destination = output / "provenance" / "code" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(source), str(destination))
            manifest["source_code"][name] = file_record(output, destination)
        if args.native_control_report:
            destination = output / "provenance" / "decode_native_control.json"
            shutil.copyfile(str(args.native_control_report), str(destination))
            manifest["native_control_report"] = file_record(output, destination)
        software = dict(smoothquant=source_provenance(smoothquant, args.smoothquant_source,
                        args.smoothquant_commit, output, "smoothquant"),
                        torch_int=source_provenance(torch_int, args.torch_int_source,
                        args.torch_int_commit, output, "torch_int"))
        software["torch_int"].update(loaded_extension=str(Path(extension.__file__).resolve()),
                                     loaded_extension_sha256=sha_file(extension.__file__))
        for name in ("smoothquant.opt", "torch_int.nn.linear", "torch_int.nn.fused", "torch_int.nn.bmm"):
            path = Path(importlib.import_module(name).__file__).resolve()
            software.setdefault("imported_sources", {})[name] = dict(file=str(path), sha256=sha_file(path))
            key = "smoothquant" if name.startswith("smoothquant.") else "torch_int"
            declared = Path(software[key]["source_root"]).joinpath(*name.split(".")).with_suffix(".py")
            if not declared.is_file() or sha_file(declared) != sha_file(path):
                raise RuntimeError("imported source differs from declared official implementation: " + name)
        manifest["software"] = software
        api = HfApi()
        model_revision, model_info = resolve_revision(api, args.model_id, args.model_revision, "model")
        tokenizer_revision, tokenizer_info = resolve_revision(api, args.tokenizer_id, args.tokenizer_revision, "model")
        corpus_revision, corpus_info = resolve_revision(api, args.dataset_id, args.dataset_revision, "dataset")
        manifest["model"] = dict(id=args.model_id, revision=model_revision,
                                 class_name="smoothquant.opt.Int8OPTForCausalLM", **repository_license(model_info))
        manifest["tokenizer"] = dict(id=args.tokenizer_id, revision=tokenizer_revision,
                                     truncation_side="right", use_fast=True, **repository_license(tokenizer_info))
        tokenizer = AutoTokenizer.from_pretrained(args.tokenizer_id, revision=tokenizer_revision,
                                                  cache_dir=args.cache_dir, use_fast=True)
        tokenizer.truncation_side = "right"
        special_ids = set(int(i) for i in tokenizer.all_special_ids)
        manifest["tokenizer"]["special_token_ids_excluded"] = sorted(special_ids)
        manifest["generation"]["eos_token_id"] = tokenizer.eos_token_id
        dataset, corpus_files = load_corpus(args, api, hf_hub_download, load_dataset, corpus_revision)
        manifest["corpus"] = dict(id=args.dataset_id, config=args.dataset_config, split=args.split,
                                  revision=corpus_revision, fingerprint=getattr(dataset, "_fingerprint", None),
                                  provenance=corpus_files, **repository_license(corpus_info))
        candidates = iter(prompt_candidates(dataset, tokenizer, args, corpus_revision))
        first_prompt = next(candidates, None)
        if first_prompt is None:
            raise RuntimeError("no eligible real corpus prompt; no fabricated decode data")
        checkpoint = hf_hub_download(args.model_id, filename="pytorch_model.bin", revision=model_revision,
                                      cache_dir=args.cache_dir)
        audit = checkpoint_weight_audit(torch, checkpoint, paths, log)
        manifest["checkpoint"] = dict(file="pytorch_model.bin", local_cache_path=str(checkpoint),
                                      bytes=Path(checkpoint).stat().st_size, checkpoint_target_weights=audit)
        log("model_load_start", id=args.model_id, revision=model_revision, floating_dtype="float32")
        load_started = time.monotonic()
        model, loading = Int8OPTForCausalLM.from_pretrained(args.model_id, revision=model_revision,
                    cache_dir=args.cache_dir, torch_dtype=torch.float32, output_loading_info=True)
        missing = [name for name in loading.get("missing_keys", []) if name != "lm_head.weight"]
        if missing or loading.get("mismatched_keys") or loading.get("error_msgs"):
            raise RuntimeError("incomplete actual checkpoint loading: " + str(loading))
        if "lm_head.weight" in loading.get("missing_keys", []) and model.lm_head.weight.data_ptr() != model.model.decoder.embed_tokens.weight.data_ptr():
            raise RuntimeError("missing lm_head is not tied to loaded embeddings")
        manifest["model"].update(loading_info=loading, load_elapsed_seconds=time.monotonic() - load_started)
        if (model.config.hidden_size, model.config.num_hidden_layers, model.config.num_attention_heads) != (4096, 32, 32):
            raise RuntimeError("not the requested32-layer4096-hiddenOPT model")
        def audit_quantization():
            state = model.state_dict()
            for target in audit.values():
                for name, witness in target["related_quantization_state"].items():
                    values = state[name].detach().cpu().contiguous().numpy()
                    if list(values.shape) != witness["shape"] or raw_sha(values.astype("<f8")) != witness["value_sha256_float64"]:
                        raise RuntimeError("calibrated quantization state changed: " + name)
        audit_quantization(); manifest["model"]["related_quantization_values_preserved"] = True
        captures = {}
        for key, path in paths.items():
            folder = output / "modules" / key; folder.mkdir(parents=True, exist_ok=False)
            module = submodule(model, path)
            expected = "W8A8B8O8Linear" if path.endswith("q_proj") else "W8A8BFP32OFP32Linear"
            if module.__class__.__name__ != expected or not module.__class__.__module__.startswith("torch_int."):
                raise RuntimeError("decode target is not original torch-int INT8 Linear")
            captures[key] = DecodeCapture(torch, key, path, module, folder, audit[key], log)
        adapter = install_decode_adapter(model)
        if not isinstance(adapter, dict):
            raise RuntimeError("decode adapter must expose JSON-compatible actual configuration/counters")
        manifest["decode_compatibility"] = dict(applied=True,
                    adapter_file=manifest["source_code"]["decode_adapter.py"]["file"],
                    adapter_sha256=manifest["source_code"]["decode_adapter.py"]["sha256"],
                    official_source_files_modified=False, metadata=adapter)
        if "native_control_report" in manifest:
            manifest["decode_compatibility"].update(
                    native_control_file=manifest["native_control_report"]["file"],
                    native_control_sha256=manifest["native_control_report"]["sha256"])
        model.eval(); model.to(device=torch.device(args.device))
        environment = dict(python=sys.version, platform=sys.platform, argv=sys.argv,
                    torch_version=torch.__version__, torch_build_cuda=torch.version.cuda,
                    device=str(torch.device(args.device)), floating_dtype="float32",
                    gpu_name=torch.cuda.get_device_properties(args.device).name,
                    gpu_total_memory_bytes=torch.cuda.get_device_properties(args.device).total_memory,
                    gpu_compute_capability=list(torch.cuda.get_device_capability(args.device)),
                    capture_source_sha256=sha_file(__file__), software=software,
                    source_sha256={name: record["sha256"] for name, record in manifest["source_code"].items()},
                    model_execution="healthy eval greedy autoregressive one-token decode; no fault injection/training",
                    phase=PHASE, source_commit=git_value(Path(__file__).parent, "rev-parse", "HEAD"))
        json_save(output / "environment.json", environment)
        def forward(ids, mask, past=None, use_cache=True):
            with torch.inference_mode():
                result = model(input_ids=ids, attention_mask=mask, past_key_values=past,
                               use_cache=use_cache, output_attentions=False, output_hidden_states=False)
            if not torch.isfinite(result.logits[:, -1, :]).all():
                raise RuntimeError("nonfinite actual model logits")
            return result
        for index in range(args.warmup_forwards):
            ids = torch.tensor([first_prompt["prompt_input_ids"]], dtype=torch.long, device=args.device)
            result = forward(ids, torch.ones_like(ids)); past = result.past_key_values
            checked_cache(torch, past, ids.shape[1])
            token = int(result.logits[:, -1, :].argmax(dim=-1).item())
            if token not in special_ids:
                result = forward(torch.tensor([[token]], dtype=torch.long, device=args.device),
                                 torch.ones((1, ids.shape[1] + 1), dtype=torch.long, device=args.device), past)
                checked_cache(torch, result.past_key_values, ids.shape[1] + 1)
            del result, past
            log("warmup_complete", warmup_index=index, captured=False,
                policy="prefill_and_one_real_decode_if_generated_token_eligible")
        for capture in captures.values():
            handles.append(capture.module.register_forward_pre_hook(capture.hook))
        prompts, controls, completed, forward_id = [], [], 0, 0
        pending_controls = set(control_steps)
        prompt = first_prompt
        while prompt is not None and completed < args.vectors_per_module:
            forward_id += 1; prompt["prefill_forward_id"] = forward_id
            ids = torch.tensor([prompt["prompt_input_ids"]], dtype=torch.long, device=args.device)
            result = forward(ids, torch.ones_like(ids))
            past = result.past_key_values
            before = checked_cache(torch, past, len(prompt["prompt_input_ids"]))
            token = int(result.logits[:, -1, :].argmax(dim=-1).item()); del result
            prompt.update(prefill_cache_length=before["length"], prefill_cache=before,
                          prefill_next_token_id=token, prefill_use_cache=True,
                          prefill_included_in_samples=False)
            log("prefill_complete", prompt_id=prompt["prompt_id"], forward_id=forward_id,
                input_shape=list(ids.shape), cache_length=before["length"], next_token_id=token,
                captured=False, use_cache=True)
            consumed = []
            for step_index in range(args.max_decode_steps_per_prompt):
                if completed >= args.vectors_per_module:
                    prompt["termination_reason"] = "requested_capture_count_reached"; break
                if token in special_ids:
                    prompt.update(termination_reason="generated_special_token_excluded",
                                  excluded_generated_token_id=token); break
                forward_id += 1
                before = checked_cache(torch, past, len(prompt["prompt_input_ids"]) + step_index)
                identity = "%s:%d:%s:%d:%d" % (corpus_revision, prompt["dataset_row_id"], PHASE, step_index, token)
                step = dict(step_index=step_index, forward_id=forward_id, input_token_id=token,
                            sample_id=hashlib.sha256(identity.encode("utf-8")).hexdigest(),
                            absolute_position=before["length"], cache_length_before=before["length"],
                            cache_before=before, attention_mask_length=before["length"] + 1,
                            use_cache=True, past_key_values_present=True, input_shape=[1, 1],
                            model_input_length=1, projection_sequence_length=1,
                            selected_for_capture=True, token_eligible=True)
                for capture in captures.values():
                    capture.prompt, capture.step = prompt, step
                current = torch.tensor([[token]], dtype=torch.long, device=args.device)
                mask = torch.ones((1, before["length"] + 1), dtype=torch.long, device=args.device)
                result = forward(current, mask, past)
                new_past = result.past_key_values
                after = checked_cache(torch, new_past, before["length"] + 1)
                logits = result.logits[:, -1, :].detach().float()
                next_token = int(logits.argmax(dim=-1).item())
                for capture in captures.values():
                    if capture.calls.get(forward_id) != 1:
                        raise RuntimeError("target did not execute once in actual decode step: " + capture.path)
                    capture.step, capture.prompt = None, None
                step.update(next_token_id=next_token, cache_length_after=after["length"], cache_after=after,
                            logits_shape=list(result.logits.shape), logits_dtype=str(result.logits.dtype))
                prompt["decode_steps"].append(step); consumed.append(token); completed += 1
                log("decode_step_complete", prompt_id=prompt["prompt_id"], **step)
                if step_index + 1 in pending_controls:
                    control = compare_full_prefix(torch, model, captures, prompt, consumed, logits, step, args.device)
                    controls.append(control); pending_controls.remove(step_index + 1)
                    log("decode_prefix_control_complete", prompt_id=prompt["prompt_id"],
                        decode_step_number=step_index + 1, greedy_next_token_equal=control["greedy_next_token_equal"],
                        selected_for_capture=False)
                past, token = new_past, next_token
                del result, new_past, logits
            else:
                prompt["termination_reason"] = "max_decode_steps_per_prompt"
            if "termination_reason" not in prompt:
                prompt["termination_reason"] = "requested_capture_count_reached"
            prompts.append(prompt)
            jsonl_save(output / "prompts.jsonl", prompts)
            del past
            prompt = next(candidates, None) if completed < args.vectors_per_module else None
        for handle in handles: handle.remove()
        handles = []
        if completed == 0:
            raise RuntimeError("no eligible actual generated token; no output fabricated")
        audit_quantization(); manifest["model"]["related_quantization_values_preserved_after_forward"] = True
        control_report = dict(schema_version="real_int8_decode_prefix_controls_v1",
                    status="RECORDED_MODEL_REFERENCE_CONTROLS", phase=PHASE,
                    requested_decode_step_numbers=control_steps,
                    unavailable_decode_step_numbers=sorted(pending_controls),
                    controls=controls, bitwise_equality_required=False,
                    greedy_next_token_equal_all=all(item["greedy_next_token_equal"] for item in controls),
                    adapter_metadata=adapter, fault_injection=False,
                    note="full-prefix teacher-forced controls are excluded from captured X and canonical KV")
        json_save(output / "decode_prefix_controls.json", control_report)
        manifest["decode_compatibility"].update(report_file="decode_prefix_controls.json",
                    report_sha256=sha_file(output / "decode_prefix_controls.json"))
        saved_x = {}
        for key, capture in captures.items():
            quant_metadata(torch, model, capture.module, capture.path, capture.path.rsplit(".", 1)[-1], capture.folder)
            manifest["modules"][key], saved_x[key] = capture.save_operands(output, args.vectors_per_module)
            manifest["modules"][key]["capture_evidence"].update(phase=PHASE, genuine_single_token_projection=True,
                    projection_M=1, selected_prefill_vectors=0, selected_warmup_vectors=0)
            capture.module = None
        environment["peak_gpu_allocated_bytes"] = torch.cuda.max_memory_allocated(args.device)
        json_save(output / "environment.json", environment)
        del model
        gc.collect(); torch.cuda.empty_cache()
        for key, info in manifest["modules"].items():
            folder = output / "modules" / key
            log("reference_start", module_key=key, vectors=info["actual_vectors"])
            y, reference = write_reference(folder / "W_int8.npy", saved_x[key], folder / "Y_ref_int64.npy",
                                             args.reference_chunk_vectors, args.reference_workers)
            info["Y_ref"] = array_record(output, folder / "Y_ref_int64.npy", y)
            info["reference_computation"] = reference
            log("reference_complete", module_key=key, **reference); del y
            for name in ("samples.jsonl", "quant_metadata.json", "quant_buffers.npz"):
                record = file_record(output, folder / name); manifest["artifacts"][record["file"]] = record
        remaining = args.vectors_per_module - completed
        manifest.update(status="PARTIAL_CAPTURED_PENDING_VALIDATION" if remaining else "CAPTURED_PENDING_VALIDATION",
                        finished_at=utc_now(), elapsed_seconds=time.monotonic() - started,
                        actual_vectors_per_module={key: info["actual_vectors"] for key, info in manifest["modules"].items()},
                        actual_decode_steps=completed, prompt_count=len(prompts))
        if remaining:
            manifest["partial_reason"] = "real corpus exhausted or generation terminated; no repeated or fabricated vectors added"
        for name in ("prompts.jsonl", "environment.json", "decode_prefix_controls.json"):
            manifest["artifacts"][name] = file_record(output, output / name)
        for record in manifest["source_code"].values():
            manifest["artifacts"][record["file"]] = record
        if "native_control_report" in manifest:
            record = manifest["native_control_report"]; manifest["artifacts"][record["file"]] = record
        log("capture_complete_pending_independent_validation", status=manifest["status"],
            counts=manifest["actual_vectors_per_module"], phase=PHASE)
        log_stream.close(); manifest["artifacts"]["capture.log"] = file_record(output, output / "capture.log")
        json_save(output / "manifest.json", manifest)
        return 0
    except BaseException as error:
        for handle in handles: handle.remove()
        manifest.update(status="FAILED", failed_at=utc_now(), error=type(error).__name__ + ": " + str(error),
                        elapsed_seconds=time.monotonic() - started)
        if not log_stream.closed:
            log("capture_failed", error=manifest["error"]); log_stream.close()
        (output / "failure.txt").write_text(traceback.format_exc(), encoding="utf-8")
        json_save(output / "manifest.json", manifest)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
