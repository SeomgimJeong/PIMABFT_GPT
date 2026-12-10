#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
action="${1:-help}"
if (($#)); then shift; fi
case "$action" in
    synth) exec python3 -B "$TASK_ROOT/tools/synthesize.py" "$@" ;;
    verify) exec python3 -B "$TASK_ROOT/tools/verify_variant.py" "$@" ;;
    commit-latency) exec python3 -B "$TASK_ROOT/tools/measure_commit.py" "$@" ;;
    report) exec python3 -B "$TASK_ROOT/tools/summarize.py" "$@" ;;
    help|-h|--help)
        printf '%s\n' \
          'Usage: bash run.sh synth --rtl-dir DIR --variant NAME --period NS --output FRESH_DIR [--optimize-period NS] [--cores 4]' \
          '       bash run.sh verify --rtl-dir DIR --output FRESH_DIR --healthy-ii 2 [--expected-normal-cycles N] [--expected-corrected-cycles N]' \
          '       bash run.sh commit-latency --rtl-dir DIR --output FRESH_DIR [--expected-normal-cycles 2] [--expected-corrected-cycles N]' \
          '       bash run.sh report' \
          'Same UMC28 SS/0.9V/125C and IO assumptions for all candidates. No wall-time limit.' ;;
    *) printf 'Unknown action: %s\n' "$action" >&2; exit 2 ;;
esac
