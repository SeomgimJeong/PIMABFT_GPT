# 2026-11-05 synthesis — real decode endpoint contract gate

Night:2026-11-05 Asia/Seoul; trigger2026-11-04T21:32:11.669Z. Repository SeomgimJeong/PIMABFT_GPT, **main**, entry head `a0b369f6b31297175652aa1f15d2a8e89ffc6a32`. Complete coverage of tonight's [Explore](2026-11-05_01_explore_real_decode_reliability_transfer.md), [Stress](2026-11-05_02_stress_decode_endpoint_metric_transfer.md) and [Alternatives](2026-11-05_03_alternatives_fifth_check_and_endpoint_veto.md). This pass performed source synthesis and bounded exact checks, not new MC,inference,native execution,synthesis,server access or live-run polling.

## Decision

**Keep D31's DEC g4/L4,L8,L12 baseline and the primary raw integer1/2/3% criterion. Do not transfer synthetic reliability to the captured decode bank,or raw relative error to projection/model quality,without the corresponding evidence.**

The real operand capture is now usable clean workload evidence. It contains no ABFT fault successes. The most important next uncertainty is the **loaded per-module accumulator-to-output map and metric denominator**,including scale/bias,conversion order,rounding/saturation and actual runtime agreement. Qualifying that map enables honest secondary endpoint scoring; it does not by itself establish any fault success rate.

All three reports converge on one smallest next task: **[EXP-20261105-01](../../30_experiments/QUEUE.md),HIGH,PROPOSED — a saved capture-to-endpoint contract audit**,using existing metadata/arrays and CPU references. No new fault sampling or model/native run. The separate PROPOSED EXP-20261104-01 L12 arithmetic/feedback audit remains unchanged.

Ranked directions are: retain the r4 baseline with correctly named raw/endpoint metrics; retain r5/correct2/detect3 as a conditional independent-check candidate; retain r4/radius1 as a cheap detection-biased comparator. A runtime endpoint-change veto is not selected. None is a demonstrated real-decode99% or native cost winner.

## 1. Authority and what actually advanced

[RESEARCH_CONTEXT v0.20](../../RESEARCH_CONTEXT.md),[CURRENT](../CURRENT.md) and the user-confirmed [D31 record](../active/2026-11-04_pud_gemv_baseline_confirmed.md) fix:
4096² signed INT8 GEMV;g4,L4/8/12;MIMDRAM-style complete products and ALL tree reduction inside PuD;DATA/CHECK MAT partition;sequential output-bundle completion;healthy exact host R=KW;separate shared healthy corrector;T0,no retry;whole original raw DATA+CHECK on DUE/unmaterializable correction;atomic feedback before parent use. MAT16/output16/tile sizes and the120/240 L12 DAG remain implementation/evaluation choices.

The [decode results](../../30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md),[capture contract](../../30_experiments/real_int8_wx_capture/DECODE_README.md) and [evidence guide](../../30_experiments/real_int8_wx_capture/evidence/README.md) report COMPLETE_REAL_W8A8_DECODE:
- Six fixed OPT-6.7B SmoothQuant weights,layer0/15/31 q_proj/out_proj,each W[4096,4096] INT8 with X[1000,4096] and raw Y_ref INT64.
-32 prompts,31×32+8=1000 shared clean greedy decode IDs. Actual projection hook[1,1,4096];the stored X bank is not a simultaneous1000-token GEMM or6000 independent prompts.
-Two published full INT64 validation passes over24,576,000 raw scalar outputs,plus separate metadata/scalar audits. Four selected full-prefix clean controls are not independent regeneration of all1000 token trajectories.
-The18 arrays remain external;their total file size is321,849,600bytes. Immutable producer-manifest SHA256 is6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae.

Y_ref=X_INT64 W_INT64^T is **before** bias,scaling,rounding,saturation/output conversion. Actual quant buffers are preserved in evidence but were not opened here. Source-reported q_proj uses an INT8 endpoint and out_proj an FP32 endpoint with bias; tonight's reports checked public pinned interfaces,not the loaded private parameters or their source-to-binary equivalence. Do not invent a/b values,apply q attention scaling twice,or substitute a generic per-channel map.

