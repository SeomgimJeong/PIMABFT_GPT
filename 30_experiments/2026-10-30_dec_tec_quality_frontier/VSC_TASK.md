# VSC execution request — EXP-20261030-03

**Historical request snapshot; current execution update2026-10-30:** the bounded functional campaign is DONE_BOUNDED, with51,788 unique physical attempts and a full independent postrun audit PASS at22:17:46 KST. [Current scope/results and reproduction](README.md) supersede the initial not-started status below. The requirements remain the original contract, not evidence that every broad-grid/native/model cell was executed or confirmed.

## Authority, goal and current status

The user explicitly authorizes implementing and running this bounded experiment on the VSC/Linux side and uploading the request/results. This package was prepared in the desktop chat; **the server campaign has not started**. Follow `AGENT_WORKFLOW.md`, preserve existing work, pull/reconcile main and read this package plus its linked evidence. Do not treat an old PROPOSED restriction for other campaigns as blocking this newly approved scope. Do not change automations or run unrelated PIM/C2M/native/RTL/GPU campaigns.

Find the practical boundary for **small g and large L with DEC/TEC**, where the entire returned GEMV differs from the fault-free intended result by at most **1% relative L2**, with success targets **99%, 95%, 90%**. Always show **no correction** alongside DEC/TEC. g counts DATA outputs; checks are additional. L's meaning depends on the named architecture below.

The user accepts raw output on uncorrectable cases, no retry, and residual errors that cancel within the same final output. Do not replace the target by all-checkpoint exactness. Numerical 1% is not a claim about model accuracy/PPL.

## 1. Freeze the experiment contract

- Inputs: signed INT8 W[M,N] and x[N]. Exact intended integer GEMV as independent evaluator. No FP, requantization, learned accuracy or saturation unless clearly separated from the primary exact-integer contract.
- Positive moment code `C[a,i]=(i+1)^a`, `R=CW`, `r=2t` with t2 DEC / t3 TEC. Reuse validated exact code and support solvers. Extend DEC/g1 as needed with independent verification; do not silently replace with a different RS/field code.
- All data/check MAJ sense-result opportunities are faultable. One event flips ONE active-bitline sense result and consistently restores the resulting value to all three destructive operand cells. Do not count this as three independent events. Actual scratch corruption persists until overwritten.
- Baseline fault law: IID p per MAJ, anchor `9.2e-5`, sensitivities `0,1e-6,1e-5,3e-5,2e-4`. This is a transferred model sensitivity, not calibrated physical MIMDRAM reliability. MOV/COPY/NOT, sources, x/control, capture, external arithmetic/decoder/accumulator and final write are healthy; count their cost anyway.
- Never use the golden result, injected F/Q, fault locations or known corruption masks as decoder inputs. The evaluator alone may know them. Full signed widths and overflow bounds must be validated, including adversarial candidate/intermediate decoder values.
- Normal checks are exact T0. Raw DUE passes through. A miscorrection remains a miscorrection even if final E2 is acceptable.

## 2. Implement three explicitly separated arms

**A: full_product_segment — primary.** For each group of g rows, execute full signed W*x products in PuD. Sum L consecutive complete products in a fresh segment, independently computing corresponding checker products/sums. Capture the data/check tuple, decode, publish corrected data or original raw data on DUE. External healthy accumulation combines segments. Clear scratch/state before the next segment; no raw erroneous segment is used as the starting accumulator of the next one. Full-product widths, signed multiplication implementation and full-adder counts must come from the actual interpreter, not an unsigned8x8 constant pasted onto all roles.

**B: bitplane_external_productmerge — targeted isolation of architecture effects.** Generate all eight signed input-bit contributions in PuD, capture them and form complete data AND checker products in healthy external arithmetic. Sum L such products externally and decode once at the completed-product boundary. Charge the transfer of all captured bitplane contributions, their data/check merge work and buffering; fewer decoder calls do not automatically reduce this traffic. A near-array healthy merge buffer is a separate placement sensitivity with explicit resources. Compare B/C using matched primitive logical fault identities when they execute the same sites. Do not claim A/B have identical sites if their primitive computations differ.

