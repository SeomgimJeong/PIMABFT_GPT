# Synthesis — mixed-copy containment and independent clean-input boundaries

Date: 2026-11-10 KST. Trigger: 2026-11-09T21:32:04.106Z.
Repository: SeomgimJeong/PIMABFT_GPT, main.
Input HEAD: 4c38c64aff0986e88b5274d62269bb9b065586c8.
Status: scoped synthesis and one PROPOSED SMALL-validation refinement; no design promotion.

The most important result is a correction to the interpretation of copy-induced error: a CHECK-only runtime copy can leave raw DATA exact and still cause DEC to publish wrong DATA. The direct column-norm expression from Explore describes pre-decoder/M1 perturbation, not general final P0 quality. Stress's exact example gives10.482848%final error after0%raw DATA error, with no DUE.

The immediate uncertainty is whether the new mixed implementation actually contains eligible shared destinations with these consumer cones. That is a state/site-binding question before it is a probability question. No shared physical site, native fault occurrence, mixed success rate or final g/L winner was established tonight.

One next action is to refine the already planned SMALL validation of **EXP-20261110-01** with occurrence→destination-version→consumer provenance and raw→candidate→published→root outcomes. The [PROPOSED supplement](../../30_experiments/QUEUE.md#2026-11-10-synthesis-refinement--exp-20261110-01-small-occurrenceconsumer-gate) is attached to the existing parent queue item. **No new EXP ID is allocated.** Parent USER_REQUESTED_VSC_HANDOFF/NOT_STARTED and its fixed configuration remain unchanged.

## 1. Active decision: compare L1/L2 under the specific new fault profile

The [new README](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) and [config](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) are an experiment-specific extension of the older MAJ-only model. They do not retroactively change completed results or the canonical g4/L4/L8/L12 family.

| M,N;t,g,L | Logical checks/protected GEMV | Existing MAJ-only real10pair P0 ≤1% descriptive success | New mixed outcome | Immediate cost/reliability decision |
|---|---:|---:|---|---|
|4096²;2,4,1|8,387,584|99.280%of20,000|NOT_STARTED/OPEN|Checks each completed product, but may not expose pre-product shared-copy codeword errors or prevent out-of-radius CHECK-only miscorrection.|
|4096²;2,4,2|4,193,280|96.545%of20,000|NOT_STARTED/OPEN|Half as many logical checks; two-product state propagation and the same zero-sibling counterexample still require actual site/decoder analysis.|

The old percentages are fixed-pair descriptive results from the [completed MAJ-only publication](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md), not new mixed predictions, guarantees for every pair, or unseen-prompt quality. Fresh random-input results are not pooled with actual OPT inputs. Final relativeL2 thresholds1/2/3%are numerical targets, not model accuracy/PPL guarantees.

Keep signed INT8 W/x4096², DECg4/t2/r4, full products and all reduction in PuM, healthy exact host R0=KW0, exact T0 separate corrector, no numerical retry, whole original raw DATA+CHECK on DUE/unmaterializable correction, full atomic feedback before parents and all upper/root checks. DATA8/CHECK10,11,11,11 and growing signed product/partial widths remain; nominal clean root DATA28/CHECK30–31 is not permission to clamp dirty state. MAT16/512columns/128terms per MAT/256term tile and Q16/cohort ownership remain.

Packed W16MiB+R21.5MiB,33,554,432numeric products and33,546,240ADDs are baseline work/storage, not eligible-copy exposure counts. Costs still require actual AAP/LC/GB writes, normal calls, alarms/repairs, feedback, finite queue, stalls, parent waits and drain. Healthy native mode differences do not identify these mixed costs. Select a nondominated g/L only after matching workload, fault/state/decoder semantics, statistical target and complete added latency/repair/circuit cost.

## 2. The exact new injection boundary

| Channel | Probability/unit | Required state and chronology |
|---|---|---|
|W_INIT|1e-9/stored INT8 bit,134,217,728sites|Compute clean R0/gold first; then draw one trial overlay on W. All flips persist across that trial's reads.|
|MAJ3|1.7e-6/logical result bit|Compute from current operands, flip the logical sense result once, update all its destructive recipients consistently.|
|AAP|1e-10/effective eligible copy destination bit|Copy current source, then XOR actual destination; track the value consumed before overwrite.|
|LC_MOV|1e-10/moved eligible destination bit|Modify the completed destination state and propagate through its actual consumers.|
|GB_MOV|1e-10/moved eligible destination bit|Same destination-state rule for the corresponding movement occurrence.|

Initial x/R storage is healthy, but their runtime copies are eligible. AAP-lowered constants and scratch preparation are included. Independent INIT/NOT fault channels, permanent lanes, retention/read-disturb, address/control errors and physical cache-upset protection are not added. Separate corrector,capture and atomic feedback remain healthy even when opcode names resemble ordinary movement. Phase/purpose eligibility must precede injection.

Count a MAJ sense result once, only actual later copy writes as AAP, and each MOV destination occurrence once; ACT/RD/WR/PRE are not extra independent events. Masked inactive bits are excluded; executed padding/scratch/CHECK bits need actual write/consume accounting. Runtime state cannot be replaced by pristine source/gold during propagation.

The README's AAP wording “until next read or overwrite” needs a literal two-read-before-overwrite state check. A consumer must see the dirty destination. An ordinary nondestructive read must not silently restore it; any actual destructive-read/write restoration must be explicitly represented. This report does not guess an unimplemented engine's lifetime semantics or edit the parent contract.

Sampling remains20,000fixture/rep base draws shared across twoL values→40,000mixed fixture-L evaluations. M0/M1/P0 and optional new-engine MAJ-only references are paired only at verified common sites, not additional independent samples. W overlay is shared across L/policy for a base draw. Keep legacy MAJ namespace real_decode_dec_g4_main_20261105_v1 independent of new W_INIT/AAP/LC_MOV/GB_MOV streams under real_decode_dec_g4_mixed_fault_20261110_v1.

Completed MAJ-only reuse requires exact common-site assignment, destructive state, downstream consumption and decoder/feedback parity when new channels are0. Equal p or similar root means do not establish parity. If the new engine changes MAJ semantics, retain old results and use the plan's separate paired new-engine MAJ-only reference rather than forcing replay equality.

## 3. What survived the night, and the necessary correction

[Explore](2026-11-10_01_explore_mixed_copy_fault_containment.md) establishes the clean-R chronology, W_ONLY sufficient bound and conditional shared-x kernel direction. [Stress](2026-11-10_02_stress_check_only_copy_miscorrection.md) preserves those findings but refutes a general final-P0 interpretation of the direct column-norm formula. [Alternatives](2026-11-10_03_alternatives_clean_input_witness_and_fanout_guards.md) distinguishes prevention at an independent input boundary from detection at an independent output witness.

For a shared runtime x change δ at columnk, let a_k=(w_k;K w_k). A consumer-role mask m gives raw error e=δdiag(m)a_k. Full sharing yields He=0, even with clean R0. L1, more frequent upper checks and additional rows K'W0 consuming the same dirtyx cannot distinguish that codeword from a correct computation on another input.

If one eligible destination reaches only one/two wrong numeric symbols at a checkpoint, clean-entry/otherfault0 and exact fit/full feedback retain DEC's two-symbol guarantee. Structural may-depend roles are only a bound: masking can reduce actual Q. One initiating bit, immediate destination label, physical lane, number of downstream nodes and numeric Q at one group/checkpoint are different quantities.

For direct raw DATA error, the conditional column-norm expression is valid:
Eraw=|δ|·||W0,Gs[:,k]||2/||W0x0||2.
For a decoder correction c(z+e), however, the published residual is
e_pub,D=P_D e−P_D c(z+e),
using c=0 for PASS/DUE. Subsequent decoder/fit/raw-DUE decisions and actual continuation must be followed to obtain final quality. Redefining Gs as the post-decoder affected DATA set does not repair the raw formula.

Clean-state source-by-source perturbations are also not generally additive. In the fully shared linear case with W0+ΔW and x0+Δx,
eD=ΔW x0+W0Δx+ΔWΔx,eC=KW0Δx,
so He=KΔW(x0+Δx). Arbitrary carry/scratch faults need literal state analysis rather than this linear shortcut.

## 4. Exact controls: credible mechanisms, unbound actual sites

The synthesis independently recomputed the following small integer/finite controls. They are not actual OPT samples or native reachability evidence.

K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]],H=[K|-I4].
All70four-column minors are nonzero,absolute values1…26. Exact candidate searches enumerate8single+28double supports,integer divisibility and all4equations.

