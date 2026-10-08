#!/usr/bin/env bash
set -euo pipefail
task_campaign_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "$task_campaign_dir/src/run.sh" "$@"