Published native status also advanced. The old Nov3 native run is PARTIAL_OR_FAILED after event-counter overflow. The [Nov4 event repair validation](../../30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md) reports actual native gates PASS:8movement cases,event peak1986;512checkpoint offers,four outcomes each128,event peak87268;observed Q16 peak3<=16;five final ACK ledger quantities0. The [launch receipt](../../30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json) describes revalidation then native full progression,not a completed full-GEMV receipt. This pass did not query later state. Simulator event counts are not extra physical Q16 credits,an empirical alarm law or a saturation proof.

Keep the ongoing repaired run,DEC/SEC frozen campaigns,locks,results and scheduling intact. Overall/stage/tool wall-time caps remain null;host fixed RAM/AS cap removal does not supply free hardware storage. No build,resource change,automatic retry or scheduler is introduced.

## 2. The g,L selection table remains conditional

M=N4096,t2,r4,g4 gives1024 groups. With B first-check leaves and every binary upper merge checked,C=1024(2B-1).

| Baseline configuration | Synthetic raw1/2/3% pilot | Checkpoints/GEMV | Current real-bank status | Selection trade-off |
|---|---|---:|---|---|
|g4/L4,B1024|16/16 at all cuts;max E2 .147201%|2,096,128|Raw fault rate,endpoint fault rate,alarm mix,latency OPEN|Keep the observed quality reference;not99% proof|
|g4/L8,B512|15/16,16/16,16/16;max1.191734%|1,047,552|All the above OPEN|Fewer checks with an observed synthetic1% tail|
|g4/L12,B342|No result in the linked pilot campaign|699,392|All the above plus its graph/faulted-state width gate OPEN|Lower check frequency;no transferred L8/L16 result|

L12 includes341×12+4 and its checked short tail. Equal node counts are not equal DAG/fault laws. Source roles remain DATA8/CHECK10,11,11,11;full products DATA16/CHECK18,19;clean nominal root DATA28/CHECK30,31,31,31. Those clean widths do not close every inherited erroneous L12 state.

For r4,there are33,554,432 numeric products and33,546,240 numeric binary ADDs/GEMV. These are not MAJ counts. Packed W16MiB plus R21.5MiB=37.5MiB/module excludes scratch,transpose,frontier,capture,Q16,metadata and physical reservation. Fixed W can reuse R preprocessing,but runtime staging/service does not automatically amortize by1000.

Normal inspection demand falls with C;alarm/corrected/DUE/miscorrection counts depend on actual operands,faults and service. Judge additional steady-GEMV makespan,repair/feedback count and complete normal+alarm+buffer/control cost. Preserve resource-legal M0 under the same total MAT budget and matched M1 diagnostic. Common40/Q16 g4 DEC152,334 generic primitive cells is an existing circuit reference,not new r5/L12 area or achieved clock.

Selection rule: retain all three settings until graph-specific quality and matched-resource cost resolve the trade-off. Real-value sparsity/range is no license to narrow the source/return widths or assume fewer active MAJ opportunities. That would create a new variant.

## 3. What survived the night

### Exact local recovery and declared conditional bank trials

If raw output is restored exactly and the same parameters/healthy deterministic actual F are applied,then F(y_hat)=F(y). This is a local equality against the clean quantized model,not a claim about FP-model accuracy.

A stronger exact-path implication is also valid under its explicit premises: starting from the same state,exact equality of every relevant endpoint preserves deterministic later states/tokens by induction. Conditional first-departure bounds delta_j give P(no departure)>=1-sum(delta_j),without independence. The present six-module bank provides neither those hazards nor coverage of every model operation. Approximate1% success is weaker than endpoint equality.

Fixed-bank reliability is a legitimate future estimand. Uniformly resample a saved ID with replacement and use independent fresh fault draws to obtain IID Bernoulli trials for that fixed mixture. The original prompts need not be independent for this conditional design. It does not generalize automatically to new prompts,faulted activations/KV,or a different model. Fixed round-robin/stratified allocation needs matching uncertainty treatment.

### Exact integer DEC within radius

The compact baseline matrix remains

```text
K4 = [ 1 -1 -1 -1
       1  2 -2  1
       3 -2  1  2
       2  2 -3 -1 ], H4=[K4|-I4].
```

