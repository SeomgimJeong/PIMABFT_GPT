# Alternative Search — fifth check versus endpoint veto

- Date: **2026-11-05, Asia/Seoul**; heartbeat 2026-11-04T20:00:09.955Z.
- Read snapshot: main **da336a381f01699bd4c7e5097649783acbdd0b93**. Status: **ANALYSIS COMPLETE / ALTERNATIVES PROPOSED**.
- Result: **a genuinely competitive conditional alternative exists**: retain two-symbol correction, add one independently computed faultable checksum, and guarantee rejection of three erroneous coordinates at a checkpoint. This is an algebraic trade-off, not a measured hardware or whole-GEMV winner.
- Scope: documents, primary literature/operator specification and bounded exact arithmetic only. No MC, inference, native simulation, RTL, server access, live-run polling, queue update or scheduler change. No proposal is promoted to CONFIRMED.

## 1. Preserve the active g,L choice before widening the code

**REPOSITORY FACT.** D31 fixes 4096² signed-INT8 GEMV, DEC g=4, L4/8/12, completed products and the full reduction tree in PuD, partitioned DATA/CHECK MATs, sequential output bundles, healthy host R=KW preparation and a shared healthy external corrector. T=0, no retry, whole original raw DATA+CHECK on DUE/unmaterializable correction, and checked upper merges/root remain the baseline. MAT16/output16/256-term tiles are an implementation variant. [Confirmed baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md).

**DERIVED / CURRENT EVIDENCE.** For G=ceil(M/g), B checked first-level leaves per group and all binary parents checked, C=G(2B−1). Merely changing L reduces C; it cannot remove a valid-codeword alias at a checked node. Sharing engines changes service/queue cost, not the information in its syndrome. A group permutation preserves the code's distance; a physical interleaver needs a specified spatial fault law to establish benefit. The current IID MAJ proxy supplies no such benefit. Changing g requires its own coefficients, widths and measured residuals; the existing g4 matrix cannot be relabeled as g2/g8.

| M,N; t,r,g,L | C checks/GEMV | Existing synthetic raw 1/2/3% pilot | Actual decode quality / decision |
|---|---:|---|---|
|4096,4096;2,4,4,4|2,096,128|16/16 at all cuts; max E2 0.147201%|OPEN; keep quality reference|
|4096,4096;2,4,4,8|1,047,552|15/16,16/16,16/16; max 1.191734%|OPEN; fewer checks with observed 1% tail|
|4096,4096;2,4,4,12|699,392|No result in the linked campaign|OPEN; separate DAG/faulted-width qualification|

Counts use B=1024/512/342, including the L12 short tail. Pilot figures are carried from tonight's [Explore](2026-11-05_01_explore_real_decode_reliability_transfer.md), not new trials or 99% certificates. Native event validation is not a fault-quality measurement. All three retain packed W 16 MiB + R 21.5 MiB/module; MAJ/move cost depends on actual widths, graph and lowering.

For a serialized normal service capacity nu checks/cycle, normal demand alone is C/nu cycles; overlap and port contention determine actual stalls. L4 has almost twice L8's requests; this does not imply twice its total latency. Keep L4/L8/L12 and the original raw 1/2/3% denominator. No measured real-operand winner exists.

Tonight's [Stress](2026-11-05_02_stress_decode_endpoint_metric_transfer.md) exposes a more specific weakness: DEC can change correct DATA after three CHECK errors, and a one-unit raw change can cross a requantization boundary. That motivates the small code extension below. It does not motivate an unrestricted new campaign or a different fault target.

## 2. Literature facts and what is new here

**LITERATURE FACT.** Hamming's distance framework explicitly trades correction strength for detection strength; a distance-five code can provide double correction or single correction plus triple detection. His paper treats binary codes. Here we use the same coordinate-distance argument on an exact integer lattice; we do not import its binary parity construction or hardware costs. [Hamming, 1950, pp.155–156](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf).

