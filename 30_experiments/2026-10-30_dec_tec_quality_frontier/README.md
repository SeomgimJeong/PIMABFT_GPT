# EXP-20261030-03 — Small groups, longer checkpoints, DEC/TEC quality frontier

**DONE_BOUNDED — functional execution completed on2026-10-30; full independent postrun audit PASS at22:17:46 KST.** Native timing, physical reliability and real-model accuracy remain OPEN.
Date: 2026-10-30, Asia/Seoul. Frozen starting evidence: `3520439129675109fccca59079aca2682ee09d10`.

## Server execution

The actual implementation is `src/kernel.cpp` plus `src/backend.py`, with independent literal/Fraction references in `validation/new_reference.py` and `validation/new_backend_validation.py`. The original source campaigns and earlier analytical results are preserved. [Final analysis](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md), [manifest](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/manifest.json), and [full audit receipt](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json) are the execution evidence.

Completed **51,788 unique physical GEMV attempts /114,668 policy outputs**: safety1,404; discovery3,584; refinement4,800; heldout42,000. The heldout set contains12 producer/code configurations and9 deduplicated M0 companions, each with exactly2,000 attempts. Four completed duplicate fragment replays were identity-checked and never counted as new statistical samples. The original Stage2 controller cap/partial state is preserved; all48 protected profiles plus27 M0 profiles were independently reconciled to their complete predeclared64-ID batches under the original deadline. No budget was restarted.

## Measured operating points and scope

All rows below use signed synthetic fullrange W/x, uniform widths, g1, transferred IID MAJ p9.2e-5 and T0. Faults affect data/check MAJ sense results; sources, COPY/NOT, capture and external correction/accumulation are healthy assumptions. P0/P1 had the same observed quality counts; this does not make their policies universally equivalent. Confirmations use a pointwise95% one-sided exact-binomial lower bound for final relative L2<=1%, not exact-output probability or a family-wide guarantee.

| Arm / shape | Code / L | Final1% successes | One-sided95% lower bound | Confirmed tested target |
|---|---|---:|---:|---|
| A full product /256² | DEC /1 | 103/2000 | 4.3614% | None of90/95/99 |
| A full product /256² | TEC /1 | 1468/2000 | 71.7250% | None of90/95/99 |
| B external product merge /256² | DEC /1 | 1994/2000 | 99.4087% | 99% |
| B external product merge /256² | TEC /4 | 1996/2000 | 99.5429% | 99% |
| C bitplane /256² | DEC /2 | 1996/2000 | 99.5429% | 99% |
| C bitplane /256² | TEC /1 | 2000/2000 | 99.8503% | 99% |
| C bitplane /256² | TEC /8 | 1920/2000 | 95.2023% | 95% and90% |
| C bitplane /1024² | TEC /4 | 1991/2000 | 99.2161% | 99% |

Each heldout M0 and M1 configuration had0/2000 final1% successes. These are separate per-configuration comparisons; M1/P0/P1 share physical tuples and are not independent additional attempts. C/256²/TEC L5 remains unresolved at99% (1977/2000), rather than proved below99%. TEC L2/L3 did not enter the12-producer heldout allocation; DEC L2 versus TEC L1 is not an intrinsic ranking of code strengths. The three large shapes4096²,16384x4096,4096x16384 have actual64-attempt exploratory results, **not2,000-attempt confirmation**. Untested L/g/populations remain unconfirmed; no monotonic interpolation or universal L limit is claimed.

Always form the final signed output before quality scoring. A raw DUE can still meet1%; e.g the last TEC L1 sample has2,000 numerical successes but1,999 exact outputs and one DUE checkpoint. Miscorrection/exact/quality labels remain separate. g1 is a5-value DEC or7-value TEC repetition-code degeneration with substantial extra storage/compute/traffic, not free protection. B/C results do not establish A's complete-product behavior.

