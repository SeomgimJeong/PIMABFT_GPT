#!/usr/bin/env bash
# The maintained implementation lives in source_code; this is only a launcher.
set -euo pipefail
EXPERIMENT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "$EXPERIMENT_DIR/../../source_code/PIM/pim_sec60_max8_rtl/run.sh" "$@"
