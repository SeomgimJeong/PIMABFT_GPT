#!/usr/bin/env bash
set -euo pipefail
engine_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${engine_dir}/../common/runner.py" --experiment cell "$@"
