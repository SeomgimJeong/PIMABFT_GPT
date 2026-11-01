# Stress / Falsify — DEC added-check aliases and exact-arithmetic gates

- Night: **2026-11-02, Asia/Seoul**; heartbeat `2026-11-01T17:55:24.042Z` (02:55:24 KST).
- Read/write branch: **main**; read snapshot `abf72c7fa4bdae9461437a0d45de1160c5c329c0`.
- Predecessor: [tonight's Explore](2026-11-02_01_explore_dec_reliability_cost_gap.md), blob `b1c53f84d78580d53917b76dc0030c2dcd358cac`.
- Coverage: **COMPLETE scoped analytical Stress pass**; no missing predecessor. New work was bounded exact reference arithmetic, counts and probability inversion, with zero new fault samples.

## 1. Verdict

**Explore's qualified conclusion survives:** DEC is a candidate for the reliability/cost gap, not a guaranteed midpoint between SEC and TEC. Its structural code argument, reference intermediate bounds, catalogue arithmetic and statistical cautions reproduce. No production defect or DEC quality advantage was established from the allowed sources.

Three concrete stress controls sharpen that conclusion:

1. With the same raw DATA error, SEC can correct exactly while DEC's two added faulty checks make DEC accept a wrong valid codeword.
2. Two DATA-exact raw-DUE children can feed a fault-free DEC parent that creates DATA error. Added radius does not remove the inherited-check mechanism.
3. Even an input with **exactly two erroneous check symbols**, fully inside DEC's guarantee, can exceed signed64 while a legitimate two-support implementation tests an incorrect candidate. Received-word width is not the solver-intermediate width.

The first two controls are outside DEC's correction radius at the relevant node and establish possibilities, not rates. The third is an implementation precision gate, not a finding that the frozen executable uses unsafe arithmetic. None authorizes changing the active run.

The strongest surviving risk is **equating theoretical two-symbol uniqueness or intermediate declared tuple sizes with qualified whole-producer quality and hardware cost**. Both added check exposure and actual solver/feedback behavior must remain in the comparison.

## 2. Authority, active execution and evidence boundary

D30 fixes the new primary experiment at **p1.7e-6 only**, the transferred CS-1 graph-IID MAJ3 proxy. It is not physical MIMDRAM calibration. g1 is excluded; g2 is reference; primary g≥4. Complete signed products and all balanced reduction remain in PUM, with a first check after L terms and every upper merge/root checked.

T=0, separate healthy verifier/corrector, original whole-tuple raw DUE fallback, atomic DATA+CHECK feedback and no retry/clipping/gold replacement remain. Unsupported large-g TEC cannot be filled with a different unqualified implementation.

**SOURCE EVIDENCE:** CURRENT/new README publish EXP-20261101-01 RUNNING from23:51:04 KST November1, source b5868c0, one frozen6h launch with the original05:51:04 KST deadline. Initial DEC validation is reported passed. Historical prelaunch/pending/NOT_RUN labels remain in planning files; they neither overturn that execution notice nor prove that every gate, noisy quality cell, RTL variant or heldout batch has completed.

This pass did not query a process, live manifest or progress endpoint, poll the producer, modify its source/seeds/plans, resume it or extend its budget. The status here is the published snapshot, not a fresh server observation.

The catalogue's234 cells reconcile as78/code:117 predecessor SEC/small-TEC revalidation cells,78 DEC integration cells and39 unavailable large-TEC cells. Its93 coarse/102 adaptive/39 conditional labels are requests, not measurements. Fifteen available matrix contexts must remain distinguished from actual frozen-run hashes and any user-added DEC variant.

## 3. Exact control: added checks can make DEC worse on an individual tuple

Use the **declared large-g positive-moment family**, K rows(1,i,i²,i³), and node i=1. This control was run at g16; it is not automatic validation of compact-prefix g2/4/8 or a different live-run variant.

From a zero intended tuple, put DATA1=+1. For the matched illustrative SEC reference using rows(1,i), leave its two checks healthy:

```text
SEC syndrome =(1,1)
one-symbol correction removes DATA1 error
published DATA1 =0.
```

Now add DEC's two extra check fields, each erroneous by+1:

```text
DEC actual error:
 DATA1=1, CHECK0=0, CHECK1=0, CHECK2=1, CHECK3=1

DEC syndrome =(1,1,0,0).
```

This is the syndrome of the legitimate two-symbol alternative

```text
d_CHECK0=-1, d_CHECK1=-1; all other d=0.
```

Required DEC subtracts that candidate. It fills the two originally healthy checks to1 while preserving wrong DATA1=1:

```text
published DATA1=1; all four checks=1
full syndrome =0.
```

Every changed value is0/1. No overflow, tolerance, bad external logic or unusual amplitude is needed.

**Interpretation:** DEC has three actual erroneous fields, outside t2; SEC sees only its correctable DATA error. This is an added-faultable-check counterexample to per-attempt monotonic improvement. It is not a claim that DEC is worse at p1.7e-6 on average. The event probability and effect of the different real matrices/programs require their own stateful producer evidence.

The accepted wrong codeword has no same-H recheck trigger. More verifier lanes do not restore information absent from that syndrome. Retry is not the current policy.

## 4. Exact control: healthy DEC parent creates DATA error

The positive-moment DEC code also permits an inherited-check transition beyond the radius. Let both children have exact DATA and only these CHECK errors:

```text
A_Z =(1,2,6,16)
B_Z =(0,-1,-5,-16).
```

An exact ≤2-support reference decoder returns DUE on both. Their received DATA therefore remains exact, but the required whole-tuple fallback preserves their bad CHECKS.

With no new parent fault, healthy addition gives CHECK errors(1,1,1,0) and DATA error0. Its syndrome is(-1,-1,-1,0), equal to

```text
d_DATA1=-1, d_CHECK3=-1.
```

Parent DEC subtracts this two-coordinate candidate, creating DATA1 error+1 and all four CHECK errors+1. The output is a wrong valid codeword.

**BOUNDED RESULT:** the g16 exact two-support solver verified both DUE children, unique parent candidate and zero recheck. Independent review also checked the same construction at other positive-moment sizes. No production MAJ sites or frequency are assigned.

One way to see the child DUE boundary is that A's four moments would require two positive data locators with sum2 and product−2, while B's sign-reversed nonzero sequence would require sum5/product9, giving a negative discriminant. Neither a one-data/one-check nor two-check support supplies the remaining equations. Full four-row recheck, not just a chosen pivot, decides the result.

This extends the inherited-error risk to DEC. It does not invalidate the sufficient exact-event induction: the child augmented errors already exceed t2. A wrong valid tuple may later cancel against another error or have small relative magnitude; neither outcome is guaranteed by its zero syndrome.

## 5. Two supported-radius review controls

These are deliberate reference implementation controls. They do not allege that the running implementation contains either shortcut.

### A fixed pair of pivot equations is insufficient

For arbitrary g and H=[K|-I4], set only CHECK2=+1 and CHECK3=+1 on an otherwise zero tuple:

```text
syndrome =(0,0,-1,-1).
```

The correct support has its nonsingular pivot in equations2/3. A reference solver deliberately restricted to equations0/1 cannot solve it and returns DUE; an adaptive exact solver restores zero.

This is a **two-symbol** input inside DEC's guarantee. A solver that generally accepts correctable checker pairs as DUE fails the declared gate. Raw DATA being correct on that particular DUE does not excuse leaving CHECK errors to influence ancestors.

### Deduplicate correction vectors, not support labels

A single DATA1 error+1 can be represented by its one-coordinate support and by two-coordinate supports whose second amplitude is zero. These are the same correction vector, not competing solutions. The exact reference deduplicated them and restored zero.

A test that labels multiple support representations “ambiguous” would wrongly reject a correctable single-symbol error. Conversely, genuinely distinct bounded correction vectors must not be merged merely because they edit DATA similarly. The full augmented vector and all syndrome equations matter.

## 6. A two-symbol, format-legal precision counterexample

Explore's wide reference guards reproduce, but a concrete input shows why “every received field fits64bits” is insufficient.

Use g64 positive moments, N4096, W=x=−128 so every true DATA output is67,108,864. The four clean CHECKS are

```text
4,294,967,296
139,586,437,120
6,002,216,796,160
290,339,789,209,600.
```

Keep DATA and CHECK0/1 exact. Change exactly two CHECK fields:

```text
received CHECK2 =−17,592,186,044,416  (signed45 minimum)
received CHECK3 =1,125,899,906,842,623 (signed51 maximum).
```

All received words fit the catalogue formats. The syndrome is

```text
(0,0,23,594,402,840,576,−835,560,117,633,023).
```

While testing the **incorrect** support DATA63/DATA64, a valid pivot uses equations2/3:

```text
Delta =63²·64³−64²·63³ =16,257,024

N63 =64³·s2−64²·s3
    =9,607,585,380,064,817,152

signed64 maximum =9,223,372,036,854,775,807.
```

The exact numerator exceeds signed64 even though all received fields and syndromes fit it. This wrong candidate is nonintegral and should be rejected, but its rejection test occurs **after** the numerator must be formed correctly. The true two-CHECK correction remains inside the required guarantee.

A second supported-radius control with DATA63/DATA64 errors2^27−1 gives Delta·s3=1,117,590,932,575,528,685,568 in a fraction-free validation, requiring71 signed bits.

**Algorithm qualification:** these controls use specified legal pivots/reference sequences. They do not prove every alternative DEC algorithm requires128, that the production pivot order reaches these cases, or that its arithmetic is unsafe. A tighter algorithm-specific proof could justify narrower operations. No implementation source/receipt was opened, and no overflow-induced wrong acceptance is claimed. Wide storage after a narrow overflowing operation would not recover its lost exact value.

### Correction amplitude is not the replacement-field width

In the first control, CHECK2's error amplitude is−23,594,402,840,576, which needs46 signed bits although both the received and restored words fit45. The correct replacement6,002,216,796,160 is legal.

Thus destination representability must be checked on the actual replacement word. An internal correction delta may need more bits. Requiring that delta itself fit the destination format can reject a legitimate correction. A deliberately delta-limited transport is a different qualified protocol, not automatically the current full-tuple feedback contract.

### Reference bounds reproduced

| g | Syndrome guard bits | Determinant | Numerator | Patch | Divided-candidate recheck | Fraction-free guard |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 44 | 27 | 57 | 57 | 70 | 71 |
| 32 | 48 | 33 | 64 | 64 | 80 | 81 |
| 64 | 52 | 39 | 71 | 71 | 90 | 91 |

These conservative bounds fit signed128 for the stated Cramer/division/recheck sequence. They are sufficient guards, not tight necessities or measurements of RTL cost. Other solvers/variants need their own bounds.

## 7. What survived in Explore's code/cost/statistical argument

### Structural DEC validity

The augmented-column proof is sound: distinct ≤2-error vectors cannot share a syndrome if every four H columns are independent. Positive moment minors of orders1–4 have the stated nonzero factors. Small compact-prefix DEC inherits only the minors of its actually verified parent/row subset; matrix identity still matters.

The catalogue/source sizes reproduce. At g8, root tuple bits288/356/422 for SEC/DEC/TEC and source-role totals88/116/142 are declared structural quantities. DEC is intermediate in those particular sums, not necessarily in solve work, alarm rate, latency or area.

Support counts and structural check counts are not circuit/transistor or native-cycle ratios. Larger g lowers some storage percentages while raising absolute tuple/solver widths. A code label cannot substitute for its matrix/format/graph hash.

### Current predecessor evidence does not certify DEC

EXP31-03 is PARTIAL_WITH_PRESERVED_RESULTS:1,325 attempts/3,975 paired outputs, no heldout, Stage0 coverage3/16. Its5,300 MODEL timing records and six generic RTL variants came from bounded deterministic postprocessing, not extra quality samples. DEC was unmeasured in that predecessor.

At the selected p1.7e-6, the published n64 rows are:

| Profile | 1% quality | MODEL mean | Mean CORRECTED / DUE |
|---|---:|---:|---:|
| SEC g8/L1 | 63/64 | 113.079547ms | 11,306.266 /216.969 |
| SEC g8/L2 | 60/64 | 112.817363ms | 11,255.234 /466.031 |
| TEC g8/L1 | 64/64 | 190.325989ms | 17,906 /0 |

Even64/64 has lower95=.9542702977, not99%. The64-attempt P99 is descriptive, not stable tail qualification. Generic SEC/TEC cells and MODEL latency cannot be averaged into a DEC result. The existing native clock/PDK/physical-channel claims remain unavailable.

### Paired and absolute qualification tests serve different purposes

The63/64 versus60/64 marginals permit discordants3/0 or4/1, with exact paired two-sided p=.25 or.375. The source correctly does not infer95% paired superiority from the marginals. Raw matched identities/outputs would be needed to know the actual table.

Fresh fixed n2000 reaches the pointwise99% lower-bound threshold at1988 successes (.9902968055), while1987 gives .9896855319. This is not permission to stop early, pool exploratory successes or certify a global optimum among234 requests.

DEC can be useful by meeting the absolute quality target with lower compatible measured cost than another qualified point. A significant difference of success probabilities is needed only for a claimed probability advantage; it is not a universal extra admission test for a cost-qualified design.

## 8. Stateful and scope checks retained

- Numerical eta remains operand/carry-dependent under IID fault occurrence. A DEC trajectory cannot be fabricated by dropping two checks from a TEC state path after their feedback decisions diverge.
- All upper nodes consume actual committed children. Same-code zero-syndrome checks cannot generally authenticate inherited wrong codewords.
- Raw DUE and unmaterializable replacements must preserve the complete original tuple; tentative solver patches cannot leak into fallback.
- Exact acceptance, DUE, miscorrection, numerical1/2/3%-quality and model accuracy/PPL remain distinct. Correction counts and radius excess are not final E2.
- No new p, g1, bit-checkpoint, FP/T>0, persistent PIM MAC or arbitrary control/transport fault was introduced. These examples have no assigned occurrence rate and do not alter the frozen launch.

The new aliases strengthen the need for actual paired whole-producer evidence, while the supported-radius arithmetic controls sharpen existing validation gates. They do not establish that the current run will fail or that DEC cannot fill the cost/reliability gap.

## 9. Verification and source receipt

New in-memory checks used BigInt and a small exact integral ≤2-support reference solver with pivot search, vector deduplication and full syndrome recheck:

1. SEC correction versus DEC added-check alias at g16.
2. Two DEC-DUE DATA-exact children followed by a fault-free miscorrecting parent.
3. Correctable two-check pivot and single-error dedup controls.
4. Legal two-symbol received-word Cramer overflow control, correction-delta width and fraction-free intermediate.
5. All three reference intermediate-bound rows.
6. Exact fixed-binomial limits and deterministic predecessor/count/catalogue reconciliation.

Independent reviewers reproduced the code proof, new controls, bounds, catalogue fields and statistical values. No new MC, RTL, timing replay, live-process/progress query or production source audit occurred.

Required context/core/CURRENT were freshly retrieved; changed portions were reconciled against previous complete reads and all changes read. Additional sources were only the new directly CURRENT-linked package files and three EXP31-03 summary/continuation files plus named workflow. No live manifest, unlinked code/receipt, nested raw trace, or historical proposal chain was opened. External literature was not needed for these exact controls; source-paper claims were not enlarged.

| Source | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `ac12aecd270f38373841820ec2c9383532b87212` | Complete reconciliation against prior full read; all changes read |
| 00_core/CLAIMS_EVIDENCE.md | `7e21611998268f87f776967d4499ccd4382982f9` | Complete reconciliation against prior full read; all changes read |
| 00_core/OPEN_QUESTIONS.md | `43f1266fe685a5512fe9b47a60e939f4718e9061` | Complete reconciliation against prior full read; all changes read |
| 00_core/ROADMAP.md | `95518e3e5d5120aec59609d386d262341814c44a` | Complete reconciliation against prior full read; all changes read |
| 10_workspace/CURRENT.md | `81d5750759620adbe97e6641fa367dbb477d2714` | Full relevant body / team coverage |
| AGENT_WORKFLOW.md | `f75dbcf591c97313d255b6a8dfc23e78375a149f` | Fresh identical blob reconciled with prior complete read |
| 10_workspace/nightly/2026-11-02_01_explore_dec_reliability_cost_gap.md | `b1c53f84d78580d53917b76dc0030c2dcd358cac` | Full relevant body / team coverage |
| 30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md | `ef9ccbb3a8f018de8aa66a4ac56b77f8db6370e8` | Full relevant body / team coverage |
| 30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md | `99ac3b96ea0bda37a5ec66c6ca4ee2735e71c6fd` | Full relevant body / team coverage |
| 30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json | `c97c5525cba7ecfb14f3cf76deb81b91798866dd` | Full relevant body / team coverage |
| 30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/search_catalogue.csv | `38f20c1608abca5107e31f96de5a9747dfc411a7` | All234 catalogue rows parsed; declared identities/status/formats/structural fields checked |
| 30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md | `5cac688a65de2dbea4904f994988ec883e525af5` | Full relevant body / team coverage |
| 30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json | `671d4578a8c6adaa37e9d7babd736d2b43c75928` | Full relevant body / team coverage |
| 30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md | `123a47e8665e506a45ecf7f9804b59ba96505df0` | Full relevant body / team coverage |

Only this dated Stress report is saved on **main**. Canonical context/core, CURRENT, running source/config/seeds/plan, experiment statuses/results, schedules and CONFIRMED decisions are preserved.

## 10. One smallest next task

**Retain Explore's matrix-hash-matched g8/L1 SEC–DEC–TEC comparison ledger after frozen outputs finish and are published.** Use the actual full stateful outputs and existing validation receipts, not virtual DEC-on-TEC or interpolated timing/area. Include benefit/regression, exact/quality/DUE labels, compatible M0/M1/P0 timing and correction/feedback work. Review the controls above against the actual matrix and arithmetic protocol where records permit. If an anchor or compatible RTL/timing was not admitted, record that gap without polling, altering or extending the launch. This adds no sampling requirement or second campaign.
