#!/usr/bin/env bash
set -euo pipefail
experiment_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
exec python3 "$experiment_dir/../2026-10-26_backlog_validation/src/runner.py" "$@" --only interleave
