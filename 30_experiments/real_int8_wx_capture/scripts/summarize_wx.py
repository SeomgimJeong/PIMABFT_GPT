#!/usr/bin/env python3
"""Summarize saved W8A8 capture arrays and distribution counts without a model."""
from __future__ import print_function

import argparse
import json
from pathlib import Path

from validation_helpers import (int8_statistics, local_file, read_json, require,
                                sha_file, wide_statistics)
from validate_wx import atomic_json
import numpy as np


def summarize(root):
    root = Path(root).resolve()
    manifest = read_json(root / "manifest.json")
    modules, statistics = [], {}
    for key, info in sorted(manifest["modules"].items()):
        values = {}
        for label in ("W", "X", "Y_ref"):
            record = info[label]
            path = local_file(root, record["file"])
            require(sha_file(path) == record["sha256"], key + "/" + label + " file hash mismatch")
            array = np.load(str(path), mmap_mode="r", allow_pickle=False)
            require(array.flags.c_contiguous, key + "/" + label + " array is not C contiguous")
            if label in ("W", "X"):
                require(array.dtype == np.int8, key + "/" + label + " must be signed INT8")
                statistics.setdefault(key, {})[label] = int8_statistics(array)
            else:
                require(array.dtype == np.dtype("<i8"), key + "/Y_ref must be signed little-endian INT64")
                statistics.setdefault(key, {})[label] = wide_statistics(array)
            values[label] = {"shape": list(array.shape), "dtype": str(array.dtype), "file_bytes": path.stat().st_size,
                             "payload_bytes": int(array.nbytes), "sha256": record["sha256"]}
        modules.append({"module_key": key, "actual_vectors": int(info["actual_vectors"]),
                        "requested_vectors": int(info["requested_vectors"]), "arrays": values})
    completion = read_json(root / "completion.json") if (root / "completion.json").is_file() else {}
    manifest_hash = sha_file(root / "manifest.json")
    validation_status = completion.get("status", "NOT_VALIDATED")
    if completion and completion.get("manifest_sha256") != manifest_hash:
        validation_status = "STALE_OR_FAILED_VALIDATION_RESULT"
    elif completion:
        report_path = local_file(root, completion.get("validation_report"))
        if sha_file(report_path) != completion.get("validation_report_sha256"):
            validation_status = "CORRUPTED_VALIDATION_REPORT"
    summary = {"schema_version": "real_int8_wx_summary_v1", "capture_kind": manifest["capture_kind"],
               "phase": manifest["phase"], "run_id": manifest["run_id"], "manifest_sha256": manifest_hash,
               "validation_status": validation_status, "modules": modules,
               "total_array_bytes": sum(value["file_bytes"] for module in modules for value in module["arrays"].values()),
               "model_loaded": False, "summary_is_not_integer_revalidation": True}
    atomic_json(root / "summary.json", summary)
    atomic_json(root / "statistics.json", {"schema_version": "real_int8_wx_statistics_v1", "manifest_sha256": summary["manifest_sha256"],
                                           "capture_kind": manifest["capture_kind"], "phase": manifest["phase"], "modules": statistics})
    print("module_key | W shape | W dtype | X shape | X dtype | phase | validation")
    for module in modules:
        arrays = module["arrays"]
        print("%s | %s | %s | %s | %s | %s | %s" % (module["module_key"], arrays["W"]["shape"], arrays["W"]["dtype"],
              arrays["X"]["shape"], arrays["X"]["dtype"], manifest["phase"], summary["validation_status"]))
    print(json.dumps({"total_array_bytes": summary["total_array_bytes"], "validation_status": summary["validation_status"]}), flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    return summarize(args.input)


if __name__ == "__main__":
    raise SystemExit(main())
