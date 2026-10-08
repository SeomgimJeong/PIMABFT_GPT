# PIEC Nightly Synthesis — Trigger, lane recovery and intended-state integrity

- **Date:** 2026-10-09, Asia/Seoul; pass 04 Synthesis/Experiment Planner.
- **Status:** COMPLETE predecessor synthesis / EXPLORATORY research. All new mechanisms and jobs remain PROPOSED.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT, main. Read head: [77b32a081ae0f4430815e2106119e01c3f4ced52](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/77b32a081ae0f4430815e2106119e01c3f4ced52).
- **Inputs:** all three current-night reports were available and read in full on main; their blob identities are recorded below. Unlike the original October 8 staged run, this synthesis has no missing predecessor.
- **Execution:** scoped repository reading and deterministic in-memory algebra/arithmetic checks only. No Monte Carlo, server run, GPU calibration, RTL or synthesis. The proposed campaigns below have not run.
- **Write scope:** this summary and appended PROPOSED queue entries only. RESEARCH_CONTEXT, 00_core, CURRENT, predecessor reports and existing experiment statuses are preserved.

## 1. What survived the night

**The strongest surviving result is conditional recovery of one fixed, confined faulty lane from complete, deliberately remapped observations. The most important unresolved issue is whether a realizable checksum/dispatch/retention path satisfies that contract and produces a trustworthy initial alarm.** A unique recovered codeword establishes neither intended operand provenance nor FP detection coverage.

[Explore](2026-10-09_01_explore_shared_lane_checksum_recovery.md) supplied the full-word temporal construction, [Stress](2026-10-09_02_stress_recovery_trigger_shared_state.md) preserved its exact theorem while breaking two deployment extrapolations, and [Alternatives](2026-10-09_03_alternatives_partitioned_checks_provenance.md) found a genuinely competitive pair-check code plus a complementary operand/record-integrity mechanism.

| Assumption or inference | Synthesis verdict | Evidence and limit |
|---|---|---|
| Same-pool checksum execution inherently defeats recovery | Rejected as a blanket assertion | Both exact temporal schedules have certified lane supports; checksum errors inside the faulty lane's support are allowed. Shared dependencies outside those supports remain a problem. |
| One fixed lane, exact arithmetic, intact common operands/records, actual remap and trusted controller/verifier | Credible conditional contract | Explore/Stress proofs; this pass independently checked both dense and pair schedules. Not a confirmed project exclusion of other faults or a physical implementation. |
| Keeping complete observations supplies information missing from syndromes | Survives | Healthy-coordinate consistency plus Hu=0 determines one word; the syndrome-only counterexample remains. A buffer and physical pass identity are part of the contract. |
| A full-column-rank exact detector guarantees a finite-FP alarm | Falsified | Stress's one-lane multiplier-zero witness changes an output 1 to 0 while both binary32 dense residuals remain zero. Reproduced here. No task-quality harm was measured. |
| A unique recovered word and correctly diagnosed lane certify intended W/x | Falsified outside the trusted-state assumption | Shared x1=1→11 plus a persistent lane fault alarms and recovers the corrupted-input word. Remapping and checksum voting do not independently establish the original x. |
| Agreement of three checksum replicas establishes correct R | Falsified without independent source integrity | Common dirty R can make every replica agree and authorize a wrong data correction. Pure one-lane checksum-compute corruption is covered by the qualified majority model. |
| Pair checks fix FP detection generally | Rejected | They expose the cross-pair witness but same-pair absorption still yields zero residual. Even a visible residual can fall below the eventual single static T. |
| Existing DUE/retry counts demonstrate completed recovery | Rejected | The October 8 campaigns requested retry but did not execute it; their checksum oracle was independent and exact-wide. |

The [latest full campaign](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) remains valid software evidence for its specified model: S4/G8/r3 corrected 9.10% and requested retry for 90.90% of 381,891 data-affected groups, with zero observed wrong acceptance in those physical modes; r2 wrongly accepted 78,862 groups. Those correlated counts do not estimate this night's G4 schedules, device failure rates or actual recovery success. The same report records modular raw-value aliases, constructed common-mode blindness and r3/GF257 three-data miscorrection. More sampling of that old oracle does not answer today's implementation gap.

## 2. Ranked candidate directions — at most three, all PROPOSED

Ranking is the order for discriminating evaluation, not selection of a final architecture.

