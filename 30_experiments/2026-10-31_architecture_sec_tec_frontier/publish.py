"""Compact, verified EXP31-02 publication; never samples or changes raw evidence.

The only reused old code is the hash-pinned generic lossless tar/restore engine.
All campaign scope, budgets, routes, quiescence, audit and replay instructions
below belong to this campaign. Run --selftest before packaging an actual run.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import fcntl
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD_ENGINE = HERE.parent / "2026-10-30_dec_tec_quality_frontier/archive_evidence.py"
OLD_ENGINE_SHA256 = "2fd80a808b78e368f4ee9b479e5dccd18c60e4b747f58e52a8bf662ea4618d48"
RAW_CAP = 20 * 1024**3
COMPACT_CAP = 100 * 1024**2
DERIVED = "publication"
GENERATED_ROOT = {"RAW.md", ".publish.lock"}
ACTIVE = {"RUNNING", "PREPARING", "STARTING", "SAMPLING_COMPLETE_PENDING_AUDIT", "RUNNING_EXACT_REPLAY"}
SOURCE_SUFFIXES = {".py", ".cpp", ".cc", ".c", ".h", ".hpp", ".sh", ".o", ".a", ".so", ".bin", ".pyc"}
_ENGINE = None


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024**2), b""):
            h.update(block)
    return h.hexdigest()


def engine():
    global _ENGINE
    if sha(OLD_ENGINE) != OLD_ENGINE_SHA256:
        raise ValueError("frozen archive engine SHA256 differs; no archive/restore is permitted")
    if _ENGINE is not None:
        return _ENGINE
    spec = importlib.util.spec_from_file_location("f31_verified_archive_engine", OLD_ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _ENGINE = module
    return module


def load(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".writing")
    with temporary.open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def stamp():
    return datetime.now().astimezone().isoformat()


def under_raw(relative):
    parts = Path(relative).parts
    return (len(parts) >= 3 and parts[1] == "jobs" or
            len(parts) >= 3 and parts[0] == "validation" and parts[1] in {"transport", "large_controls"})


def dense(relative):
    """Metrics stay compact even if they retain a .gz.partial suffix."""
    name = Path(relative).name
    if "metrics" in name.lower():
        return False
    return name in {"trials.jsonl.gz", "recovered_trials.jsonl.gz"} or name.endswith(".gz.partial")


def program(path):
    if path.suffix.lower() in SOURCE_SUFFIXES or path.stat().st_mode & 0o111:
        return True
    with path.open("rb") as stream:
        return stream.read(4) == b"\x7fELF"


def proc_record(pid):
    try:
        folder = Path("/proc") / str(pid)
        fields = (folder / "stat").read_text().rsplit(")", 1)[1].split()
        args = [x.decode(errors="replace") for x in (folder / "cmdline").read_bytes().split(b"\0") if x]
        try:
            cwd = str((folder / "cwd").resolve(strict=True))
        except (OSError, PermissionError):
            cwd = None
        return dict(pid=int(pid), parent=int(fields[1]), start_tick=int(fields[19]), args=args, cwd=cwd)
    except (OSError, ValueError, IndexError):
        return None


def quiescence(root):
    root = Path(root).resolve()
    manifest = load(root / "manifest.json")
    if manifest.get("experiment_id") != "EXP-20261031-02":
        raise ValueError("not an EXP-20261031-02 run")
    states = []
    if manifest.get("status") in ACTIVE or manifest.get("reporting_status") == "RUNNING" or manifest.get("postrun_audit_status") == "RUNNING":
        states.append("manifest status still active")
    for stage, record in manifest.get("stages", {}).items():
        if record.get("status") in ACTIVE:
            states.append("stage " + stage + " still active")
    if states:
        raise RuntimeError("reconcile active/stale states before packaging: " + repr(states))
    rows = [row for p in Path("/proc").iterdir() if p.name.isdigit() and (row := proc_record(p.name))]
    recorded = {}
    for p in [root / "pid.json", *root.glob("**/pid.json")]:
        if not p.is_file():
            continue
        record = load(p)
        if type(record.get("pid")) is int:
            recorded[record["pid"]] = record.get("start_tick", record.get("controller_start_tick"))
    if type(manifest.get("controller_pid")) is int:
        recorded[manifest["controller_pid"]] = manifest.get("controller_start_tick")
    live = []
    for row in rows:
        if row["pid"] == os.getpid():
            continue
        args = row["args"]
        identities = row["pid"] in recorded and (recorded[row["pid"]] is None or recorded[row["pid"]] == row["start_tick"])
        mentions = any(str(root) in a for a in args)
        cwd_inside = bool(row["cwd"]) and Path(row["cwd"]).is_relative_to(root)
        # A command may omit the generated ROOT. Same-campaign controllers and
        # binaries are conservatively refused; no unrelated process is stopped.
        actor = any(Path(a).name in {"run_campaign.py", "replay.py", "reporting.py", "audit.py", "publish.py"} for a in args[:3])
        native = bool(args) and (Path(args[0]).name in {"kernel", "independent_probe", "gem5.opt", "gem5.fast"})
        campaign_arg = any(str(HERE) in a for a in args)
        if identities or actor and (mentions or campaign_arg or row["cwd"] == str(HERE)) or native and (mentions or cwd_inside or campaign_arg):
            live.append({k: row[k] for k in ("pid", "start_tick", "args")})
    if live:
        raise RuntimeError("live controller/producer exists; no archives written: " + json.dumps(live[:12]))
    if manifest.get("active_worker_seconds", 0):
        raise RuntimeError("recorded active_worker_seconds must be reconciled to zero")
    return dict(status="PASS", checked_at=stamp(), live_owned_actors=0, signals_sent=0,
                manifest_sha256=sha(root / "manifest.json"), conservative_same_campaign_native_check=True)


def evidence_status(root, allow_partial=False, partial_reason=None):
    manifest = load(root / "manifest.json")
    audit_path = root / "postrun_audit_receipt.json"
    audit = load(audit_path) if audit_path.exists() else {}
    passed = manifest.get("postrun_audit_status") == "PASS" and audit.get("status") == "PASS"
    reporting = manifest.get("reporting_status") == "PASS"
    if not (passed and reporting) and not (allow_partial and partial_reason and partial_reason.strip()):
        raise RuntimeError("postrun audit and reporting must PASS; otherwise explicitly document --allow-partial --partial-reason")
    if passed and reporting and manifest.get("status", "").startswith("DONE"):
        status = "PASS_BOUNDED"
    else:
        status = "PARTIAL_WITH_PRESERVED_EVIDENCE"
    if not passed and manifest.get("status", "").startswith("DONE"):
        # Do not overwrite the original; the publication explicitly declines
        # its completion claim if audit evidence is missing or failed.
        status = "PARTIAL_WITH_UNVALIDATED_COMPLETION_CLAIM"
    return dict(status=status, original_run_status=manifest.get("status"),
                reporting_status=manifest.get("reporting_status"), postrun_audit_status=manifest.get("postrun_audit_status"),
                audit_receipt_status=audit.get("status"), audit_receipt_sha256=sha(audit_path) if audit_path.exists() else None,
                partial_reason=partial_reason if allow_partial else None,
                scientific_scope="selected bounded functional producers; physical CS calibration, native timing and broad final frontier remain OPEN")


def audit_links(root, records):
    """Bind a saved PASS to its source/build receipts and actual audited raws."""
    receipt = load(root / "postrun_audit_receipt.json")
    inventory = {r["path"]: r for r in records}
    provenance = receipt.get("source_provenance", {})
    for key, relative in (("source_hashes_sha256", "source_hashes.json"), ("build_receipt_sha256", "build_receipt.json")):
        if not provenance.get(key) or inventory.get(relative, {}).get("sha256") != provenance[key]:
            raise ValueError("postrun audit provenance is missing/changed: " + relative)
    checked = 0
    for chunk in receipt.get("raw_chunks", []):
        directory = Path(chunk["path"])
        engine().safe_member_name(str(directory))
        result = load(root / directory / "result.json")
        relative = str(directory / result["trial_file"])
        engine().safe_member_name(relative)
        if inventory.get(relative, {}).get("sha256") != chunk["raw_sha256"]:
            raise ValueError("saved audited raw changed: " + relative)
        checked += 1
    return dict(status="PASS", source_and_build_receipts_bound=True, audited_chunk_hashes_checked=checked)


def verify_directory_modes(root, archive_path):
    """The old engine verifies every file; additionally verify directory modes."""
    old = engine()
    seen = set()
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive:
            if not member.isdir():
                continue
            relative = old.safe_member_name(member.name)
            if member.name in seen or stat.S_IMODE((root / relative).stat().st_mode) != member.mode:
                raise ValueError("archive directory mode differs or directory duplicated")
            seen.add(member.name)
    return len(seen)


def check_direct_routes(root, paths):
    """Read-only Git ignore check; staging/commits remain the parent's action."""
    if not root.is_relative_to(REPO):
        return dict(status="NOT_APPLICABLE_TEMPORARY_DIRECTORY", files=len(paths))
    relative = [str(p.relative_to(REPO)) for p in paths]
    result = subprocess.run(["git", "-C", str(REPO), "check-ignore", "-z", "--stdin"],
                            input=b"".join(p.encode() + b"\0" for p in relative), capture_output=True)
    if result.returncode not in (0, 1):
        raise RuntimeError("Git ignore inspection failed: " + result.stderr.decode(errors="replace"))
    ignored = [p.decode(errors="replace") for p in result.stdout.split(b"\0") if p]
    if ignored:
        raise ValueError("direct publication candidate is ignored; do not claim it is published: " + repr(ignored[:12]))
    return dict(status="PASS", direct_candidates_not_ignored=len(paths), staging_performed=False)


