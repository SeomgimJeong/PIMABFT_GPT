# Raw evidence and reproduction — EXP-20261031-03

Publication: **PARTIAL_WITH_PRESERVED_EVIDENCE**. Original execution: **PARTIAL_WITH_PRESERVED_RESULTS**.
Audit: **PASS**.
Original timing-screen MemoryError stopped the single controller before fresh heldout admission; confirmation NOT_STARTED and Stage0 only 3/16. Saved discovery audit PASS, 5300 deterministic MODEL records and 6 generic RTL variants complete; no resampling, restart or original-deadline extension.

The original 1765 metadata files are losslessly archived and verified
by byte/SHA/mode. The 534 dense vector/event/state streams and generated
RTL netlists remain on the
server. No source tree or executable is duplicated per run; all original bytes,
including failed/partial streams, stay at their original paths.

Server run root: `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900`.
[File index](publication/file_index.jsonl.gz) gives exact sizes/SHA/routes/server
paths. [Dense paths](publication/dense_paths.txt) drives the copy below. Exact
publication size/verification is in [manifest](publication/manifest.json).

Frozen sampling source commit: `d22fd68e5e2becfd98422669c2d964189a0c4f51`.
`postmortem/frozen_source_verification_at_EOF.json` records the44 unchanged
sampling sources before post-EOF maintenance. The final Git version also records
the bounded-memory adapter and metadata repairs; their exact executed versions,
hashes and patches accompany the derived receipts. For a strict historical
source-freeze audit, use a separate checkout of the sampling commit plus the
recorded postmortem wrapper. Never overwrite the shared current checkout.

Use the recorded source/build hashes. Set `CAMPAIGN` to
`30_experiments/2026-10-31_pum_tree_latency_area` and `RUN` to this checkout path.
Restore metadata only into absent paths:

```sh
python3 "$CAMPAIGN/publish.py" --restore --run "$RUN" --destination "$RUN"
rsync -a --ignore-existing --files-from="$RUN/publication/dense_paths.txt" USER@SERVER:/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/ "$RUN/"
python3 "$CAMPAIGN/publish.py" --verify-restored --run "$RUN" --destination "$RUN"
python3 "$CAMPAIGN/reporting.py" --run "$RUN" --output NEW_REPORT_DIRECTORY
```

State codec and graph version are explicit in each frozen profile/header. The
canonical full-tree graph is distinct from legacy Stage0 replay. Sparse records
include every nonzero syndrome and supplemental PASS with fresh local changes;
omitted ordinary PASS is exactly recoverable from the DAG. Use
`src.events.iter_service_events(config,path)` for scheduling and
`iter_reconstructed_nodes(config,path,build,trial_id,include_omitted=True)` for
lossless state decoding. Do not assume omitted PASS is golden or copy M1 errors
onto P0 operands. Materialized raw/candidate/committed states preserve whole-tuple
DUE and physical fit fallback.

For exact chunk replay, read its complete restored config and call
`src.backend.prepare(NEW_BUILD_DIRECTORY)` then
`src.backend.run_chunk(config,NEW_REPLAY_DIRECTORY,build=build)` from the campaign
folder. Preserve original IDs, exact uint64 seeds, namespace, graph and codec.
Never overwrite evidence or count a replay as another independent sample. Compare
vectors, counters, costs, fault/fixture hashes and events; host timings and gzip
headers may differ. Planned-but-uncompleted identities are new evidence, not a
silent repair of a prior denominator. Stage0 reuses original16 IDs and contributes
zero independent new samples.

Quality is pointwise graph-IID functional evidence. Latency tier is declared MODEL
unless native lowering is actually verified; CPU runtime is only a budget measure.
Generic synthesized gate counts do not establish silicon um2, PVT slack or actual
MIMDRAM throughput. Missing strength/channel/grid/service/area cells remain explicit.
