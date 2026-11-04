# Published capture evidence

`2026-11-04_int8_wx_metadata.tar.gz` preserves 203 original evidence files from
the completed prefill/decode captures, their validation attempts, native controls,
the successful pipelines, the failed decode-launcher attempt and the actual
container environment. This is metadata and execution evidence, not an archive
of the model cache or operand arrays.

The publication-time [verification receipt](PUBLICATION_CHECK.json) records
archive/file/source-hash checks and successful restoration of all five metadata
contexts. This check does not repeat GPU inference or full integer matmul.

`FILES.json` lists the archive checksum, every included file checksum/size and
the 45 external W/X/Y NPY files with their original checksums/sizes. The full
decode run has six modules, each with W `[4096,4096]`, X `[1000,4096]` and
Y_ref `[1000,4096]`; those 18 NPY files total 321,849,600 bytes. Original arrays
and the shared model cache remain on the GPU server rather than in Git.

## Inspect and restore metadata

Run from this directory:

```bash
sha256sum -c SHA256SUMS
mkdir -p /tmp/wx_evidence
tar -xzf 2026-11-04_int8_wx_metadata.tar.gz -C /tmp/wx_evidence
```

Important extracted records:

- `data/capture_decode_full_20261104T105323_489142Z/`: immutable producer
  manifest, real generated-token/prompt trace, actual one-token hook log,
  quantization buffers/metadata, source snapshots, two full validation attempts,
  distributions, summary and final `COMPLETE_REAL_W8A8_DECODE` receipt.
- `data/decode_pipeline_20261104T105323_489142Z/`: exact commands, source hashes,
  stage timings/logs, native M1 Linear and attention alignment controls.
- `data/decode_pipeline_20261104T105148_316776Z/`: the preserved launcher folder
  collision, which failed before model capture; the later run fixed that path.
- `data/capture_full_20261104T091709_350211Z/`: historical prefill data evidence,
  explicitly kept separate from decode.
- `environment/`: actual package/native/container settings and both execution
  context sidecars. Historical `capture_code_is_uncommitted` and
  `git_push_performed=false` fields describe the capture-time state, before the
  user's later publication request. They are preserved as original evidence.

The native control's synthetic inputs are separate from real model captures.
The metadata-only archive cannot reproduce full integer verification until the
external operand arrays are restored. A summary/report is recorded evidence of
the executed verification, not a substitute for rerunning it.

## Restore the actual decode W/X/Y and revalidate

Authoritative GPU-server directory:

```text
wjdtjarla4@tera.skku.edu:1394
/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/data/
  capture_decode_full_20261104T105323_489142Z/
```

On the existing controller it is also accessible through
`/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/`.
The mount can be restored with the code directory's `./remote.sh mount`.

After extracting the archive above, restore the module directory, including
all NPY files and quantization metadata, using normal SSH authentication:

```bash
rsync -rt --partial -e 'ssh -p 1394' \
  wjdtjarla4@tera.skku.edu:/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/data/capture_decode_full_20261104T105323_489142Z/modules/ \
  /tmp/wx_evidence/data/capture_decode_full_20261104T105323_489142Z/modules/

# Run from 30_experiments/real_int8_wx_capture with Python and NumPy available.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 scripts/validate_decode_wx.py \
  --input /tmp/wx_evidence/data/capture_decode_full_20261104T105323_489142Z \
  --full --workers 6
```

This validator recomputes all 24,576,000 raw integer output values and checks
the saved source/array/token/cache/hook evidence. It does not rerun the LLM to
independently regenerate all greedy tokens. No model or GPU is required for this
step. To generate a new actual model capture, follow `../DECODE_README.md` and
use a new output/run ID. The producer and source hashes in the records identify
the executed versions; new captures do not overwrite historical evidence.

The corpus/tokenizer/model identifiers and their declared licenses are retained
in each original manifest. Prompt text and generated-token records are included
as evidence from the named WikiText-2 dataset and model execution.
