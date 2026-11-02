# Stress / Falsify — node-ready commit needs identity and full-tuple lifetime

- Date: 2026-11-03, Asia/Seoul; heartbeat 2026-11-02T18:01:16.639Z.
- Status: STRESS / CONDITIONAL CLAIM SURVIVES / IMPLEMENTATION EVIDENCE OPEN.
- Read branch: main, pinned at `a11376da7def84b9b9b059ed51e3d1e231b7ffaa`.
- Target: [tonight’s Explore](2026-11-03_01_explore_quality_preserving_node_ready_commit.md), especially its §6 pathwise value-equivalence theorem and §7 commit obligations.
- Work: required-source reconciliation, selected CURRENT-linked documents, exact small arithmetic/protocol controls and independent review. No new MC, production trace replay, synthesis, live process/manifest query, campaign change or scheduler change.

## 1. Verdict

**No serious counterexample was found inside Explore’s complete stated premises.** Its deterministic finite-DAG argument is sound: with identical semantic fault samples, node functions, exact child versions and coherent publication, changing the order of independent nodes preserves every root value. Operand-dependent error propagation does not break the induction because the actual operands are identical.

The important surviving risk is an unverified implementation obligation: **a valid checksum does not establish that a tuple belongs to the intended child or that its DATA and CHECK fields came from one completed publication.** A correct node-ready implementation must establish those facts before releasing a parent. Arithmetic rechecking cannot supply missing provenance.

Two exact controls below make that distinction concrete. Reusing a live child’s storage can silently substitute another valid codeword. Premature DATA-only readiness can make two individually correctable child faults turn into a parent miscorrection with 5% relative L2 error. Both violate premises Explore explicitly requires. They are validation targets, **not observed defects in the current source/RTL and not counterexamples to the qualified theorem**.

No unconditional speedup, Q16 sufficiency, new quality certification or engine-count recommendation survives merely from this theorem. Explore already keeps these claims separate; that restraint survives this pass.

## 2. Scope and current evidence

[CURRENT](../CURRENT.md) takes precedence over older prelaunch and resource notices. The active scientific boundary is complete signed INT8 products and all balanced reduction inside PuM, checks after the first L terms and every upper merge/root, exact T=0, healthy separate corrector/feedback, no retry, and original whole raw DATA+CHECK on DUE or unmaterializable replacement. DATA and CHECK MAJ outputs use the homogeneous IID proxy p=1.7e-6. W/x/R sources, control, COPY/MOV/NOT and the external corrector are healthy in this model.

The latest published operational notices describe the authorized small-DEC 12-cell fixed2000 execution/resource continuation and the four-cell small-SEC fixed2000 queue. They do not supply their completed quality here. The 63 host workers, removed host RAM/AS/duration caps and retained disk safeguards do not specify hardware verifier/decoder replication. No live run files or process state were queried.

The [technical Markdown](../../기타/PIEC_Design_Verification_20261102.md) and [evidence guide](../../기타/README.md) describe one normal ingress lane, II1/first response1cycle, one alarm core and a Q16 ordered ring. The guide states that the parallelism revision performed no new MC, synthesis or performance replay. Tagged node-ready commit and replicated engines are proposed comparisons.

Fault classification for the controls is essential:

| Control | What is exercised | Relation to the declared claim |
|---|---|---|
| Coherent child substitution | Healthy arithmetic with a deliberately wrong storage-lifetime rule | Violates exact-version/live-result premises; protocol mutation, no new injected control-fault class |
| Partial CHECK publication | Two/one erroneous CHECK fields at child boundaries plus deliberately premature readiness | Child errors lie within DEC’s symbol radius; early parent consumption violates atomic full-ACK premise |
| Allocation deadlock | Healthy finite storage and an incompatible destination-allocation rule | Violates resource-legal completion premise; no evidence current PuM allocation uses that rule |
| Long head with low average work | Abstract timing using the stated isolated core/ring conventions | Refutes using average load as a finite-capacity guarantee, which Explore does not do |
| Out-of-radius checksum alias | Ordinary integer-code ambiguity at a checked boundary | Existing reliability boundary preserved by equivalent scheduling; no frequency/native-site claim |

