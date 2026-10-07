# Experiments

This directory separates **experiment proposals** from **executed evidence**.

- `QUEUE.md`: experiments proposed by nightly/daytime research but not necessarily executed yet.
- `runs/`: one directory per meaningful experiment or campaign that is being or has been executed.

## Execution model
Heavy Monte Carlo, long simulations, RTL/synthesis, or server-specific jobs are expected to run through the user's VS Code Codex on the Linux server after daytime approval.

A queued experiment is not evidence. Only actual run outputs under `runs/` count as experimental evidence.

Example:
```
runs/EXP-20261008-01_g32_r3_lane_fault/
  README.md
  config.yaml
  run.sh
  results.csv
  analysis.md
  figures/
```

Each run should record the goal, originating queue ID, code/version, architecture, fault model, checksum configuration, precision, seed/trial count, exact command, environment, outputs, and main conclusion.

Common `scripts/`, `configs/`, `figures/`, etc. should be created only when real reuse appears across multiple runs.