A qualified exact decoder corrects<=2 erroneous coordinates under its fit/publication premises. Three CHECK errors in tonight's alias exceed that radius. Healthy correction logic cannot infer the true codeword outside its specified information bound.

### A conditional independent fifth check

Append k5=(2,3,-1,1),H5=[K5|-I5]. All126 five-column minors are nonzero,absolute1..52;the exact integer coordinate distance is6. Thus radius2 corrects<=2 and rejects exactly3 errors relative to a fitting valid intended codeword. This is coordinate support,not physical fault count or newly injected errors since arbitrary raw-DUE children. It is not a whole-GEMV no-SDC theorem.

The mathematical old radius2 core can be wrapped by fifth-row validation,total-support<=2,all-equation and fit checks before publication;no old tentative patch may leak. That reasoning does not imply unchanged RTL/cycle cost. A fifth stream must be independently prepared as R5=k5W and actually computed in faultable PuD,not regenerated from received DATA.

## 4. What was falsified or remains unsupported

### Synthetic-to-real probability transfer

Same INT8 shape,p or numeric operation count does not equate the uniform fresh-W/x law with six fixed weights and captured activations. Conditional propagation,decoder action and gold energy depend on operands. Uniform full support is not a guarantee for every input;the general total-variation transfer bound is essentially uninformative here. Clean capture verification contains no fault Bernoulli samples.

Actual loaded parameters,norms/zero cases,endpoint agreement and faulted-bank outcomes remain OPEN. Existing synthetic n16 is retained under its original population;it is not renamed a real-workload result.

### Raw quality does not imply endpoint quality

Stress connects CHECK corruption to a valid wrong output. Tuple order is4DATA then4CHECK:

```text
clean = (382,0,0,0;382,382,1146,764)
O     = (382,0,0,0;383,383,1149,764)
s4    = (-1,-1,-3,0)
d     = (-1,0,0,0;0,0,0,-2)
publish O-d = E4(383), syndrome0.
```

DATA was initially correct. Three CHECK errors cause a CORRECTED action that introduces DATA error1. With other gold outputs0,raw relativeL2=1/382=.2617801%,passing1/2/3%.

For the **synthetic** endpoint F(v)=clamp_INT8(RNE(257v/65536)),bias0:
382a=1.498016357421875,
383a=1.5019378662109375,
so outputs1→2 give100% relative endpoint error. These products are binary-exact and not ties/saturation. This is not a loaded OPT scale or a physical-MAJ realization. The strict sufficient raw radius130/257≈.50584 is smaller than actual error1,so the stated margin certificate is not refuted.

Conversely clipping can hide200→300 as127→127. Endpoint equality cannot erase raw wrong accepted/miscorrection counters or imply raw restoration.

For an exact affine diagnostic z=Ay+b,error e,
E_aff<=E_raw*||A||*||y||/||Ay+b||.
Bias cancellation can amplify relative error. The actual FP32 endpoint additionally depends on conversion order. The legal control y=2^24+1,y_hat=y+1,a1,b=-2^24+1 gives exact-affine2→3 but accumulator-first RN32 gives1→3. A CPU exact-affine substitute is not automatically a reference for an executed floating epilogue.

### Endpoint1% does not imply identical tokens

For4096-vector y=(100,101,100,...),y_hat=y+2e0,norm²40960201 and error²4,raw and identity-clamp endpoint error≈.03125%. A healthy toy readout of coordinates0/1 changes greedy argmax from1 to0. This is a nonimplication with strict logit margins,not an observed OPT failure. Neither approximate local metric supplies a universal accuracy/PPL or KV-trajectory guarantee.

### A new denominator can reverse99%

A constructed bank failing only the last prompt gives step-uniform992/1000=99.2% versus prompt-uniform31/32=96.875%;their TV distance is2.325percentage points. Six modules each failing on disjoint10-ID sets have99% marginals but94% joint success. Equal marginal counts also hide whether errors coincide.

Capture1000 clean rows is not1000 fault successes. Even16/16 true fault successes have one-sided95% lower.829250277.299/299 would be the all-pass mathematical minimum for a prespecified single IID99% endpoint,not a new sampling plan or permission to shorten fixed2000. Pointwise bounds across6modules×3L are not automatically a simultaneous95% family statement.