The CHECK-state controls are exact tuple-level tests. This pass did not construct or replay their bit-level MAJ injection traces, so it does not claim a measured occurrence rate or a specific frozen primitive-site realization.

## 3. Control A: a coherent stale child passes every checksum

Let E_K d=(d,Kd) and H=[K|-I]. Then H E_K d=0 for every representable d. Therefore a checker cannot distinguish the intended valid child from a different valid child using H alone.

Use the actual compact-g4 DEC column quoted in the technical document for DATA position2 (the second DATA coordinate, one-based):

```text
h = K[:,DATA2] = (-1, 2, -2, 2).
```

All other DATA coordinates are zero. Define the scalar shorthand E(a)=(DATA2=a, CHECK=a*h).

1. The intended children are A=E(10), B=E(10); their healthy parent should publish E(20).
2. A finishes its full correct commit/ACK. Its request descriptor becomes reusable.
3. An incorrect lifetime rule also reuses A’s still-needed payload storage for an unrelated completed C=E(11).
4. The parent’s old child reference now reads C+B and publishes E(21).

Every received operand and the parent result has zero syndrome. There is no arithmetic fault, decoder alarm or out-of-format value. The intended DATA2 is20; the result21 has relative L2 error1/20=5% when the other intended output coordinates are zero. These small values fit even narrow partial-result fields. A signed-INT8 fixture can produce the clean values; this is not a statement about the uniform full-range population frequency.

This falsifies the weakened rule “ACKed request storage can be reused because the tuple was checked.” A response-generation check only when A returns is insufficient if A’s already-committed payload is later overwritten before its consumer reads it. The child reference must still identify the correct live publication when consumed.

**Why it is not an Explore counterexample:** Explore separately requires safe slot generations, exact child versions and retained live results until parent consumption. Following those rules excludes step3. The permitted text does not establish a present stale-storage bug.

**Why another arithmetic check or retry is not a remedy:** H E(21)=0 at every same-code healthy ancestor. No check-triggered recovery occurs. Retry is disabled in the current policy; merely rereading the same substituted child would reproduce the wrong inputs.

## 4. Control B: DATA-ready can turn supported child repairs into parent SDC

This is stronger than an arbitrary over-radius raw tuple: both children are individually inside DEC’s correction radius, and the exact decoder repairs them. The only deliberately broken rule is releasing the parent before the CHECK feedback is complete.

Use the same real compact-g4 h. Each clean child has DATA2=10 and CHECK10h=(-10,20,-20,20).

| State | DATA2 | CHECK0..3 |
|---|---:|---|
| Clean A and clean B | 10 | (-10,20,-20,20) |
| Raw A: CHECK residual(-1,+2,0,0) | 10 | (-11,22,-20,20) |
| Raw B: CHECK residual(0,0,-2,0) | 10 | (-10,20,-22,20) |
| Correct final A and B | 10 | (-10,20,-20,20) |

A has two wrong symbols, B one. The qualified exact DEC decoder returns each clean child. DATA happens already to be correct, so a broken DATA-only readiness signal could assert before the nontrivial CHECK writes finish.

If the parent reads those raw CHECK fields while reading DATA2=20, its state is

```text
DATA2 = 20
CHECK = (-21,42,-42,40)
s = 20*h - CHECK = (1,-2,2,0).
```

The following two-symbol error estimate matches every syndrome row:

```text
estimated DATA2 error = -1
estimated CHECK3 error = -2
H*estimated_error = (-1)*h + (0,0,0,2) = (1,-2,2,0).
```

Subtracting it publishes

```text
DATA2 = 21
CHECK = (-21,42,-42,42) = 21*h
syndrome = 0.
```