**C: bitplane_segment — existing EXP30-02 comparison.** For a fixed input bit h, sum L terms W[:,j]*bit(x[j],h) in fresh PuD state, with matching R. Decode the numeric tuple; publish corrected or raw data, and combine externally with weights `[1,2,4,8,16,32,64,-128]`. This is whole-integer symbol correction per bitplane contribution, not independent bitwise ECC. L1 has no PuD carry accumulator. L>1 requires actual gate-level full-adder propagation and reset validation. Mixed L_by_bit is secondary after uniform-L results; preserve the same C/R/group and charge all extra state.

For every arm, explicitly choose and report `uniform_width` and/or `role_width_model`. Uniform is the conservative physical scheduling reference; role width is a separately labeled model unless selective widths are physically justified. L1 discarded-padding optimization may be validated via retained independent AND cones; do not reuse that proof automatically for L>1 carry paths. Record executed, captured and stored widths separately. Short final groups/segments use their actual sizes.

## 3. No-correction controls and policies — mandatory

**M0 (real unprotected):** r0, no checks, no decoder, natural sufficient data widths, same useful matrix/architecture/fault law. Count useful and total work. Run for each relevant L and architecture because reset/width/placement can change even without correction. If changing L only buffers identical external values, prove equivalence before reusing a result. M0 has no fictitious code group reliability; g is only a grouping/scheduling metadata choice.

**M1 (matched trace, correction off):** preserve the protected arm's data/check trace, padding, inputs and fault sites; combine raw data from ALL checkpoints. This isolates decoder benefit. Measure all actual physical work; separately identify decoder/checker operations suppressed in this diagnostic. Do not present M1 as the minimal no-check overhead baseline.

**P0:** normal exact DEC or TEC; DUE returns received data unchanged.

**P1:** P0 plus reject a proposed corrected data value outside the declared valid signed segment range; return the original received data on rejection. This guards candidate magnitude, not raw magnitude. Checks need not be clipped. Record guard rejections and compare matched P0/P1 results. Do not silently adopt P1 as the only policy.

Use per-role/logical-site RNG streams keyed by seed, architecture computation, global output row, input term, bit position, primitive kind/stage and repetition. Adding checks or changing scheduling must not shift unrelated DATA faults. Record data/check fault stream hashes. Identical seed strings alone are not proof of paired execution. For fresh reset segments, M1/P0/P1 may be replayed from the same retained tuples; protect raw snapshots before a decoder mutates them.

**Known pitfall:** EXP30-02's optimized simulator initialized a clean aggregate and used `continue` on DUE because any DUE suppressed the entire old output. Reusing that code for passthrough without inserting the raw contribution silently uses the golden contribution at DUE. In the new always-output policy, add `raw-clean` at DUE if using this proved optimization, or build the returned output explicitly. Test against a literal implementation. No missing tuple may be treated as zero or clean without the relevant proof.

## 4. Bounded staged condition grid

Read `config.json` and generate plans with `plan_jobs.py`; it is a metadata planner, not a simulator launcher. Implement a real `run.sh`/equivalent and document it after validation. No single giant Cartesian sweep.

- Primary g: 1,2,4. Comparison g8. Note g1 is a repetition-code degeneration (5 values DEC,7 TEC); validate value-majority equivalence and count storage/work rather than calling it free.
- L exploration: 1,2,4,8,16,32,64,128,256 and final-only N, removing duplicates/out-of-range values. Refine integer neighbors around promising/mixed boundary regions. **Do not binary-search under an assumed monotonic quality curve.** Longer L may help cancellation or hurt magnitude; keep distant controls.
- Shapes: tiny correctness 4x16,8x64 and ragged5x17; discovery256x256 then1024x1024; selected confirmation4096x4096,16384x4096,4096x16384. Do not use a small matrix's success probability as the large matrix's result.
- Arithmetic populations: independent fullrange signed uniform; narrow signed[-8,8]; positive control; cancellation; zero/near-zero outputs; actual already accessible model W/activation integer snapshots if available. Record distributions/scales/seeds exactly. Do not call synthetic fullrange data representative of LLM activations. No model training/GPU/download is a prerequisite; unavailable real snapshots remain OPEN.

