# PIEC Stress/Falsify — PARTIAL: current-night Explore missing

- **Date:** 2026-10-26, Asia/Seoul.
- **Trigger:** 2026-10-26T02:51:22.524Z, or 11:51:22 KST. This report uses that local date; it is not backdated.
- **Pass/status:** 02 Stress/Falsify — **PARTIAL**.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `54bbfa408202df1956c93bf8d49ed6ea7751f1f9`.
- **Missing predecessor:** `10_workspace/nightly/2026-10-26_01_explore_*.md`.
- **Write scope:** this report only. No canonical/CURRENT/queue/schedule changes or promotion to CONFIRMED.

## 1. Why the requested staged review is incomplete

The main-branch nightly directory returned 66 entries: 65 dated reports and README. There were **no October25 or October26 report names**, including no current-night Explore. The absence was independently confirmed and rechecked immediately before writing. The latest dated entry was October24’s synthesis, identified from directory metadata only. Its body was not opened or substituted.

[AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) explicitly requires: “Later passes must list any missing predecessor reports and mark their work PARTIAL.”

There is therefore no current-night Explore candidate to select, attack or declare surviving. The limited analysis below checks a CURRENT-linked reference boundary only. It does **not** complete the missing Explore-specific review, recover an upstream report, or establish a scheduler failure, pause or cause. Scheduler state was not inspected or modified.

## 2. Governing reference and scope

The unchanged context is v0.12, including D23/D24: r=3 logical checksum rows per group, PIM prediagnosis symbol SECDED, then independent diagnosis enabling e=1 erasure correction plus rejection of two additional unknown symbols. PuM targets corrected-event coverage for defined operation/migration faults. CURRENT’s older v0.11 file-list label does not override its explicit newer objectives or the actual context.

The [CURRENT-linked precision/objective note](../active/2026-10-23_checksum_precision_partial_verification.md) separates logical equations, physical checker lanes, storage width and complete per-group support. One permanent physical MAC-lane defect is fixed over data/check execution and reuse; the raw W/R sole-cell model remains separate. Whole-PU failure, arbitrary selector/control faults, RowHammer and compound cell+MAC episodes are not added.

**Surviving risk:** three independent equations do not isolate a physical checker that is reused to produce all three check symbols. Its complete footprint can exceed the correction/rejection budget.

## 3. Bounded reference check: one shared checker

This is a small exact scalar computation proxy derived from the active note’s positive-moment example, not a selected native configuration or a new current-night proposal.

Use G4, K2 and

```text
C columns = h_i=(1,i,i²), i=1..4
H=[C|-I3]
W rows = (0,0), (1,0), (0,0), (0,0)
x=(1,0)
correct data = (0,1,0,0)
correct checks = (1,2,4).
```

R=CW is prepared from correct W before the fault. Each scalar dot actually resets its accumulator and executes both products/updates. One fixed physical resource d applies a persistent product-zero computation fault on every assigned visit. Reset does not heal it; all other paths, x, source storage and verifier arithmetic are healthy.

The following rows are **different ownership schedules** for the same persistent mode. They are not a fault toggling on and off between check operations.

| Coordinates assigned to d within the group | Received data ; checks | Syndrome | Generic exact radius-one decoder |
|---|---|---|---|
| None, healthy control | (0,1,0,0);(1,2,4) | (0,0,0) | Correct acceptance |
| z0 | (0,1,0,0);(0,2,4) | (1,0,0) | Correctly restores z0 |
| z0,z1 | (0,1,0,0);(0,0,4) | (1,2,0) | Rejects |
| z0,z1,z2 | (0,1,0,0);(0,0,0) | (1,2,4)=h2 | **Subtracts1 from healthy y2; wrong all-zero tuple passes H** |
| y2,z0,z1,z2 | (0,0,0,0);(0,0,0) | (0,0,0) | **Wrong acceptance with no initial trigger** |

