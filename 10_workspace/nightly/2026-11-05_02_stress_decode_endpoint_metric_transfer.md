# Stress / Falsify — decode endpoint and trajectory transfer

- Date: 2026-11-05, Asia/Seoul; heartbeat2026-11-04T18:04:37.892Z.
- Status: STRESS / QUALIFIED CLAIMS SURVIVE / ACTUAL FAULT QUALITY OPEN.
- Read branch: main at `6985e9c3a61612f076d583d7c55b686231cc5ae2`.
- Target: [tonight’s Explore](2026-11-05_01_explore_real_decode_reliability_transfer.md): transfer from uniform INT8 reliability to captured W8A8 decode operands, and from raw accumulator quality to projection/model behavior.
- Work: required-source reconciliation, selected CURRENT-linked records, pinned primary-source checks and small exact controls. No new MC, inference, native execution, synthesis, server access or live progress query.

## 1. Verdict

**No serious counterexample was found inside Explore’s stated conditional claims.** Its separation of uniform versus fixed-bank reliability, raw versus actual endpoint metrics, and clean versus faulted decode trajectories survives. Its exact-local-recovery implication, qualified quantization-margin bound, total-variation argument and statistical qualifications also survive.

The strongest surviving risk is **mistaking raw numeric success on clean captured inputs for reliability of the actual projection or faulted model continuation**. This pass supplies a connected reliability control: three corrupted CHECK fields make the healthy DEC decoder change correct DATA, publish a zero-syndrome wrong codeword and pass the raw1% criterion, while a specified requantization endpoint changes by100%. Another control passes both raw and endpoint1% yet flips a healthy toy greedy readout.

These controls establish nonimplications. They do not show that the captured OPT modules have those parameters, that a named native MAJ trace realizes the errors, or that actual model accuracy fails. The saved scales, biases, actual endpoint agreement and faulted-bank outcomes were not available through the selected document bodies. No occurrence rate or configuration winner follows.

The user-approved raw1/2/3% criterion remains the primary GEMV target. Endpoint and trajectory distinctions explain its limits; they do not replace it or make full-model inference a prerequisite for reporting a scoped raw-GEMV result.

## 2. Authority and evidence actually available

[RESEARCH_CONTEXT v0.20](../../RESEARCH_CONTEXT.md), [CURRENT](../CURRENT.md) and the [D31 baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) fix4096² signed INT8, DEC g4/L4,L8,L12, MIMDRAM-style complete products/all tree reduction inside PuD, DATA/CHECK MAT partition, and sequential output-bundle completion. Healthy host R=KW, separate healthy correction, exact T=0, atomic feedback, no retry and whole original raw DUE remain.

MAT16, output16, the120/240 L12 graph, service counts and physical placement are implementation/evaluation parameters. Their final performance or faulted-state equivalence is not confirmed by D31.

The [decode result](../../30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md), [capture contract](../../30_experiments/real_int8_wx_capture/DECODE_README.md) and [evidence guide](../../30_experiments/real_int8_wx_capture/evidence/README.md) establish the following published evidence:

| Published record | Supported interpretation |
|---|---|
| Six W[4096,4096], each X[1000,4096] | Six fixed projection weights and1000 shared clean decode IDs; individual calls were[1,1,4096] |
|32 prompts:31×32+8 steps | A selected short clean greedy-trajectory bank |
|6000 module-input rows |6000 projection invocations, not6000 independent prompts or fault trials |
|24576000 raw scalar gold outputs, reportedly fully recomputed twice | Clean integer capture/validation evidence |
|Four full-prefix comparison steps | Selected clean execution controls, not regenerated1000-step faulted trajectories |
|Y_ref=X_INT64 W_INT64^T | Accumulator before bias, scaling, rounding and output conversion |
|Quant buffers/metadata preserved in external evidence | Parameter provenance exists; actual values were not read here |
|No ABFT/MC/accuracy/PPL/performance experiment on this bank | Those results remain OPEN |

