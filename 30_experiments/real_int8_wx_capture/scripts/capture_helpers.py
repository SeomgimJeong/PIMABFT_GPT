"""Portable, model-independent helpers for actual INT8 operand capture."""
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np


def sha_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def raw_sha(array):
    array = np.ascontiguousarray(array)
    return hashlib.sha256(memoryview(array).cast("B")).hexdigest()


def json_save(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True,
                  allow_nan=False)
        stream.write("\n")
    os.replace(str(temporary), str(path))


def jsonl_save(path, values):
    with Path(path).open("w", encoding="utf-8") as stream:
        for value in values:
            stream.write(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    allow_nan=False) + "\n")


def array_record(root, path, array):
    return dict(file=str(Path(path).relative_to(root)), shape=list(array.shape),
                dtype=str(array.dtype), layout="C_contiguous_row_major",
                sha256=sha_file(path), raw_sha256=raw_sha(array),
                byteorder="not_applicable_1byte" if array.dtype.itemsize == 1 else "little",
                bytes=Path(path).stat().st_size)


def file_record(root, path):
    return dict(file=str(Path(path).relative_to(root)), sha256=sha_file(path),
                bytes=Path(path).stat().st_size)


def git_command(directory, *arguments):
    """Trust only this explicitly inspected source root for one git process."""
    directory = Path(directory).resolve()
    root = next((item for item in (directory,) + tuple(directory.parents)
                 if (item / ".git").exists()), None)
    if root is None:
        return None
    return ["git", "-c", "safe.directory=" + str(root), "-C", str(directory)] + list(arguments)


def git_value(directory, *arguments):
    command = git_command(directory, *arguments)
    if command is None:
        return None
    result = subprocess.run(command,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            universal_newlines=True)
    return result.stdout.strip() if result.returncode == 0 else None


def source_provenance(module, requested_root, expected_commit, output, key):
    """Bind imported Python source to a pinned source tree, preserving local diff."""
    module_path = Path(module.__file__).resolve()
    candidate = Path(requested_root).resolve() if requested_root else module_path.parent
    top = git_value(candidate, "rev-parse", "--show-toplevel")
    commit = git_value(candidate, "rev-parse", "HEAD")
    if not top or commit != expected_commit:
        raise RuntimeError("Cannot verify %s source pin: actual=%r expected=%s. "
                           "Use a pinned editable checkout or --%s-source."
                           % (key, commit, expected_commit, key.replace("_", "-")))
    top = Path(top)
    # For a non-editable installation, compare its imported package file to
    # the declared checkout instead of treating its site-packages path as git.
    package_name = module.__name__.split(".")[0]
    relative = Path(package_name) / "__init__.py"
    tracked = top / relative
    if tracked.exists() and sha_file(tracked) != sha_file(module_path):
        raise RuntimeError("Imported %s differs from declared source checkout" % key)
    diff = subprocess.check_output(git_command(top, "diff", "--binary", "--no-ext-diff", "--no-textconv", "HEAD"))
    diff_path = output / "provenance" / (key + "_local_changes.patch")
    diff_path.parent.mkdir(parents=True, exist_ok=True)
    diff_path.write_bytes(diff)
    return dict(commit=commit, expected_commit=expected_commit, source_root=str(top),
                imported_file=str(module_path), imported_file_sha256=sha_file(module_path),
                local_diff=str(diff_path.relative_to(output)),
                local_diff_sha256=hashlib.sha256(diff).hexdigest(),
                local_diff_bytes=len(diff))


def reference_one_chunk(weight_path, x_chunk):
    weight = np.load(str(weight_path), allow_pickle=False, mmap_mode="r")
    return x_chunk.astype(np.int64) @ weight.astype(np.int64).T


_REFERENCE_WEIGHT = None


def _reference_initialize(weight_path):
    global _REFERENCE_WEIGHT
    weight = np.load(weight_path, allow_pickle=False, mmap_mode="r")
    _REFERENCE_WEIGHT = weight.astype(np.int64)
    _REFERENCE_WEIGHT.flags.writeable = False


def _reference_task(task):
    first, x_chunk = task
    return first, x_chunk.astype(np.int64) @ _REFERENCE_WEIGHT.T


def write_reference(weight_path, x, destination, chunk_size, workers):
    """Compute every raw dot with INT64 operands BEFORE multiplication.

    Spawn workers import only this NumPy helper. They never inherit or use the
    already initialized CUDA context in the inference process.
    """
    from concurrent.futures import ProcessPoolExecutor
    started = time.monotonic()
    destination = Path(destination)
    output = np.lib.format.open_memmap(str(destination), mode="w+", dtype="<i8",
                                       shape=(len(x), 4096))
    chunks = [(first, x[first:first + chunk_size])
              for first in range(0, len(x), chunk_size)]
    available = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    workers = max(1, min(workers, max(1, available - 1), 63, len(chunks)))
    if workers == 1:
        weight = np.load(str(weight_path), allow_pickle=False, mmap_mode="r").astype(np.int64)
        for first, chunk in chunks:
            output[first:first + len(chunk)] = chunk.astype(np.int64) @ weight.T
    else:
        with ProcessPoolExecutor(max_workers=workers,
                                 mp_context=multiprocessing.get_context("spawn"),
                                 initializer=_reference_initialize,
                                 initargs=(str(weight_path),)) as pool:
            # executor.map preserves order and bounds total inputs by the fixed
            # captured dataset; no model tensor is submitted to any worker.
            for first, values in pool.map(_reference_task, chunks):
                output[first:first + len(values)] = values
    output.flush()
    del output
    result = np.load(str(destination), allow_pickle=False, mmap_mode="r")
    return result, dict(method="CPU_INT64_OPERANDS_AND_ACCUMULATION",
                        expression="X.astype(int64) @ W.astype(int64).T",
                        chunk_vectors=chunk_size, workers=workers,
                        elapsed_seconds=time.monotonic() - started,
                        includes_bias_or_requantization=False)
