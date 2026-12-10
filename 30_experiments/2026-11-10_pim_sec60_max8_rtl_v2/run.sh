#!/usr/bin/env bash
set -euo pipefail
EXPERIMENT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "$EXPERIMENT_DIR/../../source_code/PIM/pim_sec60_max8_rtl_v2/run.sh" "$@"
