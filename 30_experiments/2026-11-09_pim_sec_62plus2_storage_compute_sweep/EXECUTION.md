# SEC 62+2: reproducible storage and compute fault campaign

Experiment namespace: **EXP-20261109-02_pim_sec_62plus2_storage_compute_sweep**. The separate high-p SECDED experiment has the same date/short number; use the complete slug and run path to distinguish them. [Original request](README.md) is preserved. This implementation performs a functional integer reliability experiment, not native LPDDR6/gem5 timing.

**DONE — 2026-11-09 22:27:31 KST; full independent audit PASS.** Started22:22:35 KST on tera:8002,39workers; elapsed4min56sec. Run: `campaign_20261109T222235_402919+0900`. Completed500 chunks,8,000 independent roots,9,072,000 numerical leaves,1,008 unconditional rows and5,040 rows including storage classes. [Completed results and Korean summary](../publication/2026-11-09_pim_highp_and_sec62_DONE/README.md), [full tables](../publication/2026-11-09_pim_highp_and_sec62_DONE/PIM_SEC62_STORAGE_COMPUTE_DONE/summary_by_storage.csv), [final audit](../publication/2026-11-09_pim_highp_and_sec62_DONE/PIM_SEC62_STORAGE_COMPUTE_DONE/independent_audit.json). [Execution/validation/start receipts](execution_artifacts/) preserve the exact command, configuration and hashes. Both local/remote synthetic validation passed; repeated actual gate passed16,128 clean/H1 cells,36 independent actual full-update cases and an8-root/9,072-leaf full-pipeline audit. The initial gate's variance comparison failed on floating-point conditioning; its outputs and diagnostic are preserved, the conditioning bound was repaired, and the entire gate was rerun successfully before launch. No failed-gate samples enter the full estimator. The following describes the executed contract and reproduction.

## Implemented contract

|Item|Implementation|
|---|---|
|Geometry|4096x4096 INT8 GEMV; 62 DATA + 2 dedicated CHECK owners; 67 groups; last group has 4 real DATA and 58 padding roles|
|SEC|C0=sum y; C1=sum a*y, a=-31..-1,+1..+31. Exact two-syndrome single-candidate decoder; signed-range check; raw DATA preserved on DUE|
|L|64,128,256,512,1024,2048,4096; independent reset segments; trusted exact merge|
|CHECK arithmetic|R=K@clean_W; balanced base128 digits -64..63; 2 limbs on owner62, 3 limbs on owner63; same owner across all phases|
|Storage|p_storage=1e-9 per stored W/x bit, independent between arrays; one draw persists through every access, segment and comparison|
|Compute|p_op=1e-12..1e-6 per active B8 ACC32 update bit, plus separate p_op=0 storage-only control|
|Hard lane|H0 plus product_zero/product_negate/ACC_bit0_stuck0/ACC_bit0_stuck1/ACC_sign_stuck1; one physical lane fixed through all groups/segments/limbs|
|Policies|M0 DATA-only, RAW protected-layout correction OFF, SEC with no retry|

The actual data are the existing six OPT-6.7B decode projection W matrices, their captured INT8 activations and clean reference outputs. Reuse the existing **24-prompt held-out confirmation split**, with 768 eligible recorded activations per matrix. Select W/x independently for each root using the frozen namespace; these are not newly generated random W/x. No GPU collection is performed. R is built from clean W, then stored fault-free. The same corrupted x feeds DATA and CHECK, and R is not regenerated from corrupted W.

The W/x injector combines byte masks, applies INT8 sign interpretation and uses the resulting values on every read. When both W and x have flips at the same multiplication, the update contains the cross term. Shared x errors can form a valid codeword with zero syndrome and still be wrong against clean gold. Such returned outputs count as SDC. They are not automatically labeled a decoder miscorrection.

All 62 padded DATA roles perform zero-input B8 updates in the tail group and remain exposed to ACC faults and hard-lane behavior, matching the explicitly active-padding model. Only 4 real tail outputs contribute to vector metrics. Padding errors can influence the decoder through syndrome. This policy is recorded rather than silently treating absent outputs as real quality dimensions.

