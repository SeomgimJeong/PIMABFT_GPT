# EXP-20261030-03 — Small groups, longer checkpoints, DEC/TEC quality frontier

**User-approved implementation and bounded VSC execution; server campaign RUNNING from2026-10-30 18:02 KST.**
Date: 2026-10-30, Asia/Seoul. Frozen starting evidence: `3520439129675109fccca59079aca2682ee09d10`.

## Server execution

The actual implementation is now `src/kernel.cpp` plus `src/backend.py`, with independent literal/Fraction references in `validation/new_reference.py` and `validation/new_backend_validation.py`. The original source campaigns and earlier analytical results are preserved. Run evidence is saved in [campaign_20261030T180232_142053+0900](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/manifest.json). Read the manifest for live stage/completion counts; a running campaign is not a completed result.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-30_dec_tec_quality_frontier
./run.sh full       # new bounded safety/pilot/refinement/heldout invocation
./run.sh pilot      # new safety plus32-attempt discovery invocation
./run.sh validate   # independent controls plus all1404 planned p0 safety jobs
./run.sh report /absolute/path/to/a/saved/run
```

Each invocation creates a unique output directory; source and build cache remain shared. `nohup ./run.sh full > frontier.log 2>&1 &` also works. Default4 workers obey `30_experiments/core_config.txt`, CPU affinity (one logical CPU reserved), max63, min(16GiB,25% initial available RAM),32 worker-hours and8h per invocation. Stage limits are30/60/120/240min. A resource-limited stage is PARTIAL with exact remaining jobs; there is no endless automatic resume or false confirmation of interrupted samples. Independent confirmation uses a frozen selection and exactly2000 fresh heldout attempts per selected producer plus its true M0 companion. Infeasible confirmation bundles are recorded before sampling. Host runtime projections are not native hardware timing.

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

Protected policies are P0 `DEC/TEC + raw DUE passthrough` and P1 the same with a small **candidate-range guard**. The guard rejects an out-of-range correction and returns the original raw data; it does not clip raw data. It is a proposed ablation, not a user requirement or an already validated full-product mechanism. Do not introduce QEC, retry, input truncation, raw clipping or replacement values as prerequisites.

## Evidence already available in this package

- `analysis/`: deterministic analytical sufficient bounds and cost forecasts for fresh bitplane segments, including DEC/TEC, small g, longer L and no-correction L1 moment diagnostics. These are **MODEL**, not actual success measurements. An uncertified point is not an experimentally failed point. Input norm conditions and range-guard assumptions remain explicit.
- `validation/raw_no_correction.csv` and its generator: reanalysis of existing EXP30-01 signed M4/N16/g4/L4 fixed-F records. This provides measured M1-vs-TEC-passthrough final errors for that one retained fixture; it is not M0 or a new BER population sample. DEC was not run in that record set.
- The new large-matrix A/B/C decoder/BER/quality boundary remains **OPEN** until VSC executes and publishes it.

Do not announce a universal L limit from the analytical table. The empirical E2-success curve need not be monotone in L. In particular, longer segments can change fault masking, signed cancellation, accumulator width and costs.

## Required final deliverable

For each named architecture, layout, matrix shape, input population, p, decoder and policy, show an L-versus-g success heatmap with **M0, M1, DEC and TEC together**, the 1% success estimate and uncertainty, 90/95/99% feasible boundary, p95/p99/max final error, and complete compute/storage/transfer/external-service costs. Give the largest confirmed tested L for each g and the smallest tested g for each L; mark unresolved and untested cells. Return the Pareto set rather than declaring that minimum g also minimizes data overhead.

Use `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/<unique-run-id>/` for VSC execution receipts. Preserve all negative/partial results, fixed settings, fault streams, tests and reproducibility metadata. Publish directly to main without force after reconciling remote changes, per AGENT_WORKFLOW. No scheduler is changed by this request.