| Rank | Direction | Why keep it | Trade-off / condition that changes the ranking |
|---:|---|---|---|
| 1 | **Dense r2/G4 retained two-pass recovery**, with the intended-state boundary stated explicitly | Best reference for the surviving full-word proof; distinct dense signatures retain more first-observation information and distinguish some cross-lane errors lost by pair sums. No assumption of a clean checksum lane or repeatable fault amplitude. | Six initial plus six recovery dot-product results; full data/check remap and protected retention; wider R and FP absorption. Falls behind if feasible operand routing or width cost is substantially worse. |
| 2 | **Partitioned r2/G4 retained two-pass recovery**, with its own certified schedule | Same conditional fixed-lane temporal guarantee and result count; smaller checksum operand magnitudes; exposes the specific cross-pair numerical witness. A real competitor, not a generic additional checksum. | Distance 2, no one-pass distinction within a pair, cross-lane (+M,-M) cancellation, same-pair FP absorption. Prefer only if the eventual supported scope and matched-quality cost justify these losses. |
| 3 | **Dense checksum-majority recovery on three distinct lanes**, retaining the four data results | Simpler recovery evidence and 10 total results on an alarm versus 12 for two full passes. Useful if moving R rows is feasible but moving all W rows is costly. Keeps checksum-based data correction. | Needs two additional direct copies of each check, identical healthy arithmetic and trusted R/x/voter. Unanimous dirty-source checks can miscorrect data. Favors this route only if the trace and measured software movement/occupancy justify it. |

Independent operand/record provenance is a **cross-cutting option for all three**, not a fourth competing correction architecture. Put the same integrity assumption or guard policy on every comparator. No OD-ECC restoration, RangeGuard representative substitution, final checksum count, PUM transition or physical redundancy budget is selected.

For illustrative INT8 W and G4, dense R0 lies in [-508,508] and R1 in [-1270,1270]; minimal signed widths are 10/12 bits. Pair R rows lie in [-254,254], requiring 9/9 bits. Packed R storage would be 22K versus 18K bits (18.2% less checksum-operand storage), whereas equal INT16 or FP32 aligned storage has no such capacity saving. These are operand range/count derivations, not measured area, latency or accessible OD-ECC storage. Retention is at least 4b_y+2b_z per active group, plus identity/integrity overhead. Result-count proxies 6+6p and 6+4p require each candidate's own alarm frequency p; no p is assumed.

## 3. The decision-relevant uncertainty and approval boundary

The immediate question is:

> Can an operation-level schedule compute direct checksums on faultable lanes, restore the original computation, retain trustworthy observations and recover supported errors without ever accepting a wrong exact word?

Three independent obligations must be reported: **initial alarm coverage, recovery correctness, and intended-state integrity**. Passing one cannot substitute for another.

The first approved server extension should implement and trace this exact model, including wider R operands. It can establish software mechanics and identify necessary routing/width features; it cannot prove an LPDDR6-PIM command exists. Physical ownership includes operand movement, partial products, accumulator updates and final output writes. A cosmetic output-label permutation supplies no new error-domain information. If operand splitting or shared accumulation expands the footprint, recertify H on the expanded support or reject that schedule.

The project currently has no selected physical dispatcher/checksum precision contract. A proposal can therefore be tested as an explicitly hypothetical software dispatcher, while its hardware feasibility remains OPEN. Require a separate routing/width feasibility ledger rather than silently using a healthy checksum oracle.

**Daytime priority:** review EXP-20261009-01 and the proposed one-fixed-lane/trusted-state contract before authorizing implementation and execution. If the user needs shared operand faults covered, review EXP-20261009-02 as well; its independent expected-reference assumption must be visible.

## 4. Exact configurations for the next experiments

The [queue](../../30_experiments/QUEUE.md) is the execution contract and contains full parameters, trial counts, metrics and required output paths. Both entries are PROPOSED, not APPROVED.

### EXP-20261009-01 — HIGH: faultable checksum schedule and actual recovery

Compare the three ranked directions, with no immediate FP campaign.

Coordinate order is (y1,y2,y3,y4,z0,z1), H=[C|-I2].

- Dense C: rows (1,1,1,1) and (1,2,3,4).
- Pair C: rows (1,1,0,0) and (0,0,1,1).

| Lane | Dense A | Dense B | Pair A | Pair B |
|---|---|---|---|---|
| L0 | y1,z0 | y4 | y1 | y2,y3 |
| L1 | y2,z1 | y1 | y2,z1 | y4 |
| L2 | y3 | y2,z0 | y3 | z0,z1 |
| L3 | y4 | y3,z1 | y4,z0 | y1 |

Checksum-majority uses dense A, then evaluates z0 additionally on L1 and L2 and z1 additionally on L2 and L3. Each check thus has three distinct lane evaluations including its initial value. Recompute from intended R/x, never from suspect y.