### CHECK-only copy: raw0%→published10.482848%

Let w=(8,1,5,1),Kw=(1,1,29,2),xk=1. A single conditional eligible x-copy destination bit0 changes1→0 and is consumed by CHECK0/1/3 only (mask0xb0). DATA and CHECK2 read normal copies.

| Stage | Exact tuple or value |
|---|---|
|Clean tuple z|(8,1,5,1;1,1,29,2)|
|Raw r|(8,1,5,1;0,0,29,0)|
|H r|(1,1,0,2)|
|Unique t2 candidate c|(1,0,0,0;0,0,3,0)|
|Published r−c|(7,1,5,1;0,0,26,0),syndrome0|
|Raw DATA SSE / published DATA SSE|0 /1|
|Gold norm² / published relativeL2|91 /1/√91=10.4828483672%|

All values fit declared widths. Q3 is outside t2; this is a correct bounded-distance decoder selecting the wrong codeword, not a faulty corrector/threshold/overflow. Normal zero siblings embed the state at L1 or L2 and preserve it through later wrong-PASS nodes/root. DUE-triggered retry would not activate, and current PuM has no retry. The example's consumer site remains UNBOUND until literal event/version/consumer evidence exists. Three corrupted CHECK coordinates do not mean three independent copy events.

Same mask0xb0 on w=(1,0,0,0) instead publishes0 with100%DATA error; on w=(1,2,3,4) it gives DUE while raw DATA remains exact. Actual operands and decoder decisions matter beyond support cardinality.

