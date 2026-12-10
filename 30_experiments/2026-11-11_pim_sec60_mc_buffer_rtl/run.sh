#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "$HERE/../../source_code/PIM/pim_sec60_mc_buffer_rtl/run.sh" "$@"
