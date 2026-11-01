# Alternative Search — detection-biased checks and exact moment decoding

**Night: 2026-11-02 KST. Status: ANALYTICAL / PROPOSED.**

**Conditional competitive alternatives were found, but no new cost/quality winner was established.** The strongest reliability-policy alternative spends the same four checks on single-symbol correction and guaranteed two-/three-symbol rejection. It blocks the three-check parent poisoning from tonight's Stress pass and can simplify trusted arithmetic, but loses legitimate two-symbol repair. A separate check-aware locator decoder can preserve full DEC's decisions while replacing augmented-pair search with six candidate families for the declared large-g moment matrices. It addresses service complexity, not SDC. Neither changes the frozen running campaign or establishes99% GEMV quality.

## 1. Governing question and current evidence

D30 in [RESEARCH_CONTEXT](../../RESEARCH_CONTEXT.md) and [CURRENT](../CURRENT.md) fixes the primary model at p=1.7e-6, the approximate PuDGhost Fig21 CS-1 GEMV graph-IID MAJ3 proxy, not measured physical MIMDRAM reliability. The candidate performs complete signed INT8 products and all balanced growing-width reduction in PUM, first checks after L completed terms and checks every later merge/root. g2 is reference, g4..64 primary, g1 excluded; no bitplane verification.

T=0, separate healthy verifier/corrector, healthy inputs/control/COPY/MOV/NOT/capture/feedback, no retry/clipping/gold substitution, and complete original raw DATA+CHECK return on DUE or an unmaterializable replacement remain the baseline. Quality is P(final relative L2<=1/2/3%)>=99%. Added GEMV latency, actual correction/feedback and total circuit size lead selection.

The new [EXP-20261101-01 README](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md) publishes RUNNING from2026-11-01 23:51:04KST, source b5868c0, one frozen6h launch, original deadline2026-11-02 05:51:04KST. This report uses that published status only. Historical prelaunch/pending labels in context/config/catalogue do not overturn it. No live process, progress endpoint or run manifest was queried; no producer, source, seeds, admission or deadline was changed.

Tonight's [Explore](2026-11-02_01_explore_dec_reliability_cost_gap.md) and [Stress](2026-11-02_02_stress_dec_added_check_aliases.md) establish the decision gap:

- DEC's four-check structure can uniquely correct two augmented numeric symbols, including check errors, but extra faultable check computation changes exposure and widths.
- Added checks can make an individual DEC outcome worse than SEC. Healthy DEC parents can also rewrite exact DATA using inherited bad checks.
- Correct supported-radius cases can overflow a naive signed64 two-support implementation before a wrong candidate is rejected. This is a precision gate, not a finding of a production bug.

The directly linked completed partial [EXP31-03 analysis](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md) and [machine summary](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json) contain the following selected-p refinement evidence:

| g8 profile, each n64 | 1/2/3% successes | Mean MODEL latency | Mean CORRECTED / DUE |
|---|---|---:|---:|
| SEC L1 |63 /63 /64|113.079547ms|11,306.266 /216.969|
| SEC L2 |60 /61 /62|112.817363ms|11,255.234 /466.031|
| TEC L1 |64 /64 /64|190.325989ms|17,906 /0|
| DEC |unmeasured in this predecessor|OPEN|OPEN|

M0's MODEL mean is77.098038ms at nominal500MHz. The predecessor is PARTIAL_WITH_PRESERVED_RESULTS:1325 attempts/3975 paired outputs, no heldout, Stage0 coverage3/16, saved-evidence audit PASS. Its5300 timing records and six generic RTL variants are bounded deterministic postprocessing, not new quality draws. Even64/64 has one-sided95% lower .9542702977. Generic pipelined g8 SEC/TEC counts96,962/358,513 are not PDK area or achieved-frequency evidence, and cannot be averaged into DEC.

The g4/L2 and g8/L1,L2 anchors remain first comparisons. The234-cell catalogue records requests, including39 unavailable large-g TEC cells; it is not234 measurements. No old external-merge result is imported into this fully-PUM qualification.

## 2. Prior work and standards boundary

**Literature fact:** Hamming's1950 paper, printed p156 after Table V, explicitly describes distance-five redundancy as usable for double-error correction, or single-error correction with triple-error detection, or detection alone. The correction-versus-detection allocation below is classical; the new work is its exact application and cost boundary for the current integer producer. [Original-paper full-text mirror](https://studylib.net/doc/27651164/hamming1950), [publisher record](https://onlinelibrary.wiley.com/doi/10.1002/j.1538-7305.1950.tb00463.x).

