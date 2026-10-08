# Experiments

Keep each experiment campaign in a dated directory:

```text
30_experiments/
  QUEUE.md
  YYYY-MM-DD_<campaign_name>/
    README.md
    run.sh
    src/
    runs/
    analysis/
```

`QUEUE.md` remains the global proposal/execution index. A campaign contains its
code, configuration, every saved run, validation, analysis, figures and command
entry point. Related EXP IDs can share one campaign and common implementation.
Create another dated campaign for a substantively different experiment; repeated
executions within one campaign get their own timestamped run directories.

## Current campaign

- [2026-10-08 MAC-lane propagation and ABFT decoder safety](2026-10-08_mac_lane_abft_safety/README.md)
- [Research analysis](2026-10-08_mac_lane_abft_safety/ANALYSIS.md)
- [Executed validation report](2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md)

Run from that campaign directory with `./run.sh smoke` or `./run.sh validate`.
Experiment-specific scripts inside `src/` support custom arguments.

## Execution and evidence

Proposals alone are not experimental evidence. Heavy server work follows the
user's daytime instructions. Completed runs must record actual parameters,
fault/arithmetic assumptions, seed/trials, exact commands, environment, code
version/source snapshot, outputs and conclusions. Keep negative and interrupted
runs; incomplete runs do not enter research-result denominators.

Never overwrite an earlier run. Large binaries/datasets need not be committed;
record their local/external locations. Promote research decisions only after
reviewing evidence with the user.