## Reproduction and publication

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-30_dec_tec_quality_frontier
./run.sh full       # new bounded safety/pilot/refinement/heldout invocation
./run.sh pilot      # new safety plus32-attempt discovery invocation
./run.sh validate   # independent controls plus all1404 planned p0 safety jobs
./run.sh report /absolute/path/to/a/saved/run  # historical primary-plan-only reporting
python3 report_combined.py --run /absolute/path/to/a/saved/run --output /new/empty/report_directory
python3 plot_frontier.py --run /absolute/path/to/a/saved/run --output /new/empty/heatmap_directory
```

Each invocation creates a unique output directory; source and build cache remain shared. `nohup ./run.sh full > frontier.log 2>&1 &` also works. Default4 workers obey `30_experiments/core_config.txt`, CPU affinity (one logical CPU reserved), max63, min(16GiB,25% initial available RAM),32 worker-hours and8h per invocation. Stage limits are30/60/120/240min. A resource-limited stage is PARTIAL with exact remaining jobs; there is no endless automatic resume or false confirmation of interrupted samples. Independent confirmation uses a frozen selection and exactly2000 fresh heldout attempts per selected producer plus its true M0 companion. Infeasible confirmation bundles are recorded before sampling. Host runtime projections are not native hardware timing.

For this completed run, the combined refinement and confirmation plans are saved separately from immutable primary plans. `report_combined.py` reads those plans and saved trials/scalar metrics without simulation or prior-report overwrite; output must be outside the input run. `plot_frontier.py` reads only final frontier.csv, separates exploratory/heldout panels, shows white NA rather than0, and marks confirmed targets only for eligible complete2000-attempt rows. It uses1 CPU, <512MiB and <=120s. Neither command adds statistical samples. A new `./run.sh full` is a new campaign, not an instruction to repeat or extend this run's original budgets.

For a **stopped, verified, not-yet-archived run**, prepare the compact evidence once with `python3 archive_evidence.py --run /absolute/path/to/run`. It refuses active writers/unverified postprocessing and existing archives. Metadata/snapshot archives retain every scalar/seed/cost record, negative/partial/original backup and primary-report snapshot losslessly; optional dense publication must fit the original5GiB server and95MiB soft compact limits. Original raw files remain on the server. See the generated RAW_RECORDS.md/publication manifests for restore commands and direct/archive/server-only routes. In a fresh checkout, reset a restored job's absolute build_dir to the new verified cache before exact replay.

The initial sampling sources are pinned to implementation commit817793d. After all original sampling ended, the reporter alone received an exact four-line duplicate useful_MN_terms guard/pop repair; mismatched workload counts now raise. The old Git blob, original initial/end hashes, failure logs, [repair receipt](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postprocessing_repair_receipt.json) and exact patch preserve that history. Producer/backend/decoder/seeds/final-output/CI arithmetic did not change. Full audit checked all51,788 unique attempts,114,668 policy outputs, four duplicate replays and10 independent W/x plus NumPy-gold exports, with0 diagnostic warnings.

All results are functional PuD_PROXY measurements plus explicitly named cost/service MODEL sensitivities. No gem5/native throughput, silicon area, physical IID calibration, actual-model W/activation population, accuracy/PPL, or universally safe1% model tolerance was established.

The user requests: “나는 가능한 L을 늘리고 g를 줄이고 싶어. (g는 그룹 사이즈.) DEC/TEC로 하면, 1% 오차 이내에 들어올 비율? 확률?이 합리적으로 되는 경계를 찾아줘. 그리고 이거 관련 실험을 VSC의 gpt가 돌리도록, 여러 조건을 줘서 github에 업로드해줘”. Follow-up: “그리고 correction이 없을 때의 수치도 같이 적어줘/나타내도록 해줘”.

## Start here

Give the VSC agent [VSC_TASK.md](VSC_TASK.md). It specifies actual implementation, validation, staged execution, statistical confirmation and publication. [config.json](config.json) and [plan_jobs.py](plan_jobs.py) provide the bounded configuration and dry-run job planner; the planner is **not** a fault simulator and must not be reported as a completed campaign. The [Korean explanation and current comparison](RESULTS_KO.md) answers the cancellation/checkpoint questions and separates measured, analytical and not-yet-run results.

The target is the probability that a **whole completed GEMV** has final relative L2 error at most 1%. Report 99%, 95% and 90% success frontiers. Prefer small data-output groups `g=1,2,4` and large checkpoint intervals `L`; `g=8` is a comparison. DEC is `t=2,r=4`; TEC is `t=3,r=6`. Preserve INT, exact syndrome `T=0`, a separate healthy corrector, faultable data/check arithmetic and no retry. **Detected uncorrectable results are returned raw**, not withheld, zeroed, recomputed, or replaced with the golden value.

Within one output, sum all signed residual contributions before computing final error. Do not add absolute partial errors in the empirical success metric. Do not cancel errors between different outputs or different runs. Exact restoration, miscorrection and numeric quality are distinct labels.

## Architecture and L must remain explicit

| Arm | Checkpoint meaning | Where computation is combined | Priority |
|---|---|---|---|
| A `full_product_segment` | `L` complete signed W*x terms per fresh segment | PuD full products and segment sum; external final sum | Primary: answers the user's WX question |
| B `bitplane_external_productmerge` | `L` reconstructed complete products | PuD bit contributions; healthy external merge of data AND checks before decoding | Targeted matched comparison |
| C `bitplane_segment` | `L` contributions of the SAME input bit position | PuD within-plane sum; external weighted final sum | Comparison to EXP30-02 |

An `L=4` in A/B is not the same computation as `L=4` in C. No cumulative live-prefix state is silently substituted for fresh segments. Existing UINT8 square-padding forecasts are not measurements of the signed A arm.

## Correction and no-correction outputs

Every selected architecture has both required baselines:

- **M0 unprotected:** no checksum generation/storage/execution or decoder. Its own legal data widths and cost are recorded. Use this for total overhead relative to useful unprotected work.
- **M1 correction disabled:** the exact check-bearing trace, widths, capture and inputs of a protected run, but return all raw data partials. Use common logical data fault sites. Use this to isolate correction's numerical effect. This is not a zero-overhead baseline.

Protected policies are P0 `DEC/TEC + raw DUE passthrough` and P1 the same with a small **candidate-range guard**. The guard rejects an out-of-range correction and returns the original raw data; it does not clip raw data. P1 was evaluated as a separate functional ablation, without adopting a hardware implementation. Equal heldout P0/P1 quality counts are a scoped observation, not a universal equivalence. No QEC, retry, input truncation, raw clipping or golden replacement was substituted for the requested comparison.

## Evidence already available in this package

- `analysis/`: deterministic analytical sufficient bounds and cost forecasts for fresh bitplane segments, including DEC/TEC, small g, longer L and no-correction L1 moment diagnostics. These are **MODEL**, not actual success measurements. An uncertified point is not an experimentally failed point. Input norm conditions and range-guard assumptions remain explicit.
- `validation/raw_no_correction.csv` and its generator: reanalysis of existing EXP30-01 signed M4/N16/g4/L4 fixed-F records. This provides measured M1-vs-TEC-passthrough final errors for that one retained fixture; it is not M0 or a new BER population sample. DEC was not run in that record set.
- The bounded A/B/C functional campaign is completed as recorded above. The original broad grid, unconfirmed large-shape reliability, native timing and real-model behavior remain OPEN.

Do not announce a universal L limit from the analytical table. The empirical E2-success curve need not be monotone in L. In particular, longer segments can change fault masking, signed cancellation, accumulator width and costs.

## Required final deliverable

For each named architecture, layout, matrix shape, input population, p, decoder and policy, show an L-versus-g success heatmap with **M0, M1, DEC and TEC together**, the 1% success estimate and uncertainty, 90/95/99% feasible boundary, p95/p99/max final error, and complete compute/storage/transfer/external-service costs. Give the largest confirmed tested L for each g and the smallest tested g for each L; mark unresolved and untested cells. Return the Pareto set rather than declaring that minimum g also minimizes data overhead.

Use `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/<unique-run-id>/` for VSC execution receipts. Preserve all negative/partial results, fixed settings, fault streams, tests and reproducibility metadata. Publish directly to main without force after reconciling remote changes, per AGENT_WORKFLOW. No scheduler is changed by this request.
