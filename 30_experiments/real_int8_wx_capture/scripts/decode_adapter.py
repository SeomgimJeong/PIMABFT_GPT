"""Runtime-only single-token decode adapter for the pinned healthy INT8 OPT.

The official decoder's whole-input pad-to16 wrapper is bypassed. Canonical
K/V cache and every Linear input stay unpadded. Only attention BMM scratch
operands are zero-extended to satisfy the existing native kernel alignment.
"""
from __future__ import print_function

import hashlib
from pathlib import Path
import types


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _source_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def cache_length(past_key_values, expected_layers=32, expected_heads=32, expected_head_dim=128):
    """Validate canonical batch1 INT8 K/V cache and return its real length."""
    if past_key_values is None:
        return 0
    import torch
    _require(isinstance(past_key_values, (tuple, list)) and len(past_key_values) == expected_layers,
             "canonical cache must contain exactly %d layer pairs" % expected_layers)
    length, device = None, None
    for layer, pair in enumerate(past_key_values):
        _require(isinstance(pair, (tuple, list)) and len(pair) == 2,
                 "cache layer%d must contain exactly K and V" % layer)
        key, value = pair
        for role, tensor in (("K", key), ("V", value)):
            _require(torch.is_tensor(tensor) and tensor.dtype == torch.int8 and tensor.ndim == 4,
                     "canonical layer%d %s must be rank4 INT8" % (layer, role))
            _require(tuple(tensor.shape[:2]) == (1, expected_heads) and tensor.shape[3] == expected_head_dim,
                     "canonical layer%d %s batch/head/feature shape differs" % (layer, role))
            _require(tensor.shape[2] > 0, "nonempty past must have positive real length")
            if length is None:
                length, device = int(tensor.shape[2]), tensor.device
            _require(int(tensor.shape[2]) == length and tensor.device == device,
                     "canonical K/V cache lengths/devices differ across roles/layers")
        _require(key.shape == value.shape, "cache K and V shapes differ")
    return length


def _record_shape(metadata, operation, shape):
    table = metadata["shape_histograms"][operation]
    name = ",".join(str(int(value)) for value in shape)
    if name in table or len(table) < 512:
        table[name] = table.get(name, 0) + 1
    else:
        metadata["counts"]["unrecorded_distinct_shapes"] += 1


def _new_metadata():
    return {
        "schema_version": "healthy_int8_decode_adapter_v1",
        "adapter_source_sha256": _source_sha256(),
        "official_source_files_modified": False,
        "projection_linear_forwards_modified": False,
        "decoder_whole_input_padding_bypassed": True,
        "decoder_backend": "existing Int8OPTDecoder.old_forward alias of HF OPTDecoder.forward",
        "attention_backend": "original torch_int native QK/PV modules with local zero scratch padding",
        "alignment_elements": 16,
        "canonical_cache_policy": "all real unpadded tokens; cached call appends exactly one real position",
        "qk_policy": "zero-pad key scratch on N only; slice original N before mask and softmax",
        "pv_policy": "zero-pad probability/value scratch on reduction K only; preserve original output shape",
        "padding_semantics": "QK padded columns never enter softmax; PV extra products are zero",
        "runtime_state_dict_names_preserved": True,
        "counts_scope": "lifetime of this runtime adapter instance, including any explicit warmup/controls",
        "counts": {name: 0 for name in (
            "decoder_prefill_calls", "decoder_cached_calls", "decoder_real_input_tokens",
            "qk_calls", "qk_padded_calls", "qk_extra_key_positions", "qk_scratch_zero_elements",
            "pv_calls", "pv_padded_calls", "pv_extra_reduction_positions", "pv_scratch_zero_elements",
            "canonical_cache_checks", "unrecorded_distinct_shapes")},
        "shape_histograms": {"qk_B_M_N_K": {}, "pv_B_M_N_K": {}},
        "max_canonical_cache_length": 0,
    }


def _validate_bmm_operands(torch, a, b):
    _require(torch.is_tensor(a) and torch.is_tensor(b), "attention operands must be tensors")
    _require(a.dtype == b.dtype == torch.int8 and a.ndim == b.ndim == 3,
             "attention native operands must be rank3 INT8")
    _require(a.device == b.device and a.is_cuda, "attention operands must share a CUDA device")
    _require(a.is_contiguous() and b.is_contiguous(), "attention source operands must be contiguous")
    _require(a.shape[0] == b.shape[0] and a.shape[2] == b.shape[2], "attention batch/K mismatch")
    _require(all(int(value) > 0 for value in a.shape) and all(int(value) > 0 for value in b.shape),
             "attention shapes must be positive")