The triple-check case has three corrupted check symbols from one physical fault. SECDED does not promise safe rejection of three errors with one-error correction enabled. The last case is a four-coordinate kernel error. Both exceed q_g<=1; neither refutes the conditional exact code.

Independent exact checking confirmed all 35 augmented three-column determinants are nonzero for this G4 reference. Thus the issue is the deliberately shared footprint, not a rank defect in this reference.

Five literal tile controls were executed in memory using BigInt products, accumulation, syndrome and candidate tests. The decoder used all three equations and did not use the injected fault label as recovery authority. This is an analytical control receipt, not a native command implementation, fault-rate sample, new campaign, or claimed novel weakness.

### Diagnosis and retry implications

- The two-check schedule rejects correctly. Repeating its unchanged mapping on the permanent bad resource remains a rejection; reset alone supplies no progress guarantee.
- In the three-check schedule, the decoder attempts a false correction and accepts the wrong codeword, so retry is not requested.
- In the data-plus-three-check schedule, the initial syndrome is zero and no numerical trigger exists.
- Raw W/R audits remain clean in all computational cases; those sources were never changed.
- Independently diagnosing the shared checker identifies **three affected check coordinates**, not e=1. Declaring one of them erased while treating the other two as unknowns makes pure-erasure DED2 reject this example. Recovering all three as trusted erasures would spend all three equations and leave no generic additional DED margin.
- A single-error decoder’s logical choice y2 is not independent evidence that the physical y2 lane is defective.

No inside-premise failure of the stated one-symbol exact contract was found in this bounded check. No conclusion about the absent Explore report follows.

## 4. Remaining work and evidence limits

The missing predecessor is the first dependency: the current-night candidate and its actual assumptions, coefficient construction, execution/observation graph and claimed result cannot be reviewed until that report exists. This PARTIAL record must not later be relabeled complete merely because the predecessor arrives.

The CURRENT-linked research still needs complete data/check/limb/merge/return ownership, independent permanent-lane diagnosis and current mapping, bounded arithmetic, actual packing/transport, supported recovery and a qualified PuM migration catalogue. Smaller groups or repeated checks cannot establish those properties without their actual propagation graph.

Stored-R13–17+ bit comparisons remain separate from accumulator/syndrome precision and FP encoding. FP nonfinite/threshold/correction and task-quality validation remain user-DEFERRED. No empirical FP study, external literature search, native/server/GPU job, source repair/rewrite/recurrence campaign or migration experiment ran in this partial pass.

Existing DONE evidence and historical PARTIAL chronology are preserved. No current queue or campaign body was reopened or independently revalidated. No new EXP ID, architecture/code choice or hardware guarantee is introduced.

## 5. Source/read receipt

Required files were freshly fetched at the pinned main head and reconciled by exact blob identity with the previously fully reviewed October24 bodies. All five identities are unchanged. CURRENT and the explicitly linked precision/objective note were freshly reviewed in full; the unchanged required context/core content was reviewed through the retained full-read context and current-priority reconciliation. The missing Explore cannot be included in that receipt.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md, v0.12 | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| 00_core/ROADMAP.md | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| 10_workspace/CURRENT.md | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 10_workspace/active/2026-10-23_checksum_precision_partial_verification.md | `318347cb790f743335648d810088f3efedc1b269` |
| Current-night01_explore | **Absent from main directory metadata** |

The complete core inventory was exactly the three files above. AGENT_WORKFLOW’s missing-predecessor rule was freshly checked; its full unchanged body was independently reviewed. A second reviewer independently verified the directory absence and a proof reviewer corroborated the reference checker-reuse controls. Directory metadata for older dates was used only to establish chronology; no unlinked historical report bodies were read.

**Handoff:** PARTIAL because October26 Explore is missing. The retained reference risk is a shared persistent checker producing multiple symbols and enabling miscorrection or a zero-syndrome escape.
