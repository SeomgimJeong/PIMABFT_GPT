#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
action="${1:-help}"
if (($#)); then shift; fi
case "$action" in
    verify|synth|dc-check)
        have_variant=0
        for argument in "$@"; do
            case "$argument" in --variant|--variant=*) have_variant=1 ;; esac
        done
        if [[ "$have_variant" == 0 ]]; then
            selected="$(cat "$TASK_ROOT/SELECTED_VARIANT")"
            set -- --variant "$selected" "$@"
        fi
        ;;
esac
case "$action" in
    widths) exec python3 -B "$TASK_ROOT/tools/check_widths.py" "$@" ;;
    coefficients) exec python3 -B "$TASK_ROOT/tools/check_coefficients.py" "$@" ;;
    corrector) exec python3 -B "$TASK_ROOT/tools/verify_corrector.py" "$@" ;;
    verify)
        have_output=0
        for argument in "$@"; do
            case "$argument" in --output|--output=*|-h|--help) have_output=1 ;; esac
        done
        if [[ "$have_output" == 0 ]]; then
            if [[ -f "$TASK_ROOT/../../../AGENT_WORKFLOW.md" ]]; then
                RUN_BASE="$TASK_ROOT/../../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/runs"
            else
                RUN_BASE="$TASK_ROOT/RUNS"
            fi
            mkdir -p "$RUN_BASE"
            VERIFY_DIR="$(mktemp -d "$RUN_BASE/$(date -u +%Y%m%dT%H%M%SZ)_verify_XXXXXX")"
            printf 'Results: %s\n' "$VERIFY_DIR"
            set -- --output "$VERIFY_DIR" "$@"
        fi
        exec python3 -B "$TASK_ROOT/tools/verify.py" "$@"
        ;;
    gate) exec python3 -B "$TASK_ROOT/tools/verify_mapped.py" "$@" ;;
    install) exec python3 -B "$TASK_ROOT/tools/install_workspace.py" "$@" ;;
    dc-check) exec "$TASK_ROOT/dc/run.synthesis" --check "$@" ;;
    synth) exec "$TASK_ROOT/dc/run.synthesis" "$@" ;;
    sweep) exec python3 -B "$TASK_ROOT/tools/synthesize_variants.py" "$@" ;;
    sta) exec python3 -B "$TASK_ROOT/tools/recheck_timing.py" "$@" ;;
    help|-h|--help)
        printf '%s\n' \
            'Usage: ./run.sh {coefficients|widths|corrector|verify|gate|install|dc-check|synth|sweep|sta} [options]' \
            'verify: selected short38 full-top function/protocol/cycle regression' \
            'synth --period 2 --optimize-period 1.8: selected short38, extra timing margin' \
            'sweep --output DIR: matched 2ns synthesis of all named comparison variants' \
            'sta --dc-run DIR --period 2 --output DIR: saved-DDC reanalysis only' \
            'gate --dc-run DIR --rtl-run DIR --output DIR: actual mapped UMC graph, zero-delay' \
            'install: make a self-contained dated STEP2 workspace; existing files are preserved' \
            'No wall-clock limit; each execution writes only outputs and provenance.'
        ;;
    *) printf 'Unknown action: %s\n' "$action" >&2; exit 2 ;;
esac
