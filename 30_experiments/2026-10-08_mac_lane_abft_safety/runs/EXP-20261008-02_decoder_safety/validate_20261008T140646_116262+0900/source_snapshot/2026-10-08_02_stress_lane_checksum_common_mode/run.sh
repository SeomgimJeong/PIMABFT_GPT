#!/usr/bin/env bash
set -euo pipefail
task_script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
task_profile="${1:-smoke}"
if [[ $# -gt 0 ]]; then shift; fi
if [[ "$task_profile" == "--help" || "$task_profile" == "-h" ]]; then
  printf '%s\n' 'Usage: ./run.sh [validate|smoke|pilot|full] [--out NEW_DIRECTORY] [engine options]' 'Default smoke: 256 sampled events per class/config, one seed; GF257 G4 exhaustive cases.'
  exit 0
fi
exec python3 "$task_script_dir/../common/runner.py" --source "$task_script_dir" --experiment decoder --profile "$task_profile" "$@"
