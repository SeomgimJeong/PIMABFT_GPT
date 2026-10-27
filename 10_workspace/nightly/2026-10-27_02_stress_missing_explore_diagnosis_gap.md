# PIEC Stress/Falsify — PARTIAL: missing Explore and diagnosis evidence boundary

- **Date:** 2026-10-27, Asia/Seoul.
- **Trigger:** 2026-10-27T02:56:06.806Z, or 11:56:06 KST.
- **Pass/status:** 02 Stress/Falsify — **PARTIAL**.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `40ffc62668d4530cd6de4ccc4f906c601768c388`.
- **Missing input:** `10_workspace/nightly/2026-10-27_01_explore_*.md`.
- **Write scope:** this report only. No canonical/CURRENT/queue/status/schedule changes or promotion to CONFIRMED.

## 1. Staged coverage and the material evidence update

No October27 report was present in main’s nightly directory. Its 70 entries comprised 69 dated reports and README. Consequently no current-night Explore candidate can be selected, attacked or declared surviving. [AGENT_WORKFLOW](../../AGENT_WORKFLOW.md) requires missing predecessors to be listed and later passes marked PARTIAL.

October26 now has four directory entries, including Explore. This does not retroactively establish that the earlier October26 Stress pass consumed it: that pass’s recorded snapshot lacked it. No October26 report body is substituted here, and no historical PARTIAL label is changed. Directory availability does not establish exact publication order or scheduler failure; scheduler state was not inspected.

There **is** a substantive new allowed input: the CURRENT-linked [experiment queue](../../30_experiments/QUEUE.md) now has an October26 daytime execution reconciliation reporting ten completed latest-r3/common software stages. The canonical context/core/CURRENT identities remain unchanged. Their historical PROPOSED summaries must not be treated as the current execution status for the newly completed slices.

This report therefore performs a bounded evidence-status/assumption audit of that queue ledger, plus a small diagnosis-observation control. It does not complete the absent Explore-specific review or independently revalidate the newly published engines/results.

## 2. What the new DONE entries establish—and leave open

The following are **claims recorded in QUEUE**, not outcomes rerun in this pass:

| Slice | Queue’s completed software receipt | Explicit remaining boundary |
|---|---|---|
| EXP-20261024-01 | r3 Stage0/1 MODEL: 19,899 logical checks; 5,778 MAC-fault records plus 27 controls | Native containment, limbs, verifier support and cost OPEN |
| EXP-20261026-01 | Stage0/1 MODEL: 1,282,419 pure-erasure checks; 25,272 faulty policy records plus 45 controls | **Physical diagnosis GIVEN**; native routing OPEN |
| EXP-20261024-02 | Common-word/transfer MODEL: 13,936 logical plus2,112 transfer records; 46 boundaries | Native acceptance/encode/commit/source retention OPEN; opaque N path UNAVAILABLE |
| EXP-20261026-02 | Complete-slot MODEL: 6,174 windows plus 12 adverse controls |72 outside-correction-envelope CONTIG wrong accepts retained; actual footprint/cost OPEN |
| EXP-20261018-01 | Selected audit-MAC StageA: 1,116 records | Unsafe U12 false writes; safe writes0; full StageB/C/watch not run |
| EXP-20261013-01 | Part B: 24,600 byte-code mutations plus 5 witnesses | Overall native/trace gate PARTIAL; Part C not executed, only 165/2,055 requested trace items retained |
| EXP-20261022-01 | Scalar Boolean arithmetic subgate 336 | Overall schedule gate PARTIAL; complete G4 graph, primitive/source-epoch matrices and native commands not executed |

The ledger also reports static EXP19 work and analytical/selected causal EXP21 gates among the ten stages. It says all ten selected software stages passed independent replay, plus unit/UBSAN checks. Repeated runs, paired policy records and logical checks are not independent physical fault samples. That statement is recorded as an execution-ledger claim here; this review did not replay validators, inspect every trace, rehash binaries or establish native independence.

**Do not turn slice completion into full-proposal completion.** The ledger deliberately preserves partial trace/PuM/native gates and excludes old r2-only matrices from that execution. FP/T/quality calibration remains deferred. Expected unsafe controls are useful evidence of limits, not unexplained in-contract failures, and must not be removed from the record.

The surviving reliability gap is precise: a successful decoder/routing test given the physical erasure ID validates behavior **conditional on that ID and mapping**. It does not establish how runtime obtains independently trustworthy permanent-lane diagnosis. The queue itself says this; no new DONE result is invalidated by observing it.

## 3. Numerical correction is not permanent hardware diagnosis

The governing unchanged context is v0.12/D23–D24: r=3, prediagnosis SECDED, then independently diagnosed e=1 pure-erasure correction plus rejection of up to two additional unknown-symbol errors. Complete group support, healthy/protected input/reference/verifier and exact bounded arithmetic remain conditions.

A stable corrected logical coordinate is insufficient by itself to distinguish stored-source corruption from a permanent computation fault. The following reference control uses the positive moment code already named in the current handoff:

```text
G4, K2, C columns h_i=(1,i,i²), i=1..4
original W rows = (0,0), (1,0), (0,0), (0,0)
correctly pre-encoded R rows = (1,0), (2,0), (4,0)
x=(a,0)
intended data=(0,a,0,0).
```

Compare **alternative sole-fault histories**, not simultaneous faults:

