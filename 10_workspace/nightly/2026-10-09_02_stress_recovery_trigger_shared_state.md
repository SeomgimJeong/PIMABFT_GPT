# PIEC Nightly Stress / Falsify — Recovery trigger and shared-state integrity

- **Date:** 2026-10-09, Asia/Seoul.
- **Pass:** 02 Stress / Falsify.
- **Status:** EXPLORATORY. Conditional proofs, analytical counterexamples and implementation risks are separated below. No proposal is promoted to CONFIRMED.
- **Read branch:** main; source snapshot [7d354b9c2e0716b23dc6e4273a9a8c6e21d2cfe5](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/7d354b9c2e0716b23dc6e4273a9a8c6e21d2cfe5).
- **Target:** [tonight's Explore report](2026-10-09_01_explore_shared_lane_checksum_recovery.md), blob 1d9b817b6e9479d2d95dbdcd024c9fa6181c8620.
- **Work performed:** permitted repository reads, primary-source checks, independent algebra review and small deterministic in-memory arithmetic checks. No fault campaign, GPU calibration, server execution, queue update or canonical-state edit.

## 1. Verdict

**The retained full-word, two-pass construction survives its stated exact-field, one-fixed-lane assumptions. No serious counterexample was found inside that complete model.** Its first-pass lane ranks and all temporal lane-hypothesis intersections were independently checked.

Two operational extrapolations fail:

1. **Exact rank-safe detection does not imply a finite-precision alarm.** A concrete persistent multiplier-zero fault below changes a data output from 1 to 0 while both computed FP32 residuals remain exactly zero. Every nonnegative static threshold accepts; the remapped second pass never runs.
2. **Successful unique recovery does not establish the intended computation.** A shared input corruption plus a persistent multiplier-zero lane produces two alarmed observations, yet the joint decoder uniquely returns the corrupted input's valid result and correctly diagnoses the lane. It repairs the lane-induced damage while preserving the earlier SDC.

The first is a falsification of an unconditional FP detection claim; the second is a falsification of an end-to-end interpretation that omits operand provenance. Explore already attaches exact arithmetic and trusted-input qualifications, so these are deployment boundaries, not contradictions of its qualified theorem.

The strongest surviving candidate is therefore **conditional exact recovery after a trustworthy trigger, with intact original operands, retained records and physical ownership**. Finite FP detection and correction safety, physical routing and actual recovery remain unvalidated. The user's one generous preselected metadata threshold is preserved. No alternative threshold policy or representative-value replacement is introduced.

## 2. What was attacked and what evidence exists

Explore's strongest new mechanism uses four lanes, four data outputs and two direct checksums. With coordinate order
\[
v=(y_1,y_2,y_3,y_4,z_0,z_1),\quad
C=\begin{bmatrix}1&1&1&1\\1&2&3&4\end{bmatrix},\quad H=[C\mid-I_2],
\]
the proposed ownership is:

| Lane | Pass A | Pass B |
|---|---|---|
| L0 | y1, z0 | y4 |
| L1 | y2, z1 | y1 |
| L2 | y3 | y2, z0 |
| L3 | y4 | y3, z1 |

A fixed faulty lane may arbitrarily corrupt its assigned symbols in each pass. Both complete observations are retained. The decoder requires one common candidate word, agreement at coordinates outside each hypothesized faulty lane, and Hu=0. This is stronger than retaining syndromes or independently correcting each pass.

**Repository evidence.** The [latest full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) and [MAC run analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md) record S4/G8/r3: 504,000 group decisions, 381,891 data-affected groups, 34,752 CE, 347,139 retry requests and zero observed SDC for the specified modes. The same r2 setting has 78,862 SDC. These settings reuse fault events; they are not independent hardware samples.

The MAC checksums are **ideal independent exact-wide oracles**. S4/G4/r2's 100% correction result therefore does not validate a same-pool schedule where a lane owns both data and checks. Neither campaign executes remapped recovery, checkpoint restore, retained-record protection or FP threshold arithmetic. DUE means recovery requested, not successful recovery.

The full decoder campaign's deliberately coherent e_z=C e_y class passed all 12,000,000 events per arithmetic/r configuration with wrong raw data. That establishes algebraic blindness under the constructed class, not its physical incidence. Existing reports do not supply a PIM fault rate, retry success probability or end-to-end quality budget.

**Evidence labels used here:**

- **Checked derivation:** a stated mathematical model plus deterministic checks performed in this pass.
- **Repository evidence:** recorded software results, without claiming an independent campaign rerun.
- **Primary-source fact:** cited arithmetic semantics or paper assumptions.
- **Conditional counterexample:** an explicit expanded fault/arithmetic model; physical occurrence remains unknown.
- **OPEN:** evidence needed before transferring a conditional result to PIEC.

## 3. Exact recovery survives the supported stress tests

For lane hypotheses l and h, a difference between two feasible candidate words lies in ker H and is supported in
\[
I_{lh}=(S_l^A\cup S_h^A)\cap(S_l^B\cup S_h^B).
\]
Full column rank of H restricted to every I_lh forces the difference to zero.

The concrete schedule gives four empty same-lane intersections and six singleton different-lane intersections. Each singleton has a nonzero H column. Over GF(257), independently checked Pass-A ranks are (2,2,1,1), and all ten intersections have their required rank. This verifies both the exact first-pass detector and the temporal uniqueness condition. It does not establish integer lifting, FP behavior or physical ownership.

A dirty-check example also survives over ordinary exact arithmetic. Let the intended word be
\[
v=(10,20,30,40,100,300).
\]
A fixed L0 produces
\[
A=(12,20,30,40,101,300),\ s_A=(1,2),
\]
\[
B=(10,20,30,37,100,300),\ s_B=(-3,-12).
\]
The joint decoder's only feasible word is the original v under L0. Error magnitudes differ between passes; a checksum is faulty in A; neither invalidates the proof.

**Do not invent a checksum-corruption weakness where the decoder safely abstains.** With healthy data in both passes and observations
\[
A=(10,20,30,40,107,295),\quad B=v,
\]
two independent checksum errors violate the one-lane support assumption. The specified joint decoder has no feasible candidate and abstains. This control did not cause SDC.

The checksum-majority comparator likewise survives its exact model: correct common R/x, three distinct lane evaluations, one confined permanent bad lane, identical healthy arithmetic and a trusted voter yield two correct checksum copies. Its final two-check locator also requires distinct projective data signatures; GF(257) with positions 1..4 satisfies this. There is no justification for claiming that all same-pool checksum reuse is inherently unsafe.

**Remaining proof boundaries:** residue correctness is not raw INT32 restoration; error confinement includes intermediate movement and accumulator use; a faulty lane may remain defective after recovering this group. Correct reset of healthy state, original operands, controller/verifier integrity and record integrity remain assumptions.

## 4. Counterexample A — one persistent lane fault, zero finite FP alarm

**Checked deterministic construction; illustrative arithmetic configuration, not a selected PIEC implementation.**

Use four outputs, k=512, x_t=256 for every t, and:
- W row 2 contains 256 in all 512 positions;
- W row 3 contains 1/256 at the first position and zero elsewhere;
- W rows 1 and 4 are zero.

All W/x operands are exactly representable in FP8 E5M2. This follows from the published exponent/significand definition; no FP8 encoding error is needed. [ONNX float8 format definitions](https://onnx.ai/onnx/technical/float8.html).

Specify the arithmetic fully: products and accumulators are binary32; R=CW is encoded and stored in binary32; direct checksum dot products and the C y verification reduction use binary32 round-to-nearest, ties-to-even. Data is verified before final output quantization. This is an explicit finite-precision test configuration, not a claim about the unselected PIEC checksum precision or LPDDR6-PIM implementation.

The first checksum operands are:
\[
(R_{0,0},R_{1,0})=(256.00390625,\ 512.01171875).
\]
All subsequent checksum operands are (256,512). Ascending per-MAC binary32 evaluation gives:
\[
y=(0,33554432,1,0),\quad z=(33554432,67108864).
\]
The healthy verifier also rounds C y to these two z values, so its computed residual is (0,0).

Now L2 has a **persistent multiplier-output-stuck-at-zero** defect. In Pass A it owns only y3, so:
\[
\widehat y=(0,33554432,0,0),
\]
and checksums computed on L0/L1 remain unchanged. The verifier again obtains:
\[
s_{\rm computed}=(0,0),
\]
although the exact change in syndrome is:
\[
C e_y=(-1,-3).
\]

The output 1 has become 0: a 100% relative error in that coordinate. Every proper residual norm yields rho=0, so **every T>=0 accepts and no Pass B occurs**. This uses finite values, no overflow, no NaN and a single fixed confined lane fault. The numerical effect is absorption by the large sums: at 2^25 the spacing above the value is 4; at 2^26 it is 8. The lost small contributions do not change the rounded checksums.

The construction was checked in memory with explicit binary32 rounding after each multiplication/addition, including checksum encoding and direct checksum computation. It is a single arithmetic witness, not a sweep, threshold calibration or device experiment. Its task-level harm is unknown; a large relative coordinate error alone does not prove model-quality degradation.

**Falsified inference:** full column rank in exact arithmetic guarantees a first-pass alarm in finite FP. It does not. Increasing T cannot restore this lost information, and lowering T to zero still does not trigger recovery. A different precision/range/reduction contract may remove this particular witness; PIEC's contract is still OPEN.

This does not refute Explore's conditional bound involving an assumed fault-conditioned numerical-error bound epsilon. In this example numerical effects cancel the nonzero projected error. Clean runs have computed residual zero, so their measured residual alone would not justify epsilon=0 on corrupted observations.

**Primary-source boundary:** NVIDIA documents limited precision, ties-to-even rounding and changes from reassociation/FMA; these support arithmetic semantics, not PIM fault frequency. [Floating-point format and associativity](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). V-ABFT derives localization under at most one error per row per cycle and distinguishes verification before/after quantization. It does not prove this temporal FP recovery mechanism or universal detection of small projected errors. [V-ABFT Sections 2.2 and 3.6](https://arxiv.org/html/2602.08043v1).

## 5. Counterexample B — an alarm and unique recovery can still return wrong intended data

**Checked exact arithmetic; expanded shared-input-plus-lane fault model.**

Let W=I4, intended x=(1,2,3,4), and use the C and schedules above. The intended word is:
\[
v=(1,2,3,4,10,30).
\]
A shared input/register/checkpoint corruption changes x1 from 1 to 11. The resulting word is:
\[
v'=(11,2,3,4,20,40),\quad Hv'=0.
\]
A pure shared-input error is already invisible in both passes. Remapping the rows or voting three checksum replicas repeats the corrupted-input computation.

The stronger control adds a **persistent multiplier-zero L0** fault:
\[
A=(0,2,3,4,0,40),\quad s_A=(9,-11),
\]
\[
B=(11,2,3,0,20,40),\quad s_B=(-4,-16).
\]
Both observations were checked. With an alarm gate that admits A to recovery, the exact joint decoder has exactly one feasible hypothesis:
\[
\text{lane}=L0,\quad u=v'.
\]

Thus the system can announce a successful recovery and correctly locate the bad lane while releasing y1=11 instead of the intended 1. The extra computation fixes the lane effects; it supplies no evidence that the retained/reloaded input was the original input.

**Falsified inference:** uniquely recovering a valid codeword from remapped observations certifies the intended W/x computation. The theorem certifies a word relative to its trusted common operands. Here its original-input assumption is violated, so the theorem behaves exactly as expected.

This is more consequential than a zero-syndrome-only common-mode example: an alarm, a changed mapping, a unique decoder result and correct lane diagnosis can all occur without removing preexisting SDC. The same issue applies conditionally to shared scale corruption, a common skipped reduction contribution, or R regenerated from an already damaged W. Their incidence and protection remain OPEN; none is silently added as a confirmed fault-model exclusion.

## 6. Checksum and retained-state cases that distinguish the candidates

### 6.1 Checksum majority does not certify checksum operands

**Conditional exact counterexample; checksum-source fault outside the one-bad-lane proof.**

With healthy retained data y=(10,20,30,40), true z=(100,300), suppose a corrupted/stale common checksum source R causes every direct checksum replica to return (101,301). Three different lanes unanimously agree on the wrong reference. The resulting syndrome is (-1,-1); the clean-checksum single-output decoder locates y1 and subtracts -1:
\[
\widetilde y=(11,20,30,40).
\]
It then passes the same wrong checksums. Both majority and recheck have succeeded, but normal data was miscorrected.

This requires correlated checksum-source corruption, not a mere single faulty checksum-compute lane. The example can be realized in an exact reference by changing both first-column checksum operands by +1 with x1=1. No frequency or single-cell physical cause is inferred.

In contrast, the full retained two-pass decoder with all data healthy in both runs and these wrong checksums has no feasible exact codeword: the healthy observations pin the original data. It abstains. Do not transfer the voting comparator's trusted-R failure directly into an unsupported assertion that the joint decoder always miscorrects dirty checks.

### 6.2 Retention is part of the proof's trusted evidence

**Checked model-violation control; two retained coordinates corrupted after the alarm.**

Let the true word be zero and a fixed L0 produce:
\[
A_{\rm before}=(0,0,0,0,1,0),\quad s_A=(-1,0),
\]
\[
B=(0,0,0,-1,0,0).
\]
After the alarm, suppose the retained A record changes y2 to 2 and y4 to -1:
\[
A_{\rm retained}=d=(0,2,0,-1,1,0),\quad Hd=0.
\]
The joint decoder using only these two full records uniquely returns the wrong word d under L2. Direct candidate enumeration verified this result.

This does not establish that one retained bit error defeats the scheme: the control changes **two** stored data coordinates in addition to the confined lane effects. Their physical common cause has not been demonstrated. It establishes that the retained buffer cannot be omitted from the fault contract.

A separately trusted saved alarm syndrome, cross-checked against the retained record, would expose this particular alteration because (-1,0) differs from (0,0). Such a check is not specified as existing hardware, and this report does not adopt it. The counterexample is conditional on record-only decoding without that additional trusted consistency evidence.

### 6.3 Retry that supplies no new trustworthy information

| Case | Consequence under the stated decoder | Evidence boundary |
|---|---|---|
| Same ownership repeated for arbitrary persistent lane errors | Pairwise support unions remain too large; ambiguity may remain and the qualified decoder must abstain | Exact rank reasoning; this does not defeat the deliberately different A/B schedule |
| Only output labels permuted after computation | Physical error supports did not move; the advertised B certificate does not apply | Conditional trace/implementation mistake, not an observed command limitation |
| Accumulators/input/R not restored to the same underlying computation | The common-word premise fails; no universal recovery claim follows | Restore implementation is absent from the saved campaigns |
| Persistent lane stays fixed and only its assigned symbols change | New amplitudes and dirty checksum results are allowed; exact recovery survives | Do not incorrectly require the lane itself to heal |
| Multiple/moving lanes, shared buffer/control effects | One-fixed-lane theorem cannot be used | Explore already supplies a moving-lane ambiguity; no occurrence rate measured |

No additional checksum count repairs wrong operand provenance automatically.

## 7. FP/threshold and metadata corners

The confirmed policy remains one preselected metadata threshold T. Its implementation must have defined arithmetic and validity semantics; this is distinct from requiring two numerical/task thresholds.

**NaN is an uncovered branch unless explicitly classified.** Under IEEE-style comparisons both NaN<=T and NaN>T are false. Therefore the conditional implementation
~~~text
if (rho > T) recover;
else publish;
~~~
publishes on NaN. A NaN accumulator or Inf-Inf checksum subtraction supplies an arithmetic route to this condition. A candidate rejection test based only on residual>T has the same issue. NVIDIA explicitly documents these comparison and exceptional-value semantics. [Special floating-point values](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).

No such PIEC code was found or audited here; this is a specification/implementation control, not an observed bug. Explore's displayed <=/> split is incomplete for nonfinite values. Explicit validity handling can keep the same single T.

**Threshold/scale metadata is also part of the trust boundary.** A corrupted T=+Inf accepts every finite residual; a corrupted fixed normalization that zeroes a component can hide its syndrome. These are conditional failures if metadata is unprotected. The metadata layout, protection and update semantics remain unspecified, so no existing vulnerability is claimed.

**Tolerance does not imply unique correction.** Replacing Hu=0 by a residual interval can permit multiple words even when exact support intersections are singletons. A decoder that chooses one convenient candidate inside the interval would need its own safety justification. Explore acknowledges this; no FP authorization rule has yet been selected.

**Profile staleness is not solved by placing selection at host.** Changes to W, C/R, scaling, accumulator precision, reduction order, schedule or verification cut can change the supported residual behavior. Static profile validity and host delivery remain deferred evidence tasks; V-ABFT host generation is not excluded. No runtime input-statistics calculation, calibration run or second task threshold is proposed here.

## 8. What survived, what remains missing, and discriminating follow-up

### Surviving result

The exact two-pass construction and the exact three-distinct-lane checksum-majority comparator remain valid under their full stated assumptions. Same-pool compute alone is not a counterexample. Retaining complete observations and moving actual physical ownership do supply information that syndrome-only or same-placement retries lack.

### Highest-priority missing evidence

1. **Actual ownership and restore trace:** show data and checksum operands, intermediate accumulators/movement, retained records and the verifier respect the certified lane domains. A final output assignment table alone is insufficient.
2. **Alarm coverage under selected arithmetic/ranges:** establish what errors the real checksum/comparison path can observe. The zero-residual FP witness must either be outside a justified supported range/precision contract or be retained as a known acceptance case. Task harm is a later empirical question.
3. **Original-state integrity:** clarify which W/x/R, scale/config, record and controller faults are protected or explicitly assumed absent. A successful lane repair must not be interpreted as provenance validation.
4. **Actual recovery outcomes:** implement the joint candidate rule and distinguish wrong accepted recovery, safe abstention, supported exact recovery and residue-only recovery. Existing DUE counts do not answer this.
5. **Deferred FP quality/correction study:** precision/cuts, static profile validity, numerical uncertainty and end-to-end impact remain under EXP-20261008-03, scheduling DEFERRED by the user.

For the later synthesis, the most discriminating approved extension would feed the exact observations from Sections 3, 5 and 6 into a recovery implementation and require supported one-fixed-lane cases to recover the intended full word; out-of-contract cases must be identified in the claims and counted separately. The Section 4/7 arithmetic controls belong in a later selected FP implementation review. This is a recommendation within this report, **not** a new queue item, execution approval or request to run the deferred GPU study.

**Carry-forward risk:** conditional uniqueness solves the lane-support ambiguity; it does not guarantee that recovery is reached or that the common state describes the intended computation.

## Appendix — Reproducible lightweight checks

All checks below are deterministic reference arithmetic. No device, simulator or Monte Carlo run is implied.

### A. Finite FP witness

The equivalent JavaScript check was executed in memory:
~~~javascript
const f = Math.fround, k = 512;
const x = Array(k).fill(256);
const W = [Array(k).fill(0), Array(k).fill(256),
           Array(k).fill(0), Array(k).fill(0)];
W[2][0] = 1/256;
const C = [[1,1,1,1], [1,2,3,4]];
function dot(a,b) {
  let q=0;
  for(let i=0;i<a.length;i++) q=f(q+f(a[i]*b[i]));
  return q;
}
const R = C.map(c => Array.from({length:k},
  (_,j) => dot(c,W.map(w => w[j]))));
const y=W.map(w => dot(w,x)), z=R.map(r => dot(r,x));
function syndrome(yy) {
  return C.map((c,i) => f(dot(c,yy)-z[i]));
}
const bad=y.slice(); bad[2]=0; // L2 multiplier-zero in Pass A
// y = [0,33554432,1,0]; z = [33554432,67108864]
// syndrome(y) = [0,0]; syndrome(bad) = [0,0]
~~~
This explicitly rounds products and sums separately. The stored checksum products here are exactly representable, so those multiply-rounding steps add no error. No general equivalence with arbitrary FMA/reassociated hardware is claimed.

### B. Joint decoder for exact examples

The examples use small exactly represented integers:
~~~javascript
const H=[[1,1,1,1,-1,0],[1,2,3,4,0,-1]];
const A=[[0,4],[1,5],[2],[3]], B=[[3],[0],[1,4],[2,5]];
const sy=v=>H.map(r=>r.reduce((s,c,j)=>s+c*v[j],0));
function candidates(a,b) {
  const answer=[];
  for(let l=0;l<4;l++) {
    const u=[]; let ok=true;
    for(let j=0;j<6;j++) {
      const o=[];
      if(!A[l].includes(j)) o.push(a[j]);
      if(!B[l].includes(j)) o.push(b[j]);
      if(!o.length || o.some(q=>q!==o[0])) {ok=false;break;}
      u.push(o[0]);
    }
    if(ok && sy(u).every(q=>q===0)) answer.push({lane:l,u});
  }
  return answer;
}
// Section 3: only {lane:0,u:[10,20,30,40,100,300]}.
// Section 5: only {lane:0,u:[11,2,3,4,20,40]}.
// Section 6.2: only {lane:2,u:[0,2,0,-1,1,0]}.
// The independent two-check-error control gives [].
~~~
GF(257) Gaussian elimination separately checked the four initial lane ranks and ten temporal intersections. Rank checks establish the conditional algebraic statement; the displayed examples establish their individual outcomes, without claiming exhaustive raw-value fault injection.

## Read scope and provenance

Required reads: [RESEARCH_CONTEXT](../../RESEARCH_CONTEXT.md), all three current 00_core files ([roadmap](../../00_core/ROADMAP.md), [open questions](../../00_core/OPEN_QUESTIONS.md), [claims/evidence](../../00_core/CLAIMS_EVIDENCE.md)), [CURRENT](../CURRENT.md), and tonight's Explore. Additional reads were restricted to CURRENT's named files and the experiment analyses it expressly delegates through its campaign README:

- [Workflow](../../AGENT_WORKFLOW.md), [October 7 handoff](../active/2026-10-07_nightly_handoff.md), [repository audit](../active/2026-10-08_repository_audit.md), [static-threshold/host review](../active/2026-10-08_static_threshold_rangeguard_review.md), [queue](../../30_experiments/QUEUE.md).
- October 8 [Explore](2026-10-08_01_explore_fault_aligned_mac_lane.md), [Stress](2026-10-08_02_stress_lane_checksum_common_mode.md), [Alternatives](2026-10-08_03_alternatives_lane_fault_reliability.md), [Synthesis](2026-10-08_04_summary_fault_domain_mapping.md).
- Campaign [README](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md), [full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md), [historical analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/ANALYSIS.md), [validation report](../../30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md), [MAC full analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md), [decoder full analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/analysis.md).

The October 8 audit and historical proposals are time-qualified; the latest queue/full synthesis control campaign status. No repository-wide content scan, unlinked design/source/PDF read or historical meeting scan was used. External primary sources were browsed directly and support only their stated arithmetic/paper facts. Canonical files and queue statuses remain unchanged.