Keep return-and-quality over the declared requested attempts,not only P(quality|return);DUE may return numerically useful raw values and cannot be censored. Norm0 requires a separately stated rule/absolute metric,not a hidden denominator floor. Old frozen rules stay intact.

## 5. Three ranked directions and their costs

### 1 — Retain r4/g4/L4,8,12 and qualify the raw/endpoint contract

This supplies the meaningful baseline comparison before claiming a real-workload winner. The audit preserves primary raw1/2/3%,adds a named secondary endpoint metric only where semantics are evidenced,and declares step/prompt/joint denominators. It adds no runtime guard or new checksum and does not make full-model inference a prerequisite for scoped raw-GEMV results.

Trade-off: it measures/contracts the uncertainty rather than preventing errors. Fault quality still needs separately approved graph-specific evidence. It is the most direct next task because the bank already exists.

### 2 — Conditional r5/correct2/detect3

The fifth independent faultable stream prevents the concrete triple-CHECK miscorrection: O with true fifth764 is DUE and retains correct DATA382. But O with fifth766 has four CHECK errors and still miscorrects. In another control,two DATA errors repairable by r4 plus one new-check error make r5 return wrong raw DATA. There is no quality dominance.

Even local triple rejection does not establish safety after DUE propagation. Two intended-zero children with raw checks(2,2,3,0,0) and(-1,-1,0,2,0),both DUE,sum to(1,1,3,2,0);the parent admits DATA0=-1/CHECK4=-2 and publishes valid wrong DATA0=1 without a new parent fault.

| Cost/coverage | r4 baseline | r5 proposal |
|---|---:|---:|
|Correct / reject at fitting valid checkpoint|correct<=2;triples may alias|correct<=2;reject triples|
|Packed W+R/module|37.5MiB|43MiB|
|Scalar products / binary ADDs|33,554,432 /33,546,240|37,748,736 /37,739,520|
|Normal K*y terms/check|16|20|
|Common40 tuple|8fields,320bits|9fields,360bits|
|Clean nominal root /height14 closed root useful bits|235 /251|266 /284|
|Preserve4groups/output16 with pair-per-role mapping|16MAT|18MAT|

At the SAME16MAT,one proposed mapping uses6DATA+10CHECK MATs,three groups/output12,342bundles instead of256 (+33.59375%),with unused CHECK column slots and a short final bundle. Alternatively time-sharing requires explicit scratch/MOV cost. Neither free extra MATs nor unchanged eight-field circuit area is legitimate. R5 source extrema-895..890 need11bits;its extra MAJ exposure and finite service can offset local detection benefit. No new native/code implementation or MC is proposed tonight.

### 3 — r4/radius1 detection-biased comparator

Distance5 permits single correction with rejection of double/triple coordinate errors under a valid intended tuple. It has no fifth PuD stream but deliberately loses double-error restoration and may increase numerically harmful raw-DUE. It is a cheap conditional policy comparator if future residual evidence shows triple miscorrection dominates cheap raw double errors. It is not selected or measured.

The endpoint-change veto is screened out as a runtime choice. Identical observation O can arise from true E4(382) with three CHECK errors or true E4(383) with DATA0−1/CHECK3−2. A deterministic rule seeing only O,K,F cannot distinguish them. Vetoing the patch saves the first world and loses valid double repair in the second. Endpoint margins remain offline diagnostics,not independent redundancy or a justified T>0 policy.

## 6. Highest-information next experiment — PROPOSED EXP-20261105-01

**Saved decode capture-to-endpoint metric contract audit**,one model-free CPU task after daytime approval. Exact configuration,resources,controls and outputs are appended to [QUEUE](../../30_experiments/QUEUE.md).

Read the immutable capture and all18 saved arrays/quant buffers with file hashes and common IDs. Use recorded full INT64 validation as evidence;do not repeat the enormous full matrix products merely to compute endpoint metrics. Recover actual a/b/bias,dtypes/scalar conversions,q scaling placement,source/binary/arch dispatch and actual endpoint conversion order from saved evidence. Compute clean norms,zeros,saturation and qualified map-specific one-sided margins for6000vectors/24,576,000 output coordinates. Do not substitute synthetic scales or ideal nearest/clamp semantics for actual loaded F.