Under the qualified full-spark DEC condition the at-most-two-symbol solution is unique. The parent makes a mathematically consistent correction to a wrong codeword. The relative error is5%, failing all1/2/3% cuts. Exactly, for percent cut k=1,2,3, the success comparison is10000*1 <= k²*400; each is false. No FP rounding, nonzero verifier threshold, zero-denominator convention or overflow is involved.

With the required full DATA+CHECK ACK, the parent instead reads both repaired children and publishes E(20) exactly. Thus the supported-radius guarantee survives proper publication.

The important distinction is **not** that one new physical fault was proven to create three parent errors. The child raw errors are specified symbolically; a healthy-control implementation mutation lets old fields escape their completed corrections. No parent MAJ fault is needed after that mutation. A generic “CORRECTED” action count, DATA-ready bit or final zero syndrome would not expose the lost commit invariant.

## 5. DUE, checksum corruption and inherited wrong codewords

A node-ready schedule must publish the identical original whole tuple on DUE/fit rejection. “DATA unchanged” is not sufficient: applying some tentative CHECK patches before restoring raw DATA changes the state inherited by the parent.

Control B’s parent raw state also provides a direct checksum-only overload example if taken as an original completed tuple: its three erroneous CHECK fields exceed DEC’s radius and alias the two-symbol estimate above. That is ordinary bounded-distance ambiguity, not a newly discovered failure of DEC inside radius.

Once a wrong E_K delta has been published, an otherwise healthy same-code merge preserves that component:

```text
H(E_K delta + E_K d) = 0.
```

A later check therefore need not trigger. Additional actual faults can alter subsequent decisions; this is not a claim that every random trajectory permanently retains a fixed numeric delta. DUE children may cancel, remain wrong, or become locally correctable at their parent. The actual full child state must be propagated.

Equivalent scheduling preserves all of these favorable and unfavorable outcomes. It cannot convert “same quality” into “safe against all checksum errors,” or make a preexisting rare miscorrection tail disappear.

The no-retry policy is unchanged. Persistent MAC-lane/accumulator defects, shared input/storage corruption, FP and T>0 are outside this night’s selected homogeneous-IID PuM claim. Its theorem supplies no coverage for them. They were checked as scope boundaries, not added as new primary fault campaigns or used to refute a narrower claim.

## 6. Free request credits do not prove progress

**NEW deterministic resource negative control:** two committed children occupy the only two live-result slots. Their request descriptors have been fully ACKed and freed. The parent requires a distinct free destination before it may issue; child storage is released only after parent consumption.

No destination exists, so the parent cannot start reading. No child can be released until that read starts. There is no enabled operation, although all arithmetic/control components are healthy, request credits are free and arbitration is fair.

The same wait-for pattern can fill a16-slot live-result pool with16 children. This pool is not automatically the Q16 request ring. Actual PuM may provide in-place reuse after safe input capture, reserved scratch or a different allocation schedule; none was inspected here. The example does not establish a production deadlock.

It does establish why fairness, exactly-once requests and backpressure alone do not prove liveness. Explore’s assumption of a complete resource-legal execution is an additional obligation. One must validate the actual allocation/consumption schedule; adding an alarm core would not break this particular storage wait cycle.

## 7. Low work per tuple cannot certify Q16 or useful speedup

The source’s four n1 V/A/W records reproduce:

| DEC profile | W/V intrinsic cycles per normal request |
|---|---:|
| g4/L1 | .020060723 |
| g8/L1 | .039284018 |
| g4/L2 | .040293040 |
| g8/L2 | .079046474 |

These are separate individual benchmark records. W is the sum of isolated m+4 next-accept spacings, not end-to-end core occupancy under every output hold, population utilization or GEMV added latency.

