# EXP-20261008-02 — pilot

Status: **DONE**. Started: 2026-10-08T13:40:33.940500+09:00.

This directory is one executed pilot run, not a claim that every queued campaign is complete.

See `manifest.json` for environment, command timings, source hashes, and exact arguments; `source_snapshot/` preserves the executed implementation. Codewords use syndrome Cy-z and unique full-codeword one-symbol correction. DUE means a retry request; no retry is implemented.

`config.json` is the engine's actual configuration. `results.csv` contains complete denominators. Read `analysis.md` for metric definitions and scope limits. All source snapshots/builds stay local; Git publication is a separate action.

## Commands

- `g++ -std=c++17 -O2 -g -Wall -Wextra -Werror -I /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/common /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/2026-10-08_02_stress_lane_checksum_common_mode/main.cpp -o /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/build/experiment`
- `g++ -std=c++17 -O2 -g -Wall -Wextra -Werror -I /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/common /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/common/probe.cpp -o /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/build/probe`
- `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/build/experiment --self-test`
- `/bin/python3 /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/common/validate.py --probe /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/build/probe --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08`
- `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/build/experiment --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08 --events 1000 --seeds 20261008,20261009,20261010 --exhaustive`
- `/bin/python3 /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/source_snapshot/common/summarize.py --experiment decoder --out /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08`