Stage A checks all lane and temporal intersection ranks over GF257, labels field values residue-only, and validates full raw-word recovery separately over exact integers. Joint decoding enumerates every lane hypothesis, requires agreement of observations outside that lane and Hu=0, and publishes only a singleton set of feasible full words. Empty/multiple sets abstain. r2 singleton-ratio correction with dirty checks, syndrome-only retention, same-placement replay, changed-lane controls and pair cancellation are negative controls.

Stage B uses W(64×128), 16 contiguous G4 groups, INT8 W/x, INT16 R operands, signed32 accumulators/output and independent arbitrary-precision golden arithmetic. Every direct data/checksum dot executes on its assigned faultable lane with reset state and ascending k. This deliberately wider checksum multiply is a software correctness model, not a native INT8 hardware claim.

Persistent multiplier-zero/sign-inversion and accumulator bit {0,8,16} stuck-at-0/1 apply to one fixed physical lane from initial data through all recovery/checksum phases. Apply accumulator faults after reset and every update. Transient product sign inversion applies at one explicit operation and disappears before recovery. Enumerate four lanes; do not replace these faults by final-output corruption. Use five seeds 20261009–20261013 and three input families, 20 tiles per seed/family after a bounded smoke. Record no-effect cases, actual data/check footprints, initial wrong acceptance, safe raw-data/full-word recovery, candidate multiplicity, requested/completed retry, wrong accepted correction, refailure and bytes/operation counts.

Any wrong accepted exact word inside the supported contract rejects that implementation. The rank-certified temporal methods should recover every supported alarmed case, not merely abstain to obtain zero SDC. If software trace confinement fails, repair or reject the schedule before comparing it. Prefer pair only for a defensible cost/range advantage without hidden scope loss; prefer majority only for practical distinct-lane R dispatch. No software timing or packed-width result alone selects the hardware design.

### EXP-20261009-02 — HIGH, after 01's exact reference: intended-state and retained-record integrity

Measure the complementary weakness, under the same three recovery methods: can an independent expected payload/identity reference stop corrupted-input-word recovery and dirty-source miscorrection before publication?

Use exact W=I4/x=(1,2,3,4) fixtures plus the queue's reproducible INT8 tiles. Compare unguarded operation; independently generated SHA-256 payload+descriptor checks with an exact-byte oracle; and self-generated guards on consumed live data as a negative control. Expected state is generated before exposure and stored outside the injected domain. Identity includes model/W/R version, tile, input epoch, coefficient/precision/profile, pass and physical mapping. A valid stale bundle must still fail its independently expected epoch. Guards are a software/reference comparator, not a chosen PIM implementation or OD-ECC substitute.

SHA-256 is used here as a reproducible digest baseline; the standards reference specifies message digests for detecting message changes, not a PIM fault guarantee. [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final). No arbitrary-fault 2^-256 miss probability is claimed.

Inject x1=1→11 before both passes, stale/dirty R shared by all checksum copies, W changes, stale versions, wrong mapping/pass identity and post-alarm retained-record alterations. Run the Stress shared-input-plus-L0 fault and two-coordinate retention witness exactly. On independent mismatch, invalidate records, reload pristine state, restore accumulators and retry once; persistent storage writes reapply to every load and must end in explicit failure when the clean source cannot be delivered. Co-corrupting the expected reference and errors after the final check are separately uncovered controls, not counted as covered successes.

Success is zero unintended publication for the specified guarded/pre-check mutations, zero clean false rejection and correct reload recovery where an intact source is available. Record intended-word equality separately from equality to the consumed corrupted state. If a guard is checked too far from consumption or needs an expensive extra scan, report that boundary/cost; do not claim all provenance is solved.

## 5. Lightweight checks performed here and a sign reconciliation

This pass ran only deterministic in-memory checks, not either proposed experiment.

- GF257 Gaussian elimination: dense A/B lane ranks (2,2,1,1)/(1,1,2,2); pair ranks (1,2,1,2)/(2,1,2,1). All 16 lane support checks passed.
- For each code, ten temporal lane-hypothesis intersections were enumerated: four empty same-lane sets, six singleton sets of rank one. All 20 passed.
- Five finite-arithmetic configurations reproduced the trigger distinctions below.