A small countermodel is enough to reject an average-only queue guarantee. Suppose4096 independent requests are offered at one per cycle, one head alarm searches36 candidates, and the remaining requests are PASS. With normal classification at1, alarm start1, response at40 and one-cycle commit/ACK ending41, the ordered Q16 ring can accept requests at0..15, then has no reusable entry for the request offered at16 until41. Here ACK releases its credit before admission at the same cycle boundary; a convention with next-cycle credit visibility would resume at42 instead. Under the declared convention the request waits25cycles. Yet W/V=40/4096=.009765625, less than1% nominal intrinsic load at one tuple/cycle.

This is an abstract ring/ACK timing illustration, not a sampled DEC trace or a whole-GEMV speedup estimate. All complete resources and dependency releases would have to be modeled for that claim. A DECg4 single+pair catalogue has8+28=36 candidates, making the illustrative search length compatible with its abstract search bound; no actual saved m=36 event is asserted.

Likewise64 times the g8/L2 empirical W/V divided by four cores is1.26474359 under the stated saturated-input hypothesis. This does not establish an observed overload of the (64,4) MODEL, whose actual arrivals may be producer-limited/backpressured.

Explore’s seven-node examples already distinguish earlier internal completion from last-root improvement. No universal speedup follows, and no source-backed actual HOL contribution can be recovered from V/A/W totals alone. Current generic area sums also reproduce:152334=113234+39100 and218764=156370+62394. They are one-design anchors, not replicated or node-ready area/clock measurements.

## 8. Semantic fault assignment and threshold controls

The retained pathwise theorem requires the same fault bits attached to the same semantic primitive/role/bitline opportunity, alongside the same matrix variant, widths, local operation order and deterministic decoder/publication rule. Matching a seed or a numeric error delta is weaker.

For example, a scheduler-order global draw stream(1,0) assigns the first fault to A under order A,B and to B under order B,A. A minimal arithmetic illustration with clean offset100 and fault weights1 and2 gives101 versus102, changing a1% quality classification. This is an abstract RNG-mapping unit control, not a constructed MAJ/DEC campaign case.

That witness refutes automatic **pathwise** identity under a reordered global cursor. It does not prove that the marginal quality distribution changes: genuinely IID draws assigned nonanticipatively to a fixed set of semantic opportunities can remain exchangeable. A separate distributional equivalence argument may suffice for a population claim, but cannot turn a changed per-seed output into a paired identical-output replay or an additional independent trial.

Offline replay may know a request’s recorded intrinsic m in order to model its eventual response. The scheduler itself must choose only from presently available information. Using future m/PASS labels to prioritize work can bias a latency comparison even when all values are preserved. Explore explicitly excludes such choices.

The current acceptance test is exact integer T=0. Output relative-L21/2/3% is a scoring criterion, not a runtime syndrome tolerance. The concrete5% controls above avoid threshold ambiguity. FP/T>0 behavior was not reintroduced, and no numerical weakness was invented for an unchanged exact-int computation.

## 9. The measured quality boundary is unchanged

The [completed EXP-20261101-01 analysis](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) and [summary](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) reconcile to5869 attempts/17607 policy outputs:93 benchmarks+880 pilot+896 refinement+4000 confirmation. There are two fresh fixed2000 producers, not5869 independent confirmations of one setting.

| Fully-PuM setting | Successes at1/2/3% | Pointwise99% target disposition |
|---|---|---|
| SEC g4/L1, n2000 | 1939 /1962 /1976 | Excluded /excluded /unresolved |
| DEC g64/L1, n2000 | 1957 /1963 /1969 | Excluded at all three cuts |
| TEC g8/L8, refinement n128 | 128 /128 /128 | No heldout confirmation; one-sided95% lower .976867595 |

SEC3% upper .991712079 leaves the target unresolved. DEC3% upper .988756433 excludes it; the tighter cuts are also excluded. DEC’s574/2000 exact results and small median do not remove its tail. The small compact DEC matrix is distinct from g64’s positive-moment matrix.

