# LP6 g61 / L4096: correction OFF versus one/two retries

**EXP-20261109-02 — DONE, 2026-11-09 17:26:40 KST; independent audit PASS.** Elapsed31min24sec,294,000 first draws,9,261 chunks and54 summary rows. [Completed results and Korean analysis](../publication/2026-11-09_pim_highp_and_sec62_DONE/README.md), [all rows](../publication/2026-11-09_pim_highp_and_sec62_DONE/PIM_G61_HIGHP_DONE/summary.csv), [final audit](../publication/2026-11-09_pim_highp_and_sec62_DONE/PIM_G61_HIGHP_DONE/independent_audit.json). See [execution receipts](execution_artifacts/) for exact commands, hashes, process identity and validation evidence. Large raw outputs remain on tera:8002; the following sections specify the executed contract and reproduction.

## Scope and comparison

- Only `g=61`, `L=4096`, `p_eff = 1e-8, 1e-7, 1e-6`.
- Three paired policies: **RAW_NO_CORRECTION**, **SECDED_RETRY_ONCE**, **SECDED_RETRY_TWICE**. Retry counts are maxima after the initial SECDED-protected attempt. There is no separate SECDED-without-retry result in this study.
- RAW is the DATA vector before decoding in the same protected DATA/CHECK layout. It is an actual correction-OFF result, distinct from the prior study's SECDED/no-retry baseline. It is not a DATA-only M0 placement. Without a detector, RAW DUE is **not applicable**, not zero; compare its wrong-return probability and numerical error.
- Same six fault modes as the predecessor: H0 and the five persistent-lane H1 modes. The hard lane/function persists throughout the GEMV and retries. Only transient ACC32 bit-flip sites are resampled; retry only failed group/segment checkpoints. Accepted wrong outputs are not automatically retried.
- LP6 refers to the lane-layout **functional B8/ACC32 model**. No native LPDDR6 timing or gem5 performance measurement is performed here. MAC/recheck counts are operation costs, not measured latency.

## Actual W/x and pairing

Use the previously captured OPT-6.7B decode W8A8 projection inputs: six distinct `4096 x 4096` INT8 W matrices and their recorded decode x vectors of length 4096. No random W/x or new GPU extraction is used. The existing held-out 24-prompt confirmation split and input hashes are preserved; the discovery split is not added to this evaluation. Matrix/vector selection remains the predecessor's deterministic confirmation selection, rather than a new fixed ten-pair selection.

The first draw includes input choice, hard lane and transient sites. Every draw is shared across all six modes and the three policies. Applicable p points reuse those same first draws with different binomial weights. The existing 16,000 g61 first draws at F=0..7 reproduce byte-equivalent draw dictionaries; F=8..146 deterministically extends the same namespace and generator. Draws paired across policies/p are not independent extra samples or distinct W/x pairs.

## Sampling at the higher error rates

There are 76,873,728 exposed ACC bit-update sites per protected GEMV. A truncated binomial mixture models transient flips, uniformly sampling F distinct sites conditional on F. The old F<=7 range is insufficient at these p values.

|p_eff|Expected first F|Covered F range|Omitted initial probability|
|---|---:|---|---:|
|1e-8|0.76873728|0..13|1.41057e-13|
|1e-7|7.6873728|0..34|5.66101e-13|
|1e-6|76.873728|0..146|7.96402e-13|

Each F has **2,000 first draws**, including the F=0 control. Across the largest range this is **294,000 first draws**, 1,764,000 draw/mode cases and **9,261 chunks**; 54 final rows = 3p x 6modes x 3policies. The lower-p estimates use their own covered F range. These are stratified weighted estimates, not 294,000 ordinary Bernoulli trials per p.

For each retry, integrate the F=0 binomial mass explicitly. For the covered positive-F mass, use **four independent samples** of F from the conditional binomial distribution, then uniform distinct bit sites. Each positive branch has weight `covered_positive_mass / 4`. A second retry is sampled only for unresolved first-retry DUE checkpoints. The positive and zero strata form one weighted estimator; numerical leaves are not equally weighted observations.

This bounded branching avoids an exhaustive F1 x F2 tree. It preserves the model's bit-flip law while changing the retry estimator and seed namespace from the prior low-p experiment. Do not claim identical retry samples/results to that older study. Each stage truncates at tail <=1e-12, and propagated omitted mass is recorded. The seed namespace and all sample counts are frozen in [config.json](config.json).

## Saved metrics and denominators

Each numerical leaf stores sparse output delta, exact integer SSE and golden squared norm Q. Save absolute L2, relative L2, NMSE and Linf, plus:

- Final DUE, exact return, wrong return/SDC, and returned-and-relative-L2-within-1/2/3-percent probabilities.
- Overall covered-probability numerical means, accepted-only means, and rejected-only diagnostic raw means. The overall mean includes DUE diagnostic vectors; it is not the mean error of returned results. Accepted-only means divide by returned probability.
- First/second retry MAC work, failed group/segment reissues, waves, captures, resets and rechecks. Already-issued work is charged even when later paths fall in an omitted tail.
- First-draw cluster standard errors and explicit omitted probability. **A cluster SE or tail-only upper value is not a confidence interval.** The postrun audit verifies saved data and arithmetic; it is not additional Monte Carlo sampling.

`mean_NMSE` is the mean of per-leaf `SSE/Q`; `mean_relative_L2` is the mean of per-leaf `sqrt(SSE/Q)`. Taking the square root of mean NMSE generally gives a different statistic.

Final outputs: `summary.csv`, `error_rates.csv`, `l2_errors.csv`, `retry_costs.csv`, `RESULTS.md`, `REPORT_HASHES.json`, `independent_audit.json`, `COMPLETED.json`, raw compressed chunks and receipts. `run_receipt.json` becomes DONE only after the full independent numeric audit and final input/source/binary hash checks pass. Failures retain evidence with FAILED status.

## Source changes and validation

[kernel.cpp](kernel.cpp) extends the frozen November 8 retry kernel with raw pre-decode DATA reporting and batched checkpoint reissues. [KERNEL_CHANGES.patch](KERNEL_CHANGES.patch) records the changes. The original arithmetic/decoder and all historical experiment sources remain unchanged.

`./run.sh validate` builds this experiment's C++17 kernel and checks high-F controls, raw-OFF versus decoder behavior, batch/single/literal equivalence, independent decoder/arithmetic and analytic retry weights. Both local and remote validation passed. `actual_gate.py` passed 24 actual OPT native cells at F=0/7/77/146, 840 numerical checks, original vector parity and an independently audited dense pilot. The pilot is separate from the full estimator.

The frozen dependencies are the November 9 retry-L2/retry-twice, November 8 retry and November 5 PIM functional sources, plus compact published input manifests. [deployment_hashes.json](execution_artifacts/deployment_hashes.json) identifies the deployed files. The remote binary hash is in [REMOTE_BUILD_RECEIPT.json](execution_artifacts/REMOTE_BUILD_RECEIPT.json); compiler-dependent binary differences from the local build are recorded rather than hidden.

## Running and reproduction

Management directory on this server:

```text
/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_lp6_highp_tera8002/
  connection.json            # host/root, no password
  status.sh                  # one snapshot; no polling or auto-resume
  server/                    # SSHFS view of the dedicated remote root
    checkout/                # one source deployment, not copied per run
    latest_run/              # relative symlink to the active output
    full.log
    FULL_LAUNCH.json
```

One-shot status:

```bash
/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_lp6_highp_tera8002/status.sh
```

Remote root has the same absolute name on `wjdtjarla4@tera.skku.edu`, SSH port 8002. Launch is detached from SSH and this conversation. **39 workers on 40 logical CPUs / 20 physical cores**, affinity CPU0..38 with CPU39 reserved. BLAS/OpenMP threads are one per process. Wall time, CPU time, address space and fixed RAM caps are absent; free-disk guard is 20 GiB. There is no automatic resume, retry of failed campaigns, scheduler addition or GitHub publication.

Use a Python environment containing NumPy. The remote system `python3` lacks NumPy; this run uses the existing scientific venv below. Reproduction commands on the remote server, with a new output path:

```bash
export PATH=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/venv/bin:$PATH
cd /home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_lp6_highp_tera8002/checkout/30_experiments/2026-11-09_pim_lp6_g61_highp
DATA=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/data/capture_decode_full_20261104T105323_489142Z
DRAWS=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/checkout/30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/campaign_20261105T204411_259231+0900/confirmation/frozen_draws.jsonl.gz
./run.sh validate
./run.sh gate --data "$DATA" --output /path/to/new_gate_directory
nohup ./run.sh full --data "$DATA" --draws "$DRAWS" --output /path/to/new_run_directory --workers 39 > /path/to/new_run.log 2>&1 &
```

Do not rebuild/edit a running campaign's sources or binary. Fresh output directories are required. W/x remain in the original dataset and are hash-checked before/after execution. Workers share a derived immutable fixture cache in `/dev/shm` when capacity allows, avoiding repeated per-draw fixture writes. Successful completion removes this cache; raw outputs, R cache, provenance and failures are preserved. Large outputs stay on the experiment server and are not automatically added to Git.