**Stage0 correctness/cost gate:** validate clean signed multiplication/addition, p0 outputs for all arms/width contracts and tails, code rank and every feasible support up to t for the small groups, independent Fraction/RREF decoder comparison, checker faults and t+1 miscorrection controls, DUE raw passthrough, P1 guard behavior, all raw/corrected final sums, cancellation and zero denominator handling, byte/bit/cost accounting. Add targeted same-input-bit and cross-input-bit faults demonstrating A/B/C distinctions. No unsupported primitive pruning.

**Stage1 anchor discovery:** small pilot from the bounded plan at256², g1/2/4, DEC/TEC, L1/4/16/64, p9.2e-5, fullrange and narrow signed. A is mandatory primary, C the architectural comparison; B only selected matched cases. Use a small fixed discovery sample per profile and shared M1/P0/P1 tuples. Include M0 for the corresponding arithmetic/shape/L populations. Pilot proportions are exploratory, not99% certification. Benchmark runtime/memory first and publish any unsupported profiles.

**Stage2 frontier expansion:** use the pilot to choose promising profiles but retain obvious failures and nonmonotone controls. Add missing powers and integer neighbors, g8 references, selected p sensitivity, actual input populations, and1024² then full shapes. Analytical uncertified cells are NOT grounds to skip a quality experiment. If every candidate fails, report that boundary with observed tails; do not switch to QEC, a healthier p or a different metric silently.

**Stage3 independent confirmation:** freeze at most12 final producer/code configurations (each architecture/layout/shape/population/p/t/g/L is explicit) before fresh held-out sampling. Each produces separate M1/P0/P1 policy claims, so this can mean up to36 policy hypotheses plus the corresponding M0 controls. Target a fixed2000 independent physical attempts per selected configuration and its M0 companion, with resource feasibility estimated first. Complete each highest-priority small-g/larger-L finalist and its M0 companion before adding more. Do not stop when a confidence interval first crosses a target. If resources interrupt the predetermined sample, mark it PARTIAL and descriptive; obtain a new prespecified confirmatory batch or use a validated confidence-sequence method for an optional-stopping claim. Paired policies may share physical attempts, but policy claims still have explicit sample denominators. Optional fixed-fixture fault panels must fit inside the existing refinement budget; they do not add another mandatory campaign.

## 5. Success, confidence and population definitions

For every completed attempt, first form the final signed output and residual `e=returned-gold`. Calculate `E2=sqrt(sum(e_i^2)/sum(gold_i^2))`. A primary success is E2<=.01 with equality included. Use integer squared comparisons where possible to avoid threshold rounding. Check widths of squares and sums separately: a valid decoder value can still overflow a128-bit squared-error accumulator; use arbitrary-precision evaluation when needed. If gold norm is0, require exact zero error for the primary success and report absolute L2/Linf separately. Secondary2%/3% thresholds reuse the same final residual; no new trials needed. Record coordinate error statistics but do not replace the L2 target with maximum-coordinate relative error.

Always report all attempted/complete/aborted counts. Algorithmic passthrough normally returns100%; infrastructure failures are not successful numerical samples, must not disappear from denominators, and must be resolved or reported separately. Do not pool missing or killed jobs as normal DUE.

Per configuration, report successes/n, a two-sided95% exact binomial interval and one-sided95% lower confidence bound when the sampling design is IID Bernoulli. The labels CONFIRMED99/95/90 require that lower bound >= target. Otherwise classify estimated-pass/unresolved/failed-evidence and show the interval. 100/100 is not99% certification; even zero failures needs at least299 IID attempts for a95% one-sided lower bound >=.99. Confirmation uses fresh seeds after candidate selection.

Declare the population: (a) repeated independent fault draws for a named fixed W/x, or (b) independently sampled W/x from a frozen specified distribution plus independent faults. A fixed multi-fixture stratified design has heterogeneous probabilities: use per-stratum intervals and predeclared weighted combination with valid simultaneous coverage, not a naïve pooled binomial interval. Real corpus sampling may use a frozen empirical distribution with replacement, clearly labeled. For a global claim over multiple finalists/targets, use simultaneous multiplicity correction or explicitly label intervals pointwise; no family-wide99% claim from unadjusted selected cells.

