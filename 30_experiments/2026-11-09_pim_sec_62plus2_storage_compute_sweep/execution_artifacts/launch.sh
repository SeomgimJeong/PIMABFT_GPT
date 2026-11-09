#!/usr/bin/env bash
set -euo pipefail
exec ssh -S /home/wjdtjarla4/.ssh/cm-pim-retry-8002-20261108 -p 8002 -o BatchMode=yes wjdtjarla4@tera.skku.edu /home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/venv/bin/python -B /home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_sec62_tera8002/launch_remote.py