The bank’s immutable producer-manifest SHA256 is `6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae`. The18 original arrays remain outside Git; reading a metadata guide is not independent recomputation of them.

The [event-repair validation](../../30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md) now reports actual native protocol controls PASS, superseding the earlier failed run:512 controlled offers, four outcomes each128, observed Q16 peak3, and zero final ACK-ledger discrepancies. The [launch record](../../30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json) and CURRENT describe revalidation followed by continued execution at their publication times. These records do not certify completed full runs, queue saturation under a fault population, or an ABFT failure rate. No current process or manifest was polled.

## 3. Control A: CHECK-only errors make raw success hide an endpoint failure

### 3.1 Exact DEC alias

Use the unchanged actual compact g4 matrix from the directly CURRENT-linked [MAT16 handoff](../active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md):

~~~text
K = [ 1 -1 -1 -1
      1  2 -2  1
      3 -2  1  2
      2  2 -3 -1 ],     H=[K|-I4].
~~~

Its DATA0 column is h0=(1,1,3,2). Coordinates below are(DATA0..3;CHECK0..3).

~~~text
clean = (382,0,0,0; 382,382,1146,764)

raw   = (382,0,0,0; 383,383,1149,764)
        CHECK errors = (1,1,3,0), DATA still correct

syndrome = (-1,-1,-3,0).
~~~

The error estimate

~~~text
estimated DATA0 error = -1
estimated CHECK3 error = -2
H*estimated_error = -h0 + (0,0,0,2)
                  = (-1,-1,-3,0)
~~~

matches all four equations. Exact single/pair enumeration returns this unique at-most-two-symbol candidate. Subtraction publishes

~~~text
published = (383,0,0,0; 383,383,1149,766)
          = E_K(383,0,0,0)

postrepair syndrome = 0.
~~~

Thus a healthy decoder’s CORRECTED action introduced a DATA error. The initial three CHECK errors exceed DEC’s radius; this is not a two-symbol-guarantee failure. All values fit declared words. Clean DATA382 is realizable using legal INT8 products127×3+1×1, with zero padding to4096 terms.

At the root with other intended outputs zero, relative raw L2 is1/382≈0.2617801%, passing all1/2/3% cuts. At a lower valid publication, healthy same-code upper merges with zero siblings preserve the wrong codeword and provide no new alarm. This is an exact tuple/decoder control, without a constructed native MAJ-site realization or frequency estimate.

### 3.2 A binary-exact requantization control

Define a **synthetic qualified endpoint**, not a loaded OPT parameter:

~~~text
a = 257/65536, bias = 0
F(y) = nearest_INT8_with_clamp(a*y).
~~~

The two prequantized values are

~~~text
382*a = 1.498016357421875
383*a = 1.5019378662109375.
~~~

Both products are binary-exact in FP32; neither is a tie or near saturation. Therefore F(382)=1 and F(383)=2. Endpoint relative error is100%, despite raw error0.2617801% and final zero syndrome.

This connects checksum corruption, miscorrection, valid wrong acceptance and nonlinear output conversion in one concrete control. It corroborates Explore’s warning against transferring a raw percentage directly to a requantized percentage. It does not assert that any actual captured a/b/bias has this boundary.

The proposed margin bound survives the same test. Gold’s distance to the next quantization boundary is130/65536. Dividing by a gives the strict sufficient raw-error radius

~~~text
R < 130/257 ≈ 0.505836576.
~~~

The actual raw error1 is outside that radius. A1% raw ball around382 has radius3.82 and supplies no endpoint-exact guarantee. There is no counterexample inside the stated margin certificate.

Clipping can also conceal a large raw error: a qualified nearest-clamp map sends200 and300 to127. Endpoint equality therefore cannot be used to erase raw miscorrection/valid-wrong counters or infer raw recovery.

## 4. Control B: small raw and endpoint error can still change the next token

Use an explicitly constructed4096-coordinate vector