def raw_instructions(root, status, metadata_count, dense_count):
    return f"""# Raw evidence and exact replay — EXP-20261031-02

Publication status: **{status['status']}**. Original run status: **{status['original_run_status']}**.
Postrun audit: **{status['audit_receipt_status']}**. {status.get('partial_reason') or ''}
This package preserves all original, partial, recovered and replay files at their server locations. No producer was run by publication.

The metadata archive contains {metadata_count} original files, including exact chunk configurations, integer seed tables, kernel input, result/counter receipts and scalar metric streams. Every member is verified against the original bytes, SHA256 and mode. The {dense_count} dense files remain server-only, including failed or truncated streams. Scalar metrics are never classified as dense. File-by-file routes, SHA256, sizes, modes and absolute server paths are in [the index](publication/file_index.jsonl.gz); [dense paths](publication/dense_paths.txt) are relative to this run. Source trees and executables are not copied into an evidence archive. Original file modes are retained, not rewritten to claim immutability.

Server run root: `{root}`. Fill in the actual SSH account/host; the absolute path alone is not a public download link.

From a fresh checkout, set `CAMPAIGN=30_experiments/2026-10-31_architecture_sec_tec_frontier` and `RUN` to this compact run directory. Restore metadata only into absent raw paths:

```sh
python3 "$CAMPAIGN/publish.py" --restore --run "$RUN" --destination "$RUN"
```

Copy the indexed dense originals from the server into the same relative paths, without overwriting existing evidence, then verify all restored files:

```sh
rsync -a --ignore-existing --files-from="$RUN/publication/dense_paths.txt" USER@SERVER:{root}/ "$RUN/"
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
""".rstrip() + "\n"


