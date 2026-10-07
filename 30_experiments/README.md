# Experiments

Keep experiment organization campaign-centric rather than pre-creating many category folders.

Use:
- `runs/`: one directory per meaningful experiment or campaign.

Example:
```
runs/2026-10-15_g32_r3_lane_fault/
  README.md
  config.yaml
  run.sh
  results.csv
  analysis.md
  figures/
```

Each run should record the goal, code/version, architecture, fault model, checksum configuration, precision, seed/trial count, exact command, outputs, and main conclusion.

Common `scripts/`, `configs/`, `figures/`, etc. should be created only when real reuse appears across multiple runs.
