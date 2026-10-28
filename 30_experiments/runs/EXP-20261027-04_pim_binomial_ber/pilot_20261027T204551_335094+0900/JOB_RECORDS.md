# Per-job evidence archive

All 80,392 files from 8,932 completed jobs are retained losslessly in `job_records.tar.gz`. `job_records_index.jsonl.gz` records the original SHA256 and byte size of every file. The original `jobs/` directory remains on the execution server and is ignored by Git; no original files were deleted. Summaries, plots, manifests, source hashes and this archive are published.

After cloning, extract from this run directory before using per-job links, auditing raw records, aggregating again or resuming:

```bash
tar -xzf job_records.tar.gz
```

Verify archive/file hashes without extraction using the campaign utility:

```bash
python3 /path/to/2026-10-27_pum_throughput_ber_request/publication/archive_jobs.py verify /path/to/this/run
```

The utility also checks any corresponding local files. Archive publication changes neither outcomes nor original manifests.