def _install_qk(module, metadata):
    import torch
    from torch.nn.functional import pad
    original = module.forward

    def forward(self, a, b):
        _validate_bmm_operands(torch, a, b)
        batch, m, k = map(int, a.shape)
        n = int(b.shape[1]);extra = (-n) % 16
        _require(k % 16 == 0, "QK feature K must retain native INT8 alignment")
        metadata["counts"]["qk_calls"] += 1
        _record_shape(metadata, "qk_B_M_N_K", (batch, m, n, k))
        scratch_b = pad(b, (0, 0, 0, extra), value=0) if extra else b
        if extra:
            metadata["counts"]["qk_padded_calls"] += 1
            metadata["counts"]["qk_extra_key_positions"] += extra
            metadata["counts"]["qk_scratch_zero_elements"] += batch * extra * k
        output = original(a, scratch_b)
        _require(output.dtype == torch.float32 and tuple(output.shape) == (batch, m, n + extra),
                 "native QK output shape/dtype mismatch")
        # Discard alignment columns BEFORE attention mask and softmax. They
        # never become logical cache entries or extra attention candidates.
        return output[:, :, :n].contiguous() if extra else output

    module.forward = types.MethodType(forward, module)


def _install_pv(module, metadata):
    import torch
    from torch.nn.functional import pad
    original = module.forward

    def forward(self, a, b):
        _validate_bmm_operands(torch, a, b)
        batch, m, k = map(int, a.shape)
        n = int(b.shape[1]);extra = (-k) % 16
        _require(n % 16 == 0, "PV output feature N must retain native INT8 alignment")
        metadata["counts"]["pv_calls"] += 1
        _record_shape(metadata, "pv_B_M_N_K", (batch, m, n, k))
        scratch_a = pad(a, (0, extra), value=0) if extra else a
        scratch_b = pad(b, (0, extra), value=0) if extra else b
        if extra:
            metadata["counts"]["pv_padded_calls"] += 1
            metadata["counts"]["pv_extra_reduction_positions"] += extra
            metadata["counts"]["pv_scratch_zero_elements"] += batch * extra * (m + n)
        output = original(scratch_a, scratch_b)
        _require(output.dtype == torch.int8 and tuple(output.shape) == (batch, m, n),
                 "native PV output shape/dtype mismatch")
        return output

    module.forward = types.MethodType(forward, module)


def install_decode_adapter(model):
    """Modify instance forwards only; return live, JSON-serializable metadata."""
    import torch
    _require(not hasattr(model, "_wx_decode_adapter_metadata"), "decode adapter is already installed")
    decoder = model.model.decoder
    _require(decoder.__class__.__name__ == "Int8OPTDecoder" and hasattr(decoder, "old_forward"),
             "expected official Int8OPTDecoder.old_forward")
    _require(len(decoder.layers) == 32 and model.config.hidden_size == 4096,
             "decode capture requires the32-layer4096-hidden OPT variant")
    original = decoder.old_forward
    _require(getattr(original, "__self__", None) is decoder,
             "old_forward must be the decoder's bound HF implementation")
    _require(getattr(original, "__func__", None).__module__ == "transformers.models.opt.modeling_opt",
             "unexpected old_forward implementation")
    metadata = _new_metadata()
    for layer in decoder.layers:
        attention = layer.self_attn
        _require(attention.qk_bmm.__class__.__name__ == "BMM_S8T_S8N_F32T" and
                 attention.pv_bmm.__class__.__name__ == "BMM_S8T_S8N_S8T", "unexpected native attention classes")
        _install_qk(attention.qk_bmm, metadata)
        _install_pv(attention.pv_bmm, metadata)

    def forward(self, input_ids=None, attention_mask=None, head_mask=None, past_key_values=None,
                inputs_embeds=None, use_cache=None, output_attentions=None,
                output_hidden_states=None, return_dict=None):
        _require(input_ids is not None and inputs_embeds is None and input_ids.ndim == 2 and input_ids.shape[0] == 1,
                 "decode adapter requires batch1 token IDs, without inputs_embeds")
        _require(not self.training, "decode extraction requires eval mode")
        tokens = int(input_ids.shape[1]);_require(tokens > 0, "empty decoder input")
        past_length = cache_length(past_key_values)
        metadata["counts"]["canonical_cache_checks"] += 1
        if past_key_values is not None:
            _require(tokens == 1, "cached decode must consume exactly one token")
            metadata["counts"]["decoder_cached_calls"] += 1
            _require(attention_mask is not None, "cached decode must provide the entire real-prefix mask")
        else:
            metadata["counts"]["decoder_prefill_calls"] += 1
        if attention_mask is None:
            attention_mask = torch.ones((1, tokens), dtype=torch.long, device=input_ids.device)
        _require(tuple(attention_mask.shape) == (1, past_length + tokens),
                 "decoder attention mask length must equal past plus current real tokens")
        _require(attention_mask.device == input_ids.device and bool(torch.all(attention_mask == 1).item()),
                 "canonical batch1 capture requires unpadded all-valid real token positions")
        metadata["counts"]["decoder_real_input_tokens"] += tokens
        output = original(input_ids=input_ids, attention_mask=attention_mask, head_mask=head_mask,
                          past_key_values=past_key_values, inputs_embeds=None, use_cache=use_cache,
                          output_attentions=output_attentions, output_hidden_states=output_hidden_states,
                          return_dict=return_dict)
        cache_enabled = self.config.use_cache if use_cache is None else use_cache
        if cache_enabled:
            present = output.past_key_values if hasattr(output, "past_key_values") else output[1]
            actual = cache_length(present)
            metadata["counts"]["canonical_cache_checks"] += 1
            _require(actual == past_length + tokens, "canonical cache growth differs from real input count")
            metadata["max_canonical_cache_length"] = max(metadata["max_canonical_cache_length"], actual)
        return output

    decoder.forward = types.MethodType(forward, decoder)
    model._wx_decode_adapter_metadata = metadata
    return metadata


