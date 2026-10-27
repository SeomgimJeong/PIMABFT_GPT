# Stress / Falsify — mixed checksum aliases and checkpoint closure

- Night: **2026-10-28, Asia/Seoul**; heartbeat `2026-10-27T18:00:50.111Z` (03:00:50 KST).
- Read branch: **main**, pinned head `8b43c1f8c4c8af2d20e110c0bed1305517864e32`.
- Predecessor: [tonight's Explore](2026-10-28_01_explore_pum_single_fault_failure_floor.md), blob `7d52052f40a3bd74b88a2ec19bd6834d3ef29e94`.
- Coverage: **COMPLETE for the required/scoped analytical pass**; Explore was present and read in full. This is not completion of the approved implementation experiments.
- Evidence class: exact deductions and bounded in-memory controls; **no native MAJ interpreter, physical fault injection, new Monte Carlo campaign, or throughput measurement**.

## 1. Verdict

**Explore's strongest conclusion survives:** symbol QEC alone does not imply correction of four MAJ events or fifth-order primitive-fault failure probability. Its first-order term is conditional on actual unsafe single-event paths; it does not establish that such paths exist in the selected MIMDRAM program.

A sharper algebraic stress case was found. For every minimum-row SEC/DEC/TEC/QEC moment code, **one wrong data value plus t wrong checks can be miscorrected as t check-only errors**, leaving a wrong valid codeword. Every changed value is just 0↔1. This works even at **G4**, including QEC; it does not need the nine data positions in Explore's all-data QEC witness.

This falsifies an unrestricted extension such as “a small-G QEC pilot or a successful full syndrome recheck rules out unsupported miscorrection.” It **does not falsify** the stated correction guarantee for support≤t, nor show that one native MAJ can generate the constructed pattern. The decisive surviving uncertainty is still **actual primitive-to-data/check propagation followed by real restoration of every future-consumed state**.

No serious counterexample was found inside all of Explore's explicit exact-arithmetic, support, independence and continuation premises. Missing empirical evidence is identified below rather than counted as an observed hardware defect.

## 2. Current authority and fault classification

**REPOSITORY EVIDENCE:** v0.14 context and the top of CURRENT supersede conflicting historical sections:

- PuM: INT, exact T=0 primary, SEC/DEC/TEC/QEC with t=1/2/3/4 and minimum r=2/4/6/8; **PIEC no retry**. Uncorrectable events are DUE. Integer T>0 is a separate sensitivity.
- PIM: logical **61 data+3 checks**, 16 banks × one PU/bank × four lanes/PU by user decision; no added dedicated checker MACs. Persistent physical lane faults are a separate panel, not IID MAJ events. Erasure and native PIM simulator/timing are outside the current execution request.
- EXP-20261027-02/03/04 remain **APPROVED / NOT RUN** in the inspected queue. Existing October26 DONE slices remain historical MODEL evidence, not validation of this new mapping or PuM correction strength.
- MIMDRAM+PIEC versus C2M ECC adapted to the same MIMDRAM arithmetic is the current performance comparison. Comparator replay is charged to that comparator; it is not a PIEC recovery mechanism.

| Stress case | Initiating event / location / persistence | Classification |
|---|---|---|
| Mixed data/check alias below | Constructed checkpoint output errors; no physical event asserted | Exact in-scope decoder boundary; physical F and occurrence probability unknown |
| One-MAJ realization of that alias | One active-bitline sense result, propagated by its actual downstream consumers | In-scope hypothesis, **unproved** until the primitive graph realizes it |
| Shared input or reference already wrong | Correlated corruption upstream of independent expected computation | Declared healthy/protected boundary; not an added primary selector/control campaign |
| Dirty carry after display-only correction | One corrupted live arithmetic bit remains after observational repair | Analytical continuation-contract counterexample; completed-word repair/reset can exclude it |
| PIM fixed MAC/ACC lane reused across symbols | Same permanent physical site over the full GEMV | In-scope mapping risk; actual ownership determines q_g |
| FP/NaN/rounding experiments | Superseded datatype path | Not reopened by the generic Stress checklist |

No cell+MAC compound fault, whole-PU failure, arbitrary selector fault or new physical BER is assumed.

## 3. New minimal-amplitude data/check miscorrection

Use the approved exact moment reference

```text
C[j,i] = i^j, i=1..G, j=0..r-1
H = [C | -I_r], r=2t.
```

The data node i=1 has column h_1=(1,…,1). Thus the vector

```text
v: data1=1; all other data=0; every one of the r checks=1
```

satisfies Hv=0 and has weight 2t+1.

Starting from the all-zero correct codeword, inject the actual error e:

```text
data1 = +1
checks z0 .. z(t-1) = +1
remaining t checks = 0
```

Its support is t+1, and

```text
He = (0 repeated t times, 1 repeated t times).
```

The competing t-sparse error d has only the last t check coordinates equal to −1. Because a check column is minus a basis vector, **Hd=He**. A codeword/syndrome bounded-distance decoder required to correct every t-sparse error must accept this competing interpretation. Subtracting d changes those last checks from 0 to 1:

```text
received e → corrected e-d = v
wrong data1 remains 1; every check is now 1; H(v)=0.
```

Equivalently, the same received word is t+1 away from the actual zero codeword but only t away from the legitimate codeword v. Repeating the same H check adds no distinguishing information. This is a statement about the codeword/syndrome observation interface, not an impossibility result for systems with additional independent computation.

| Arm | G used in exact control | Actual support | Competing check-only support | Syndrome |
|---|---:|---:|---:|---|
| SEC, r2 | 4 | data1 + z0: 2 | z1: 1 | (0,1) |
| DEC, r4 | 4 | data1 + z0,z1: 3 | z2,z3: 2 | (0,0,1,1) |
| TEC, r6 | 4 | data1 + z0,z1,z2: 4 | z3,z4,z5: 3 | (0,0,0,1,1,1) |
| QEC, r8 | 4 | data1 + z0,z1,z2,z3: 5 | z4,z5,z6,z7: 4 | (0,0,0,0,1,1,1,1) |

**BOUNDED RESULT:** all four controls passed exact BigInt equality and zero postcorrection residual checks. The construction actually works for any G≥1 containing node i=1, including G4/8 bringup. Received and accepted values are all 0 or 1; candidate error amplitudes are −1. Signed overflow, floating-point rounding, large coefficients, tolerance, injected-location access and solver ill-conditioning are unnecessary.

**Scoring implication:** the decoder writes only checks, but the actual data was already wrong. This event must be **wrong-accepted / SDC**, not “checksum-only correction,” masking or codeword restoration. The approved protocol already requires independent evaluation labels, so this is a discriminating negative control within its existing Stage B, not evidence of a logging bug.

### What this proves about a primitive fault

It does **not** assign F=1 to t+1 symbol errors. One MAJ opportunity is one active physical bitline's sense result. The three rows overwritten by TRA receive that same result; they are not automatically three independent output symbols. A command spanning B bitlines is B opportunities.

A one-event realization requires a concrete consumer graph that copies/uses that one bad result in the selected data and checksum words. The primary model's p=0 copies can propagate existing corruption, but cannot be used to invent cross-column fanout absent from the schedule. Output-per-column arithmetic with independent check state may exclude this realization completely.

Consequently neither this construction nor Explore's finite differences establishes positive h_t in actual MIMDRAM. The needed evidence is a site, active bitline, overwritten rows, normal consumer/movement graph, resulting numeric errors and full continuation outcome. A final-output vector injection supplies only the decoder boundary.

## 4. Trigger escapes, threshold and shared paths

### Exact zero-syndrome escape

The whole vector v above is already a wrong valid codeword. If an actual event or faulty check-construction path produces it, exact T=0 sees zero syndrome and invokes no correction. The independence of z=Rx from the corrupted y path is therefore material. Computing “checks” from the same corrupted result would not authenticate the intended GEMV.

This is an exact conditional observation, not evidence that the approved independent R path is implemented incorrectly. Shared x/reference corruption remains outside its healthy/protected boundary unless separately modeled.

### One-symbol integer tolerance escape

A smaller control needs only e_data1=+1 with all checks healthy. Then s=(1,…,1) for every strength. Under the explicitly hypothetical raw component policy

```text
accept without correction iff every |s_j| <= T_j, with every T_j >= 1
```

wrong data is accepted and correction is never invoked. Exact T=0 bounded-distance decoding repairs that singleton. For the mixed witness, this same permissive policy accepts the received wrong data immediately, whereas T=0 miscorrects outside its envelope.

This is an in-range integer control, not an FP calibration result. Threshold scales, comparison strictness and any additional acceptance gates must be stated before transferring it to an implementation. It supports Explore's existing refusal to inherit exact-distance guarantees at T>0.

### Persistent PIM lane / accumulator counterpart

For current PIM r3 with the same node1 column, received errors

```text
data1=+1, checks=(+1,+1,0)
```

give s=(0,0,1), identical to a sole last-check error −1. A one-symbol corrector can set the last check to 1 and retain wrong data. All three checks plus data1 equal to 1 instead yield zero syndrome directly.

These are respectively **q_g=3** miscorrection and **q_g=4** undetected codeword boundaries, not violations of one-symbol correction / two-symbol rejection. A single ACC bit0 stuck at 1 could supply the needed +1 errors from zero-valued words **only if that physical lane actually visits those words**. A qualified map assigning at most one affected output per group excludes these particular histories. Wide-check limbs, multiple logical visits and the full GEMV must be counted rather than presuming the map.

PIM DUE-aftercare is outside the present experiment. Even hypothetically, replay on the same permanently faulty lane need not change the outcome. For a zero-syndrome or accepted-miscorrection history there is no rejection trigger to request it.

## 5. Checkpoint closure survived the attack, but is not implemented evidence

Explore's carry example is sound as a boundary against display-only repair. Intended live state (a,c)=(0,1), representing a+2c=2, suffers a carry-bit error to (0,0). Correcting only an observed output to 2 does not update that state. A later addition of 1 produces 1 instead of the intended 3. A healthy syndrome at the earlier observation does not prove that later consumers use the repaired representation.

**Qualification:** this does not demonstrate inevitable final SDC. A later independent check could repair the propagated error. More importantly, the stated completed-word writeback with carry dead, or completed-segment commit/reset with all future-live dependencies closed, excludes the witness. No actual interpreter or bank-state access path was inspected here, so neither a concrete defect nor successful physical repair is established.

The current correction-only policy also prevents “retry will fix the scratch” from filling this gap. Unsupported decode/restoration ends DUE; a normal successful segment reset is not replay of failed arithmetic. MAJs used for commit, repair, reset or final movement retain their declared fault opportunities unless assigned to the explicitly healthy bank-logic boundary. No evidence here expands that boundary.

## 6. Probability claims: attempted falsification and surviving limits

For a fixed finite opportunity universe, exact no-fault execution and matched deterministic/fixed-law fault effects, the disjoint exactly-one-fault histories give

```text
failure(p) >= h_t p(1-p)^(N-1)
failure(p) = h_t p + O(p^2).
```

The proof survives masking by additional faults. It is a first-order term as p→0, **not a positive probability floor independent of p**.

A useful adversarial countermodel to overreading the title is a fixed additive graph with each primitive confined to one codeword coordinate, all support≤t patterns exactly decoded and all continuation state correctly committed. Then every F≤t event set is safe. In that declared model QEC failure is at most Pr(F≥5)=O(p^5). Thus **first-order failure is not inevitable**; stronger coding can remove it when the necessary propagation/restoration conditions actually hold. Explore explicitly allows this, so its “does not by itself” conclusion remains intact.

Other attempted attacks did not reveal a contradiction:

- h_t=0 alone does not certify pair/triple/quadruple safety. An isolated event support map is not a proof about nonlinear interacting faults.
- A failed repair-only MAJ reached only after an earlier primary fault contributes at least two events under the IID law. It is not automatically an additional first-order site.
- A normal-path N cannot reweight a full fault-dependent repair/replay path. The protocol correctly specifies p-specific direct MC for that case.
- Whole-GEMV success needs conditional transition bounds or direct whole-path scoring. A product of unconditional per-checkpoint success values is insufficient.
- An unmeasured tail is not free success; zero observed SDC is not zero risk. Confidence intervals do not cover omitted physical/model failure mechanisms.

**BOUNDED NUMERICAL REPLAY:** the illustrative N100, p0.001, h4=12 success upper bound reproduced as 0.989131625860496. The all-success one-sided sample threshold reproduced as 299 for one fixed prespecified 99% claim; simultaneous 11-stratum n1000 bound reproduced as 0.9946208919467272, and the stated common-law local-risk sizing as 552,305. These are calculations, not new confidence claims for PIEC.

No empirical h_t, physical IID law, final workload denominator or new 99% result is established.

## 7. Bounded verification receipt

All execution in this pass was lightweight in-memory JavaScript; BigInt was used for the exact algebra. Independent reviewers cross-checked the derivations.

| Check | Executed scope / result |
|---|---|
| New mixed data/check witness | t1..4 at G4: equal actual/candidate syndromes, support t+1 versus t, wrong data retained, all postcorrection syndromes zero |
| Explore finite differences | All four t1..4 vectors: every required 2t moment exactly zero |
| Explore two additive proxies | Exhausted 256 subsets each, **512 total**, including check errors; reproduced all outcome counts |
| LOCAL proxy | Single sites exact8/8; two-site E2/D9/SDC17; p0.01 exact success 0.9974982182903596 |
| FANOUT proxy | Single sites exact7/8 and SDC1; two-site E1/D5/SDC22; p0.01 exact success 0.9880834167963495 |
| Integer threshold and dirty-carry controls | Evaluated the explicit arithmetic above; no actual policy/interpreter run |
| CI/scalar arithmetic | Reproduced reported bounds/sample sizes; no sampling campaign |

The proxies remain additive final-vector models. Their counts must not be relabeled native MAJ trials or independent physical fault samples. The mixed witness checks are also algebraic controls, not an executed SEC–QEC implementation campaign.

Standalone reproduction of the new principal test:

```text
for t in 1..4:
    G=4; r=2*t; H=[moment_C(G,r) | -I_r]
    e=zeros(G+r); d=zeros(G+r)
    e[data1]=1
    e[check0 .. check(t-1)]=1
    d[check(t) .. check(r-1)]=-1
    assert support(e)==t+1 and support(d)==t
    assert H*e == H*d
    v=e-d
    assert v[data1]==1 and H*v==0
```

No exhaustive SEC–QEC decoder-kernel validation, finite-width kernel audit, primitive trace execution, native timing or published experiment result was produced.

## 8. Evidence still needed, without adding features

The existing approved Stage B/D contract already contains the relevant tests. The mixed witness sharpens one of its negative controls; it creates no new EXP, scheduler or guard mechanism.

1. **Real single-site outcome map:** enumerate or structurally prove actual active-bitline MAJ paths for every t and selected valid checkpoint, with data/check corruption and later continuation. Report both safe sites and unsafe sites; do not assume h_t>0 or h_t=0.
2. **Restoration evidence:** perform actual physical-state writeback/commit/reset, disable later injected faults and execute the real remaining program. Identify future-read carry, scratch, aliases, partials and final publication. Bank-logic health does not prove state access.
3. **Arithmetic and mapping evidence:** finite-width output/check/limb ranges, exact decoder agreement, and full-GEMV PIM lane visits. The 0/1 alias above bypasses width excuses but does not validate larger moment arithmetic.
4. **Whole-path probability evidence:** actual propagation-conditioned outcomes, fixed-N versus dynamic-path treatment, tail/CI coverage and a named workload/p range. Model helper arithmetic and historical r3 MODEL results cannot supply this evidence.

The highest surviving risk is **unsupported data/check patterns being accepted as a different valid codeword, or numerical repair leaving dirty live state**, before actual one-MAJ coverage is known. Explore correctly identifies this risk; no measured single-MAJ vulnerability has been invented to make the pass appear decisive.

## 9. Read and provenance ledger

All repository bodies below were read at the pinned main head. Required context/core/CURRENT and Explore received full team coverage; the coordinator reviewed the latest authority and relevant analytical sections. QUEUE was fetched whole but only current execution entries, the October26 reconciliation and selected status context were reviewed. It was not audited end to end.

| File | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `95ba9e96be0497913aa3583061bb3bdc61ae257b` | Full team read |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` | Full team read |
| 00_core/OPEN_QUESTIONS.md | `f109dbdf2b27f656da97c3d2f4cde91de9dfd549` | Full team read |
| 00_core/ROADMAP.md | `c52f5cebb6981633a0a09dbf99ca91eb383a91e3` | Full team read |
| 10_workspace/CURRENT.md | `c9888374f6f6d8ba661c93b2118beeee7f977c4d` | Full team read |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` | Full team read |
| 10_workspace/meetings/2026-10-27_pim_pud_decisions.md | `dc71118abdb12798b67f90c7a8da6263097d60f2` | Full team read |
| 10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md | `712119692ebe7ef5f73de59c30ea0b787c9a2db0` | Full team read |
| 30_experiments/2026-10-27_pum_throughput_ber_request/README.md | `526fbd8590a9708d77db40bd297b48a8e104b009` | Full team read |
| 30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md | `1ae05be659fce0e6152d963f2945f41a3dd45978` | Full team read |
| 30_experiments/2026-10-27_pum_throughput_ber_request/PUM_THROUGHPUT.md | `b2e981d3b685b226e85d39b5c1f13ff4ee4d7eae` | Full team read |
| 30_experiments/2026-10-27_pum_throughput_ber_request/VSC_TASK.md | `f712c2c5af6a850476e112d927101f897fe18602` | Full team read |
| 30_experiments/QUEUE.md | `585048f7c7341ef4aefb2e52e2ac8ffae0415bb3` | Selected sections as stated |
| 10_workspace/nightly/2026-10-28_01_explore_pum_single_fault_failure_floor.md | `7d52052f40a3bd74b88a2ec19bd6834d3ef29e94` | Full team read |

Only the current night's predecessor and relevant bodies directly named by CURRENT were used, plus the context/CURRENT-named operational workflow. Directory/branch metadata established the snapshot; no repository-wide tree scan, nested result/source checkout or historical-nightly body substitution occurred. The “no relevant professor input” and v0.11 labels lower in CURRENT are stale against its explicit top meeting/request links and context v0.14; current explicit authority was used without editing those files.

External paper mechanisms were not re-audited in this Stress pass. The findings above depend on the allowed exact protocol and own derivations, not new hardware facts inferred from citations in Explore.

This save is confined to this dated Stress report on **main**. No canonical context/core, CURRENT, queue, experiment status, branch, scheduler or CONFIRMED decision is changed.
