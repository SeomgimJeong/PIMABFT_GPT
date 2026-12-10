#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
action="${1:-help}"
if (($#)); then shift; fi
case "$action" in
    widths) exec python3 -B "$TASK_ROOT/tools/check_widths.py" "$@" ;;
    verify)
        have_output=0
        for argument in "$@"; do
            case "$argument" in --output|--output=*|-h|--help) have_output=1 ;; esac
        done
        if [[ "$have_output" == 0 ]]; then
            RUN_BASE="$TASK_ROOT/../../../30_experiments/2026-11-11_pim_sec60_mc_buffer_rtl/runs"
            mkdir -p "$RUN_BASE"
            VERIFY_DIR="$(mktemp -d "$RUN_BASE/$(date -u +%Y%m%dT%H%M%SZ)_verify_XXXXXX")"
            printf 'Results: %s\n' "$VERIFY_DIR"
            set -- --output "$VERIFY_DIR" "$@"
        fi
        exec python3 -B "$TASK_ROOT/tools/verify.py" "$@"
        ;;
    install) exec python3 -B "$TASK_ROOT/tools/install_dc_workspace.py" "$@" ;;
    gate) exec python3 -B "$TASK_ROOT/tools/verify_mapped.py" "$@" ;;
    dc-check) exec "$TASK_ROOT/dc/run.synthesis" --check "$@" ;;
    synth) exec "$TASK_ROOT/dc/run.synthesis" "$@" ;;
    help|-h|--help)
        printf '%s\n' \
            'Usage: ./run.sh {widths|verify|gate|install|dc-check|synth} [options]' \
            'widths: exact signed32 interval and coefficient-direction proof' \
            'verify: independent functional regression (Icarus + Python Fraction oracle)' \
            'gate: actual mapped graph with local UMC functional models, zero delay' \
            'install: create/update the separate SEC60_MC_BUFFER manual DC workspace' \
            'dc-check: native DC library / RTL / constraints check only' \
            'synth: native UMC 28nm synthesis and pre-layout timing reports'
        ;;
    *) printf 'Unknown action: %s\n' "$action" >&2; exit 2 ;;
esac
