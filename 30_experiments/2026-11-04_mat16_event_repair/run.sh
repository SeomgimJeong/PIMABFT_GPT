#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec ../2026-11-03_gem5_cimd_mat16_gemv/run.sh full "$@"