~~~text
y = (100,101,100,...,100)
y_hat = y + 2*e0.
~~~

These values come from legal INT8 products using one active input coordinate and zero padding. Scaling the previous CHECK-corruption alias by2 can publish the corresponding valid wrong first group: raw CHECK errors(2,2,6,0) alias DATA0=-2,CHECK3=-4. The other groups are unchanged.

For the synthetic identity nearest-clamp endpoint, all values remain within INT8 and F(y)=y,F(y_hat)=y_hat. Exact energies are

~~~text
||y||² = 4096*10000 + 201 = 40960201
||y_hat-y||² = 4
relative error = 0.0312499233%.
~~~

Both raw and endpoint easily pass1%. Now define a healthy two-logit readout selecting coordinates0 and1:

~~~text
clean logits = (100,101) -> greedy token1
fault logits = (102,101) -> greedy token0.
~~~

Both decisions have strict margins; no tie rule is involved. A deterministic next-state/input function may then receive a different token, so the next operand need not lie on the saved clean path.

This is a source-independent nonimplication, not a claim that OPT’s readout selects these coordinates or that its token actually flips. It shows that even an endpoint1% criterion is not a universal token, KV-cache or model-accuracy certificate. The actual downstream margins and sensitivities were not measured.

## 5. Control C: an exact-affine reference need not reproduce FP32 conversion order