| Exhaustive256consumer-topology masks | Exact PASS/CORRECTED | Wrong CORRECTED | Wrong PASS | DUE |
|---|---:|---:|---:|---:|
|w=(1,0,0,0)|128|120|8|0|
|w=(1,2,3,4)|37|36|1|182|

Zero coordinates duplicate numeric states in the first panel; Q0…5mask multiplicities are8/40/80/80/40/8. These are hypothetical topologies, not256equiprobable physical sites, independent trials or measured probabilities. In particular DUE0 in the first panel does not mean exact output.

### Fully shared x and the isolated W bound

For w=(1,2,3,4),Kw=(-8,3,10,-7), a sharedx1→0 gives the wrong zero codeword and100%DATA error. Healthy initial x does not exclude a later faultable shared copy. MAT partition alone does not prove upstream copy isolation.

The W_INIT count calculation gives E[Fw]=0.134217728,P(Fw≥1)=0.1256003374723,P(Fw≥2)=0.00824040128645,P(Fw≥3)=0.000364509340716. The expected multibit draws among20,000are164.808,not an observed count or a cap at one flip.

With ONLY W_INIT,clean R0,all transient channels0,each stored bit belonging to one DATA row/first leaf,exact arithmetic and feedback:
qL=1−(1−r)^(8L),T4=4qL³−3qL⁴,J=1024·4096/L.
If each first leaf has≤2exposed DATA rows, DEC restores children and normal upper merges remain exact. The sufficient-condition-escape union bounds JT4 are8.5899344503e−18(L1) and3.4359737183e−17(L2). Stable log1p/expm1 avoids a tiny tail rounding to0.

These are conditional W_ONLY bounds, not mixed predictions. W plus transient errors creates cross terms; one shared copy can already reach3roles, so counting it as three independent p_copy events is wrong. Nothing here supplies a numeric mixed failure floor, success probability or physical BER.

## 5. Assumptions now rejected or still open

| Assumption | Synthesis verdict |
|---|---|
|One copy bit implies one DEC symbol|False in a shared consumer cone; actual cone remains UNBOUND.|
|Healthy initialx/R implies healthy runtime copies|False for this explicitly expanded profile; older MAJ-only scope remains intact.|
|CHECK-only raw corruption cannot damage clean DATA|False outside t2; the exact wrong-CORRECTED example suffices.|
|Raw column-norm error is general final P0 error|False; include selected correction and subsequent continuation.|
|Q3visible syndrome implies safe DUE|False; operands can select a wrong radius-two candidate.|
|More K rows or lowerL removes fully shared-input blindness|False when all encoded roles consistently use the same dirtyx.|
|W_ONLY tiny bound means storage is negligible in mixed execution|Unsupported; mixed correlations/interactions and eligible exposures are unknown.|
|pMAJ+pAAP+pLC+pGB is an output error rate|False units/propagation model; use actual occurrence families and state.|
|Equal MAJ sites alone preserve optimized movement quality|False if eligible AAP/MOV writes are removed/merged; the fault law changes.|
|A detector flag automatically improves numerical relativeL2|False without a separately reviewed repair/reject/retry policy.|
|No bound shared site means no risk|False unless the required consumer proof is complete; missing evidence is UNBOUND.|