M0 uses 64 DATA-only lanes and maps output row r to owner r%64. Protected DATA maps to owner r%62; owners62/63 are CHECK-only. M0 projects the same logical DATA bit sites from the protected experiment and excludes CHECK/padding sites. Marginal DATA fault probability remains p_op under the weighted full-exposure mixture, up to its recorded truncation tail. H1 may therefore affect different DATA rows in M0 and SEC. RAW has the protected mapping and provides a matched-layout correction-OFF comparison.

## Sampling and exact probability masses

The three injection axes are independent: actual input/hard-lane selection, W/x storage sites, and transient ACC sites. The covered binomial distributions use 90-digit Decimal arithmetic and a per-axis omitted probability <=1e-12. Uniform distinct bit sites conditional on count reproduce the IID bit-flip law. There is no additional product/adder/output fault injection on top of the ACC events.

Use **2,000 independent root clusters per storage class**: NONE, W_ONLY, X_ONLY, BOTH, for **8,000 roots total**. Positive W/x counts are sampled from the corresponding covered conditional binomial. Approximate class masses are:

|Class|Probability mass|
|---|---:|
|NONE|0.8743710106690241|
|W_ONLY|0.1255962218677901|
|X_ONLY|0.000028651858716291136|
|BOTH|0.0000041156044291798275|

The class masses sum to the covered storage probability; the residual is recorded. Stratifying the rare x/both cases prevents them from disappearing in ordinary low-count Monte Carlo sampling. It does not imply they occur 25% of the time.

For each root, compute these nodes:

1. F=0, integrated with its binomial probability for each p; weight1 for p_op=0.
2. F=1, uniformly chosen site; the same site is paired across all seven p values with their respective exact F=1 masses.
3. For each p, one F>=2 count/sites sample from its covered conditional binomial, weighted by the entire covered F>=2 probability.

Thus there are **9 compute nodes per root**, not 2,000 draws at every exact F. This estimator deliberately differs from the prior F-by-F SECDED study. It includes rare multi-error conditions at the low p values without discarding the high-p distribution. Every node is shared across 7 L values, 6 modes and 3 policies. Storage-only outputs reuse the F0 node; p comparisons and policies are paired, not additional independent roots.

|p_op|Expected F|Fmax of covered distribution|
|---|---:|---:|
|1e-12|0.000073547776|2|
|1e-11|0.00073547776|3|
|1e-10|0.0073547776|4|
|1e-9|0.073547776|7|
|1e-8|0.73547776|13|
|1e-7|7.3547776|33|
|1e-6|73.547776|141|

Protected exposure E=73,547,776 bit-update sites. Actual DATA exposure=67,108,864; padding DATA=950,272; CHECK=5,488,640. Storage W exposure=134,217,728 bits; x=32,768 bits. F count in a node includes protected CHECK and padding events even when M0 projects them away.

Full campaign: **500 chunks**, **72,000 compute nodes**, **3,024,000 node/L/mode rows**, **9,072,000 numerical policy leaves**. `summary.csv` has **1,008 unconditional rows** (7L x 6modes x 3policies x 8p, including p0). `summary_by_storage.csv` has those 1,008 plus 4,032 class-conditional rows, total **5,040**. Do not interpret the numerical leaf count as 9,072,000 independent trials.

## Metrics and uncertainty

Each saved root contains input selection, persistent W/x sites, common storage output delta and exact golden squared norm Q. Each node preserves its transient sites, probability weights and three sparse arithmetic residuals relative to that storage delta. This representation preserves complete numerical outputs without repeating a dense shared-x delta for every policy/L/mode. Exact SSE is saved as an integer string; golden vectors can be recovered from the hashed original input files.

Outputs include exact return, wrong return/SDC, DUE, return probability, relative-L2 thresholds1/2/3%, absolute and relative L2, NMSE, Linf, correction counts and miscorrection:

- **Overall covered numerical means include rejected DUE diagnostic DATA.** These are not the quality of returned-only outputs. Separate accepted-only and DUE-only means use their respective probability denominators.
- `mean_X_covered` is the probability-weighted moment over covered paths; it is not renormalized by `covered_mass`. Accepted/DUE conditional means divide by their corresponding covered event mass. Omitted probability is reported separately.
- M0/RAW have no detector: DUE and miscorrection are **N/A**, not evidence of zero detection failures. Their wrong-return probability is the output error rate.
- `wrong_patch_codeword` compares a patched checkpoint to the clean-W/current-corrupted-x reference codeword. `patch_not_clean_gold` also counts surviving shared-x corruption. The former identifies decoder miscorrection; the latter is a quality diagnostic. These must not be conflated.
- `miscorrection_probability` means at least one wrongly patched checkpoint. `miscorrection_AND_return_probability` additionally requires the whole GEMV not be DUE. An incorrect CHECK-only patch need not corrupt the DATA output; SDC is measured from the final DATA independently.
- NMSE is mean(SSE/Q); relative-L2 arithmetic mean is mean(sqrt(SSE/Q)). Their square-root relationship does not generally hold after averaging.
- Standard errors use independent root clusters, after combining their paired compute strata, with stable central moments. Class estimates are independent and combine using squared class weights for variance. **Cluster SE and omitted-tail bounds are not confidence intervals or reliability guarantees.** A zero observed rare-event estimate does not prove zero risk.

The cost ledger records real/padded DATA and CHECK B8 updates, CHECK0/1 updates, normal checks, resets, ACC capture bits, reconstruction terms and correction payload. Group/segment phases use an explicit three-phase model with the same two owners; this is an operation-count model, not a measured concurrency/speedup result. SECDED results are references with different code/fault exposure, not matched measurements for this new mixed-storage experiment.

## Verification and execution

[validation.py](validation.py) checks rank2016 column pairs, exact decoder controls including deliberate two-symbol SEC miscorrection, fit/DUE behavior, every hard lane/function, four-output tail, persistent shared x and W/x cross terms. Fast jump arithmetic and cached checkpoint replacement are compared against both literal update execution and an independent NumPy full-update model. The clean reference uses clean W/current x when diagnosing miscorrection; vector quality always uses the original clean W/x gold.

[actual_gate.py](actual_gate.py) verifies the actual six matrices, all64 lanes, five hard modes and all7 L settings, independent actual-4K full-update adversarial cases, plus a separate eight-root end-to-end pilot of all sampling strata, reporters and postrun audit. Pilot samples are not merged into full sampling. Full execution begins only after all gates pass.

[audit.py](audit.py) independently reconstructs W/x storage propagation, saved output SSE/Q/norms and quality events, Decimal mixture masses, root-cluster moments, summary denominators and operation counts; verifies all chunk/report hashes. It does not rerun the decoder on every leaf; separate native/literal/NumPy gates cover that scope. Source, input and binary hashes are rechecked at completion. DONE and COMPLETED.json are written only after successful full postrun audit; failures preserve evidence as FAILED.

Source directory is this folder. Dedicated management/remote root:

```text
/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_sec62_tera8002/
  connection.json
  status.sh                 # one snapshot, no polling or restart
  server/                   # local SSHFS view
    checkout/               # source deployed once
    latest_run/             # relative symlink to new output
    full.log
    FULL_LAUNCH.json
```

The remote host is `wjdtjarla4@tera.skku.edu`, SSH port8002. This server has20 physical cores /40 logical CPUs; use **39 workers, CPU0..38, CPU39 reserved**, BLAS/OpenMP1. No wall/CPU time, fixed RAM or address-space cap; free-disk guard20GiB. No automatic campaign retry/resume, scheduler change or GitHub publication. Existing local gem5 and previous PIM runs remain separate.

The remote scientific interpreter is `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/venv/bin/python` (Python3.7, NumPy1.21.6); system Python lacks NumPy. A source checkout with this folder, the frozen November5 C++ kernel and the two published input metadata JSON files is required. Original W/x and large outputs stay on the server. Source is not copied per run. A shared derived module/fixture cache uses tmpfs when capacity permits; success removes it, failures retain it. Per-root records retain input/fixture binding hashes for regeneration.

Reproduce on that server with **fresh output paths**:

```bash
export PATH=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/venv/bin:$PATH
cd /home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_sec62_tera8002/checkout/30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep
DATA=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/data/capture_decode_full_20261104T105323_489142Z
./run.sh validate
./run.sh gate --data "$DATA" --output /path/to/new_gate
nohup ./run.sh full --data "$DATA" --output /path/to/new_output --workers 39 > /path/to/new_output.log 2>&1 &
```

Do not rebuild or modify a running campaign's source/binary. `summary.csv`, per-storage/error/L2/cost CSV, `RESULTS.md`, report hashes, independent audit and completion receipt are generated automatically. Check progress once with the management `status.sh`; closing this conversation does not stop the detached remote campaign. Execution receipts and the final run identity are recorded separately from this design description.
