# PIEC Alternative Search — DUE provenance and trusted tree cuts

**Night: 2026-11-01 KST. Status: research report; new policies and intermediate cuts are PROPOSED.**

**A genuinely competitive alternative exists:** stop the checked PUM tree at an explicit boundary and finish with trusted **DATA-only** reduction. The already measured external-final-merge endpoint supports the low-p numerical target; intermediate cuts offer a concrete dependency-depth versus external-work trade-off. This does not establish a hardware winner or validate the preferred all-PUM hierarchy. A second, cheaper policy alternative—carrying DUE history and disabling ancestor correction after it—blocks tonight's check-only failure, but can also destroy beneficial healing. It merits a small discriminating control, not adoption. An extra checksum fed into the ordinary decoder does not automatically solve inherited wrong codewords.

## 1. Decision context and evidence freshness

The governing [CURRENT](../CURRENT.md) prioritizes added GEMV latency, actual correction invocations and total normal-check/solver/queue/readiness/control area. Complete signed products and all reductions in PUM remain the primary proposed vehicle; the separate verifier/corrector is healthy. External aggregation was explicitly reopened as a comparator. No final architecture is selected.

The retained scope is signed INT8, exact T=0, no PIEC retry, healthy W/x/control, COPY/MOV/NOT, capture and external correction/feedback; data and checksum MAJ operations are faultable. DUE publishes the **entire original received tuple**, including checks, and computation continues. No clipping, gold replacement, hidden numerical threshold or arbitrary control-fault model is introduced. The transferred IID probabilities p=1.7e-6 and 2.6e-6 are approximate PuDGhost Fig21 GEMV geometric-mean proxies, not calibrated physical CS channels.

Tonight's [Explore](2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md) derives inherited-state recurrence and fixed-code kernel blindness. [Stress](2026-11-01_02_stress_check_only_inheritance.md) adds a sharper case: two DATA-exact/CHECK-bad raw-DUE children cause a healthy parent corrector to introduce wrong DATA. These are exact tuple-level witnesses, not measured occurrence rates or one-MAJ realizations. They do not violate supported-radius SEC correctness.

Evidence has advanced beyond Explore's running-predecessor snapshot:

| Read source / condition | Current evidence | Permitted conclusion |
|---|---|---|
| EXP31-02, external-final-merge Wx SEC g8/L2, p1.7e-6 | 1994/1998/2000 successes of 2000 at 1/2/3%; pointwise one-sided 95% lower at 1% = .994087448 | Numerical 99% target supported for that frozen cell/population |
| Same architecture, SEC g16/L4, p2.6e-6 | 315/1983/1996 of 2000 | 1% excluded; 2% unresolved; 3% supported |
| Fully-PUM hierarchy SEC g8/L4, p2.6e-6 | 48/128 at 1%, refinement only | Named cell unfavorable; no hierarchy heldout certificate and no universal SEC rejection |
| Fully-PUM TEC g4/L2, p2.6e-6 | Linked analytical sufficient whole-exact lower approximately .9962597 | Conditional model existence point; no measured latency/area winner |
| EXP31-03 | PROPOSED / HANDOFF_READY; analytical preflight only | Heavy execution, native timing and synthesis not started |

Sources: directly CURRENT-linked [EXP31-02 README](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md), [completed analysis](../../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md), [audit receipt](../../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json), and [EXP31-03 handoff](../../30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md). All heldout P0 exact-match counts are zero: quality success is not exact restoration. Low-p Wx M0/M1 succeed at 3% in 1592/2000, so baseline failure is not assumed at every tolerance. The two measured architecture rows use different g/L/p; neither can be compared causally with 48/128. TEC has pilot n32 only in EXP31-02; missing heldout is missing evidence, not measured failure.

## 2. Literature and standard facts, kept separate from proposals