A healthy capture-only replacement can still preserve snapshots if it returns the actual post-copy-fault bits,coherence,versions,neighbor state and parent visibility. It must not cache pristine source aliases to conceal dirty destinations. Eliminating fault-eligible writes is a different implementation with different exposure, even when MAJ work is unchanged. The prior capture proposals remain scoped proposals, not invalidated implementations or automatically adopted optimizations.

## 6. Ranked conditional directions — at most two

Baseline reference: existing local DEC and its planned SMALL site/containment validation. Do not change it before the comparison.

| Rank | Direction | What it can change | Trade-off and missing evidence |
|---|---|---|---|
|1|Guard selected last-shared operand cuts against independent canonicalx0|Can prevent the isolated three-CHECK and fully sharedx mechanisms before consumers,without numeric recomputation.|Adds a real healthy operand read/compare/patch path,version/lease protection and stalls. Later unguarded shared copies reopen the cone. Actual guardable sites and countS are unknown.|
|2|Independent clean-input root projection as a monitor|Can detect errors that already form valid K-codewords,including wrong DEC commits.|Adds protected preprocessing/a/v/state,exact modular work,final capture/hold and independence/range requirements. Monitoring alone does not repair raw DATA or improve the numerical quality target.|

Rank1 addresses prevention; rank2 addresses observability. They are not interchangeable99%-quality solutions, measured winners or adopted trust extensions.

For a guard, compare after the last shared eligible write,not before. Two replicas from one dirty ancestor can agree incorrectly. Cover every later unguarded fanout>2cone or acknowledge the hole. Charge S actual destination-byte reads,8Sbit comparisons,physical bursts,canonicalx0 up to4KiBif additional,patch/metadata/lease/barrier/stall resources. Current healthy output correction does not supply that operand-repair capability for free. No current ledger justifies S=4096or one scan/GEMV.

For the root witness, preprocess v=W0^T a modq from clean fixedW0,then compare v^Tx0 with a^Typublished using the exact final versions consumed after the last eligible output move. Healthy a/v/verifier and canonicalx0 must be outside the dirty copy cone and bound to model/invocation. Under uniform independenta and a fixed nonzero error modulo primeq,miss probability is1/q. This is an algebraic conditional bound,not sampled BER/CI/system reliability; reused/adaptive sketches require their own dependence/multi-use accounting.

q=2^61−1 with exact wide multiplication/reduction is a possible future verifier choice; correctly decoded signed40bit output versus clean roots excludes a nonzero coordinate alias modulo thatq. Bad widths/sign extension must fail,not wrap. The synthesis's59step Lucas–Lehmer arithmetic ends at0 for this candidate modulus; no verifier implementation is claimed.

| Per4096²projection | Operation/storage ledger, not latency |
|---|---:|
|Clean-W preprocessing|16,777,216modular terms and a cleanW pass|
|Online input+output check|8,192modular terms|
|a+v at64bit/element|64KiB|
|Canonical INT8x0 if additional|4KiB|
|Held output example at64bit/coordinate|32KiB or a qualified existing pinned buffer|

8192/16777216=0.048828125%is an operation-count ratio,not runtime overhead. Full CHECK/DEC costs remain when either comparator is added. No free data path,clock/PDK area or fifth-check advantage is inferred.

The F17four-coordinate control was independently enumerated over83,521vectors: errors(-1,0,0,0),(-1,-2,-3,-4),(1,-1,0,0) each have4,913zero dots; error(17,0,0,0) has83,521. This illustrates independence/cancellation/range requirements,not GEMV sampling. Expected computed from dirtyx would restore the shared-input blind spot.

Flagged erasures are secondary: distance5permits2e+s≤4only with reliable complete runtime flags. An injector's known location is not a deployable erasure oracle, and all8roles erased are underdetermined. A new erasure decoder is not selected. Naive triple-copy with a faultable MAJ voter can add the larger voter error term; healthy voting again needs the same sort of explicitly charged trusted boundary. DUE-only retry and more arithmetic parity are not selected fixes for this wrong-CORRECTED path.

## 7. One highest-information next task: parent SMALL refinement

