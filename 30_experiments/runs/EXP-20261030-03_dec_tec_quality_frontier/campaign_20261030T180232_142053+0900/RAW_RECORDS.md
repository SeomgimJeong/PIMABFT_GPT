# Verified raw evidence archives and exact replay

All original files remain untouched at this server run directory:

`/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900`

`publication_file_index.jsonl.gz` records every original file path, size, SHA256, mode and explicit route. Individual raw trees are Git-ignored; `published_via_archive` means their bytes are included indirectly in the named verified archive. `server_only_original` is never labeled directly or indirectly published. `publication_checksums.json` lists the final direct publication files; earlier report_checksums files are report-time snapshots.

## Restore in a fresh checkout

Restore into the corresponding run directory in the fresh checkout. The ignored raw paths must be absent; published plans/reports may already exist. The safe extractor refuses overwriting files, links and path traversal.

```bash
python3 30_experiments/2026-10-30_dec_tec_quality_frontier/archive_evidence.py \
  --restore-to NEW_CHECKOUT_RUN_DIRECTORY \
  --archive CURRENT_RUN_DIRECTORY/evidence_archives/metadata.tar.gz \
  --member-index CURRENT_RUN_DIRECTORY/evidence_archives/member_index.jsonl.gz
```

The extractor verifies every member hash and restores recorded read permissions, including immutable0444 backups. Read `evidence_archives/archive_manifest.json` for whole-archive SHA256 and byte-for-byte verification receipts.

## Dense vectors retained on the original server

Dense duplicate archives were omitted to respect the original5GiB raw and/or95MiB soft compact budgets. Every original dense path/SHA/size appears in both compressed indexes. Copy those exact originals from their `server_path` entries if needed; verify SHA256 after copying. No dense vector was deleted.

## Exact original-job replay

The metadata archive retains every job.json, kernel_input.txt, scalar metrics/seeds/costs, result, logs, negative/partial records and nested/flat original backups, plus the frozen primary-report Markdown/CSV/PNG snapshot tree. Snapshot bytes and modes are preserved, including original Markdown whitespace. Restore it first. Use the frozen implementation commit/source hashes and compiler receipt; build with `src.backend.prepare(new_build_dir)`, then load a saved job.json, explicitly set `job["build_dir"]=str(new_build_dir.resolve())` and call `src.backend.run_job(job, NEW_OUTPUT_DIRECTORY)`. The saved absolute old-server build_dir is provenance, not a portable cache path; compare rebuilt binary/source/solver hashes with the frozen receipts and validate any environment differences before asserting identical replay. Do not overwrite any restored/original output. For a fragment, its saved trial_offset/namespace reproduces that exact existing trial. No source/binary cache was copied into these archives; build/source hashes identify them.

## Reproduce the final combined reports

Use the read-only combined-plan wrapper rather than the original primary-plan-only report command. It overlays the predeclared extra refinement and supplemental confirmation plans, preserves this input run, and writes a separate new report directory. No statistical samples or simulator jobs are executed.

```bash
python3 30_experiments/2026-10-30_dec_tec_quality_frontier/report_combined.py \
  --run CURRENT_RUN_DIRECTORY \
  --output NEW_EMPTY_REPORT_DIRECTORY
```

NEW_EMPTY_REPORT_DIRECTORY must be outside CURRENT_RUN_DIRECTORY and contain no previous report. If only metadata/scalar records are restored, the wrapper reproduces exact numerical success/CI tables and explicitly marks dense residual/covariance information unavailable. Restore/copy the indexed dense originals to reproduce those factors; no vectors are fabricated. Covariance/replay references resolve to this actual run, not to a disposable metadata view.

The entire run is a bounded functional/model experiment. Archiving does not promote partial samples, change confidence labels, alter policies, manufacture native timing or add statistical attempts.