**Literature fact — actual outer encoding:** Forney's *Concatenated Codes*, RLE TR440 (1965), §1.2 pp3–4 and §6.1 p75, treats the inner coder/channel/decoder as a channel on which an additional outer code operates. An inner decoder's wrong guess can be an outer error. Repeating the same constraints is not this extra encoding. Its communication-channel results do not certify the PUM producer. [Primary report](https://ntrs.nasa.gov/api/citations/19660011586/downloads/19660011586.pdf?attachment=true).

**Standard fact — explicit error provenance:** CXL Specification revision 1.1 (June2019), §3.3.5/Table32 p66, includes a Poison field in a data response. Section11.2.2.1 p196 requires uncorrected memory data to be returned with poison and gives the requester responsibility for handling it. This versioned precedent separates data transport from its reliability status; it specifies no PIEC arithmetic guard. [CXL Consortium specification](https://computeexpresslink.org/wp-content/uploads/2024/02/CXL-1.1-Specification.pdf). Intel's June2024 Xeon6 RAS technical paper §3.2 p9 similarly describes poison status travelling and being stored with data. [Intel primary technical paper](https://cdrdv2-public.intel.com/825951/Intel%20Xeon%206%20RAS%20Technical%20Paper%20June%2028%202024.pdf). Neither establishes native MIMDRAM metadata support.

**Literature fact — a legitimate compute boundary:** MVDRAM v1, §IV and §VI-C, computes partial sums in DRAM and aggregates them in the processor; §VII partitions its inner dimension at128. Its dual-track implementation uses MAJ3 and MAJ5, and its reliable-column selection is a different physical reliability approach. These facts motivate considering an external boundary, not transplanting its timing, error-free-column claim or MAJ5 behavior into this IID MAJ3 experiment. [Primary paper](https://arxiv.org/html/2503.23817v1).

The following mechanisms, controls and cut formulas are **new proposals or deductions for this pass**, rather than claims that these sources implement them.

## 3. Alternative A — retain DUE provenance; suppress ancestor correction

### Precisely defined proposed policy

Attach a healthy logical history bit tau to each committed tuple. It describes decoder history, **not whether DATA is wrong**.

1. Form a parent's actual raw PUM tuple from its actual committed children.
2. If either child has tau=1, publish that parent's entire raw tuple, label the action PROPAGATED_DUE, and retain tau=1. Do not run an active correction or clear history merely because its syndrome would be zero.
3. Otherwise run the unchanged exact decoder. On ordinary DUE, publish the original whole raw tuple and set tau=1; on PASS/CORRECTED publish its ordinary whole result and tau=0.

The flag can gate a verifier request before syndrome service. It cannot bypass PUM DATA/CHECK arithmetic under this definition. Capture/commit/readiness still preserve coherent state. PROPAGATED_DUE must be counted separately from a newly observed local decoder DUE. This is an optional policy arm; the canonical baseline remains unchanged.

### Exact benefit and exact harm

Use the small illustrative SEC code K=[[1,1],[1,2]], H=[K|-I], tuple order DATA1,DATA2,CHECK0,CHECK1. Entries below are errors relative to intended tuples; choose healthy child DATA=(1,0) each, so intended parent DATA=(2,0) and the quality denominator is nonzero.

| Deterministic control | Child A / B raw errors | Baseline healthy parent | Guarded healthy parent |
|---|---|---|---|
| Stress check-only poisoning | (0,0,1,3) / (0,0,3,1), both DUE | Raw (0,0,4,4); subtracts DATA error -4; publishes (4,0,4,4), valid but wrong | Retains raw (0,0,4,4); DATA exact, history retained |
| Beneficial healing lost | (1,1,0,0) / (3,-1,0,0), both DUE | Raw (4,0,0,0); removes DATA error +4; publishes exact zero error | Retains DATA error (4,0), history retained |
| Unflagged wrong valid child | Child error (1,0,1,1), exact sibling | PASS, inherited wrong codeword | Same PASS; no DUE history exists to trigger the guard |

New BigInt reference checks reproduce the first two transitions and the one-coordinate decoder decisions. The third follows directly from H(1,0,1,1)=0. The first control establishes the intended benefit; the second rules out numerical non-degradation even with healthy parent arithmetic. In a 4K output, these magnitudes would need actual whole-vector scoring; no frequency or quality rate is assigned to them. Production K and primitive-site reachability require their own checks.

**Derived guarantee:** on the original sufficient event that every node, starting from exact children, stays within its supported correction radius, no DUE occurs and every history bit stays zero. The policy behaves identically and retains that sufficient exact-event bound. Under a fixed-graph, time-independent semantic-fault coupling, the policies also agree whenever the baseline has no DUE anywhere. Thus the absolute difference in a quality-success probability is at most P(baseline has some DUE). That quantity is not measured here and need not be small across a million checks.

**Trade-off:** the policy prevents inherited DUE checks from steering a later correction, while sacrificing all healing and fresh local correction on flagged ancestry. It does not detect an earlier miscorrection with tau=0. Raw-DUE DATA can be exact, or can be badly wrong; the flag is not a certified erasure location. A tuple-level flag cannot be charged as one known faulty DATA symbol.

**Cost:** one protected logical bit per live tuple plus routing, OR/gating, response ordering and queue/readiness integration. This is not a one-transistor or one-bit physical-area claim. If Bypass ancestors avoid normal service, normal requests become C minus the number actually bypassed. Alarm solving and corrective writeback at those nodes are also avoided; raw commit and all PUM arithmetic remain. Native row-wide feedback granularity may limit physical savings. No service reduction can be converted to latency or area without the finite scheduler and RTL.

**Disposition:** conditionally competitive within the all-PUM vehicle if harmful post-DUE corrections and their service dominate the healing it removes. No new quality certificate. The two opposite controls are enough to discriminate the policy's semantics without another broad campaign.

## 4. Alternative B — end the PUM tree at a trusted DATA reduction boundary

Define **S**, the complete-term span of a cut subtree, with L<=S<=N and S/L a power of two. S is a new cut coordinate, **not MVDRAM's physical chunk B**. Check every node inside each S-term subtree as before, including its cut root. Export its published DATA and sum those values in healthy exact external arithmetic. Do not use the inherited CHECK fields to perform another ordinary correction above the cut.

This last condition matters. Moving a tuple addition to healthy hardware while retaining the same parent decoder still permits Stress's check-only poisoning. DATA-only accumulation removes those parent decisions. It also removes parent healing, including Alternative A's second control. Wrong cut-root DATA, including accepted kernel errors, survives unless numerical cancellation occurs.

### Structural cost model

For divisible power-of-two geometry, r=2t checks and G=M/g:

~~~
fully-PUM normal checks:       C_full = G(2N/L - 1)
cut-tree normal checks:        C_cut  = G(2N/L - N/S)
checks removed:               G(N/S - 1)
checked depth below cut:      1 + log2(S/L)
external DATA additions:      M(N/S - 1)
exported cut DATA scalars:     MN/S
~~~

The external additions are ordinary growing-width scalar additions, not PUM MAJ commands. Above-cut PUM DATA/CHECK field additions are removed, with logical count (g+r)G(N/S-1); their widths and mapped command schedule still determine actual work. Bottom product/checksum-source generation is retained.

New exact counts for4096², SEC g8/L4:

| S | Normal checks | Checked path depth | Removed upper checks | External DATA additions | Cut DATA scalars |
|---:|---:|---:|---:|---:|---:|
|4096, full PUM endpoint|1,048,064|11|0|0|4,096 final outputs|
|64|1,015,808|5|32,256|258,048|262,144|
|16|917,504|3|130,560|1,044,480|1,048,576|
|4, external block endpoint|524,288|1|523,776|4,190,208|4,194,304|

S64 removes six checked levels but only about3.08% of normal calls. It might help dependency latency without much throughput/area relief; external aggregation could erase that benefit. Cutting at L removes nearly half the checks but exports many more partials. Smaller S does not give a free monotone quality or performance improvement.

For the measured low-p SEC g8/L2 external endpoint, S=L=2 gives1,048,576 decisions, versus2,096,640 at the matched full-PUM g8/L2 structural endpoint. It is **not** the S4 row above. Its heldout numerical evidence makes this a credible competitor under the reopened compute boundary; the new intermediate S16/64 policies remain unmeasured.

### What must be charged

Replace above-cut PUM reduction/verification/feedback dependencies with collection, packing, external adder service, finite queues and output readiness. Charge trusted adder width/lanes/area, memory ports and transport latency; no reduction is free because it is healthy. Sources/check state inside the cut remain unchanged, while a streaming external accumulator may reduce retained frontier storage or instead serialize work. Both possibilities require an actual mapping. Summing N/S arbitrary signed w-bit cut DATA words safely needs w+ceil(log2(N/S)) signed bits; derive actual per-level bounds rather than assuming only clean-value extrema.

Use a distinct architecture and M0 ID for each cut. Compare ECC with a natural-width no-check graph using the **same cut**, and compare whole architectures separately against canonical all-PUM M0. A changed fault graph, reduced arithmetic exposure and changed baseline must not be described as ECC improvement alone.

**Disposition:** genuinely competitive comparator, especially where the measured external endpoint already supports quality. It relaxes the primary all-PUM requirement and must stay explicitly labeled. No claim that S64 attains99%, that hybrid quality dominates, or that this architecture explains the hierarchy48/128 result.

## 5. Alternative C screened out — fresh checks inside the old decoder

A different grouping or row basis only helps inherited blindness if it introduces information that was not derived from the already corrupted committed tuple. For intended y, old encoding E_K y=(y,Ky), and inherited error E_K v, every same-code check sees zero syndrome. Re-encoding the received DATA with a different K merely encodes y+v again.

Suppose a genuinely fresh row a is computed from pristine source (aW)x and appended at the root. Even then, feeding it into an ordinary expanded bounded-distance decoder is unsafe. With old residual (v,Kv) and an exact fresh check, the expanded syndrome is:

~~~
old rows: 0
new row:  a v
~~~

The decoder can explain this as a single error -a v in the new check field, change that field, and keep wrong DATA. Root's exact reference reproduces v=(4,0), a=(1,-1): received error (4,0,4,4,0) becomes (4,0,4,4,4), now a valid expanded wrong codeword. More generally, m fresh rows with m<=t can all be absorbed as correctable new-check errors. m>t removes this particular argument, not every alias.

A fixed one-row detector also has nonzero integer null directions when g>=2. An **immutable detect-only comparison** with an independently computed reference can catch v when av!=0, but a mismatch does not identify which faultable producer is wrong. Generating the reference in faultable PUM needs its own fault/alias analysis; computing it in trusted logic adds source storage, dot-product and verification work. Same-H root TEC without fresh independent information cannot recover an inherited old-codeword error.

Under the current raw-DUE return rule, detection alone does not change the final DATA vector or improve the relative-L2 metric. Retrying, dropping outputs or replacing them with gold would change the authorized problem. A truly separate outer code over independently encoded data, with a stated new support bound, is a different and more expensive construction; Forney's outer-code fact does not supply that bound for free.

**Disposition:** useful diagnostic or future separately specified outer-code direction; not a competitive numeric-quality alternative in this pass. No extra code campaign is proposed. Deterministic group remapping is likewise not credited with an IID BER reduction; correlated physical mapping evidence is presently unavailable.

## 6. Comparison on the required axes

| Approach | Fault coverage | Miscorrection / SDC risk | Retry behavior | Precision / threshold | Storage / compute / service | Implementation complexity |
|---|---|---|---|---|---|---|
|Current checked all-PUM SEC; TEC fallback|Correct supported local role errors including check faults; whole-tree exact sufficient event remains valid|Out-of-radius guesses and inherited valid-wrong tuples remain possible; healthy parent can act on inherited bad checks|None; whole raw tuple on DUE|T0 exact integers; arbitrary received-word and solver widths required|C_full normal calls plus alarms, full feedback, checksum sources, queues; TEC adds equations/solver work|Current reference semantics; finite service/native/RTL still OPEN|
|A: DUE-history correction guard|Same sufficient all-in-radius event; contains the specified post-DUE rewrite pathway|Blocks check-only poisoning; loses useful healing and cannot see unflagged wrong codewords; no global quality dominance|None; whole raw tuple and sticky history continue|No new numerical threshold; same field widths; flag has no numeric truth meaning|Adds metadata/control; bypass can remove external checks/solves above flagged nodes; all PUM arithmetic retained|Small logical change, but atomic state/status and native feedback granularity need validation|
|B: checked subtrees plus trusted DATA-only top sum|Protects within cut; avoids new above-cut PUM errors and above-cut correction poisoning|Wrong cut DATA persists; parent repairs removed; cancellation possible|None; DUE cut-root DATA still included|Exact external growing-width sum; T0 inside cut; no clipping|Fewer checks/dependencies; adds trusted additions, partial export/ports/queues; depth gains are not measured latency|Simple arithmetic boundary, larger placement/service change; distinct M0 required|
|C: independent root witness, detect-only|Detects only residual directions visible to correct fresh reference|Fixed-row kernel and reference faults remain; ordinary decoder can erase new evidence|None under retained scope|Exact comparison and sufficiently wide independent computation|Extra encoded source/reference generation and root comparison; no numeric improvement by itself|Additional producer/trust boundary; separate outer repair would require a new validated decoder|

The source TEC all-PUM example has4,193,280 normal calls versus1,048,064 for the SEC g8/L4 example; path depths12 versus11. This illustrates why normal service, replication and widths matter more than a support-count or depth ratio. Neither row is a native cost measurement. Stress's illustrative g8 syndrome needs35 signed bits; no fixed34-bit port is assumed for any proposal.

## 7. One smallest next task

**PROPOSED — extend the existing EXP31-03 inherited-state audit with one bounded provenance-versus-healing control table.** Do not launch a new Monte Carlo grid or alter the completed predecessor.

First retain the three deterministic controls in §3 and the fresh-check absorption control in §5 as small exact reference invariants. Show child status/history, original raw parent tuple, candidate/returned full tuple, changed DATA/CHECK fields, and final DATA correctness separately. Include a clean/all-in-radius case to verify identical behavior.

Then, only on the already predeclared diagnostic trace IDs and available lossless replay state, classify baseline post-DUE ancestor actions as DATA harm, DATA healing, inherited wrong-codeword preservation or neutral. Report signed residuals and their whole-vector cross terms, normal/alarm/commit service and the number of potentially bypassed ancestors. This baseline classification is an attribution screen, **not a counterfactual guarded success rate**: once feedback diverges, later arithmetic must be evaluated on the guard's own operands with matched semantic fault draws. Copying baseline additive errors is invalid.

If the retained evidence cannot reconstruct the needed ancestry, report the precise observability gap; do not create dense PASS logs or claim the audit ran. No fresh draws, n change, queue update or heavy execution is authorized here. Existing EXP31-03 remains PROPOSED.

Decision rule: pursue A only if actual harmful post-DUE service is material relative to healing and unflagged kernel escapes; retain all-PUM SEC/TEC otherwise. Keep B's audited external endpoint on the architecture frontier, and evaluate an intermediate cut only if the finite critical path is dominated by upper dependencies after charging external work. C does not enter the numerical frontier without a new output-changing mechanism. These are proposal filters, not new confirmed decisions.

## 8. Verification, read scope and provenance

New work here comprises exact in-memory BigInt decoder/control checks, cut-count arithmetic and independent analytical review. **Zero new Monte Carlo attempts, no primitive reachability claim, no native benchmark and no synthesis.** The completed run's audit JSON was parsed for status/count/provenance summaries; this is not a second audit of its raw vectors.

Main source snapshot on entry: 425ff00f5357669bc8f42db259a9a1e743132c3f. Required context/core blobs were freshly fetched and reconciled as identical to the preceding complete reads. CURRENT and both tonight reports were read; CURRENT/Stress's completed-predecessor update supersedes older RUNNING language in Explore and frozen handoffs/configs.

| Required source | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|6a20f9d99020c90f0b6dc20e1a5b236e2b579466|
|00_core/CLAIMS_EVIDENCE.md|8e7841e166f1c8eb6ccb50d26d33965391fa6c58|
|00_core/OPEN_QUESTIONS.md|be915a2002ba82cb738599567add21a8671a15ca|
|00_core/ROADMAP.md|08d5498d38134badf0c02b96b1e458e5efaec232|
|10_workspace/CURRENT.md|ea0e365c0649c689b772d0a73c2134167c551ea6|
|Tonight01 Explore|84b325bd37a442b5e57b4ad7e931732f203f447f|
|Tonight02 Stress|21b34a13bbc67e1b9a248588831e2f8dc6b55281|

Additional repository reads were only directly CURRENT-linked AGENT_WORKFLOW, EXP31-02/03 README/task/config, completed ANALYSIS_KO and its audit receipt. Workflow SHA f75dbcf591c97313d255b6a8dfc23e78375a149f; EXP31-03 README/task/config SHAs 47077640c524f3221c56acaa831ff8448c5975e5 / 48d84c8fa2fdc83812ce60008659345dac68c06d / 53c46e827d113afb57656beda042408d9e0bf9bd; EXP31-02 README/task/config SHAs 906761a0849178d50f40a28bbf041af1b56f14f0 / 20ee39c50da6f59ddfc79d814222b7107722b4f0 / b2852eedf301e7ec8576f3b1c0b7dc0160452d78; analysis/audit SHAs f63118d086e4f924c1eaa1e7661580831f4d2d0f / bc48e669f19cde0d5cd85afb52aa31f0a0eb364d. No unlinked production source, nested manifest/nomination, old nightly chain or raw archive was opened. External research used the primary papers and versioned standard linked above.

Only this dated report is written directly to main. Context/core, CURRENT, experiment implementations/statuses, schedules and CONFIRMED decisions are unchanged.