Direct Bernoulli MAJ sampling is the primary estimator. A fixed-F shortcut must preserve full exposure count and residual distribution with justified weighting and tail bounds; do not truncate atF10 for large workloads. Existing EXP30-01 F<=10 covers neither the full current-BER tail nor a broad input population. Rare-event accelerations need separate validation and valid weighted uncertainty. Never infer actual E2 from Q>t alone.

## 6. Complete cost and correction-logic accounting

For every arm and M0/M1/P0/P1 report:

- Useful MN multiply terms; actual role widths; all MAJ/COPY/MOV/NOT and reset/source-load/checksum-computation counts; final external shifts/adds, including B's checker merging. Aggregate bitline work is not elapsed SIMD commands.
- Original W, additional stored R, padding, scratch, buffers, metadata separately, with packed and allocated/byte-rounded totals. R generation per W version is separate from per-GEMV amortized execution; declare reuse count. Tiny g can make redundancy expensive.
- Capture/transfer per field plus bytes after rounding, headers/alignment assumptions, correction/writeback/final output and source transfer. Fresh external merge must not be charged with fictional PuD writeback; live-state arms would need actual restoration costs.
- Normal syndrome arithmetic, alarm rate, solver supports/steps, guard compares, patch bytes and corrected data/check counts. Use a shared serial decoder model as the low-area candidate. Enumerated candidate counts do not equal silicon area.
- Finite engine count, clock/service-time parameters, link bandwidth, queue/buffer capacity, stalls and final drain. Use named parametric sweeps if native timing is unavailable. Host simulator wall time is not hardware latency. Report separate compute/data/decoder costs and Pareto tradeoffs rather than an unsupported single overhead percentage.

Plots must display M0 raw, M1 correction-off, DEC and TEC on the same success/E2/cost comparisons. Unmeasured cells are NA, not0. Show per-g success versus L, target bands90/95/99, final E2 tails and success-versus-traffic/MAJ Pareto plots. For each g report largest confirmed tested L and nearby failing/unresolved samples. A g1 result is not automatically cheapest.

## 7. Resource and publication contract

Start with4 workers or fewer; obey `core_config.txt`, process CPU affinity, actual available cores and aggregate memory. Never exceed63 workers and reserve at least one logical CPU when more than one is available. Set BLAS/OpenMP threads1 per worker. Cap aggregate run memory at min(16GiB,25% currently available RAM); reduce worker count to fit. Respect other active server work. No GPU/native gem5/RTL rebuild is required for this scoped functional campaign.

Use stage wall limits: Stage0 30min; Stage1 60min; Stage2 120min; Stage3 240min; one orchestrated invocation total <=8h. Cap newly generated raw output5GiB and committed compact evidence100MiB. Preserve lossless compressed residuals and seeds/site replay metadata; use established external storage references for larger raw records. Do not manufacture completion when time/resources are exhausted. Publish PARTIAL with the exact remaining commands/profiles and runtime projection. A longer continuation needs an explicit configured budget/user authorization; no automatic endless resume.

For each stage save source commit/hash, dirty-diff if any, config snapshot, seed definitions, environment, commands, profile statuses, validation receipts, counters, raw/final residual replay data, confidence procedure, resources and limitations. At `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/<unique-run-id>/`, include `RESULT_ANALYSIS.md`, `frontier.csv`, `no_correction_comparison.csv`, `costs.csv`, `confidence.json`, and source/record checksums. Do not overwrite prior runs.

After each completed/partial bounded run, commit code/config/tests/results/analysis and update campaign README, experiment index, QUEUE and CURRENT truthfully. Reconcile remote main, commit/push directly to main without force, then verify remote files/commit. Existing experiment publication authorization applies; do not ask again. Keep this experiment's actual outcome separate from the earlier analytical MODEL and tiny fixed-F reanalysis. Report the resulting commit plus largest confirmed L/smallest g for each stated target, or the precise unresolved boundary.
