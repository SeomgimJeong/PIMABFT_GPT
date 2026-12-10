#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
action="${1:-help}"
if (($#)); then shift; fi
case "$action" in
    verify) exec python3 -B "$TASK_ROOT/tools/verify_core.py" "$@" ;;
    synth) exec python3 -B "$TASK_ROOT/tools/synthesize.py" "$@" ;;
    *) printf '%s\n' 'Usage: ./run.sh {verify|synth} --rtl-dir DIR --output FRESH_DIR [options]' ;;
esac
