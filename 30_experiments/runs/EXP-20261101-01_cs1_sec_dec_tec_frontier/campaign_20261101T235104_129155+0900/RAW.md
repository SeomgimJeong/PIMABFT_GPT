# Raw evidence and reproduction — EXP-20261101-01

Publication: **PARTIAL_WITH_PRESERVED_EVIDENCE**. Original execution: **PARTIAL_WITH_PRESERVED_RESULTS**.
Audit: **PASS**.
All admitted 5869 attempts complete and independent saved-evidence audit PASS. TEC fixed2000 confirmation was not admitted; SEC3percent unresolved and other tested99percent targets excluded. Timing only DECg64L1; matching51bit RTL area unavailable. Original audit TIME_CAP preserved; same-gate raw-only overlapping audit PASS within original deadline, no resampling or restart.

The original 6538 metadata files are losslessly archived and verified
by byte/SHA/mode. The 1826 dense vector/event/state streams and generated
RTL netlists remain on the
server. No source tree or executable is duplicated per run; all original bytes,
including failed/partial streams, stay at their original paths.

Server run root: `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900`.
[File index](publication/file_index.jsonl.gz) gives exact sizes/SHA/routes/server
paths. [Dense paths](publication/dense_paths.txt) drives the copy below. Exact
publication size/verification is in [manifest](publication/manifest.json).

Frozen sampling source commit: `b5868c0ce1bf67930bf1d90fbade46d63c0ec279`.
`source_hashes.json`, the declared matrix/code variants and build receipts freeze
this campaign. The52 pinned predecessor source blobs were independently checked;
old experiments and seeds were not modified or resumed. DEC is the declared
four-row compact-prefix or positive-moment variant, not a silently pooled code.

Use the recorded source/build hashes. Set `CAMPAIGN` to
`30_experiments/2026-11-01_cs1_sec_dec_tec_frontier` and `RUN` to this checkout path.
Restore metadata only into absent paths:

```sh
python3 "$CAMPAIGN/publish.py" --restore --run "$RUN" --destination "$RUN"
rsync -a --ignore-existing --files-from="$RUN/publication/dense_paths.txt" USER@SERVER:/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/ "$RUN/"
python3 "$CAMPAIGN/publish.py" --verify-restored --run "$RUN" --destination "$RUN"
python3 "$CAMPAIGN/reporting.py" --run "$RUN" --output NEW_REPORT_DIRECTORY
```

State codec and graph version are explicit in each frozen profile/header. The
canonical full-tree graph is code/g/L invariant for the natural DATA baseline. Sparse records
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
silent repair of a prior denominator. Fixed deep audit controls and raw-only MODEL replays contribute zero independent
new samples; no predecessor partial producer is resumed.

Quality is pointwise graph-IID functional evidence. Latency tier is declared MODEL
unless native lowering is actually verified; CPU runtime is only a budget measure.
Generic synthesized gate counts do not establish silicon um2, PVT slack or actual
MIMDRAM throughput. Only p1.7e-6 is newly sampled. Missing code/grid/service/area cells remain explicit.
