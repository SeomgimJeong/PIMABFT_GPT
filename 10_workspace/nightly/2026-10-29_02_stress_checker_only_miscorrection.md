# Stress / Falsify — checker-only miscorrection and wide-return bounds

- Night: **2026-10-29, Asia/Seoul**; trigger `2026-10-28T18:01:50.833Z` (03:01:50 KST).
- Branch and read snapshot: **main**, `1946530875ad2774155087c388305759dc10d104`.
- Predecessor: [tonight's Explore](2026-10-29_01_explore_wide_checker_exposure.md), blob `ad817f612a3ddf17c4b16eced567f1b1148de9a5`.
- Status: **COMPLETE scoped analytical Stress pass**; no missing predecessor. Native/physical validation remains incomplete.
- Execution: bounded in-memory integer/probability checks only. No new simulator, heavy campaign, Monte Carlo run, queue entry or code adoption.

## 1. Result

**The conditional Explore calculation survives.** Its moment/Pascal widths, padded MAJ counts, in-radius probabilities and finite G8 Pascal rank result reproduce. No serious counterexample was found inside the explicitly declared IID, absorbing-error, independent-cone and perfect-restoration assumptions.

Three concrete boundaries prevent interpreting that calculation as a hardware reliability result:

1. **Checks alone can induce SDC:** at every minimum-row strength, t+1 erroneous checks can make the ordinary t-correcting decoder overwrite healthy data and pass the full syndrome recheck. The lower-width Pascal proposal retains this exact alias.
2. **COMMON-width needs a return-width contract:** if its data outputs return all60 accumulator bits, its worst-case syndrome widths reach83 bits. The MIXED profile's at-most61-bit table cannot be reused. If high data planes are discarded, faults confined to those planes can be numerically masked.
3. **Marginals do not identify whole-job reliability:** explicit alternative joint laws preserve all symbol q_i but change the radius result dramatically, including changing whether the p1e-5 case crosses99%. These are dependence countermodels, not measured PuDGhost behavior or refutations of the declared IID curve.

The strongest surviving risk is **wide-check faults causing accepted miscorrection before actual representation-dependent propagation and live-state restoration have been measured**. The pass does not invent a native single-MAJ realization or assign a physical SDC probability to its algebraic witnesses.

## 2. Authority and evidence boundaries

**REPOSITORY EVIDENCE:** context is now v0.15. CURRENT's October28 update takes precedence over historical “NOT RUN” and earlier datatype/comparator language.

- PIEC PuM remains **INT, no retry**, output-symbol SEC/DEC/TEC/QEC with faultable data and checks; exact T=0 primary and integer T>0 separate.
- Native C2M RAW followed by XOR-ECC is now an authorized analytical comparison. It is distinct from the existing same-MIMDRAM protection adapter; C2M+PIEC execution is still excluded.
- PIM61+3 remains a functional study with no extra checker MAC hardware, no erasure study and no new native PIM simulator/timing work.
- The directly linked **EXECUTION.md reports17,234 completed pilot jobs /763,932 heterogeneous trials**, while the whole request remains PARTIAL. Native builds reached their caps. This report read that execution account, not its nested logs, archives or result bodies.
- Its moment arm is G4; the scalable G16 integer-RS arm uses different coefficients. Neither is evidence for an implemented G8 Pascal or moment square-padded schedule. PuD_PROXY and PIM IDEAL_WIDE_CHECK labels remain material.
- The October28 analytical package is complete for its stated arithmetic/probability models; native functional work was not run in that package.

The counted pilot records are not a pooled physical fault-rate sample. A lack of job failures is not the absence of DUE or SDC within a fault experiment. No historical completed result or current experiment status is changed.

## 3. Exact counterexample: only checks are initially wrong

### Scope

This attacks an **unrestricted safe-correction interpretation outside the radius**, for the codeword/syndrome bounded-distance decoder interface. It does not refute correction of every support≤t error. Additional independent observations could distinguish histories; repeating the same H equations cannot.

For either current moment code or proposed Pascal code,

```text
moment: C[j,i] = i^j
Pascal: C[j,i] = choose(i+j-1,j)
H = [C | -I_r], r=2t
```

the data node i=1 has column (1,…,1). Therefore

```text
v = (data1=1, other data=0, every check=1)
```

is a nonzero valid codeword: Hv=0.

Start from the correct all-zero codeword. Let the actual error e change only the **first t+1 checks** to +1. Every data value is still healthy. Then

```text
He = (-1 repeated t+1 times, 0 repeated t-1 times).
```

The competing t-sparse error d changes data1 to −1 and the remaining t−1 checks to −1. It has the same syndrome. Required t-error decoding of that competing interpretation subtracts d:

```text
e - d = v
data1 changes from healthy0 to wrong1;
all checks become1;
full postcorrection syndrome is0.
```

The received word is t+1 away from the actual zero word and t away from legitimate codeword v. A decoder that must correct all legitimate t-sparse patterns cannot infer the actual transmitted word from those same code observations alone.

| Arm | Actual errors, all +1 | Competing error, all −1 | Accepted result |
|---|---|---|---|
| SEC r2 | z0,z1 | data1 | Healthy data1 overwritten to1 |
| DEC r4 | z0,z1,z2 | data1,z3 | Same |
| TEC r6 | z0,z1,z2,z3 | data1,z4,z5 | Same |
| QEC r8 | z0,z1,z2,z3,z4 | data1,z5,z6,z7 | Same |

**BOUNDED RESULT:** all eight tests—four strengths in each of the moment and Pascal G8 codes—passed exact BigInt syndrome equality, support counts and zero final residual checks. Received and accepted values are all0/1. No overflow, tolerance, floating point or extreme coefficient amplitude is needed.

For QEC specifically, five wrong checks are enough to cause this SDC even with initially perfect data. Thus check-only overload is not intrinsically harmless or necessarily DUE. Equally, it is wrong to label every overload SDC: the error amplitudes, actual decoder and acceptance path determine the outcome.

The independent scoring oracle must label this as **prewrong_data=false, prewrong_codeword=true, wrong_accepted=true** after decoding. It is neither successful checksum-only restoration nor successful data correction. The existing protocol already separates these labels; no logging defect in the repository is asserted.

### Primitive-count and physical limits

This is an output-symbol construction, not five measured MAJ failures or one correlated command failure. Giving it F=1 requires an actual one-bitline sense result and a normal downstream graph reaching all selected check symbols. A SIMD command common to several columns does not itself establish one shared random corruption.

Conversely, a trace with independent check owners could reach these symbols through several independent faults. Its occurrence probability and resulting numeric amplitudes still require actual primitive replay. The proxy probability Pr(Q_check>4) cannot be substituted for this specific QEC SDC probability.

The prior mixed data/check alias also survives both codes because the same node1 column is unchanged. Pascal's positive minors establish finite exact distance; they do not add rejection of every t+1 pattern. No new checksum row or alternative mechanism is adopted here.

## 4. COMMON-width return policy changes the faulted arithmetic bound

Explore explicitly bounds MIXED-width syndromes using22-bit returned data and row-specific check accumulator widths. Its moment signed syndrome table

```text
26 /29 /33 /39 /45 /49 /55 /61
```

reproduces under those premises.

COMMON-width QEC executes all columns with b30/a60. This leaves two distinct possible interfaces:

### A. Full60-bit data values are checked

If every returned data word can be any unsigned60-bit value and each check word can also be any unsigned60-bit value, then

```text
-(2^60-1) <= s_j <= (2^60-1) * S_j
S_j = sum(i^j), i=1..8.
```

The required signed widths are

```text
64 /67 /69 /72 /75 /77 /80 /83 bits.
```

A single data-node8 bit59 error from an all-zero state already gives

```text
s_7 = 8^7 * 2^59 = 2^80,
```

requiring82 signed bits for that particular value. A verifier designed only for the MIXED return table cannot represent it.

**This falsifies reuse of the MIXED bound as an unconditional COMMON bound**, not a claim that Explore made that reuse or that existing code contains this overflow. The implemented return policy was not established by the report. Cast/shift/multiply must widen before arithmetic; merely storing a wrapped result in a wider variable does not restore the lost value.

### B. Data is sliced to22 bits before numeric checking/publication

A bit59 upset confined to the discarded high data planes becomes zero under a22-bit slice. Provided it does not contaminate later live state or low bits, it is masked numerically. Counting every one of the3,690 padded ordinary-prefix MAJs as a lasting data-symbol error is then not an actual propagation law.

This does not prove all padding faults are harmless. High-plane scratch reuse, carry/state aliases or later full-word consumption may keep a fault live. The boundary must specify which word is checked, written back, reused and published.

Explore's absorbing-error proxy is explicit, so neither interface invalidates its deterministic arithmetic calculation. They show why the physical implementation cannot inherit both the smaller return bound and the pessimistic “every padded event damages the observed symbol” interpretation without checking their compatibility.

## 5. A quantified joint-law countermodel

The Poisson-binomial calculation needs independent symbol indicators; whole-job exponentiation also needs the stated composition conditions. Operation counts or marginal q_i alone do not supply them.

For the MIXED moment QEC ordinary prefix, preserve exactly

```text
q_i = 1-(1-p)^u_i.
```

Define an alternative joint law using a common uniform U:

```text
bad_i = 1 if U < q_i, else0.
```

Every symbol keeps the same marginal q_i. But at most4 symbols are bad iff U is at least the fifth-largest q_i. Here that threshold is check j3, with u=1,501 at ordinary prefixes and1,387 at first prefixes.

If a fresh U is used independently at each group/frontier, whole-radius probability is

```text
(1-p)^[32*(1387 +63*1501)] = (1-p)^3,070,400.
```

If instead the same U is shared across the entire job, the ordinary prefix dominates and whole-radius probability is simply (1-p)^1501.

| p | Explore's independent MIXED QEC radius result | Coupled symbols, independent frontiers | U shared across all symbols/frontiers |
|---:|---:|---:|---:|
| 9.2e-5 | 1.2853630e-7 | 2.0712902e-123 | 0.8710130 |
| 1e-5 | 0.99939945 | 4.6275972e-14 | 0.9851020 |

**DEDUCTION:** the same marginal q_i can support sharply different whole-radius results. At p1e-5 even target crossing changes. The last column is not a mitigation or a prediction: it concentrates failures across frontiers instead of assigning them independently.

All alternative columns **violate Explore's explicit independence model**. They do not refute its conditional probability result, show measured temporal correlation, or calibrate a PuDGhost joint distribution. In particular, common command issue and common arithmetic width alone do not justify any of these couplings. The countermodel rules out identifying hardware reliability from scalar BER/marginals alone.

**EXTERNAL EVIDENCE:** PuDGhost §10.1 reports the Base post-screen MAJ3 BER anchor and a screening-specific improvement. §8.3.3 warns that concurrent computations depend on other columns' inputs and that independent-column simulations can misestimate output quality. This motivates checking the joint law; it does not quantify the countermodel above or transfer a calibrated law to MIMDRAM. [PuDGhost original paper](https://arxiv.org/pdf/2606.19119).

No arbitrary new control/selector fault or permanent PIM lane is inserted into this PuM sensitivity.

## 6. Checkpoint, trigger and persistent-fault stress

**No-retry PuM:** an out-of-radius refusal is DUE, not successful recovery. The check-only alias is accepted, so its same-syndrome recheck does not request any recovery. Retrying PIEC would also contradict the current policy. Comparator C2M replay remains a separate charged path.

**Shared-path zero syndrome:** v above is wrong but valid. A producer fault that reaches data1 and all checks in that pattern could escape even the initial T=0 trigger. Independent R execution excludes some such graphs; it must be established rather than replacing z=Rx by checks of already-corrupted y. No actual one-event realization is claimed.

**INT threshold:** because both codes retain the all-ones node1 column, a sole +1 data1 error gives s=(1,…,1). A raw inclusive |s_j|≤T_j policy with all T_j≥1 can accept it without invoking correction. Exact T=0 repairs that singleton. This is a policy-specific negative control, not a claim about an unspecified scaled threshold implementation. FP/NaN experiments remain outside the current INT scope.

**Live limbs/carry:** correcting a final z register without its future-consumed limb accumulators does not prove the next prefix is clean. The same applies to data ACC, copied partials and deferred pending state. A bit-identical dead scratch is unnecessary, but every future read must see a correct equivalent state. Correctness after display-only repair and actual continuation are different tests. Explore already states this requirement; no actual repair trace was tested here.

**Permanent PIM MAC/ACC lane:** the completed functional identity mapping results in EXECUTION do not validate the ideal wide checker on physical INT8 limbs. The dedicated permanent-lane panel must count every full-GEMV data/check/limb visit. One lane affecting several symbols can exceed SECDED; q_g≤1 cannot be forced by assertion. Repeating work on the same faulty path need not remove the fault, while an accepted alias or zero syndrome has no rejection trigger. This is a mapping boundary, not evidence that the recorded qualified functional mapping failed.

## 7. What was stress-tested and survived

Independent bounded checks reproduced:

| Item | Result |
|---|---|
| Moment G8 R bits | 11/14/16/19/22/24/27/30 |
| Pascal G8 R bits | 11/14/15/17/18/19/20/21 |
| Moment G8/K64 group arithmetic MAJs, SEC→QEC | 238,417 /402,879 /682,795 /1,110,421 |
| QEC M256 arithmetic total | 35,533,472; checks86.3072% |
| MIXED moment TEC/QEC radius at p9.2e-5 | 1.7110116e-8 /1.2853630e-7 |
| MIXED Pascal TEC/QEC radius at same p | 3.4391083e-5 /0.00714539769 |
| Finite Pascal minors | All12,869 nonempty G8 square minors positive; minimum1; no singular minor |
| New check-only aliases | Eight exact tests; moment/Pascal × SEC–QEC; healthy data becomes wrong and recheck passes |
| New COMMON full-return bound | Eight signed widths64…83 and explicit s7=2^80 control |
| Joint-law sensitivity | Exact formulas/probability recurrence; two p points as above |

BigInt checked coefficient sums, bitlengths and alias equations. Probability calculations used stable q=-expm1(u*log1p(-p)) and log-space composition. Reviewers independently replayed all Pascal minors and the published p99 roots. These are mathematical controls, not additional physical samples or actual decoder trials.

The source-count formulas m(b)=4b²−3b and m_add(a)=3a were checked as the declared schedule assumptions. An attempted web fetch of the pinned upstream multiplier failed; this pass does not claim a fresh source-code-body audit or native trace reproduction. Nor did it rerun Explore's522,240 Bernoulli-subset cross-checks.

The finite exact rank and smaller Pascal widths therefore survive. Actual decoder behavior, data/check amplitudes, physical masking/correlation and restored-state coverage remain unestablished by those checks.

## 8. Evidence still missing

No new feature or campaign is needed to state the next falsification gate; the directly linked VSC follow-up already requires it:

- Freeze coefficient table, execution widths and **returned data/check words**. Emit actual primitive/active-bitline traces for the highest-order checks and COMMON/MIXED layouts.
- Replay check-only patterns above through the real decoder and gold labels. Keep in-radius correctness, DUE and accepted miscorrection separate. Actual propagation must establish their reachability/frequency.
- Measure joint E_data/E_check and error amplitudes after real padded arithmetic. Exposure-only q cannot decide which high-plane events survive, cancel or fan out.
- Perform actual correction/writeback, disable later injected faults, and continue the real program. Verify all live representations and final publication.
- Preserve the fixed-N versus dynamic-path distinction, workload denominator, tail/CI limits and the separate physical-rate sensitivity. An analytical p99 root is not an empirical99% certification.

If these gates pass, the current code/schedule may remain viable despite the pessimistic absorbing proxy. If they fail, report the observed failing configuration and counterexample. Neither hardware infeasibility nor success is inferred from the extreme proxy numbers alone.

## 9. Scoped read ledger

Required bodies were freshly fetched at the pinned main head. Previously fully read unchanged bodies/sections were reconciled by exact identity; all context/CURRENT changes were read. Tonight's Explore and directly relevant linked bodies received full coverage. No older nightly report body or nested result/code artifact was substituted.

| File | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `d21e918f259eda3972a4fff941762069f896ea80` | Full coverage with prior-body reconciliation and all changes read |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` | Fresh blob; identical to prior full read |
| 00_core/OPEN_QUESTIONS.md | `f109dbdf2b27f656da97c3d2f4cde91de9dfd549` | Fresh blob; identical to prior full read |
| 00_core/ROADMAP.md | `c52f5cebb6981633a0a09dbf99ca91eb383a91e3` | Fresh blob; identical to prior full read |
| 10_workspace/CURRENT.md | `97d481c175d4323ca4ae5538b61cba569710df46` | Full coverage with prior-body reconciliation and all changes read |
| AGENT_WORKFLOW.md | `7290dd0bab9b0edbde459af6418d3e24306e0aed` | Full relevant body |
| 10_workspace/nightly/2026-10-29_01_explore_wide_checker_exposure.md | `ad817f612a3ddf17c4b16eced567f1b1148de9a5` | Full relevant body |
| 10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` | Full relevant body |
| 30_experiments/2026-10-28_pudghost_ber_analysis/README.md | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` | Full relevant body |
| 30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md | `dc0019f1b2d84510f1da911add60ca62af82235f` | Full relevant body |
| 30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md | `e187d1780bde61d06816957a2b3d4bc7e8078184` | Full relevant body |
| 30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md | `1ae05be659fce0e6152d963f2945f41a3dd45978` | Full relevant body |

Only branch/directory metadata outside these bodies was used to pin the read and locate tonight's predecessor. External primary reading was limited to the relevant PuDGhost sections above; source-backed observations, own algebra, proxy calculations and unmeasured implementation risks are distinguished.

This save adds only this dated Stress report to **main**. It does not modify RESEARCH_CONTEXT, 00_core, CURRENT, experiment results/statuses, a scheduler, or any CONFIRMED decision.
