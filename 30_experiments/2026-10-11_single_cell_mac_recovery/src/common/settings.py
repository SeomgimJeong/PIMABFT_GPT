"""Shared resource settings for the bounded October 11/12 campaigns."""
from pathlib import Path
import os
import re


def available_cpus():
    try:
        return max(1, len(os.sched_getaffinity(0)))
    except (AttributeError, OSError):
        return max(1, os.cpu_count() or 1)


def worker_settings(path, requested=None, jobs=1):
    path = Path(path).resolve()
    content = path.read_text() if path.exists() else ""
    tokens = [line.split("#", 1)[0].strip() for line in content.splitlines()]
    tokens = [token for token in tokens if token]
    if tokens:
        if len(tokens) != 1 or not re.fullmatch(r"[0-9]+", tokens[0]) or int(tokens[0]) < 1:
            raise ValueError(f"{path}: enter one positive integer, or leave it empty")
        configured = int(tokens[0])
        mode = "explicit"
    else:
        configured = max(1, available_cpus() - 1)
        mode = "auto"
    if requested is not None and requested < 1:
        raise ValueError("--workers must be positive")
    limit = min(configured, requested if requested is not None else configured, 4, available_cpus())
    return {
        "core_config_path": str(path), "core_config_exists": path.exists(),
        "core_config_content": content, "mode": mode, "configured_processes": configured,
        "requested_processes": requested, "available_logical_cpus": available_cpus(),
        "experiment_process_cap": 4, "actual_worker_limit": max(1, min(limit, jobs)),
    }
