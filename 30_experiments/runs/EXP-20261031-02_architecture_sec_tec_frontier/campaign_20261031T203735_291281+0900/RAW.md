# Raw evidence and exact replay — EXP-20261031-02

Publication status: **PASS_BOUNDED**. Original run status: **DONE_BOUNDED**.
Postrun audit: **PASS**.
This package preserves all original, partial, recovered and replay files at their server locations. No producer was run by publication.

The metadata archive contains 7590 original files, including exact chunk configurations, integer seed tables, kernel input, result/counter receipts and scalar metric streams. Every member is verified against the original bytes, SHA256 and mode. The 983 dense files remain server-only, including failed or truncated streams. Scalar metrics are never classified as dense. File-by-file routes, SHA256, sizes, modes and absolute server paths are in [the index](publication/file_index.jsonl.gz); [dense paths](publication/dense_paths.txt) are relative to this run. Source trees and executables are not copied into an evidence archive. Original file modes are retained, not rewritten to claim immutability.

Server run root: `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900`. Fill in the actual SSH account/host; the absolute path alone is not a public download link.

From a fresh checkout, set `CAMPAIGN=30_experiments/2026-10-31_architecture_sec_tec_frontier` and `RUN` to this compact run directory. Restore metadata only into absent raw paths:

```sh
python3 "$CAMPAIGN/publish.py" --restore --run "$RUN" --destination "$RUN"
```

Copy the indexed dense originals from the server into the same relative paths, without overwriting existing evidence, then verify all restored files:

```sh
rsync -a --ignore-existing --files-from="$RUN/publication/dense_paths.txt" USER@SERVER:/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ "$RUN/"
python3 "$CAMPAIGN/publish.py" --verify-restored --run "$RUN" --destination "$RUN"
```

The old `report_combined.py` schema is incompatible. Full current reports require dense vectors, copied as above or exactly replayed. A scalar-only regeneration path has not been proven; published scalar summaries alone do not recreate full-vector auditing. After restoring all evidence, use the new reporter and write regenerated reports to a new directory:

```sh
python3 "$CAMPAIGN/reporting.py" --run "$RUN" --output NEW_REPORT_DIRECTORY
```

For an exact chunk replay, restore its `config.json` first. Run from the campaign directory with `ORIGINAL_CONFIG`, an absent `NEW_BUILD_DIRECTORY`, and an absent `NEW_REPLAY_DIRECTORY` set to absolute paths. Replay is a duplicate execution of the original identities, never added statistical samples:

```python
import json, os
from pathlib import Path
from src import backend
config = json.loads(Path(os.environ["ORIGINAL_CONFIG"]).read_text())
build = backend.prepare(os.environ["NEW_BUILD_DIRECTORY"])
# Compare build.source_hashes/source_signature and solver_sha256 with the
# archived build_receipt.json. A new compiler may change binary_sha256;
# record that difference rather than calling a different binary bit-identical.
result = backend.run_chunk(config, os.environ["NEW_REPLAY_DIRECTORY"], build=build)
print(result)
```

Use the entire saved chunk config: original `chunk_id`, `producer_id`, `profile`, exact ordered `trial_ids`, four uint64 integer seeds per trial, policies and `seed_namespace`. Do not regenerate IDs, coerce seeds to floats, or draw a new namespace. The backend refuses overwriting existing chunks. Preserve replay files separately and compare policy vectors, gold, counters, costs, fixture/fault hashes and seeds with indexed originals; host timings differ. An interrupted chunk may contain fewer completed IDs than planned: replaying planned-but-uncompleted IDs creates new evidence and must not silently fill the original publication denominator. A separate reconciliation receipt is required before using any replay to restore canonical full reports. Partial raw originals remain preserved.

The total run storage cap is 20 GiB, counting derived archives too. The compact publication cap is 100 MiB. [Publication manifest](publication/manifest.json) records exact counts and budgets. [Direct checksums](publication/direct_checksums.json) hashes every directly published file except that checksum ledger itself, which cannot hash itself. No dense-vector publication is implied by a server-only reference.