The pinned public interfaces confirm that q_proj uses an INT8-output class and out_proj an FP32-output class with scalar runtime coefficients; the conversion uses per-tensor weight quantization. They do not reveal the loaded module values or certify a CPU reconstruction of the executed binary. [Pinned torch-int Linear](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/nn/linear.py), [pinned SmoothQuant attention construction](https://github.com/mit-han-lab/smoothquant/blob/c61476d728e42ae0d8a35e7e78494edcac3237b5/smoothquant/opt.py).

A small **defined arithmetic-order control** shows why an exact-affine diagnostic cannot be substituted for every healthy FP32 endpoint:

~~~text
y = 2^24+1 = 16777217
y_hat = y+1
a = 1
b = -2^24+1 = -16777215

exact affine:
    y+b -> 2
    y_hat+b -> 3

accumulator-first RN32:
    RN32(y) = 16777216
    RN32(y_hat) = 16777218
    RN32(RN32(y)+b) -> 1
    RN32(RN32(y_hat)+b) -> 3.
~~~

The exact-affine relative change is50%; the specified converted endpoint change is200%. The raw relative error is only1/16777217≈5.96046e-8. Bias is itself exactly representable; the differing first conversion is sufficient.

The integer dot16777217 is legal:1024 products(−128)(−128) plus1×1 and zeros. It safely fits INT32 and the declared root DATA format. This is **not** an INT32-overflow concern or evidence of a loaded bias/binary defect. It validates Explore’s explicit qualification that the actual conversion/rounding order must be preserved. Exact raw recovery followed by the same healthy actual F still gives exactly the clean F output.

FP32 here is an offline endpoint-semantic control. PuD arithmetic and the runtime syndrome threshold remain integer/T=0; no FP fault campaign or new tolerance policy is introduced.

## 6. Control D: changing the probability denominator changes the conclusion

### 6.1 Step versus prompt weighting

Construct conditional quality outcomes that fail only on the last prompt’s eight saved rows. This is a weighting example, not an observation of the captured data.

| Declared target | Success probability |
|---|---:|
| Uniform among1000 saved steps | 992/1000=99.2% |
| Uniform among32 prompts, then within each prompt | 31/32=96.875% |

The same outcomes support one99% target and miss the other. The total-variation distance between these two finite-bank weighting laws is2.325 percentage points, attained by that event. Prompt weighting must be declared before reporting a winner; neither weighting is automatically the user’s intended new-prompt distribution.

### 6.2 Six marginals versus one joint event

On1000 shared IDs, let each of six modules fail on its own disjoint set of10 IDs. Every module has99% marginal success; all six succeed jointly on940 IDs, or94%. This attains the union-bound floor and shows why a shared ID and six marginal certificates do not imply joint99%.

It is a constructed probability table, not a claim about actual MAJ dependence. Even conditional independent fault draws can coexist with operand-dependent conditional probabilities, so the mean of per-ID products generally differs from the product of bank means.

### 6.3 What remains valid

Once the saved bank is fixed, independently resampling IDs with replacement and using fresh independent fault draws can produce IID Bernoulli trials for that specified mixture. Sequential dependence during the original clean capture does not invalidate this conditional design. Fixed round-robin or stratified sampling has a different design and must use corresponding uncertainty treatment.

All-pass one-sided95% bounds reproduce:16/16→.829250277,128/128→.976867595,299/299→.990030853,1000/1000→.997008750,2000/2000→.998503255. The capture’s1000 clean validations are not Bernoulli fault successes to which these bounds apply. No fixed2000 campaign is shortened here.

The mean-square uniform-input calculation also reproduces500434794971136. It is an expected gold energy under fresh uniform operands, not a norm or failure bound for a captured row. Matching shape/dtype/p does not identify the conditional quality law. Explore’s near-unit TV separation from six fixed W matrices is correct and gives no useful automatic probability-transfer guarantee.

## 7. A precise positive bridge for exact continuation

The limitation should not be overstated as “clean data can never support any trajectory result.”

For a fixed initial token/cache and matching deterministic remaining computation, if every relevant protected call publishes the exact same endpoint as the clean execution, induction preserves the model state and next token. Raw exact restoration is sufficient for each such endpoint equality, provided its parameters and actual deterministic F match.

More precisely, let E_j mean that all endpoint publications through call j equal the clean path, and let delta_j bound

~~~text
P(endpoint differs at call j | E_(j-1)).
~~~

Then the first-departure/union bound gives P(E_n) >= 1-sum(delta_j). No independence is required for this conditional-bound statement. A complete memoryless fault model can sometimes obtain these hazards from the corresponding clean-path inputs; off-path states are not needed merely to bound the event of never leaving that path.

The present bank supplies no such fault hazards or complete model-wide guarantee. Its average raw/endpoint1% success is weaker than endpoint equality, and the selected six modules are not every operation in OPT. As a sensitivity illustration only, hypothetical independent99%-exact calls across6 modules×32steps give .99^192≈14.5197% all-call exactness. That is neither measured accuracy nor the probability of a token difference.

Thus the exact-recovery implication and a potential exact-path theorem survive. Current approximate bank success cannot be promoted into them. Full-model accuracy/PPL remains a separate objective; this does not prevent a valid scoped GEMV benchmark.

## 8. Checks, triggers and scope boundaries

| Attempted inference | Stress result |
|---|---|
| Healthy external decoder means CORRECTED restores true DATA | False outside radius; Control A changes previously correct DATA |
| Final zero syndrome means raw or endpoint correctness | False for a wrong valid codeword |
| Raw1% means projection1% | False under the explicit quantization control |
| Projection1% means identical greedy continuation | False under the explicit toy readout |
| Exact raw restoration implies same healthy local F | Survives with matching parameters/semantics |
| Quantization-margin bound applies without a residual-radius guarantee | Unsupported; the bound requires its stated R |
|6000 capture rows establish6000 fault successes | False; capture contains no fault experiment |
| Conditional IID bank replay requires independent original prompts | False; fresh ID resampling/fault draws suffice for that fixed mixture |
| Same p/operation count proves old/native/real-operand reliability | Unsupported; conditional input and faulted-state semantics remain unqualified |

In Control A, later zero-syndrome PASS supplies no retry trigger. Retry is disabled by the current policy. Rechecking the same wrong valid tuple cannot distinguish it from another valid codeword.

The initial corruption has three CHECK symbols; it is not classified as one physical persistent fault or a failure inside t=2. No native MAJ-site realization or occurrence probability was established. Persistent MAC/accumulator, shared-input/storage, scale/control corruption and arbitrary endpoint faults are outside this selected IID PuD claim. They were considered as trust boundaries and do not expand the fault target.

L12’s returned-state width contract and old-to-native graph compatibility remain independent OPEN issues. A real operand bank, a healthy p0 endpoint comparison or successful event bookkeeping does not resolve them.

## 9. Decision consequence and one smallest next task

Keep g4/L4,L8,L12 and the primary raw1/2/3% target. The existing synthetic L4/L8 n16 evidence does not select an actual-decode99% winner; L12 has its own graph/width qualification. Current alarm/repair mix, endpoint percentages and actual model effects remain OPEN.

Retain Explore’s one proposed **offline capture-to-endpoint contract audit** on already saved evidence when available through its authorized access:
- Bind exact W/X/Y ordering and hashes to loaded a/b/bias, scalar conversions, endpoint binary/dispatch and clean outputs.
- Report actual clean norms, zeros, saturation and quantization margins; preserve raw and endpoint metric names and weighting.
- Leave runtime endpoint agreement OPEN if actual outputs or conversion semantics cannot be reconstructed. Do not generate a fault success rate or accuracy result from that audit.

Controls A–C can test the proposed endpoint reference before it is used to label residuals. The actual captured buffers must determine applicability; synthetic parameters are not substitutes. No new MC/inference, formal runtime guard, code feature or queue change is proposed here. No running source/config/experiment is modified.

## 10. Reproducibility and read receipt

Mandatory files were freshly fetched at the pinned main head. All three core blobs and AGENT_WORKFLOW are unchanged from their prior complete reads. Context v0.20/D31 and CURRENT were reconciled against prior complete content; all changed/added lines were read and unchanged text retained.

Additional repository reads were only CURRENT’s directly linked baseline, decode README/results/evidence guide, event-repair validation/launch, MAT16 handoff, family decision and original CS-1 config. The latter’s historical prelaunch/resource fields do not override latest CURRENT/workflow. No nested metadata/archive/quant buffer, original NPY, repository implementation source, upstream checkout, server, live process or old nightly body was opened.

Pinned public torch-int Linear and SmoothQuant attention source were checked as literature/implementation references. Source interfaces do not establish the loaded private parameters or actual binary agreement.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 8ddff2e050ef24f88ac2b4c35090c423cf7d9224 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| 10_workspace/CURRENT.md | 8666e0878d902e6bd16e4b4f0248f814a98df5f1 |
| Tonight’s Explore | f5631bb050f7bd85aa475a7e2b792837baa8707e |
| AGENT_WORKFLOW.md | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| Confirmed baseline | eec82d958a24e8657cc14808471ab1b536754822 |
| Decode README | a20c2f9e02085ef81c8ea0af8eb2aced4a7fee10 |
| Decode results | 7a34d3ca10384c7784cf60bdb9019b385d128fef |
| Evidence guide | 8e04a3712ecc20ec10f6a05d86f91f5c785c3757 |
| Event validation | e1ef8c088417b7e7479363829cb0f814b7431e34 |
| Event launch | 07da496be4fae637fa28486fd0c817a46f7da166 |
| MAT16 handoff | a822135d56d0e429f970716e6c6e8012591fa18c |
| Family decision | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
| Original CS-1 config | c97c5525cba7ecfb14f3cf76deb81b91798866dd |

New deterministic checks used exact BigInt support solving and squared-error comparisons, binary-exact requantization products, FP32 round-to-nearest controls, constructed probability tables, binomial all-pass bounds and uniform-energy arithmetic. Independent reviewers checked the central alias, endpoint example and statistical boundaries. These are mathematical/semantic controls, not fault trials, native tests, capture revalidation or measured model failures.

Only this dated Stress report is added to main. RESEARCH_CONTEXT, core, CURRENT, code, experiments, queues and canonical statuses remain unchanged.