The [queue supplement](../../30_experiments/QUEUE.md#2026-11-10-synthesis-refinement--exp-20261110-01-small-occurrenceconsumer-gate),gate key EXP-20261110-01:SMALL:occurrence_consumer_v1,contains the complete after-daytime-review execution contract. It refines existing validation rather than creating another statistical campaign.

**Exact scope:** first output bundle0..15/first tile0..255,L1/L2 under the unchanged parent config,actual input manifest and named literal AP/AAP/movement references. All-zero and new-channel-zero checks bind the existing engine or document the separate new-engine MAJ reference. New MC trials/draws=0. Deterministic sparse M16×N256fixtures use x0=1,other contributions0 and the three w columns above; they are explicitly separate from actual OPT samples.

Record each relevant channel/phase/purpose,source version,destination MAT/row/column/bit/write generation,overwrite and transitive consumers. Structural may-depend masks and actual numeric Q_DATA/Q_CHECK must remain separate. Bind no more than one deterministic first eligible event per channel/site-class/L; include privateDATA/privateCHECK,sharedx/sharedR candidates,partial/carry,constants/scratch and explicit healthy capture/feedback exclusions. A class without an actual eligible event is unavailable,not a fabricated injection site.

Trace first and second reads before overwrite,explicit overwrite,raw tuple,syndrome,candidate/fit/status,full published tuple/DATA residual and actual small-root continuation. The abstract CHECK0/1/3andfull-sharing masks remain conditional topology controls until bound. Add guard-before/after-last-write,later-copy and shared-dirty-replica controls,plus canonical-versus-dirty-input witness/cancellation/modulus/stale-version/later-output-move controls. They are idealized comparison fixtures,not production guard/witness adoption.

**Metrics:** source/config/input/seed/event binding; eligible bit writes/flips in64bit-or-wider counters by channel/purpose; lifetime/consumer coverage; raw/candidate/published/root errors and statuses; MAJ-only parity/new-reference disposition; conditional guardable cuts and missing cones; detection versus numerical-quality effects; complete trusted-state/work/stall resources or OPEN fields.

**Success/failure/decision changes:** PASS_SCOPED_GATE requires correct literal state propagation and exact controls,original fit/full raw-DUE/atomic parent feedback,recorded lifetime semantics and honest UNBOUND site fields. Missing mapping is PARTIAL/UNBOUND. Integrity/state/parity mismatch is FAIL with a minimal trace. A real bound shared cone or wrong-CORRECTED event changes the containment claim and supports considering a priced guard; a complete proof that those sites are private is also valuable. Q alone does not choose an outcome. Neither result certifies mixed99%or favorsL1/L2without the parent's actual paired outcomes.

Prefer a later guard only when relevant cuts exist and their healthy implementation/later cones are justified and priced. A root monitor may be competitive for SDC detection,but leaves raw quality and local DUE unchanged unless a new output policy is separately reviewed. Keep both unselected when actual sites/costs are absent. Existing parent execution approval/status is not changed by this proposed supplement.

**Resources/output:** one CPU worker/thread,reserve one logical CPU,BLAS/OMP1,noGPU/model load. Small functional helpers/controls should be seconds–minutes once dependencies exist;record actual engine/parser runtime/RSS. Overall/stage/tool wall caps=null,no fixedRAM/AS cap,supplement output≤1GiB/free disk≥20GiBguards. Parent full-run64GiB/63worker limits remain untouched. No fullMC/native/gem5/RTL/simulator build/live query/automatic retry/resume/scheduler or active-source changes occur tonight.

Future outputs:
30_experiments/runs/EXP-20261110-01_pum_dec_g4_L1_L2_mixed_faults/<unique-run>/validation/occurrence_consumer_v1/,
with approval/config/source/input/seed bindings,event/consumer-version ledger,two-read/overwrite/feedback controls,raw→candidate→published→root records,abstract mask/witness controls,guard/monitor trust-and-cost-or-OPEN,parity/new-reference record,coverage/UNBOUND list,decision/resource receipts and compact reproduction scripts. No such run is represented as completed here. Future publication follows D35's explicit task scope.

## 8. Broader completed evidence and paper boundary

The [Nov9 completed results](../../30_experiments/publication/2026-11-09_completed_results/README.md) closes original gem5L4/8/12four modes and6cancellation/tail controls. L12P0simulated ROI644.9991493625s is completed,not still RUNNING. That11:49snapshot had L1/L2CHECK/P0active; later CURRENT/recap14:58reports L2PASS and L1still running. No final L2ROI was newly extracted or live state refreshed. These healthy synthetic cases do not measure new mixed faults.

The [PIM retry continuous-L2 results](../../30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md) and [high-p/SEC62publication](../../30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/README.md) are DONE/independently audited in their saved records. High-p retry retains DUE/SDC and can worsen accepted accuracy; sharedxSDC exists in that separate storage/ACC32model. These are useful boundary reminders,not PuM copy-site qualification. H0/H1,first roots,internal leaves,policies/paired outcomes,whole-DUE diagnostic means and accepted conditional means retain distinct denominators. Tail-only bounds/clusterSEare not samplingCIor physical reliability certificates.

Only if validated, the SMALL ledger could support a figure of occurrence→post-copy version→transitive role cone→raw/candidate/published error,including private,three-CHECK andfully sharedxexamples. Label conditional versus actual bound sites. A plot of the exact decoder-mask table is a topology/control map,not a probability distribution. Existing completed profiles may be plotted with their model/population tags.

A guard figure/claim requires a concrete priced healthy cut,version/lifetime closure and later-copy coverage. A root-witness claim must specify field/range/randomness/model-input-output binding and monitor policy; detection must not be presented as numeric repair. MixedL1/L2quality/cost claims require actual completed parent execution and independent audit,proper paired denominators and any stated confidence analysis. No new physicalBER,native speedup,whole-topRTL,modelPPLor universal99%claim is made.

## 9. Read/check receipt and write boundary

All repository reads used main. Required context,all3current00_corefiles,CURRENT,workflow,queue handoff rules and the complete3Nov10reports were reconciled. Context/core/workflow and unchanged technical contracts matched prior complete reads by blob SHA. CURRENT had30new paragraphs/157unchanged paragraphs; the new mixed request and completed/status records were read. Other bodies were only the9CURRENT-linked files below. No primitive tree,actual array,CSV/raw/run receipt or unrelated historical chain was read; no targeted exception or web lookup was needed for these source-given/scalar calculations.

New deterministic computations were70exact integer minors,36support searches per decoder case,256topology masks for each of two columns,the10.482848%case,stable W_INIT/tiny-tail arithmetic,83,521F17projection vectors and modulus arithmetic. These are finite analytical checks,not statistical trials,actual gate execution or native faults. Publication/source/fullraw audits remain attributed completed evidence.

This heartbeat authorizes this summary and the PROPOSED supplement directly on main. Only the summary and an inserted supplement in QUEUE change; removing that insertion recovers the exact original queue bytes. RESEARCH_CONTEXT.md,00_core/,CURRENT,parent README/config,existing queue states and prior runs are preserved. Proposals are not promoted to CONFIRMED;D35does not grant future blanket publication permission.

### Input blob ledger

| main input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | fb3640ef9fc2a37bf407181c529bc883ce2291e6 |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | e295ba13d031a67c2196bd00ecad4118b553c095 |
| [10_workspace/nightly/2026-11-10_01_explore_mixed_copy_fault_containment.md](../../10_workspace/nightly/2026-11-10_01_explore_mixed_copy_fault_containment.md) | a683da42cc74221ea9b0fab108a2e9b2595ff98a |
| [10_workspace/nightly/2026-11-10_02_stress_check_only_copy_miscorrection.md](../../10_workspace/nightly/2026-11-10_02_stress_check_only_copy_miscorrection.md) | 63d0c9298e8d0fc5ac299887d4ae03295773bd8c |
| [10_workspace/nightly/2026-11-10_03_alternatives_clean_input_witness_and_fanout_guards.md](../../10_workspace/nightly/2026-11-10_03_alternatives_clean_input_witness_and_fanout_guards.md) | ff646d469750681b01e183eac993d02f7ac56f7e |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) | 2d3021d0cd5f444f4cd361703e16a998c0dba311 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) | aed0e6fedeb5c1b5ce87cc64ac4b92c9ea9522c4 |
| [10_workspace/active/2026-11-09_piec_discussion_recap.md](../../10_workspace/active/2026-11-09_piec_discussion_recap.md) | 3ec8f78deb12420b7b3a3d94b9d3f34ff49da793 |
| [30_experiments/publication/2026-11-09_completed_results/README.md](../../30_experiments/publication/2026-11-09_completed_results/README.md) | c2f6d74f55f6860d30f8c5a5d23a6deb9b3c6308 |
| [30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/README.md](../../30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/README.md) | 1bd6c35f029a8fa604db2fc70b1ad7cc98a4fd73 |
| [30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md](../../30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md) | 7dd7a5876fbeea973c5f48e7f87233dcbda7f187 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](../../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) | bb980978aa9273a76bd68ab1fae0ac600f588e16 |

Single next-day review item: review the proposed SMALL occurrence/consumer and MAJ-only replay gate for EXP-20261110-01 before interpreting or launching its mixed main evaluations.