A proven identical-output scheduling change preserves these classifications. It cannot certify an excluded/unresolved point, borrow Wx external-merge quality for fully-PuM, pool timing records as trials or supply missing small-DEC/SEC results.

Consequently the active g,L selection rule survives: first establish the specified cell/epsilon quality support, then compare compatible finite-resource makespan, actual correction/commit work and area. No g,L or engine count is promoted here.

## 10. One decision-relevant next task

Retain Explore’s one proposed comparison: a read-only, paired ordered-versus-node-ready audit of one already COMPLETE saved DECg4/L1 benchmark at the same(1 normal lane,1 alarm core,Q16) and capture/feedback resources.

The first gate is reconstructability. The allowed summaries do not establish that the saved artifact contains every normal request, node/version/variant identity, semantic fault mapping and full publication/handshake state. If those cannot be reconstructed faithfully, report the value equivalence/HOL effect as unverified rather than fabricating timing order or requesting another MC campaign.

For a later authorized implementation/replay, the controls in §§3–6 should distinguish a correct protocol from deliberately weakened variants. Compare complete publication tuples keyed by epoch/node/interval/variant/version and dependency consumption, not just scalar ready times. A root hash alone can conceal internal discrepancies that cancel. Existing per-node matching in Explore’s proposal is therefore justified.

Only after that value/progress gate should the paired replay report last-root makespan and actual slot/storage/port stalls. Count the retained trace once. This report does not execute the replay, edit frozen scenarios or change the live DEC run, SEC queue, resource continuation or scheduler.

## 11. Reproducibility and read receipt

All required files were fetched at the pinned main head. CURRENT and tonight’s Explore were read in full. The three core blobs are byte-identical to the preceding complete reads. Context was fully reconciled against the prior complete content: its sole inserted operational paragraph removes future host wall-time caps; its remaining text is unchanged. AGENT_WORKFLOW was also read/reconciled. Latest CURRENT supersedes historical prelaunch/resource statements.

Additional reads were confined to CURRENT’s directly linked technical Markdown/guide, the three small-DEC/resource/small-SEC READMEs, and the completed analysis/summary. No nested source, raw trace, unlinked receipt, Word binary, live manifest, process or unrelated archive was opened. The source architecture/counters are attributed to those published documents, not to an independent inspection of their unlinked implementation.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 589816539c62f942002a3c8e4221af692f2e3dc9 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| 10_workspace/CURRENT.md | 824070d50d0fee032ab9c9b3c941a39d1dd0a4f7 |
| Tonight’s Explore | 3399874992a08403c7e817ca3be3fa0c35005104 |
| AGENT_WORKFLOW.md | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| Technical Markdown | 021173537560aa2dbc5b811a8bb1a808a4ffd289 |
| Technical evidence guide | f671e28e2203b704ecd314dafe9c5765038a4a38 |
| Small DEC README | f7c7873cf38e45235ac0054fd35c709d44203a19 |
| Resource continuation README | 66f93caaa24c9c894e7279475cbb96e9e060d81a |
| Small SEC README | 29bee51741fc32568c199cad47ffbdcbf7ad196a |
| Completed RUN_ANALYSIS_KO | 7b65da399e1965f7e12e8f454d49f6cfdf27ce83 |
| Completed EXPERIMENT_SUMMARY | 98d15e3829e0bf8b19446b88a1683b66af2860f8 |

New deterministic work verified the h-column arithmetic, child supported-error counts, all four parent syndrome equations, exact1/2/3% failure comparisons, stale-codeword identity, correct full-ACK result and the stated resource/timing countermodels. Twelve small assertions passed; independent reviewers checked the theorem, numeric alias and evidence/CI limits. These are analytical controls, not Monte Carlo samples, RTL tests or source replay. No new literature fact is required for the counterexamples.

Only this dated report is written on main. RESEARCH_CONTEXT, core, CURRENT, code, experiments, queues and canonical statuses are not modified.
