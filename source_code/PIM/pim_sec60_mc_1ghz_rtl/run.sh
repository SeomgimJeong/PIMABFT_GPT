#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
action="${1:-help}"
if (($#)); then shift; fi
case "$action" in
    verify|verify-vcs|synth|dc-check)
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
    adders) exec python3 -B "$TASK_ROOT/tools/verify_adders.py" "$@" ;;
    corrector) exec python3 -B "$TASK_ROOT/tools/verify_1g_corrector.py" "$@" ;;
    guard) exec python3 -B "$TASK_ROOT/tools/check_1g_guard.py" "$@" ;;
    leaves) exec python3 -B "$TASK_ROOT/tools/check_leaf_widths.py" "$@" ;;
    verify|verify-vcs)
        have_output=0
        for argument in "$@"; do
            case "$argument" in --output|--output=*|-h|--help) have_output=1 ;; esac
        done
        if [[ "$have_output" == 0 ]]; then
            if [[ -f "$TASK_ROOT/../../../AGENT_WORKFLOW.md" ]]; then
                RUN_BASE="$TASK_ROOT/../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/runs"
            else
                RUN_BASE="$TASK_ROOT/RUNS"
            fi
            mkdir -p "$RUN_BASE"
            VERIFY_DIR="$(mktemp -d "$RUN_BASE/$(date -u +%Y%m%dT%H%M%SZ)_verify_XXXXXX")"
            printf 'Results: %s\n' "$VERIFY_DIR"
            set -- --output "$VERIFY_DIR" "$@"
        fi
        if [[ "$action" == verify-vcs ]]; then
            exec python3 -B "$TASK_ROOT/tools/verify_vcs.py" "$@"
        fi
        exec python3 -B "$TASK_ROOT/tools/verify.py" "$@"
        ;;
    gate) exec python3 -B "$TASK_ROOT/tools/verify_mapped.py" "$@" ;;
    gate-vcs) exec python3 -B "$TASK_ROOT/tools/verify_mapped_vcs.py" "$@" ;;
    verify-all) exec python3 -B "$TASK_ROOT/tools/verify_vcs_variants.py" "$@" ;;
    install) exec python3 -B "$TASK_ROOT/tools/install_workspace.py" "$@" ;;
    dc-check) exec "$TASK_ROOT/dc/run.synthesis" --check "$@" ;;
    synth) exec "$TASK_ROOT/dc/run.synthesis" "$@" ;;
    sweep) exec python3 -B "$TASK_ROOT/tools/synthesize_variants.py" "$@" ;;
    sta) exec python3 -B "$TASK_ROOT/tools/recheck_timing.py" "$@" ;;
    help|-h|--help)
        printf '%s\n' \
            'Usage: ./run.sh {coefficients|widths|guard|leaves|adders|corrector|verify|verify-vcs|verify-all|gate|gate-vcs|install|dc-check|synth|sweep|sta} [options]' \
            'verify: selected native-flat full-top function/protocol/cycle regression' \
            'synth: selected native-flat, optimize0.9ns then actual1ns STA/DDC' \
            'sweep --output DIR: matched 1ns synthesis of all named comparison variants' \
            'sta --dc-run DIR --period 1 --output DIR: saved-DDC reanalysis only' \
            'gate --dc-run DIR --rtl-run DIR --output DIR: actual mapped UMC graph, zero-delay' \
            'install: make a self-contained dated STEP2 workspace; existing files are preserved' \
            'No wall-clock limit; each execution writes only outputs and provenance.'
        ;;
    *) printf 'Unknown action: %s\n' "$action" >&2; exit 2 ;;
esac
