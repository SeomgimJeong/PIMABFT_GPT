# 2026-10-26 accumulated experiment execution

User-authorized scope: **latest r3 and common validation**, explicitly confirmed on 2026-10-26. The selected finite software matrices have completed; [RESULT_ANALYSIS.md](RESULT_ANALYSIS.md) is the reviewed result index. Native interfaces and incomplete historical components are listed separately below. No research decision is automatically promoted to `00_core` or `CURRENT.md`.

## Run

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-26_backlog_validation
./run.sh full                  # All 10 bounded software stages, including validation
./run.sh gate                  # r3/routing gates and byte P/Q, no physical MAC matrix
./run.sh validate              # Same gate selection, C++ UBSAN build
./run.sh full --only r3        # Mandatory r3 gate, then the MAC experiment
./run.sh full --only routing   # r3 gate, routing gate, then the policy comparison
./run.sh full --only raw       # Other choices: checkpoint/interleave/authority/pum_gate/pq
```

Each dated campaign also has its own `run.sh`, forwarding to the same implementation and cache. Scripts resolve their own directory and work from another current directory. `--help` lists the available choices. A positive integer in `../core_config.txt` is read and recorded; empty/missing selects affinity CPU count minus one, with minimum one. **These proposals additionally cap execution at one worker**, so the stages and their validators run serially.

Completed runs automatically receive `RESULT_ANALYSIS.md`, `results_summary.json`, `analysis.md` and a batch manifest under `runs/<KST timestamp>/`. Per-experiment outputs go to the queue's dated campaign, EXP ID and timestamped run directory. Validation/build failures return nonzero and retain logs/status rather than producing a success report.

The C++17 engine requires `g++`; controllers and independent validators use Python3 standard libraries (Python 3.9+). No extra packages, native simulator, device or GPU are used.

## Layout and reproducibility

- `src/engine.cpp`: operation-level signed64 MAC faults; checked128 integer decoder; byte coding, transfer and raw repair experiments.
- `src/reference.py`, `validate.py`: independent BigInt arithmetic, log/antilog field implementation and all-row replay. Validators compare saved observations, not only the engine's verdict.
- `src/authority.py`: executed audit-MAC authority pilot; independent replay is in `validate.py`.
- `src/protocol_gates.py`, `boolean_gate.py`, `supplement_check.py`: raw-repair freshness, negative witnesses and executable destructive Boolean arithmetic.
- `src/ledgers.py`, `metadata_check.py`: explicit byte/role cost ledgers and independent source-image/owner-graph/metadata checks.
- `src/report.py`: automatic analysis of completed matrices, preserving unsafe outcomes.
- `validation/`: unit test receipts and immutable historical trace inventory.
- `build/<content hash>/`: reusable binary cache, ignored by Git. Runs contain source/binary hashes and commands rather than source or executable copies.

Every experiment manifest records the actual main commit (4296b9b at execution), uncommitted state, current source hashes, guard hash, input-document hashes, compiler/build flags, binary hash, environment, core settings, stage plan and results. The implementation was uncommitted during these runs, so the commit alone does not identify its source: use the recorded hashes as well. Later queue/result documentation edits do not alter the historical input hashes.

Each simulation/validator child has a 384 MiB address-space cap; each stage has its proposal's elapsed/output cap and kills/reaps its process group on interruption or cap breach. Compilation has a separate 180s timeout. Child CPU time is recorded. `cumulative_child_maxrss_KiB` is a cumulative child high-water mark including compilation, **not** isolated per-stage peak memory. Stages share one worker but no process-wide aggregate RSS limiter is claimed.

The retained full run uses about **53 MiB of output**, principally per-case CSV. Repeated runs add outputs, not source/executable snapshots. Development runs and UBSAN runs are retained and are repetitions of the same deterministic fixtures; do not add them as independent evidence. No old runs were removed.

## Execution scope

| Proposal | Completed here | Remaining / excluded |
|---|---|---|
| EXP-20261024-01 | Selected r3 P/M/C rank, widths, checked128, ownership MODEL; Stage1 MAC catalogue | Native limbs/commands/containment/cost OPEN |
| EXP-20261026-01 | Pure-erasure + outside-two-error rejection; SAME/CHECK0/1/2/SPARE MODEL comparison | Physical diagnosis/current-map and native routing OPEN |
| EXP-20261024-02 | Common-word r3 byte gate, N/R/W transfer MODEL, policy/boundary controls | Accepted-object/encode/commit/retained-source native interfaces OPEN |
| EXP-20261026-02 | Complete-slot interleaving MODEL and adverse stride/reload controls | Actual native transfer footprint/cost OPEN |
| EXP-20261019-01 | Static StageA N/BE/BL and R0 reuse controls | Optional old chronology/recurrence integration excluded |
| EXP-20261018-01 | Audit-MAC StageA and selected freshness/authority controls | Full old StageB/StageC/watch catalogue not executed |
| EXP-20261013-01 | Part B exact raw32 P/Q gate and witnesses | Part A native profile OPEN; Part C full trace adapter NOT EXECUTED |
| EXP-20261022-01 | 336 scalar destructive Boolean arithmetic cases and literal allocation | Full G4 S/A/V owner graph, primitive injection/source epochs and native schedule NOT EXECUTED |
| EXP-20261021-01 | 56 analytical access geometries and selected causal controls | Old r2 later-query/recurrence matrices excluded |
| EXP-20261014/17/23 | Reusable common algebra/authority/cost concepts only | r2-exclusive large comparison matrices excluded by user's latest scope |
| EXP-20261009/10 | Historical work and source/control boundaries preserved | No additional legacy chronology/schedule matrix launched |
| EXP-20261008-03 | None | FP/T calibration/task quality remain user-DEFERRED |

Part C's retained October12 F4 validation traces have 330 paired method rows representing **165/2,055 requested physical events**, with copy partials present. These are sampled validation receipts, not the full operation catalogue. [The file/hash inventory](validation/pq_trace_input_inventory.json) records the gap; missing observations were not fabricated or regenerated.

All executed work is integer T=0 / opaque-byte **software MODEL** evidence. It does not choose FP8 precision/T, validate physical diagnosis or establish native area, speed, energy or reliability. `pum_gate` completion means its scalar arithmetic subgate passed; it does not mean EXP22's complete schedule passed.