Use K=512, x[k]=256, W2[k]=256, W3[0]=1/256, other W entries zero. y=(0,33554432,1,0). Round each product and addition in ascending k; no reassociation/FMA. Data remains binary32. R encoding, direct z and Cy/subtraction use the stated path. All input values are exactly representable in E5M2 under the [ONNX format definition](https://onnx.ai/onnx/technical/float8.html); this is a witness format, not a selected PIEC precision.

| Check path | Clean s=Cy-z | Faulty s after multiplier-zero removes y3 |
|---|---|---|
| Dense binary32 throughout | (0,0) | (0,0) |
| Pair binary32 throughout | (0,0) | (0,-1) |
| Dense, only Cy/subtraction binary64; R/z already binary32 | **(+1,+3)** | (0,0) |
| Dense R encoding, z and verifier all binary64 | (0,0) | (-1,-3) |

Moving the small contribution to y1 while leaving the large output at y2 makes both clean and faulty pair residuals (0,0). These five checks establish individual arithmetic witnesses, not calibrated failure probabilities.

**Targeted reconciliation:** Alternatives §7 states (-1,-3) for the clean verifier-only upgrade. Under the repository's fixed syndrome convention Cy-z, the reproduced sign is **(+1,+3)**. The substantive warning survives: upgrading only the verifier can leave the faulty case looking cleaner. Predecessor files are preserved; this summary resolves the sign conflict explicitly.

A pair residual magnitude of 1 triggers only if its eventual static profile has T<1 in those units. No T is selected here. Wider witness arithmetic through R, direct z and subtraction removes this particular absorption case; binary64 is not a universal exact solution or a task-quality guarantee.

Reproduction: define dot(a,b,q) by s=0; for k ascending, s=q(s+q(a[k]*b[k])); q is binary32 round-to-nearest/ties-to-even or binary64 for the listed path. Encode R[t,k]=dot(C[t,:],W[:,k],q_R), compute each z with q_z, and compare dot(C[t,:],y,q_v)-z using q_v. For ranks use H=[C|-I2], the table's lane sets, and ordinary modular elimination at p=257; test H restricted to each lane set and to (S_l^A ∪ S_h^A) ∩ (S_l^B ∪ S_h^B).

## 6. What stays deferred and what could support a paper

EXP-20261008-03 remains PROPOSED with scheduling DEFERRED by the user. No FP threshold calibration, workload-quality sweep, GPU/large-simulator setup, host V-ABFT measurement or FP correction authorization is scheduled by the new exact jobs. Keep one preselected generous metadata T, checksum correction and retry. Do not introduce runtime mean/variance generation, mandatory numerical/task dual thresholds or representative replacement. Nonfinite values and invalid metadata need explicit validity handling, separate from the single numerical policy.

Potential claims/figures **only after validation**:

1. A conditional fixed-lane temporal recovery result with complete observations, explicit schedules and rank certificates; figures can contrast faultable-checksum recovery against oracle-only DUE. Software traces and correct decoder implementation are needed; physical PIM coverage needs a realizable dispatch/width/restore/retention contract.
2. A dense-versus-partitioned checksum trade-off: footprint coverage, packed/aligned operands, actual movement and recovery cost at a matched supported fault scope. FP/quality claims additionally need the deferred calibration study; one repaired witness does not suffice.
3. An intended-state-versus-valid-codeword table showing why lane repair and provenance are different obligations, with independently guarded source/record injection evidence and honest uncovered controls.

Partitioning, ABFT, remapped retry, majority and message integrity are established ideas. The predecessors' literature findings remain source-qualified; this pass did not independently revisit every cited paper. No novelty, LPDDR6 hardware savings, residual device SDC or paper-ready performance claim is established.

## 7. Read ledger and next-day handoff

Current-night blobs, read in full from main:

- 01 Explore: 1d9b817b6e9479d2d95dbdcd024c9fa6181c8620.
- 02 Stress: d0467ba07b20061827cbb6f1afa40c80e3f64cd8.
- 03 Alternatives: 26bf580ae7459afde288e3fbe0b96607084cc7f9.

Required reads: [context](../../RESEARCH_CONTEXT.md), all three 00_core files ([roadmap](../../00_core/ROADMAP.md), [open questions](../../00_core/OPEN_QUESTIONS.md), [claims/evidence](../../00_core/CLAIMS_EVIDENCE.md)), [CURRENT](../CURRENT.md), and [QUEUE](../../30_experiments/QUEUE.md), pre-update blob ca23477b4a6276da6026a00deda310decb5b6c37.

Additional reads were restricted to CURRENT's named files: [workflow](../../AGENT_WORKFLOW.md), [October 7 handoff](../active/2026-10-07_nightly_handoff.md), [repository audit](../active/2026-10-08_repository_audit.md), [static-threshold/host review](../active/2026-10-08_static_threshold_rangeguard_review.md), all four October 8 reports including the reconciliation addendum, and the [campaign README](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) with its expressly linked latest full synthesis (blob ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94). Older audit/summary PROPOSED statuses do not override the freshly read queue's DONE records. No unlinked code/PDF/meeting content or repository-wide tree scan was read. The only additional conflict check was the in-memory syndrome-sign reproduction above.

**Single most important next-day review:** approve or revise EXP-20261009-01's faultable-checksum dispatch and trust contract before treating a mathematically valid recovery schedule as an implementable PIEC design.