- **A — stored cell:** after correct encoding, clear bit0 of W2,0 from1 to0. The change persists until actual repair; MAC paths are healthy.
- **B — computation:** W/R remain pristine. One permanent physical data2 lane produces zero products on all its visits. The check lanes are separate and healthy. Other rows visited by that same lane may be zero, masking those visits.

Both histories produce the same numerical tuple for every a within this fixture’s declared exact arithmetic/value envelope:

```text
received data=(0,0,0,0)
received checks=(a,2a,4a)
syndrome=(-a,-2a,-4a).
```

Five exact integer observation pairs were evaluated in memory:

| a | Syndrome in both histories |
|---:|---|
|0 | (0,0,0) |
|1 | (-1,-2,-4) |
|-1 | (1,2,4) |
|2 | (-2,-4,-8) |
|-2 | (2,4,8) |

All five pairs matched. For nonzero a, exact SEC can restore logical data2 in **both** histories; it cannot infer which physical cause occurred from that syndrome alone. Repeated unchanged numerical execution preserves this ambiguity. At a=0 the error is masked.

An actual independent raw comparison to the original W would distinguish the histories: A has a raw mismatch; B does not. This ambiguity applies while both cause classes remain admissible without a trusted source observation; it is not a counterexample to a deliberately MAC-only model with a qualified ownership map. Thus this is **not an impossibility theorem for independent diagnosis**, nor a demand for a new mechanism. It identifies the information missing from any shortcut that treats repeated SEC location as a permanent-lane certificate. Source/reference observation is already part of the current research boundary.

These are five small analytical pairs, not a hardware fault-rate sample, source-repair campaign, FP experiment or re-execution of the new batch. The source-cell and MAC models remain separate; no second lane, whole-PU/control fault or compound cell+MAC episode is introduced.

## 4. Why the distinction matters to rejection, repair and retry

- Prediagnosis r3 can correct a supported one-symbol numerical error without diagnosing a permanently failed physical lane. The logical correction can succeed in both histories above.
- A source fault does not authorize permanent hardware retirement solely from the syndrome; a MAC fault does not authorize W/R rewriting. Output repair and stored-source repair remain separate.
- The postdiagnosis MODEL’s supplied physical ID must map to the actual current e=1 coordinate. Complete checker/limb/partial/return ownership and transition/retention evidence remain necessary. A shared owner touching several coordinates is not one erased symbol.
- Repeating the same source/mapping on a persistent error does not necessarily create a new diagnostic observation or progress. A recovery route that remains exposed needs an explicit bounded failure outcome.
- A nonzero residual need not invoke retry if an unsupported correction is accepted; a zero residual may never trigger it. The queue’s retained outside-envelope wrong accepts and unsafe-audit writes must not be summarized as universal zero-SDC or universal repair safety.
- The migration MODEL’s favorable complete-slot envelope does not establish an actual physical event catalogue. Nor does passing a scalar Boolean subgate establish the complete destructive PuM schedule.

No current-night candidate is being falsified here: its input is missing. The invalid inference being stress-tested is **“DONE postdiagnosis model + repeated correction location establishes runtime permanent-lane diagnosis.”** The new ledger makes no such claim and correctly keeps the physical diagnosis assumption explicit.

## 5. What remains unassessed

The absent October27 Explore may contain a different candidate or a proposed diagnostic path; neither can be inferred from a commit message, prior-night metadata or the queue. This pass cannot compare or falsify that missing proposal.

The most important remaining evidence is the independent diagnosis/current-mapping source coupled to the complete physical execution and arithmetic/publication contract. No final architecture, coefficient code, R width, native route or PuM corrected-event probability is selected here. The user’s one preselected metadata threshold and deferred FP/T/quality work remain unchanged.

No heavy job, engine run, native test, external literature search, source write/repair or new EXP ID was initiated. No previously completed model slice is relabeled PROPOSED or rejected. No historical PARTIAL coverage or scheduler state is silently repaired.

## 6. Evidence and read receipt

All required canonical bodies were freshly fetched and reconciled by exact identity with their previously fully reviewed versions. CURRENT was freshly reviewed in full; context/core priorities and unchanged content were reconciled with those retained full reads. The complete core inventory is exactly the three files below. The current-night Explore is absent.

| Input used | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.12 | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| 00_core/ROADMAP.md | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| 10_workspace/CURRENT.md | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 30_experiments/QUEUE.md | `5628ec66bd49612bf0b3c5eaca2bec1052cc7ea9` |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| 2026-10-27_01_explore | **Missing from main directory metadata** |

QUEUE was fetched whole but reviewed selectively: its rules, new execution reconciliation and relevant r3/diagnosis/migration specification sections, not all 359KB. The old campaign README remains unchanged and was read as historical evidence; its results were not rerun.

The report’s status/count claims come from the **directly CURRENT-linked queue**. One reviewer initially followed four internal queue result links before the direct-link scope was clarified; those nested documents were excluded from this report’s evidence and were not independently validated here. No further nested reads, source/engine inspection or experiments followed. Older nightly bodies were not used as replacement Explore inputs.

Independent metadata review confirmed the missing current-night input and the October26 availability distinction. The final file is to be written only on main after head/path preflight and exact readback.

**Handoff:** PARTIAL because October27 Explore is missing. New selected software slices are reported DONE; trustworthy physical diagnosis and native containment remain assumptions rather than demonstrated capabilities.