**Literature fact:** Forney's *Concatenated Codes*, TR440, §4.3–4.4 pp41–43, uses syndrome-Hankel structure and an error-locator polynomial to determine errors. Vetterli, Marziliano and Blu likewise describe annihilating/locator filters for sparse reconstruction. These motivate a structured solver, not an unchanged import of finite-field BCH or noisy signal-processing algorithms. The integer/check-coordinate case split in §4 is derived here. [Forney primary report](https://ntrs.nasa.gov/api/citations/19660011586/downloads/19660011586.pdf?attachment=true), [authors'2002 paper page](https://bigwww.epfl.ch/publications/vetterli0201.html).

**Standard fact:** CXL revision1.1, §11.2.2.1 p196, returns uncorrected memory data with poison and assigns handling to its consumer. This is a versioned precedent for keeping data and reliability status distinct. It neither authenticates an integer checksum nor supplies a PIEC correction guarantee. Detection here continues with the required raw tuple; it does not silently discard or retry a GEMV. No new CXL interface or fault model is proposed. [CXL Consortium specification](https://computeexpresslink.org/wp-content/uploads/2024/02/CXL-1.1-Specification.pdf).

All remaining formulas and policies are **DERIVED** or **PROPOSED**, not measured literature performance.

## 3. Alternative A — use four checks for correction radius one

### Definition and exact coverage

Keep the same qualified four-row K and H=[K|-I4], source R=KW, PUM computation, normal four-equation syndrome and tuple formats. Change only the healthy decoder policy:

~~~
all four syndromes zero: PASS
otherwise find an exact one-coordinate augmented error candidate
accept only after full four-equation equality and legal replacement checks
if no such candidate: DUE, publish the entire original raw tuple
~~~

This is **four-check radius-one decoding**, not a DEC implementation satisfying the current two-symbol gate. It must be a separate policy identity, never substituted for the frozen DEC producer.

If every four columns of H are independent, a nonzero kernel vector needs at least five coordinates. Therefore:

- Every one-symbol error is corrected, including any check symbol.
- Every two- or three-symbol error is rejected. A false radius-one correction would leave a nonzero kernel vector on at most3+1=4 coordinates.
- Four-symbol errors can still miscorrect, and an inherited wrong valid codeword remains invisible.

These are augmented **integer-coordinate** claims over exact, non-wrapping arithmetic, not counts of MAJ faults. Four faulty checks can still fool it: CHECK errors(1,1,1,1) and exact DATA have syndrome minus the node1 DATA column, so radius-one correction can introduce DATA1+1.

### Direct response to Stress, with a losing control

Use the declared positive-moment K column(1,i,i²,i³), g16. All vectors below are errors relative to an intended codeword. A nonzero intended DATA vector can be chosen by translation; no physical frequency is assigned.

| Raw error | Ordinary DEC | Four-check radius one |
|---|---|---|
| DATA exact, CHECK errors(1,1,1,0), syndrome(-1,-1,-1,0) | Chooses DATA1=-1 and CHECK3=-1; creates DATA1+1 and a wrong valid tuple | DUE; preserves exact DATA and original bad checks |
| DATA1=+1, DATA2=+1, healthy checks; syndrome(2,3,5,9) | Repairs both DATA symbols | DUE; loses useful restoration |
| Stress added-check alias: DATA1=+1, CHECK2/3=+1; syndrome(1,1,0,0) | Repairs the originally healthy CHECK0/1, retains wrong DATA | DUE; still retains wrong DATA, so no immediate numeric gain |

The first row is exactly the healthy parent input produced by Stress's two raw-DUE children. The policy removes that harmful rewrite. The second rules out quality dominance. The third distinguishes a safer acceptance decision from actual reduction of the output error.

New bounded reference checks covered all40 signed unit single-symbol cases,760 signed unit two-symbol cases and9120 signed unit three-symbol cases at g16, with zero violations of the stated coverage. The three table transitions were checked against an exact two-support reference. These are algebraic decoder controls, not native fault realizations or Monte Carlo attempts.

### A concrete precision/service trade-off

For the positive-moment variant, a DATA correction amplitude is delta=s0 and its locator is i=s1/delta. Require nonzero delta, exact division and1<=i<=g. Check the actual replacement DATA word fits signed28 bits **before** weighted validation. Since received and replacement DATA both fit, |delta|<=2^28-1. Then for g<=64, i³|delta|<2^46. Validate s2=i²delta, s3=i³delta and all four equations. Check-only axis candidates require explicit handling; s0=s1=0 is not a clean shortcut.

Using the catalogue's arbitrary received-word bounds, the largest syndrome magnitude guards at g16/32/64 are6,880,537,608,192;107,786,499,260,416;1,706,579,485,261,824. Initial sums, bounded-locator arithmetic, check-only replacements and the gated one-DATA rechecks fit signed64 in this specified reference sequence. This avoids the two-support Cramer path whose conservative divided-recheck guards are70/80/90 signed bits.

This is an algorithm-specific proof, not certification of a production implementation or compact small-g solver. Range-check the replacement, not whether the correction delta fits the destination width. Exact signed operations must be widened before use.

**Cost consequence:** same four check streams, source storage, PUM exposure, normal syndrome work, capture and raw/accepted tuple size as DEC. Only pair-location/two-error repair logic and associated trusted alarm service can disappear. At g8 the catalogue still declares356 root bits and116 source-role bits; ordinary SEC is288/88. No SEC storage or PUM-work saving is claimed. Fewer local acceptance cases need not imply fewer whole-producer repair invocations after state divergence.

**Disposition:** a conditional competitor when harmful out-of-radius rewrites and pair-solver cost outweigh lost two-symbol healing. It does not inherit DEC's all-nodes-within-radius-two sufficient bound, and its extra faultable rows prevent importing an ordinary two-check SEC bound unchanged. Whole-GEMV quality remains unmeasured.

## 4. Alternative B — preserve DEC, replace pair search with a check-aware locator solver

This is a trusted-service alternative for the declared **positive-moment g16/32/64** matrices. It does not automatically apply to compact-prefix g2/4/8, or an actual frozen matrix variant with different coefficients.

Write the four syndromes as

~~~
s_k = sum_i a_i i^k - b_k,   k=0,1,2,3
~~~

where a_i are DATA error amplitudes and b_k CHECK errors. A radius-two candidate has zero, one or two nonzero DATA coordinates. Search these **six families**:

| Family | Proposed reconstruction |
|---|---|
| Only CHECK errors | If nnz(s)<=2, use b=-s |
| One DATA, possible CHECK0 error | i=s2/s1; a=s1/i |
| One DATA, possible CHECK1 error | i=s3/s2; a=s0 |
| One DATA, possible CHECK2 error | i=s1/s0; a=s0 |
| One DATA, possible CHECK3 error | i=s1/s0; a=s0 |
| Two DATA errors | Use the quadratic locator below |

For the mixed branch omitting moment ell, set b_ell=a*i^ell-s_ell and all other check errors zero. Reject zero denominators/invalid ratios as appropriate; enforce exact integer amplitudes and locators1..g. The three unaffected moments must all agree.

For two distinct DATA locations:

~~~
D = s0*s2 - s1*s1
u = (s0*s3 - s1*s2) / D
v = (s1*s3 - s2*s2) / D
~~~

Require D!=0 and exact divisions. Bound3<=u<=2g-1 and2<=v<=g(g-1) **before** forming the discriminant. Require two distinct integer roots i,j in1..g of z²-u*z+v, then a=(s1-j*s0)/(i-j), b=s0-a, with exact division.

Every candidate must reproduce **all four original syndrome equations**, have total augmented support<=2, and follow the same materializability/full-tuple fallback rules. Deduplicate full correction vectors, not support labels. D=0 alone does not identify a singleton; checker-error branches still matter. No floating ratios, approximate roots or tolerance is permitted.

### Why the result can be exactly equivalent

Any true radius-two candidate has:

- Zero DATA errors: at most two nonzero syndrome axes.
- One DATA error: at most one CHECK error; one omitted-moment branch sees three exact geometric moments and reconstructs it.
- Two nonzero DATA errors: no CHECK errors, and D=a*b*(i-j)²!=0, so the quadratic reconstruction recovers the two locations and amplitudes.

Conversely, full validation admits only a genuine radius-two solution. The qualified four-column independence makes it unique. Preserve the baseline's unmaterializable-candidate diagnostic as well as its unchanged raw return.

An independent bounded BigInt differential review compared this case split with exhaustive decoding on2022 abstract controls, including arbitrary small syndromes, signed supports, extreme-width invalid candidates and both Stress fixtures, with zero disagreements. These are not producer samples. The alias(1,1,0,0) still repairs CHECK0/1; the parent-poison syndrome still selects DATA1/CHECK3. **The alternative intentionally preserves those risks.**

### Cost and precision limits

| g | Nonempty supports of size<=2 in exhaustive search | Proposed families |
|---:|---:|---:|
|16|210|at most6|
|32|666|at most6|
|64|2346|at most6|

These are hypotheses, not cycles, speedup or area ratios. Exact division, root finding, control and validation can dominate. Normal checking, source R, all PUM operations and feedback traffic are unchanged; only trusted alarm implementation changes.

If |s_k|<2^52, each determinant/numerator magnitude is below2^105. Signed128 suffices for this reference with g<=64, provided u/v are range-gated before squaring. An invalid quotient can itself be very wide; squaring it first can overflow. A speculative mixed-branch CHECK amplitude can reach (64³+1)S before validation, where S=max|s_k|; it must not be assigned a two-DATA amplitude bound. Bounded locators still keep all speculative products and full rechecks within signed128, with a safe recheck magnitude envelope below2^78. Validate the mathematical candidate before assigning the baseline's unmaterializable status. This is **not automatically a narrower circuit** than Cramer enumeration.

If the exact node decisions and statuses match, stateful child feedback matches by induction for identical primitive draws in the declared time-independent IID graph. Thus whole-producer DATA quality can be preserved while service changes. A timing-dependent physical channel would need separate validation; no native speedup is inferred.

**Disposition:** conditional competitive corrector simplification with unchanged reliability. Prefer this route over adding more faultable redundancy when alarm-service complexity, rather than missing correction coverage, is the bottleneck. It requires its own reference/RTL qualification and cannot be silently introduced into the active run.

## 5. Secondary screen — static strength by tree level

A genuine placement alternative is DEC below a fixed height and SEC above it, with literal nested checksum rows. For P=N/L first-check leaves per group and DEC through height h (leaves height0):

~~~
DEC nodes/group = 2P - P/2^h
SEC nodes/group = P/2^h - 1
~~~

At g8,L1,4096²,h0 this means2,097,152 DEC and2,096,640 SEC requests. Direct normal Cy coefficient terms fall from134,201,344 for uniform DEC to100,655,104, about25%; request count is unchanged. Two upper check-word additions are removed per SEC node.

However, all four independent R product streams were still computed at the bottom. The first two DEC rows need not equal the existing SEC matrix: compact g8 prefix rows retain13/13-bit source checks rather than the catalogue SEC's11/13. Matrix/R/width/decoder identities must match. Rank alone is insufficient; the required square-minor property must survive.

Puncturing an accepted wrong DEC codeword yields a valid wrong SEC word, so inherited blindness remains. Rebuilding missing checks from received DATA adds no independent evidence. Reversing the ladder requires independently computed shadow check streams, largely retaining the added arithmetic exposure.

This needs an explicitly new level-schema contract; it cannot quietly discard fields from the frozen whole-tuple producer. It trades upper coverage/precision for upper arithmetic and service savings, while retaining lower source cost. **Deferred behind A/B and the pending actual DEC ledger; no new profile or quality prediction is proposed.** The previously discussed trusted external final reduction does not satisfy this night's all-reduction-in-PUM primary contract.

## 6. Required-axis comparison

| Approach | Fault coverage | Miscorrection / SDC | Retry | Precision / threshold | Storage / compute | Complexity |
|---|---|---|---|---|---|---|
|Current SEC/DEC/TEC|Qualified local radius1/2/3 over DATA+CHECK; exact-event induction conditional on all nodes|Outside-radius guesses and inherited wrong codewords remain; stronger code is not monotone per attempt|None; original whole raw tuple on DUE|T0; true solver/intermediate widths|Code-specific sources, PUM checks, queues and normal/alarm work; native claims separate|Actual matrix/producer/RTL gates required; DEC predecessor cost OPEN|
|A: four checks, radius one|Corrects1; guaranteed rejection of2/3 numeric symbols|Blocks demonstrated three-check poisoning; loses two-error repair; four-error aliases and valid-wrong inheritance remain|None; raw whole tuple continues|T0; specified moment gate fits64 with replacement-first checks|Same four-row PUM/storage/normal work as DEC; simpler potential alarm engine|New policy identity, one-coordinate validation; no DEC two-symbol gate claim|
|B: check-aware moment DEC|Identical qualified radius-two decisions|Identical SDC/miscorrection, including Stress controls|None|T0; exact divisions/roots; bounded signed128 reference|Same sources/PUM/capture; fewer candidate families, potentially wider expensive arithmetic|Structured family logic and full equivalence/RTL validation; large-g moments only|
|Level ladder, deferred|Radius2 below/radius1 above under nested declared codes|Punctured wrong codewords survive; upper repair capability reduced|None|T0; level-specific formats/solver bounds|Fewer upper check adds/normal terms; four lower R streams retained|New typed transition and matched matrices; not a frozen-run modification|

No row establishes a new physical error rate, measured native latency, achieved MHz, PDK area or real-model accuracy/PPL. None permits treating correction counts as final numerical success.

## 7. One smallest next task

**Retain Explore/Stress's post-publication, matrix-hash-matched comparison ledger as the only next task.** Do not poll or alter the frozen launch.

Add the §3 benefit/loss/alias controls as a small decoder-policy appendix and a clearly labeled column identifying where actual matrix evidence permits the §4 exact-service alternative. Use already published reference/callback records if available; if they do not retain the required syndromes or use a different matrix, report that precise gap. No new Monte Carlo, synthetic replacement for a missing anchor, heldout extension or new launch is required.

For A, score only local DATA preservation versus lost repair on the controlled tuple corpus; do not turn that into a whole-GEMV rate. Future global comparison would require its own downstream operands and primitive evaluation after the first differing feedback. For B, any disagreement in mathematical candidate, full returned state or status blocks the claimed equivalence; CPU runtime alone cannot establish circuit area or native GEMV latency.

This preserves the primary g4/L2 and g8/L1,L2 decision. Pursue A only if actual harmful corrections and circuit cost justify losing two-symbol repair. Pursue B where a measured moment-DEC alarm engine is expensive enough to justify its wider structured arithmetic. If the frozen results already settle the cost/quality gap or omit the relevant matrix, record that outcome without manufacturing another campaign.

## 8. Verification and source receipt

New work was exact in-memory decoder controls and integer bounds, structural/count arithmetic, and independent differential review. **Zero new fault samples; no heavy execution, timing replay, RTL synthesis, progress query or production-code audit.** All proposals remain unadopted.

Entry main head:356a423a175e35dc444e0e3c9128190119b8a62a. Required context/core changed to v0.19/D30; all changed lines were read and reconciled against preceding complete bodies. CURRENT and tonight's01/02 were read. The unchanged workflow was freshly fetched and matched the preceding full read.

| Required source | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|ac12aecd270f38373841820ec2c9383532b87212|
|00_core/CLAIMS_EVIDENCE.md|7e21611998268f87f776967d4499ccd4382982f9|
|00_core/OPEN_QUESTIONS.md|43f1266fe685a5512fe9b47a60e939f4718e9061|
|00_core/ROADMAP.md|95518e3e5d5120aec59609d386d262341814c44a|
|10_workspace/CURRENT.md|81d5750759620adbe97e6641fa367dbb477d2714|
|Tonight01 Explore|b1c53f84d78580d53917b76dc0030c2dcd358cac|
|Tonight02 Stress|b32246b7b1e25ef53578ca8e60703da8cbde45fc|

Additional reads were only directly CURRENT-named AGENT_WORKFLOW and new README/VSC_TASK/config/catalogue plus completed EXP31-03 RUN_ANALYSIS_KO/EXPERIMENT_SUMMARY/CONTINUATION_PROPOSAL. Workflow SHA:f75dbcf591c97313d255b6a8dfc23e78375a149f. New package SHAs:ef9ccbb3a8f018de8aa66a4ac56b77f8db6370e8 /99ac3b96ea0bda37a5ec66c6ca4ee2735e71c6fd /c97c5525cba7ecfb14f3cf76deb81b91798866dd /38f20c1608abca5107e31f96de5a9747dfc411a7. Completed partial summary SHAs:5cac688a65de2dbea4904f994988ec883e525af5 /671d4578a8c6adaa37e9d7babd736d2b43c75928 /123a47e8665e506a45ecf7f9804b59ba96505df0. All234 catalogue rows were parsed as declarations, not sampled results. No unlinked implementation/receipt, live manifest, process, nested raw trace or old nightly chain was opened.

Only this dated report is written to main. RESEARCH_CONTEXT,00_core,CURRENT, experiment state/source/seeds/results, schedules and CONFIRMED decisions remain unchanged.