def alignment_control(device="cuda:0"):
    """Synthetic native-operator control; creates no actual-model samples."""
    import numpy as np
    import torch
    from torch_int.nn.bmm import BMM_S8T_S8N_F32T, BMM_S8T_S8N_S8T
    metadata = _new_metadata()
    qk = BMM_S8T_S8N_F32T(1.0).to(device)
    pv = BMM_S8T_S8N_S8T(1.0 / 128).to(device)
    _install_qk(qk, metadata);_install_pv(pv, metadata)
    lengths = (1, 15, 16, 17, 31, 32, 127, 128, 129, 159)
    records = []
    for m in (1, 7):
        for length in lengths:
            a = ((torch.arange(2*m*64, device=device).reshape(2, m, 64) % 7) - 3).to(torch.int8)
            b = ((torch.arange(2*length*64, device=device).reshape(2, length, 64) % 5) - 2).to(torch.int8)
            a0=a.cpu().numpy().copy();b0=b.cpu().numpy().copy()
            actual = qk(a, b)
            expected = np.matmul(a0.astype(np.int64), b0.astype(np.int64).transpose(0, 2, 1))
            _require(np.array_equal(actual.cpu().numpy(), expected.astype(np.float32)), "QK native zero-padding differs from CPU INT64")
            _require(np.array_equal(a.cpu().numpy(), a0) and np.array_equal(b.cpu().numpy(), b0), "QK adapter changed source operands")
            probabilities = (torch.arange(2*m*length, device=device).reshape(2, m, length) % 8).to(torch.int8)
            values = ((torch.arange(2*64*length, device=device).reshape(2, 64, length) % 7) - 3).to(torch.int8)
            p0=probabilities.cpu().numpy().copy();v0=values.cpu().numpy().copy()
            output = pv(probabilities, values)
            raw = np.matmul(p0.astype(np.int64), v0.astype(np.int64).transpose(0, 2, 1))
            golden = np.clip(np.rint(raw.astype(np.float64) / 128.0), -128, 127).astype(np.int8)
            _require(np.array_equal(output.cpu().numpy(), golden), "PV native zero-padding differs from CPU INT64 and exact binary scale")
            _require(np.array_equal(probabilities.cpu().numpy(), p0) and np.array_equal(values.cpu().numpy(), v0), "PV adapter changed source operands")
            scalar = sum(int(p0[0, 0, k]) * int(v0[0, 0, k]) for k in range(length))
            _require(scalar == int(raw[0, 0, 0]), "independent Python integer scalar dot differs")
            records.append(dict(query_tokens=m, real_cache_length=length, aligned_scratch_length=((length+15)//16)*16,
                                heads=2, head_dim=64, qk="PASS_INT64_EXACT", pv="PASS_INT64_SCALED_ROUNDED",
                                source_inputs_unchanged=True))
    torch.cuda.synchronize(device)
    return dict(status="PASS_NATIVE_ATTENTION_ALIGNMENT_CONTROL", capture_kind="CONTROL_NATIVE_ALIGNMENT_ONLY",
                model_loaded=False, actual_decode_samples=0, adapter_source_sha256=_source_sha256(),
                records=records, runtime_adapter=metadata)
