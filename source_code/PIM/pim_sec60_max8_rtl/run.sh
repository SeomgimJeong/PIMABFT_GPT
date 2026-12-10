#!/usr/bin/env bash
# Fresh evidence directory per invocation. No wall-time or stage-time limit.
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 -B "$TASK_ROOT/tools/run_all.py" "$@"