**SPECIFICATION FACT.** ONNX QuantizeLinear version 10 specifies nearest-even rounding and INT8 saturation. It is a useful explicit boundary-semantics reference, not evidence that the captured torch-int binary implements ONNX or uses any particular loaded scale. [Official operator specification, version 10](https://onnx.ai/onnx/operators/onnx__QuantizeLinear.html#quantizelinear-10).

**LITERATURE FACT.** Chow studies error versus rejection as a trade-off. Current numerical raw-DUE continuation is not a discarded decision or coding erasure, so that literature supplies no automatic improvement in the quality denominator. [Chow, 1970, author/publisher record](https://research.ibm.com/publications/on-optimum-recognition-error-and-reject-tradeoff).

**NEW ANALYSIS / PROPOSAL.** The compact fifth row, exact minors, decoder wrapper, costs and controls below are this pass's analysis. Adding redundancy for distance/detection is established coding practice; no new coding-family or publication-novelty claim is made.

## 3. Alternative A: r5, correct two and detect three

Keep the existing matrix and append one row:

~~~
K4 = [ 1 -1 -1 -1
       1  2 -2  1
       3 -2  1  2
       2  2 -3 -1 ]

k5 = (2,3,-1,1)
K5 = [K4; k5],       H5 = [K5 | -I5].
~~~

For received integer tuple u=(y,z), use s=K5*y−z. A correction d satisfies H5*d=s and publishes u−d.

**EXACT RESULT.** All 126 five-column minors of H5 are nonzero; absolute determinants range 1–52. Seventy contain the new CHECK column and reduce to old H4 four-column minors; 56 do not. Thus no nonzero integer codeword has support at most five. A unit DATA0 difference has that DATA coordinate and five nonzero checks, giving distance exactly six.

A radius-two exact decoder therefore:
- corrects every one/two-coordinate error when the intended valid tuple fits the declared representation;
- returns DUE for every exactly-three-coordinate error relative to a valid intended H5 codeword: a different codeword within two would be at distance at most 3+2=5;
- can miscorrect four or more erroneous coordinates.

These count erroneous numeric DATA/CHECK coordinates, **not physical MAJ faults**, nor new faults since an arbitrary DUE child. The coefficients operate over exact integers, not a modular ring. Keep all five CHECK streams faultable. Compute R5=k5*W in healthy preprocessing and R5*x in PuD at the same logical nodes as the other streams; computing z5 from already received DATA or faulty checks supplies no independent evidence.

### Reuse the mathematical DEC core

Full nine-coordinate enumeration has 9+C(9,2)=45 nonempty supports. It is not compulsory:

1. Solve the first four syndrome equations with the existing eight-coordinate radius-two mathematical core, obtaining unique d_old or no mathematical candidate.
2. If a candidate exists, set d5=k5*d_old,DATA−s5.
3. Require total support wt(d_old)+1[d5!=0]≤2, all five equations exactly, and legal replacements under the node's declared widths.
4. Publish the full tuple atomically only after those gates. Otherwise retain the original **nine-coordinate raw tuple**.

Any full radius-two candidate restricts to the unique old candidate, so this wrapper is equivalent to full enumeration. Old first-four-syndrome zero means d_old=0, not immediate PASS; a fifth-check-only error must still be handled. Keep “no mathematical candidate” distinct from “candidate outside representation.” Never expose a tentative old DATA/CHECK patch before fifth-row validation. This reuses the old 36-support search structure; it does not establish unchanged RTL area, cycles or transport.

### Positive, losing and counterexample controls

Let E4(v)=(v,0,0,0;v,v,3v,2v). Stress's observation is

~~~
O = (382,0,0,0;383,383,1149,764).
s4 = (-1,-1,-3,0).
old d = (-1,0,0,0;0,0,0,-2).
~~~

With true E4(382), three CHECK errors (+1,+1,+3) cause DEC to publish E4(383). Raw relative error is 1/382≈0.2617801%, passing all raw 1/2/3% cuts.

Use the explicit synthetic endpoint F(v)=clip_INT8(RNE(257*v/65536)), with zero bias. F(382)=1 and F(383)=2; the local endpoint relative error is 100%. This is a binary-exact arithmetic control, not a loaded OPT scale or observed model failure.

| Control | r4 radius2 | r5 radius2 |
|---|---|---|
|O, healthy fifth check764; s5=0|Miscorrects DATA382→383|Old patch needs fifth syndrome−2; no radius2 candidate, DUE retains DATA382|
|Same O, fifth check766; s5=−2|Miscorrects|Four actual check errors admit the old patch; still miscorrects to E5(383)|
|True E5(382); received DATA=(383,1,0,0), old checks healthy, fifth765|Repairs both DATA errors|Two DATA errors plus new-check error1: support3, DUE retains wrong raw DATA|

The third control prevents a dominance claim: the added faultable path can turn a previously correctable case into raw-DUE. These are legal numerical tuple controls. No native MAJ-site construction or occurrence rate was established.

**DUE propagation countercontrol.** With intended zero DATA in two children, return raw CHECK vectors A=(2,2,3,0,0) and B=(−1,−1,0,2,0). Each has exactly three check errors and r5 correctly declares DUE. A fault-free parent ADD receives zero DATA and checks (1,1,3,2,0). Its syndrome equals that of d=(−1,0,0,0;0,0,0,0,−2); the parent miscorrects to DATA0=1 and valid checks (1,1,3,2,2). There is no new parent fault. Distance six remains true, but raw-DUE children do not preserve the intended codeword invariant. Root-only addition of the fifth check and repeated zero-syndrome verification do not cure this history. Thus **checkpoint three-error rejection is not a whole-GEMV no-SDC theorem**.

## 4. Cost and implementation test for Alternative A

**DERIVED**, retaining the existing generic source-width-plus-input-width product convention. R5's signed-W8 extrema are −895 and 890, requiring 11 source bits and a generic 19-bit product. A narrower healthy-value bound is not permission to reduce faulted-state widths.

| Logical payload / work | Baseline r4 | Proposed r5 |
|---|---:|---:|
|Source bits/group-column, DATA+R|4×8+10+3×11=75|86 (+14.67%)|
|Packed R/module|21.5 MiB|27 MiB|
|Packed W+R/module|37.5 MiB|43 MiB|
|Product tuple bits|139|158|
|Clean nominal 4096-term root bits|235|266|
|Height14 closed returned-state root bits|251|284|
|Common40 transport bits/tuple|320|360 (+12.5%)|
|Scalar products/GEMV|33,554,432|37,748,736|
|Binary numeric ADDs/GEMV|33,546,240|37,739,520|

Root bit totals are layout/width-model quantities, not measured link bursts. L12 faulted-state compatibility remains OPEN; r5 requires fifth-coordinate closure at every checked level. Normal syndrome K*y terms per check rise 16→20 (+25%); coefficients allow shift/add lowering, but no native instruction count is asserted.

| L | Unchanged C, same logical graph | K*y terms r4 → r5 |
|---:|---:|---:|
|4|2,096,128|33,538,048 → 41,922,560|
|8|1,047,552|16,760,832 → 20,951,040|
|12|699,392|11,190,272 → 13,987,840|

**MAT16 constraint.** In the linked [mapping](../active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md), each DATA group owns a MAT pair, splitting the two 128-term halves; each CHECK row also owns a pair, with columns for four groups. Keeping four groups/output16 needs eight DATA plus ten CHECK MATs, **18 total**.

A resource-matched **PROPOSED** organization retains three DATA pairs (six MATs) and five CHECK pairs (ten), output12 per bundle. CHECK columns use three of four group slots, leaving 128 columns unused per CHECK MAT. Processing 1024 groups needs ceil(1024/3)=342 bundles versus 256, +33.59375%. The final one-group bundle, ownership, feedback gathers, masks and source/frontier lifetimes still need proof. Alternatively time-share the fifth stream with explicit scratch/movement cost. Neither count predicts runtime; two extra MATs or free extra parallelism cannot be assumed. The L12 spare columns likewise do not establish room for a complete independent fifth stream.

Common40/Q16 capture, feedback RMW and transport need nine fields; existing eight-field circuit counts cannot be reused as r5 measurements. Added source traffic, MAT control, finite normal/alarm service, queue/drain and wider syndrome arithmetic must be charged. Actual MAJ exposure and residual distribution change, so replaying old aggregate rates is invalid.

## 5. Compare the alternatives on the six required axes

| Axis | Current r4 radius2 | r5 radius2 proposal | r4 radius1 detection-biased comparator |
|---|---|---|---|
|Fault coverage|Corrects≤2 coordinates; triples may miscorrect|Corrects≤2 across nine coordinates; rejects all triples at a valid checkpoint|Corrects≤1; rejects two/three coordinates|
|Miscorrection / SDC|Wrong valid tuples can pass; stress alias exists|Removes triple aliases locally; four-plus/inherited DUE poison remain|Sacrifices double repair; four-plus/inherited errors remain|
|Retry / return|No retry; original whole raw-DUE continues|Same policy, nine-field raw preserved|Same policy; more raw-DUE, not numerical erasure|
|Precision / thresholds|Exact integer T=0; existing widths|Same T=0; fifth closed width and fit gates|Same T=0 and widths; new acceptance radius|
|Storage / compute|Existing four faultable streams|One additional faultable source/product/tree/transport stream; costs above|No extra PuD checksum; simpler alarm search possible|
|Implementation|Existing eight-field decoder/feedback|Reusable mathematical core plus fifth-row validation; new mapping/protocol qualification|Small policy/core change, but changed residual/quality law|

All code guarantees assume a valid intended codeword and a legal exact restoration. DUE is scored using its returned raw DATA. Neither additional detection nor fewer wrong accepted tuples implies lower final E2 without the residual comparison. r5 is competitive when harmful triple miscorrection matters enough to justify its exposure/cost while retaining double-error repair. Radius1 can be preferable if retaining raw double errors is numerically cheap. The existing real-bank data contains no faulted comparison to decide this.

**Alternative B — endpoint-change veto.** A rule “reject a repair when F(raw DATA) differs from F(candidate DATA)” blocks Stress's harmful patch. But the identical O can also arise from true E4(383) with two errors, DATA0−1 and CHECK3−2. DEC must restore383 in that legitimate case. A deterministic rule observing only O,K,F makes the same decision under both truths. Returning raw/DUE saves the first world and loses the second. An independent operand computation would add information and must be costed separately.

| Axis | Endpoint veto versus current DEC |
|---|---|
|Fault coverage|Loses valid double-error repairs that change the endpoint|
|Miscorrection / SDC|Blocks this patch; no universal improvement; wrong zero-syndrome tuples unchanged|
|Retry / return|No retry; raw-DUE still enters numerical quality denominator|
|Precision / thresholds|Requires exact loaded F: bias, conversion order, rounding, saturation and dtype; introduces no justified T>0|
|Storage / compute|Retain raw/candidate state and evaluate their epilogues; no PuD exposure reduction|
|Implementation|Endpoint-version coupling and new acceptance policy; candidate-fit/atomicity still required|

**Disposition:** do not select a runtime veto. Preserve it as an offline negative control proving why endpoint margins alone cannot replace independent redundancy. Equality of raw/candidate endpoints establishes only equality of those two immediate outputs.

## 6. A different problem formulation worth retaining

**PROPOSED secondary scoring, not a new campaign.** Once the actual epilogue is qualified, use a shared captured sample ID and fresh declared fault trials to record all six module endpoint errors and their joint event J_i(tau)=1[max_j E_ij≤tau], alongside every existing raw 1/2/3% marginal. Verify association through capture keys; equal row counts alone are insufficient.

With 2000 constructed joint trials, suppose each module succeeds 1996 times. If the same four IDs fail all six, joint success is 1996/2000=99.8%. If each module's four failures are disjoint, it is 1976/2000=98.8%. Equal marginals do not decide the joint 99% criterion. This changes a meaningful evaluation trade-off without inventing a new checksum.

It requires all six evaluations per joint trial, stored IDs/residuals and an explicit six-module fault law; no sixfold compute saving or extra protection results. Retry, T=0 and PuD arithmetic stay unchanged. Qualify F and record zero-norm conventions before scoring. Preserve fixed trial counts and the declared confidence/multiple-panel policy; no adaptive stopping, censored DUE or multiplication of marginal rates. Existing aggregate pilots cannot reconstruct this joint event.

This is simultaneous **fixed-bank endpoint quality**, not faulted autoregressive accuracy: an earlier nonzero residual can change later inputs. The six selected projections are not the whole model. Exact raw recovery implies the same healthy local endpoint under matching semantics; approximate raw quality does not imply endpoint quality or unchanged greedy continuation.

## 7. Decision, one next task and evidence receipt

**Decision:** keep the g=4/L4,L8,L12 baseline. Retain r5/correct2/detect3 as one genuinely competitive **PROPOSED** code alternative, conditional on matched-resource cost and actual residual benefit. No code, layout, runtime veto, new target, experiment queue or canonical decision is adopted.

Retain tonight's single next task: **offline capture-to-endpoint contract audit on already saved evidence**, when available through authorized access. Bind W/X/Y ordering and manifest hashes to actual loaded scale/bias, binary conversion/rounding and clean endpoint outputs; report clean norms, zeros, saturation and one-sided margins. In that same reference audit, keep the identical-observation two-truth control and the r4/r5 positive/losing/propagated-DUE controls as typed arithmetic fixtures. This does not require a new native/fault run or make endpoint audit a prerequisite for valid scoped raw-INT results. Leave actual runtime endpoint agreement OPEN if its inputs/semantics are unavailable.

The new decode bank's immutable producer manifest is SHA256 **6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae**. The posted full INT64 validation twice covers 24,576,000 raw outputs; it is not fault-success evidence. Actual quantization values, fault rates and model quality were not recovered by this pass. Published event-repair validation covers 512 offers/four outcomes and Q16 peak 3; the linked launch describes ongoing validation/full progression, not verified completion. [Decode results](../../30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md), [evidence access boundary](../../30_experiments/real_int8_wx_capture/evidence/README.md), [native validation](../../30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md).

### Exact-check receipt and reproduction

Independent exact integer checks enumerated all 126 five-column minors and solved one/two-coordinate syndrome candidates. The root repeated835 signed-unit controls: zero,18 singletons,144 pairs,672 triples. Full enumeration and wrapper agreed in all 835; all 163 weight≤2 controls restored, all 672 triples DUE. A separate reviewer additionally checked ±2 singletons:853 controls, 181 weight≤2 restorations and the same 672 triple rejections. Finite controls validate implementation reasoning; the distance proof supplies the arbitrary-amplitude claim.

Reproduce the certificate with exact integer determinants over every five-column subset of H5. For each received e, enumerate zero/one/two-support d, solve the nonzero one-row or two-row determinant system, reject nonintegral solutions and verify all rows; compare with the wrapper. Use singleton amplitudes±1/±2, pair/triple amplitudes±1. Include all nine coordinates, especially the new check. No random samples, probability estimate, hardware build or file mutation was used for these checks.

### Read receipt

Mandatory files were fetched from main. Unchanged core/workflow text was reconciled with prior complete reads; changed context/CURRENT lines and tonight's two reports were read. Additional bodies were directly CURRENT-linked focus/quality plan, D31 baseline, capture README/results/evidence guide, event validation/launch and MAT16 handoff. No old nightly chain, nested archive, source checkout, operand array, quant buffer or server was opened.

| Input | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|8ddff2e050ef24f88ac2b4c35090c423cf7d9224|
|00_core/CLAIMS_EVIDENCE.md|7e21611998268f87f776967d4499ccd4382982f9|
|00_core/OPEN_QUESTIONS.md|43f1266fe685a5512fe9b47a60e939f4718e9061|
|00_core/ROADMAP.md|95518e3e5d5120aec59609d386d262341814c44a|
|10_workspace/CURRENT.md|8666e0878d902e6bd16e4b4f0248f814a98df5f1|
|Tonight's Explore|f5631bb050f7bd85aa475a7e2b792837baa8707e|
|Tonight's Stress|51e45ef6063d386664500bcdea228d936324f466|
|AGENT_WORKFLOW.md|e6668192f4c7b6f1821fa906962fcccef3ede845|
|Group/checkpoint focus|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|Quality-aware plan|b91b4c0e561dcb126a9faf518a4f1608da84d10f|
|D31 baseline|eec82d958a24e8657cc14808471ab1b536754822|
|Decode README|a20c2f9e02085ef81c8ea0af8eb2aced4a7fee10|
|Decode results|7a34d3ca10384c7784cf60bdb9019b385d128fef|
|Evidence guide|8e04a3712ecc20ec10f6a05d86f91f5c785c3757|
|Event validation|e1ef8c088417b7e7479363829cb0f814b7431e34|
|Event launch|07da496be4fae637fa28486fd0c817a46f7da166|
|MAT16 handoff|a822135d56d0e429f970716e6c6e8012591fa18c|

Only this dated Alternative Search report is added to main. RESEARCH_CONTEXT, core, CURRENT, implementations, experiments, running processes and scheduler remain unchanged.
