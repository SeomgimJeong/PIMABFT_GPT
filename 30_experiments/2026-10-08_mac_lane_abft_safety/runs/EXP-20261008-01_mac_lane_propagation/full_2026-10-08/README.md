# EXP-20261008-01 — full

Status: **DONE**. Started: 2026-10-08T13:39:19.113219+09:00.

This directory is one executed full run, not a claim that every queued campaign is complete.

See `manifest.json` for environment, command timings, source hashes, and exact arguments; `source_snapshot/` preserves the executed implementation. Codewords use syndrome Cy-z and unique full-codeword one-symbol correction. DUE means a retry request; no retry is implemented.

`config.json` is the engine's actual configuration. `results.csv` contains complete denominators. Read `analysis.md` for metric definitions and scope limits. All source snapshots/builds stay local; Git publication is a separate action.

## Commands

- `g++ -std=c++17 -O2 -g -Wall -Wextra -Werror -I /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/2026-10-08_01_explore_fault_aligned_mac_lane/main.cpp -o /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/experiment`
- `g++ -std=c++17 -O2 -g -Wall -Wextra -Werror -I /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common/probe.cpp -o /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/probe`
- `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/experiment --self-test`
- `/bin/python3 /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common/validate.py --probe /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/probe --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08`
- `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/experiment --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08 --tiles 100 --seeds 20261008,20261009,20261010,20261011,20261012 --transients 10 --fixtures 64`
- `/bin/python3 /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common/validate.py --probe /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/build/probe --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08 --mac-fixtures /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/fixtures.jsonl`
- `/bin/python3 /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/source_snapshot/common/summarize.py --experiment lane --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08`
