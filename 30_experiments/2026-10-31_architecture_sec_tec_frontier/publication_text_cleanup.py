"""Repair generated RAW.md trailing spaces, preserving every original evidence byte.

Postpublication metadata-only action. Frozen publish.py and producer sources are
never edited. The parent must explicitly invoke --run after sampling has exited.
"""
from __future__ import annotations

import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
PUBLISH_SHA256 = "df2241068e4d1f86ff42b89c182b047a3030f6d9dd7a0883197a4af6bbaf4bf0"


def publisher():
    import hashlib
    source = HERE / "publish.py"
    if hashlib.sha256(source.read_bytes()).hexdigest() != PUBLISH_SHA256:
        raise ValueError("frozen publisher hash differs")
    spec = importlib.util.spec_from_file_location("f31_frozen_text_cleanup_publisher", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_records(root, records, p):
    """Verify every original route, including archived/server-only originals."""
    for record in records:
        relative = record.get("preserved_path", record["path"])
        p.engine().safe_member_name(relative)
        path = root / relative
        p.engine().inside(path, root)
        if not path.is_file() or path.is_symlink():
            raise ValueError("nonregular original evidence: " + relative)
        info = path.stat()
        if (info.st_size != record["bytes"] or stat.S_IMODE(info.st_mode) != record["mode"] or
                p.sha(path) != record["sha256"]):
            raise ValueError("original evidence hash/size/mode differs: " + relative)
    return len(records)


def verify_direct(root, files, p):
    for relative, record in files.items():
        p.engine().safe_member_name(relative)
        path = root / relative
        p.engine().inside(path, root)
        if path.stat().st_size != record["bytes"] or p.sha(path) != record["sha256"]:
            raise ValueError("direct publication hash/size differs: " + relative)
    return len(files)


def clean(root):
    p = publisher()
    old = p.engine()  # Independently verifies the old lossless engine SHA.
    root = Path(root).resolve(strict=True)
    publication = root / "publication"
    manifest_path = publication / "manifest.json"
    checksum_path = publication / "direct_checksums.json"
    raw_path = root / "RAW.md"
    with (root / ".publish.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        quiet_before = p.quiescence(root)
        manifest, records = p.index_records(root)
        ledger = p.load(checksum_path)
        if ledger.get("excluded_self") != "publication/direct_checksums.json":
            raise ValueError("unexpected direct checksum self-exclusion rule")
        if any(r["path"] == "RAW.md" or r.get("preserved_path") == "RAW.md" for r in records):
            raise ValueError("RAW.md is original evidence, not a generated publication text")
        if "RAW.md" not in ledger["files"] or "publication/manifest.json" not in ledger["files"]:
            raise ValueError("generated RAW/manifest are absent from the verified direct ledger")
        direct_before = verify_direct(root, ledger["files"], p)
        originals_before = verify_records(root, records, p)
        original_index_sha = p.sha(publication / "file_index.jsonl.gz")
        archive = manifest["metadata_archive"]
        archive_path = root / archive["path"]
        old.safe_member_name(archive["path"])
        if p.sha(archive_path) != archive["sha256"] or archive_path.stat().st_size != archive["bytes"]:
            raise ValueError("verified original metadata archive differs")
        old_manifest_sha = p.sha(manifest_path)
        old_ledger_sha = p.sha(checksum_path)
        raw = raw_path.read_bytes()
        if not raw.startswith(b"# Raw evidence and exact replay") or b"\r" in raw:
            raise ValueError("unexpected generated RAW.md schema/newlines")
        cleaned = b"\n".join(line.rstrip(b" \t") for line in raw.split(b"\n"))
        if cleaned == raw:
            return dict(status="PASS", action="NO_CHANGE", direct_hashes_verified=direct_before,
                        original_routes_verified=originals_before, new_MC_samples=0)
        # Fix only trailing ASCII spaces/tabs; line content, order and newline
        # bytes remain unchanged. No original evidence is in the write set.
        unchanged = {relative: record for relative, record in ledger["files"].items()
                     if relative not in {"RAW.md", "publication/manifest.json"}}
        excluded = {r["path"] for r in records if r["route"] != "published_directly" and r["path"] != ".gitignore"}

        def direct_paths():
            return [path for path in old.regular_inventory(root)
                    if str(path.relative_to(root)) not in excluded and path.name != ".publish.lock"]

        expected_direct = set(ledger["files"]) | {"publication/direct_checksums.json"}
        if {str(path.relative_to(root)) for path in direct_paths()} != expected_direct:
            raise ValueError("actual direct file set differs from old verified publication ledger")
        raw_mode = stat.S_IMODE(raw_path.stat().st_mode)
        temporary = root / ".RAW.md.whitespace_cleanup.writing"
        with temporary.open("xb") as stream:
            stream.write(cleaned)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(raw_mode)
        temporary.replace(raw_path)
        manifest["generated_text_cleanup"] = dict(
            action="remove only trailing ASCII spaces/tabs from generated RAW.md",
            created_at=p.stamp(), helper_sha256=p.sha(__file__), frozen_publisher_sha256=PUBLISH_SHA256,
            previous_publication_manifest_sha256=old_manifest_sha,
            previous_direct_checksum_ledger_sha256=old_ledger_sha,
            old_RAW_sha256=ledger["files"]["RAW.md"]["sha256"], new_RAW_sha256=p.sha(raw_path),
            bytes_removed=len(raw) - len(cleaned), old_RAW_bytes=len(raw), new_RAW_bytes=len(cleaned),
            original_inventory_routes_verified_before=originals_before,
            original_inventory_routes_verified_after=originals_before,
            unchanged_direct_files_verified_before=len(unchanged), unchanged_direct_files_verified_after=len(unchanged),
            original_index_sha256=original_index_sha, original_archive_sha256=archive["sha256"],
            original_evidence_changes=0, new_MC_samples=0, quiescence_before=quiet_before)

        def write_derived():
            p.write_json(manifest_path, manifest)
            files = {str(path.relative_to(root)): dict(bytes=path.stat().st_size, sha256=p.sha(path))
                     for path in direct_paths() if path != checksum_path}
            p.write_json(checksum_path, {**ledger, "files": files})

        # Only two derived JSON documents are refreshed. Their actual byte
        # sizes converge without a self-SHA cycle, exactly as in publish.py.
        write_derived()
        for _ in range(8):
            accounting = dict(total_run_bytes=old.total_bytes(root),
                              compact_publication_bytes=sum(path.stat().st_size for path in direct_paths()))
            if manifest.get("actual_storage") == accounting:
                break
            manifest["actual_storage"] = accounting
            write_derived()
        else:
            raise RuntimeError("refreshed publication storage counters did not converge")
        raw_cap = min(int(manifest["total_run_cap_bytes"]), p.RAW_CAP)
        compact_cap = min(int(manifest["compact_cap_bytes"]), p.COMPACT_CAP)
        if accounting["total_run_bytes"] > raw_cap or accounting["compact_publication_bytes"] > compact_cap:
            raise ValueError("refreshed derived publication exceeds original total/compact caps")
        # Meaningful postwrite verification: all8822 original routes and all
        # unchanged direct files, not merely the single corrected line.
        originals_after = verify_records(root, records, p)
        verify_direct(root, unchanged, p)
        verify_direct(root, p.load(checksum_path)["files"], p)
        if p.sha(publication / "file_index.jsonl.gz") != original_index_sha or p.sha(archive_path) != archive["sha256"]:
            raise ValueError("original file index/archive changed")
        p.quiescence(root)
        p.check_direct_routes(root, direct_paths())
        return dict(status="PASS", action="GENERATED_RAW_TRAILING_WHITESPACE_ONLY", bytes_removed=len(raw) - len(cleaned),
                    original_routes_verified_before=originals_before, original_routes_verified_after=originals_after,
                    unchanged_direct_hashes_verified=len(unchanged), final_direct_hashes_verified=len(p.load(checksum_path)["files"]),
                    previous_manifest_sha256=old_manifest_sha, manifest_sha256=p.sha(manifest_path),
                    previous_checksum_ledger_sha256=old_ledger_sha, direct_checksums_sha256=p.sha(checksum_path),
                    **accounting, original_evidence_changes=0, new_MC_samples=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(clean(args.run), indent=2))