If actual stored endpoint outputs and executed-path evidence exist,compare them with the CPU semantic reference. Otherwise label SOURCE_REFERENCE_ONLY or OPEN/PARTIAL;no new GPU calls to close the gap. Raw gold,binary association and clean endpoint agreement are separate receipt fields.

Fault configuration remains the D31 p1.7e-6 homogeneous active-bitline MAJ3 proxy:all DATA/CHECK product/add/upper-merge outputs faultable,destructive result restored consistently to3cells and retained until overwrite;healthy W/x/R,MOV/COPY/NOT,control,capture,external corrector/feedback/endpoint. **Zero faults are sampled by the audit.**

Typed controls replace received CHECK coordinates at a declared checkpoint before healthy exact decoding;complete publication then persists through healthy zero-sibling ancestors. They are over-radius algebraic controls,not native MAJ-site samples or new persistent/shared-input/control faults. Require the r4 alias/binary-exact quantizer,identical-observation two-truth case,FP32-order control,approximate-path counterexample and step/prompt/joint tables. Retain the small r5 minors/gain/losing/inherited-DUE controls within the same reference audit,no new producer.

Trial/seed contract: no statistical trials,new RNG namespace or fault seed. Analyze the existing fixed1000IDs/module,all18file identities and deterministic controls. Preserve producer seed20261104 as capture provenance,not a fault seed. Proposed future bank weighting is step-uniform,with separately named prompt-uniform sensitivity;independent ID/fault draws or a different fixed/stratified design must be frozen only in a separately approved campaign. No fixed2000 job changes.

Success means a complete honest per-module provenance/metric table and control receipts;actual endpoint agreement requires actual corresponding evidence and exact identified semantics. Missing parameters/outputs/dispatch stays PARTIAL/OPEN;mismatch stays FAIL with a fixture. Fault success,alarm mix,latency,accuracy/PPL stay OPEN even after an audit PASS.

Decision triggers: verified F permits named secondary scoring of later residuals;bias/requantization sensitivity forbids raw-only endpoint claims;missing F limits results to raw or explicitly conditional references. r5 remains conditional until actual residual benefit outweighs its fault/cost exposure. L12 widths and old/native graph compatibility remain independent gates.

One CPU worker/thread,reserve one CPU,stream/mmap/chunk existing321,849,600bytes and endpoint scalar evaluations;no full matmul/model/GPU. Small reference time expected seconds–minutes where vectorizable;parsing/exact semantics runtime and RSS UNKNOWN until measured. Estimates are informational;overall/stage/tool caps=null,no fixed RAM/AS cap,output<=1GiB/free disk>=20GiB guards,no automatic retry/resume.

Required future output:
`30_experiments/runs/EXP-20261105-01_decode_endpoint_contract_audit/<unique-audit-id>/`.
Include input/quant manifest,per-module endpoint semantics,metric/weighting table,clean norm/zero/saturation/margin summaries,runtime-agreement/missing-evidence receipt,typed/r4-r5 controls,resource receipt,analysis and compact reproducible scripts. These are future artifacts,not results generated tonight.

## 7. What could become paper claims/figures, only if validated

A verified raw→actual-endpoint table could support a scoped workload/metric-method figure. The exact alias/quantization examples could become a mathematical nonimplication figure after reproducible independent review;they are not native occurrence rates or observed model degradation.

The r5 exact-minor/distance certificate could support a correct2/detect3 checkpoint lemma once its decoder/fit/publication implementation is validated. It is a conventional redundancy/detection trade-off,not a new code-family claim. Whole-GEMV or cost superiority additionally needs faulted-DUE propagation evidence,new faultable stream accounting,matched16MAT organization and graph-specific trials.

A future bank-quality figure must name its fixed-bank sampling weights,raw/endpoint metric,zero/return rule and pointwise/family uncertainty. Faulted-autoregressive accuracy/PPL,new-prompt generalization,physical BER,native timing/PDK area/achieved MHz and final configuration selection remain separately OPEN. No proposal is promoted to CONFIRMED.

