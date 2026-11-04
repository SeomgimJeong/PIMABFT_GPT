#!/usr/bin/env bash
set -euo pipefail
WX_SCRIPT_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec "$WX_SCRIPT_ROOT/remote.sh" run-decode "${1:-full}" "${2:-6}"