def package(root, *, allow_partial=False, partial_reason=None, raw_cap=RAW_CAP,
            compact_cap=COMPACT_CAP, stopped_check=None):
    root = Path(root).resolve(strict=True)
    old = engine()
    if (root / DERIVED).exists() or (root / "RAW.md").exists():
        raise FileExistsError("refuse overwriting a prior publication; preserve it and choose an explicitly reviewed new publication directory")
    if (root / ".gitignore").exists() and not (root / ".gitignore").is_file():
        raise ValueError("nonregular original .gitignore")
    with (root / ".publish.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        quiet = (stopped_check or quiescence)(root)
        status = evidence_status(root, allow_partial, partial_reason)
        paths = [p for p in old.regular_inventory(root) if p.name != ".publish.lock"]
        initial_bytes = sum(p.stat().st_size for p in paths)
        if initial_bytes >= raw_cap:
            raise old.ArchiveBudgetExceeded("original run already reaches total20GiB cap")
        records = []
        for p in paths:
            record = old.entry(p, root)
            relative = record["path"]
            if program(p):
                record.update(route="server_only_program", reason="source/executable not copied to evidence archive")
            elif dense(relative):
                record.update(route="server_only_dense", reason="lossless raw vectors remain outside Git")
            elif under_raw(relative):
                record.update(route="published_via_archive", archive="publication/metadata.tar.gz", member=relative)
            else:
                record.update(route="published_directly")
            records.append(record)
        metadata = [r for r in records if r["route"] == "published_via_archive"]
        vectors = [r for r in records if r["route"] == "server_only_dense"]
        if status["audit_receipt_status"] == "PASS":
            try:
                audit_binding = audit_links(root, records)
            except (OSError, ValueError, KeyError) as error:
                if not (allow_partial and partial_reason and partial_reason.strip()):
                    raise
                audit_binding = dict(status="FAIL", error=str(error))
                status["status"] = "PARTIAL_WITH_UNVALIDATED_COMPLETION_CLAIM"
        else:
            audit_binding = dict(status="NOT_PASS", reason="original independent audit missing/failed; partial publication only")
        output = root / DERIVED
        output.mkdir()
        # Keep room for all index/manifests/checksums/docs before streaming the
        # archive; both final strict limits are checked again after generation.
        reserve = max(2 * 1024**2, len(records) * 2048)
        direct_original_bytes = sum(r["bytes"] for r in records if r["route"] == "published_directly" and r["path"] != ".gitignore")
        limit = min(raw_cap - initial_bytes - reserve, compact_cap - direct_original_bytes - reserve)
        if limit <= 0:
            raise old.ArchiveBudgetExceeded("no space under20GiB total/100MiB compact cap for verified metadata archive")
        archive = old.write_archive(root, metadata, output / "metadata.tar.gz", limit)
        verified = old.verify_archive(root, root / archive["path"], metadata)
        verified["directory_modes_verified"] = verify_directory_modes(root, root / archive["path"])
        with gzip.GzipFile(filename=str(output / "file_index.jsonl.gz"), mode="wb", mtime=0) as stream:
            for r in records:
                stream.write((json.dumps(r, separators=(",", ":"), allow_nan=False) + "\n").encode())
        # Neither rsync nor the index parser accepts embedded path newlines.
        if any("\n" in r["path"] or "\r" in r["path"] for r in vectors):
            raise ValueError("dense path cannot be represented in rsync files-from")
        (output / "dense_paths.txt").write_text("".join(r["path"] + "\n" for r in vectors))
        roots = sorted({str(Path(r["path"]).parents[len(Path(r["path"]).parts) - 3])
                        for r in records if under_raw(r["path"])})
        # Use exact observed raw roots. Existing ignore text remains a prefix.
        prior_ignore = (root / ".gitignore").read_text() if (root / ".gitignore").exists() else ""
        ignore_lines = ["", "# EXP31-02 verified compact publication; originals remain on server", "/.publish.lock"]
        for raw in roots:
            ignore_lines.append("/" + raw + "/")
        ignored_files = sorted(r["path"] for r in records if r["route"].startswith("server_only") and not under_raw(r["path"]))
        ignore_lines.extend("/" + p.replace("[", "[[]").replace("*", "[*]").replace("?", "[?]") for p in ignored_files)
        (root / ".gitignore").write_text((prior_ignore.rstrip() + "\n" + "\n".join(ignore_lines)).rstrip() + "\n")
        (root / "RAW.md").write_text(raw_instructions(root, status, len(metadata), len(vectors)))
        # If an original .gitignore existed, keep its exact bytes in a separate
        # derived record instead of losing its indexed original during routing.
        old_ignore = next((r for r in records if r["path"] == ".gitignore"), None)
        if old_ignore:
            (output / "original.gitignore").write_text(prior_ignore)
            (output / "original.gitignore").chmod(old_ignore["mode"])
            if sha(output / "original.gitignore") != old_ignore["sha256"]:
                raise ValueError("original .gitignore preservation differs")
            old_ignore.update(route="published_preserved_copy", preserved_path="publication/original.gitignore")
            with gzip.GzipFile(filename=str(output / "file_index.jsonl.gz"), mode="wb", mtime=0) as stream:
                for r in records:
                    stream.write((json.dumps(r, separators=(",", ":"), allow_nan=False) + "\n").encode())
        # Recheck every untouched original after archiving. No gzip-EOF
        # completeness is inferred for historical partial streams.
        for r in records:
            p = root / (r.get("preserved_path") or r["path"])
            if sha(p) != r["sha256"] or p.stat().st_size != r["bytes"]:
                raise ValueError("original evidence changed while packaging: " + r["path"])
        quiet_after = (stopped_check or quiescence)(root)
        excluded = {r["path"] for r in records if r["route"] != "published_directly" and r["path"] != ".gitignore"}
        def direct_paths():
            return [p for p in old.regular_inventory(root)
                    if str(p.relative_to(root)) not in excluded and p.name != ".publish.lock"]
        manifest = dict(schema="EXP31-02-publication-v1", created_at=stamp(), **status,
            engine_sha256=OLD_ENGINE_SHA256, helper_sha256=sha(__file__),
            source_tree_copied=False, native_binaries_copied=False, new_MC_samples=0,
            original_inventory_files=len(records), original_inventory_bytes=initial_bytes,
            metadata_files=len(metadata), dense_server_only_files=len(vectors),
            server_only_program_files=sum(r["route"] == "server_only_program" for r in records),
            metadata_archive=archive, archive_verification=verified,
            audit_binding=audit_binding,
            file_index_sha256=sha(output / "file_index.jsonl.gz"),
            inventory_routes="all original files; source/binaries and dense original bytes stay server-only; scalar metrics included",
            quiescence_before=quiet, quiescence_after=quiet_after, total_run_cap_bytes=raw_cap,
            compact_cap_bytes=compact_cap, actual_observed_raw_roots=roots,
            direct_checksum_self_exclusion="publication/direct_checksums.json cannot hash itself; every other direct file is hashed",
            full_report_requires_dense=True, scalar_only_full_report_regeneration="UNPROVEN")
        write_json(output / "manifest.json", manifest)
        manifest["direct_route_ignore_check"] = check_direct_routes(root, direct_paths())
        write_json(output / "manifest.json", manifest)
        def write_checksums():
            checksums = {str(p.relative_to(root)): dict(bytes=p.stat().st_size, sha256=sha(p)) for p in direct_paths()
                         if p != output / "direct_checksums.json"}
            write_json(output / "direct_checksums.json", dict(schema="EXP31-02-direct-checksums-v1", files=checksums,
                       excluded_self="publication/direct_checksums.json", excluded_original_routes=["published_via_archive", "server_only_dense", "server_only_program", "published_preserved_copy"]))
        write_checksums()
        # Sizes converge once the decimal length of the two counters settles.
        # There is no SHA cycle: the manifest excludes the checksum's own SHA.
        for _ in range(8):
            accounting = dict(total_run_bytes=old.total_bytes(root),
                              compact_publication_bytes=sum(p.stat().st_size for p in direct_paths()))
            if manifest.get("actual_storage") == accounting:
                break
            manifest["actual_storage"] = accounting
            write_json(output / "manifest.json", manifest)
            write_checksums()
        else:
            raise RuntimeError("publication storage counters did not converge")
        final_total = old.total_bytes(root)
        compact_bytes = sum(p.stat().st_size for p in direct_paths())
        check_direct_routes(root, direct_paths())
        if final_total > raw_cap or compact_bytes > compact_cap:
            raise old.ArchiveBudgetExceeded("generated package exceeds total20GiB or compact100MiB cap; untouched originals retained")
        return dict(status="PASS", publication_status=status["status"], run=str(root),
                    total_run_bytes=final_total, compact_publication_bytes=compact_bytes,
                    metadata_files=len(metadata), server_only_dense_files=len(vectors),
                    manifest_sha256=sha(output / "manifest.json"), direct_checksums_sha256=sha(output / "direct_checksums.json"),
                    originals_deleted=0, new_MC_samples=0)


def index_records(root):
    publication = root / DERIVED
    manifest = load(publication / "manifest.json")
    if sha(publication / "file_index.jsonl.gz") != manifest["file_index_sha256"]:
        raise ValueError("file index SHA differs from publication manifest")
    with gzip.open(publication / "file_index.jsonl.gz", "rt") as stream:
        records = [json.loads(line) for line in stream]
    return manifest, records


def restore(root, destination):
    root = Path(root).resolve(strict=True)
    destination = Path(destination).resolve()
    old = engine()
    manifest, records = index_records(root)
    archive = manifest["metadata_archive"]
    path = root / archive["path"]
    if path.stat().st_size != archive["bytes"] or sha(path) != archive["sha256"]:
        raise ValueError("archive SHA/size differs from verified publication")
    # Strong all-member no-overwrite preflight before even one extraction.
    for r in records:
        if r.get("route") == "published_via_archive":
            relative = old.safe_member_name(r["member"])
            target = destination / relative
            if target.exists() or target.is_symlink():
                raise FileExistsError("restore never overwrites existing evidence: " + str(target))
    return old.restore_archives([path], destination, root / "publication/file_index.jsonl.gz")


def verify_restored(root, destination):
    root = Path(root).resolve(strict=True)
    destination = Path(destination).resolve(strict=True)
    _, records = index_records(root)
    old = engine()
    result = dict(status="PASS", verified_metadata=0, verified_dense=0, missing=[], mismatched=[], server_only_programs=0)
    for r in records:
        route = r["route"]
        if route == "server_only_program":
            result["server_only_programs"] += 1
            continue
        if route not in {"published_via_archive", "server_only_dense"}:
            continue
        relative = old.safe_member_name(r["path"])
        p = destination / relative
        if not p.exists():
            result["missing"].append(r["path"])
            continue
        for ancestor in [p, *p.parents]:
            if ancestor == destination.parent:
                break
            if ancestor.is_symlink():
                raise ValueError("restored evidence contains symlink")
        if not p.resolve().is_relative_to(destination):
            raise ValueError("restored evidence escapes destination")
        if p.stat().st_size != r["bytes"] or sha(p) != r["sha256"] or stat.S_IMODE(p.stat().st_mode) != r["mode"]:
            result["mismatched"].append(r["path"])
        else:
            result["verified_dense" if route == "server_only_dense" else "verified_metadata"] += 1
    if result["missing"] or result["mismatched"]:
        result["status"] = "PARTIAL_OR_MISMATCH"
    return result


def selftest():
    """Metadata-only archive/restore checks; no build, producer or real ROOT."""
    old = engine()
    checks = 0
    assert dense("pilot/jobs/a/trials.jsonl.gz")
    assert dense("validation/transport/a/trials.jsonl.gz.partial")
    assert dense("refine/jobs/a/recovered_trials.jsonl.gz")
    assert not dense("pilot/jobs/a/metrics.jsonl.gz.partial")
    assert not dense("confirm/jobs/a/recovered_metrics.jsonl.gz")
    checks += 5
    with tempfile.TemporaryDirectory(prefix="f31-publish-selftest-") as temporary:
        base = Path(temporary)
        root = base / "run"
        root.mkdir()
        write_json(root / "manifest.json", dict(experiment_id="EXP-20261031-02", status="DONE_BOUNDED",
                   reporting_status="PASS", postrun_audit_status="PASS", stages={}, active_worker_seconds=0))
        write_json(root / "source_hashes.json", {})
        write_json(root / "build_receipt.json", dict(status="PASS", scope="metadata only; no actual binary"))
        write_json(root / "postrun_audit_receipt.json", dict(status="PASS", scope="metadata selftest only", raw_chunks=[],
                   source_provenance=dict(source_hashes_sha256=sha(root / "source_hashes.json"), build_receipt_sha256=sha(root / "build_receipt.json"))))
        (root / ".gitignore").write_text("# original ignore\n")
        for stage in ("benchmark", "refinement_benchmark", "pilot", "refinement", "confirmation", "refine", "confirm"):
            folder = root / stage / "jobs/a"
            folder.mkdir(parents=True)
            write_json(folder / "config.json", dict(trial_ids=[7], seeds=[dict(W=2**64-1, x=4, data=5, check=6)]))
            (folder / "metrics.jsonl.gz.partial").write_bytes(gzip.compress(b'{"E":123}\n'))
            (folder / "trials.jsonl.gz.partial").write_bytes(gzip.compress(b'{"outputs":[1]}\n')[:-4])
            (folder / "recovered_trials.jsonl.gz").write_bytes(gzip.compress(b'{"outputs":[1]}\n'))
        for group in ("transport", "large_controls"):
            folder = root / "validation" / group / "a"
            folder.mkdir(parents=True)
            (folder / "trials.jsonl.gz").write_bytes(gzip.compress(b'{"gold":[1]}\n'))
            write_json(folder / "result.json", dict(status="DONE"))
        immutable = root / "pilot/jobs/a/config.json"
        immutable.chmod(0o444)
        (root / "validation/receipts.json").write_text('{"status":"PASS"}\n')
        binary = root / "validation/native_program"
        binary.write_bytes(b"\x7fELFnot an actual executable")
        source = root / "validation/helper.py"
        source.write_text("# not copied into evidence archive\n")
        original = {str(p.relative_to(root)): (p.read_bytes(), stat.S_IMODE(p.stat().st_mode)) for p in old.regular_inventory(root)}
        receipt = package(root, stopped_check=lambda r: dict(status="PASS", scope="TemporaryDirectory only"))
        assert receipt["status"] == "PASS" and receipt["server_only_dense_files"] == 16
        manifest, records = index_records(root)
        assert manifest["new_MC_samples"] == 0 and manifest["metadata_files"] == 16
        assert set(manifest["actual_observed_raw_roots"]) == {stage + "/jobs" for stage in ("benchmark", "refinement_benchmark", "pilot", "refinement", "confirmation", "refine", "confirm")} | {"validation/transport", "validation/large_controls"}
        assert all(r["route"] == "published_via_archive" for r in records if "metrics" in r["path"])
        assert all(r["route"] == "server_only_program" for r in records if r["path"] in {"validation/native_program", "validation/helper.py"})
        for relative, (data, mode) in original.items():
            p = root / ("publication/original.gitignore" if relative == ".gitignore" else relative)
            assert p.read_bytes() == data and stat.S_IMODE(p.stat().st_mode) == mode
        assert (root / "RAW.md").read_bytes().endswith(b"\n") and not (root / "RAW.md").read_bytes().endswith(b"\n\n")
        checksums = load(root / "publication/direct_checksums.json")
        assert "publication/manifest.json" in checksums["files"] and "RAW.md" in checksums["files"]
        assert not any(under_raw(p) for p in checksums["files"])
        assert not any(dense(p) for p in checksums["files"])
        for relative, expected in checksums["files"].items():
            assert sha(root / relative) == expected["sha256"]
        restored = base / "restored"
        assert restore(root, restored)["status"] == "PASS"
        assert verify_restored(root, restored)["status"] == "PARTIAL_OR_MISMATCH"
        for r in records:
            if r["route"] == "server_only_dense":
                target = restored / r["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / r["path"], target)
        assert verify_restored(root, restored)["status"] == "PASS"
        try:
            restore(root, restored)
            raise AssertionError("overwrite permitted")
        except FileExistsError:
            pass
        # An existing last member must reject extraction before any first
        # member is written, rather than produce a misleading partial restore.
        preflight = base / "preflight"
        last = [r for r in records if r["route"] == "published_via_archive"][-1]
        target = preflight / last["path"]
        target.parent.mkdir(parents=True)
        target.write_bytes(b"keep")
        try:
            restore(root, preflight)
            raise AssertionError("preflight overwrite permitted")
        except FileExistsError:
            assert len(list(p for p in preflight.rglob("*") if p.is_file())) == 1
        target = restored / "pilot/jobs/a/trials.jsonl.gz.partial"
        target.write_bytes(b"wrong")
        assert verify_restored(root, restored)["status"] == "PARTIAL_OR_MISMATCH"
        checks += 18
        # Raw and compact caps fail without removing any original input.
        for raw_cap, compact_cap in ((1, COMPACT_CAP), (RAW_CAP, 1)):
            small = base / ("budget" + str(raw_cap))
            small.mkdir()
            shutil.copy2(root / "manifest.json", small / "manifest.json")
            shutil.copy2(root / "postrun_audit_receipt.json", small / "postrun_audit_receipt.json")
            shutil.copy2(root / "source_hashes.json", small / "source_hashes.json")
            shutil.copy2(root / "build_receipt.json", small / "build_receipt.json")
            try:
                package(small, raw_cap=raw_cap, compact_cap=compact_cap, stopped_check=lambda r: {"status": "PASS"})
                raise AssertionError("budget was not enforced")
            except old.ArchiveBudgetExceeded:
                assert (small / "manifest.json").exists()
        checks += 2
        partial = base / "partial"
        partial.mkdir()
        write_json(partial / "manifest.json", dict(status="FAILED_OR_PARTIAL"))
        try:
            evidence_status(partial)
            raise AssertionError("missing audit silently accepted")
        except RuntimeError:
            pass
        assert evidence_status(partial, True, "audit budget exhausted; original samples remain partial")["status"].startswith("PARTIAL")
        checks += 2
        # Engine traversal/link controls are shared but exercised here too.
        try:
            old.safe_member_name("../escape")
            raise AssertionError("traversal accepted")
        except ValueError:
            pass
        symlink = base / "symlinkroot"
        symlink.mkdir()
        (symlink / "link").symlink_to(root / "manifest.json")
        try:
            old.regular_inventory(symlink)
            raise AssertionError("symlink evidence accepted")
        except ValueError:
            pass
        checks += 2
    return dict(status="PASS", checks=checks, new_MC_samples=0,
                scope="TemporaryDirectory metadata/dense routing, byte+SHA+mode, partial preservation, archive/restore/nooverwrite, caps and unsafe-path checks",
                old_engine_sha256=OLD_ENGINE_SHA256, helper_sha256=sha(__file__))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--allow-partial", action="store_true")
    parser.add_argument("--partial-reason")
    parser.add_argument("--restore", action="store_true")
    parser.add_argument("--verify-restored", action="store_true")
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        result = selftest()
    elif args.run and args.restore and args.destination:
        result = restore(args.run, args.destination)
    elif args.run and args.verify_restored and args.destination:
        result = verify_restored(args.run, args.destination)
    elif args.run and not args.restore and not args.verify_restored:
        result = package(args.run, allow_partial=args.allow_partial, partial_reason=args.partial_reason)
    else:
        parser.error("--selftest, --run ROOT, or --run ROOT --restore/--verify-restored --destination ROOT required")
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
