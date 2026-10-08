#!/usr/bin/env bash
set -euo pipefail
task_script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
task_profile="${1:-smoke}"
if [[ $# -gt 0 ]]; then shift; fi
if [[ "$task_profile" == "--help" || "$task_profile" == "-h" ]]; then
  printf '%s\n' 'Usage: ./run.sh [validate|smoke|pilot|full] [--out NEW_DIRECTORY] [engine options]' 'Default smoke: 10 tiles per family, one seed. All profiles build and independently validate first.'
  exit 0
fi
exec python3 "$task_script_dir/../common/runner.py" --source "$task_script_dir" --experiment lane --profile "$task_profile" "$@"