## 8. Read and bounded-check receipt

Mandatory files were freshly fetched on main. All core files and workflow match their previous complete reads exactly. Context v0.20/D31 changes were read and199unchanged paragraphs reconciled by exact identity;CURRENT's16changed and89unchanged paragraphs were fully covered. An initially oversized diff display was replaced with paragraph-level reconciliation rather than treated as complete. All three new nightly reports were read completely.

Additional repository bodies were only directly CURRENT-linked baseline,capture README/results/evidence guide,event validation/launch,original CS-1 config,MAT16 handoff,VSC task and family decision. The last three match prior full reads and were reused by identity. The config's old6h/admission/resource fields are historical and superseded by current workflow. No archive/quant buffer/NPY,implementation source,upstream checkout,server/cache/live manifest or unrelated historical chain was opened. Public-source claims remain attributed to tonight's reports,not a new external/binary audit here.

New in-memory exact checks enumerated126 H5 minors (nonzero,abs1..52),solved the central r4/r5 gain/four-error/losing/propagated-DUE tuples,and reproduced the binary-exact quantization,FP32-order and probability-weight controls. They did not repeat the predecessor's835-control suite,implement the wrapper,measure real parameters or generate fault trials. This is bounded mathematical validation,not production/native/capture revalidation.

| Input on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `8ddff2e050ef24f88ac2b4c35090c423cf7d9224` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `7e21611998268f87f776967d4499ccd4382982f9` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `43f1266fe685a5512fe9b47a60e939f4718e9061` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `95518e3e5d5120aec59609d386d262341814c44a` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `8666e0878d902e6bd16e4b4f0248f814a98df5f1` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `c67ac14180f38e76845a2b24df78f36ef18f4c78` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `e6668192f4c7b6f1821fa906962fcccef3ede845` |
| [10_workspace/nightly/2026-11-05_01_explore_real_decode_reliability_transfer.md](../../10_workspace/nightly/2026-11-05_01_explore_real_decode_reliability_transfer.md) | `f5631bb050f7bd85aa475a7e2b792837baa8707e` |
| [10_workspace/nightly/2026-11-05_02_stress_decode_endpoint_metric_transfer.md](../../10_workspace/nightly/2026-11-05_02_stress_decode_endpoint_metric_transfer.md) | `51e45ef6063d386664500bcdea228d936324f466` |
| [10_workspace/nightly/2026-11-05_03_alternatives_fifth_check_and_endpoint_veto.md](../../10_workspace/nightly/2026-11-05_03_alternatives_fifth_check_and_endpoint_veto.md) | `f9380980ec3c0fbe1781b657f616a04ca946546c` |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](../../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | `eec82d958a24e8657cc14808471ab1b536754822` |
| [30_experiments/real_int8_wx_capture/DECODE_README.md](../../30_experiments/real_int8_wx_capture/DECODE_README.md) | `a20c2f9e02085ef81c8ea0af8eb2aced4a7fee10` |
| [30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md](../../30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md) | `7a34d3ca10384c7784cf60bdb9019b385d128fef` |
| [30_experiments/real_int8_wx_capture/evidence/README.md](../../30_experiments/real_int8_wx_capture/evidence/README.md) | `8e04a3712ecc20ec10f6a05d86f91f5c785c3757` |
| [30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md](../../30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md) | `e1ef8c088417b7e7479363829cb0f814b7431e34` |
| [30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json](../../30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json) | `07da496be4fae637fa28486fd0c817a46f7da166` |
| [10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md](../../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md) | `a822135d56d0e429f970716e6c6e8012591fa18c` |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | `4829964c0b3c06c19db11bcb7226a0d353f3d510` |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) | `c97c5525cba7ecfb14f3cf76deb81b91798866dd` |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | `b31dfa8aa60b68780d844238c91e789adb21aa08` |

Only this dated summary and an appended PROPOSED EXP-20261105-01 are written. RESEARCH_CONTEXT,00_core,CURRENT,existing proposals/results/approvals,active native/DEC/SEC sources and scheduling remain unchanged.

**Single next-day review:** approve/revise the saved capture-to-endpoint audit so real decode residuals can later be scored with the actual loaded output semantics and an explicit denominator.
