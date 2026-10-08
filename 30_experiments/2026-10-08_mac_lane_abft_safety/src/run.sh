#!/usr/bin/env bash
set -euo pipefail
task_src_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
task_profile="${1:-smoke}"
if [[ $# -gt 0 ]]; then shift; fi
if [[ $# -ne 0 ]]; then
  printf '%s\n' 'Use experiment-specific run.sh to override engine arguments.' >&2
  exit 2
fi
"$task_src_dir/2026-10-08_01_explore_fault_aligned_mac_lane/run.sh" "$task_profile"
"$task_src_dir/2026-10-08_02_stress_lane_checksum_common_mode/run.sh" "$task_profile"
