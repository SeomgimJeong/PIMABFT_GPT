# Synthesis — close every query before reusing final operand captures

- **Date:** 2026-10-21, Asia/Seoul; heartbeat2026-10-20T21:27:59.493Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; read head `245941f706ce188676783ee37f5e3102851b69f8`.
- **Source coverage:** COMPLETE current-night three-pass set: [Explore](2026-10-21_01_explore_final_operand_capture_certificate.md), [Stress](2026-10-21_02_stress_final_capture_query_closure.md), [Alternatives](2026-10-21_03_alternatives_query_veto_frozen_operands_and_split_r.md), all read in full.
- **Status:** conditional analytical synthesis and PROPOSED experiment planning. No implementation, campaign, execution approval, native feasibility or CONFIRMED promotion.
- **Write:** this summary plus a new PROPOSED queue entry on main; canonical context/core, CURRENT and completed artifacts are untouched.

## Decision and the uncertainty that matters most

**The object to certify is a selected raw operand image with complete later-consumer coverage, not an XOR of memory visits.** Reusing the final B captures can remove the dedicated post-use W scan under a precise causal contract. Strict complete-batch D2 has a useful narrow property: with identical healthy A/B/query row functions and only disagreement-triggered queries, a clean final-B witness rules out the very W-cell history needed to trigger a dirty later query.

That theorem survived tonight. Its native extension is not established: ordinary FP profile differences can trigger a real query after clean B, and one later cell event can change the selected result. Query coverage must therefore be proved or checked, rather than inferred from dtype or an API return.

The highest-information next step is **EXP-20261021-01, PROPOSED HIGH**: compare a full postquery scan, correctly maintained indexed row history, and retained-B row parity with a sticky query veto; isolate the R-access geometry and preserve numerical eligibility separately. This is a new dynamic capture/query question. EXP19/R0's static raw-repair success, if ever obtained, would not answer it. No queued job was run.

The single design-relevant unknown is whether the actual backend exposes the original-format bytes from every relevant numerical capture, with independent coverage/association and matching/query semantics, cheaply enough to remove the later W observation. A result-only interface makes the claimed read saving unavailable. All physical tap, protected-state and dispatch capabilities remain OPEN until supported by evidence.

## What survived, and what was falsified

| Proposition / assumption | Synthesis verdict | Scope and consequence |
|---|---|---|
| A clean selected capture at/after every relevant operand capture certifies historical storage use | **Credible conditional deduction.** Sole persistence and no intervening restoring write are essential; equality means the exact same immutable captured bytes feed both checker and computation. | This is historical storage evidence, not arithmetic correctness or permanent clean memory. Late dirt may affect future reuse only. |
| Strict final-B D2 can omit indexed query history | **Survives its complete premises.** Earlier invocations/queries finish first; matching A/B on clean B imply no final disagreement-triggered cell query. | Zero query-directory state is appropriate there. A supposed clean-B→cell→strict query counterexample must explain the trigger. |
| Same dtype or healthy arithmetic implies identical A/B/query raw functions | **Falsified as a native-extension shortcut.** Stress supplies a benign reduction mismatch that reaches a later dirty query with only one stored-cell fault. | Unmatched numerical profiles remain ineligible; a new storage veto does not calibrate or repair FP acceptance. |
| XORing all visits is a valid captured image | **Falsified.** Two dirty visits at the same label cancel both parity and location. | Select each protected location once, or perform correct replacement using actual included history. |
| Whole aligned R units can be folded atop the old B W image | **Falsified by an exact integer witness.** An incidental W bit can be counted twice. | Use logical R masks, or a separately proved replacement/full-scan view. More read bytes are not automatically more coverage. |
| PRE repair preceding RUN makes operands fresh | **Falsified if PRE-prefetched dirty values remain resident.** One allowed recurrence then reaches a dirty query. | Freshness starts at the earliest actual capture still used, not the arithmetic-command timestamp. Repair must invalidate/reload it. |
| Two fresh reads can supply LI's old contribution | **False.** They may both see the new dirty value and cancel. | Retain the actual previously included old record; update it after every query. |
| Separate query parity can close a later raw-use gap | **Competitive conditional deduction.** A clean global B/R base qualifies the stored B-row parity; each query compares against that anchor and mismatches are ORed. | Detects later singleton changes, but cannot locate them. DUE or a charged fresh full locator is required. Numerical validity remains separate. |
| Frozen query operands or split R eliminate all other obligations | **False.** Frozen dirty input can make all computations agree; split R does not certify a later query or numerical matching. | Original reference, fresh PRE/patch operands, full final recovery audit and complete owner graph remain mandatory. |

### The reached query matters

Stress's fixed scalar witness has W=(64,q,-64,0), x=(1,q,1,q), q=2^-9,t=q²=2^-18. A/query order(0,1,2,3) returns0; B order(0,2,1,3) returns t. This healthy arithmetic difference creates a genuine row disagreement. After B's raw capture, sole W4 bit0 sets the fourth stored value from0 to q. The reached query now returns t and matches the wrong earlier endpoint. B's selected image plus unchanged R is still clean.

This defeats the mismatched-profile extension, not the strict theorem. It is an exact causal/controller witness, not a task-quality finding or a numerical threshold selection. NVIDIA documents reduction/rounding-order effects; the values/chronology are the reports' deductions and were independently checked with a few scalar additions here. [NVIDIA floating-point guide, §2.2](https://docs.nvidia.com/cuda/floating-point/index.html).

### The duplicate-read witness is independent of FP

At G256,K32 packed [W,P,Q] layout, C261,L8352, W[0,1]bit0 is offset261,label2089. An aligned16B R read covering previous-column bytes256..260 also brings that W byte. If it changed before A, healthy A/B agree on wrong output and correct B-only fingerprint is(1,2089). Folding all R-unit bytes includes it again and yields(0,0). Masked logical R preserves the alarm. This uses one in-scope raw cell and healthy computation;16B is an illustrative geometry, not an asserted PIM command.

The scope remains sole raw W/R bit after correct encoding, persisting until genuine repair; recurrence is same-cell/polarity after correct rewrite/renewed exposure. MAC-only faults are separate. Shared x, scales/reference/metadata, verifier/control and retained buffers require declared healthy/protected boundaries. No simultaneous cell+MAC, selector/control, burst, RowHammer or permanent stuck-storage guarantee is added.

## Three ranked directions and trade-offs

Ranking is information value for review, not adoption or permission to execute.

1. **Selected-B capture plus explicit later-query certificate.** Use strict T2 without extra history only where its matching/query-closure premises hold. Otherwise compare sticky B-row parity veto against true latest-indexed-history and full postquery scan. At G256,K32, bit-packed row parity is32B, versus576B tightly packed indexed row history (768B if byte-aligned); protection/association/coverage cost is additional. A new query alarm either ends DUE or pays a full fresh L8352-byte locator before repair. LI retains more history but can locate without that extra scan. Sticky OR is essential: two dirty queries cannot cancel. Neither method fixes an unmatched numerical profile.
2. **Split canonical R into a separate aligned plane, while holding code and numerical work fixed.** This removes incidental-W R-overreads geometrically and can reduce supplement transfers. It is complementary to the query choice, not a replacement for it. At aligned16B/G256/K32, R cover drops640→160B with unchanged coefficient payload; native placement/commands, column validation, R24 neighbor accesses and gather costs can erase that benefit. Masks and once-only R folding still apply.
3. **Frozen row/tile operands with a retained first-dispute query anchor.** A and B consume the same protected staged row/tile, and a later query uses the saved first-dispute data rather than live W. This changes the original complete-A-then-B schedule and needs a matching native kernel/owner proof. Ideal h1/K32 working+anchor payload is64B (h4 is256B) plus protected state, staging writes/copies and buffer delivery. A/B arithmetic remains2EG rows; an unchanged complete-batch snapshot instead needs GK bytes. Sparse strided gathers or existing cache reuse can erase the apparent source-fill saving. Global checking against the original reference is still necessary for common dirty staged inputs.

Keeping consistent load values for redundant execution is established prior work; the SRT paper describes a Load Value Queue. Its CPU guarantees, ECC and performance do not establish a PIM buffer or these protocols. [Reinhardt–Mukherjee, ISCA2000, §3.3.1.2](https://people.eecs.berkeley.edu/~kubitron/courses/cs252-S09/handouts/papers/p25-reinhardt.pdf). No novelty is claimed for parity, replay buffers or split arrays.

## Guarantees and cost across G

Canonical exact comparison: W/x8; r2 P=sum W,Q=sum(i+1)W, P16/Q16 through G16 and P16/Q24 thereafter. All original physical bits are included. Let W_b=GK,R_b=B_RK,L=W_b+R_b. The binary original reference has m+1 bits, m=ceil(log2(8L+1)), allocated2B through G64 and3B at G128/256, before protection/alignment/access. Code/metadata storage is unchanged by reuse; available OD-ECC array budget remains OPEN.

One selected raw W image plus separately covered R can locate a supported sole bit. MAC-result coverage still needs its own complete physical footprint, matching numerical kernel and actual off-fault recovery. r2 is not arbitrary reused-lane correction, a query request is not completed recovery, and a clean storage image cannot rule out a product-zero MAC. D2 remains a comparator, not a replacement adopted for the user's checksum/single-T policy.

The following dedicated audit-read counts hold numerical work equal, with K32, aligned base, ideal coalesced16B units. Full baseline clean=2L; capture clean=L+R-cover. Postrepair FINAL remains full. Logical split-R cover is aligned here only because the stated sizes permit it.

| G | L bytes | Packed / split R cover | Full / packed-tap / split-tap clean bytes | B-row parity / tight indexed history bytes |
|---:|---:|---:|---:|---:|
| 4 | 256 | 256 /128 | 512 /512 /384 | 1 /7 |
| 8 | 384 | 384 /128 | 768 /768 /512 | 1 /13 |
| 16 | 640 | 512 /128 | 1280 /1152 /768 | 2 /28 |
| 32 | 1184 | 640 /160 | 2368 /1824 /1344 | 4 /60 |
| 64 | 2208 | 640 /160 | 4416 /2848 /2368 | 8 /128 |
| 128 | 4256 | 640 /160 | 8512 /4896 /4416 | 16 /272 |
| 256 | 8352 | 640 /160 | 16704 /8992 /8512 | 32 /576 |

Packed G4/G8 provides no post-use read saving in this access model. The withdrawn G4 cheap-design recommendation is not revived. Split R gives a different geometry, not proof that small G is affordable after all other costs. At other units/base offsets/padding, recompute actual unions.

At G256:
- Positive-base late repair: full3L25056B, packed tap2L+640=17344B, split2L+160=16864B.
- Newly dirty query with CLEAN base: QV-L adds one full locator beyond LI. Packed QV-L3L+640=25696B, versus LI2L+640=17344B; F3L25056B. QV-D can terminate DUE without locator/repair. Savings and availability trade places on this branch.
- E4 still has2EGK=65536 numerical W-byte deliveries plus queries/recovery; a W tap still transports8192 raw bytes independently and performs checker work over all8352 logical W/R bytes. Staging useful source fills are not measured native array transactions.
- E4 selected raw32 outputs4096B and x128B, alternatives8192B plus records/protection can dominate the small checker reference.

All target rereads, column/neighbor/write/readback operations, commands, gathers, checker state/protection, source/buffer traffic, numerical recovery and critical-path synchronization are additional. N can exploit the same raw feed with eligible independent wide sums; an example2K INT64 running sums is512B at K32, not proof of cost or native support. This experiment holds the code fixed for temporal comparisons and cannot choose BE over N by optimizing only one interface.

For sole R damage D2 has no numerical dependency; a dependency-aware full baseline can also skip data replay. For a supported W cell, every retained E dependent row and old operand copy must be invalidated, actual physical repair/readback completed and matching fresh outputs REPLACED. One write/one patch round includes PRE repair; renewed failure cannot reset that budget. No optional WATCH or early publication is inserted.

## Highest-information experiment handoff

**EXP-20261021-01 — PROPOSED, no execution.** The queue contains the exact configuration and independent artifacts.

**Stage0/readiness:** qualify original-format shared captures, full independent checker/gate paths, actual byte labels, exact numerical profiles/query triggers, PRE/patch freshness and protected state. Reproduce the repeated-read cancellation, R-overread label2089, wrong stream-ordinal label, real-old-versus-fresh-old replacement, sticky-OR behavior, fixed scalar mismatched-query and stale-prefetch/recurrence controls. A result-only backend is UNAVAILABLE for the claimed saving; a reference-model assumption is not native evidence. Frozen h1/h4 anchors are small proof/cost controls only.

**Primary cell slice:** G16/256,K32, fixtures Z all0 and D=((71i+13k) mod256)-128; E1/4 with parent deterministic x sequence; correct P/Q and original protected references, no random seeds/Monte Carlo. All numerical owners are healthy. Compare F full postquery scan, LI true old-index history, QV-D sticky veto/DUE and QV-L sticky veto/fresh locator.

Later-query schedules are explicitly broader controls: complete any actually required ordinary D2 query, then add one or two full row0 live queries regardless of D, using matching healthy row function, with the last query replacing the final row tentatively. LI/QV cover every post-B query; the extra probes do not erase or hide ordinary D2 work. They are actual later consumers for the test, not fabricated strict-D2 reachability or an adopted production policy. T2 must reject their eligibility or use F.

Expose one fixed-direction bit after encoding, before final A / between final A-B / after B-before query1 / between query1-query2 / after queries-before seal. Target eight W/P/Q positions with both directions, persistent through reads until genuine repair. Planned1280 source slots with128 Q1/between-query N/A, leaving1152 executable source episodes if complete; four methods5120 slots/512 N/A=4608 executable policy records plus64 clean controls. Seeds N/A because fixtures/cuts are deterministic. Inactive/masked/unreachable events remain explicit.

**Separate bounded slices:** same-cell/polarity recurrence after genuine rewrite at readback/use/patch/final-read cuts, maximum384 conditional method records before N/A; no second write. MAC-only strict-D2 control at G16/256,K32,E1,W/x1, four fixed owners and eight operation modes (product0/sign, accumulator bits0/8/30 stuck0/1 after reset/update):64 initiating executions paired over five eligible certificate policies320 records. Storage is pristine and any W/R write fails. No full native-lane or simultaneous-fault claim follows.

**Geometry:** G7,K32, packed/split layouts, u16/32 and base0/8 gives56 coordinate/access configurations. Verify bijections/full high-bit coverage, distinct R masks, target label2089→2049, numerical-N/repair-column gathers and physical neighbor units. Frozen first-dispute-anchor schedule stays a Stage0/ledger comparator; a full pilot needs its own approved matrix.

Required metrics separate actual captured values from final memory state: d/s, B-row/query parity and sticky V, LI included old/new records, actual labels/coverage, dirty consumers versus accepted/replaced outputs, wrong write/misrepair, DUE/uncertain, latent dirt, budgets/all-E freshness, every logical/physical read/write/buffer/fanout/product/query/patch and protected byte. Require zero supported unauthorized/MAC-only writes, misrepair or wrong/stale publication. QV-D is allowed to lose availability; late latent dirt is not invented current-output SDC. A vetoed dirty FP query does not make the unmatched arithmetic profile eligible.

**What changes the decision:** retain zero-state strict T2 where its real premises hold; otherwise compare actual query-parity/state plus DUE/extra locator cost against LI/full scan. Keep full scan if raw query coverage, independence or matching semantics cannot be established. Prefer split R only if command/gather/validation cost preserves its geometry benefit. Consider frozen operands only if native schedule equivalence and locality costs are credible. A model pass cannot fill native OPEN fields or select T/G/code automatically.

Future run root:
`30_experiments/2026-10-21_query_capture/runs/EXP-20261021-01_query_veto_geometry/<unique-run-id>/`.

Require actual main execution commit/dirty-source-binary hashes, commands/environment/approval stage/partial counts; raw capture/owner graph, model-versus-native readiness, deterministic fixtures, history/veto and repair/recurrence traces, paired metrics, geometry masks, fair cost ledger, failures and independent validators. Stage0 target<=120s/512MiB/10MiB/one worker; separate pilot<=600s/<2GiB/<100MiB/<=4workers. Build/runtime unknown. Nothing was launched by this pass.

## Evidence and possible paper material

The completed README was rechecked unchanged: exact-integer cell primary244480 policy records, zero reported wrong publication/misrepair and5376 recurrence DUEs; separate Stage0/K32 MAC10710 initial executions/19725 paired outcomes, six supported candidates with zero reported wrong publication/DUE/storage writes. These do not validate the new tap/query/split-layout mechanisms. Existing provenance includes dirty/untracked execution state and hashes; no code/binary was rerun or independently rehashed today. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

This synthesis executed only small in-memory arithmetic: seven R-unit unions/state tables, a16-history bit/query truth table (10 accepted,4 query vetoes,2 dirty bases,0 accepted dirty history under its model), four scalar FP query values, label/XOR identities and planned matrix counts. These are mathematical sanity checks, not campaign coverage/rates or native interface evidence. The FP arithmetic reproduced A0,B2^-18,clean query0,dirty query2^-18. No random fixture, repository operation engine, FP8 codec, GPU, threshold/quality, RTL or benchmark ran.

**Only if validated**, potential figures/claims include a model-qualified strict-query closure versus later-consumer coverage distinction; a failure/correction/DUE table for full scan, indexed history and sticky veto; protected state versus alarm-locator traffic; and packed/split total access-unit cost across G with real native evidence. Parity/replay/layout ideas themselves are established. Native speed/area/energy, full-lane universality, numerical FP8 quality/correction, safe cadence and novelty remain unproved.

FP8/checksum correction/retry and one generous preselected numerical metadata T stay the direction; no representatives, dynamic runtime statistics or mandatory dual tolerances are added. Empirical FP/T/quality stays user-DEFERRED. Former source-hash/selector proposals keep their narrower/deferred or stopped dispositions. No canonical promotion or scheduler modification occurs.

## Read, chronology and write ledger

All current-night predecessors are present. October20's missing-input note in EXP19/R0 remains a historical snapshot; it is neither today's coverage nor proof of any scheduler state. This report does not rewrite that prior partial record.

Required context/core/CURRENT/QUEUE were fetched from main; every file in the three-entry core inventory was read. The group-priority handoff preceded subsequent research comparisons. All three current-night reports were read completely. Additional file bodies were only CURRENT-linked workflow and completed README; unchanged older queue contracts were reconciled by known blob identity and the current strict-repair/R0 portions. No unlinked prior-night body, unrelated meeting or source-tree sweep was opened. External checks used the primary/official references cited above.

| Input | Main blob |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| Group-priority note | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| QUEUE.md before append | cd959e8e21705939ce36419576a314470636bb13 |
| October21 Explore | 6b753c0f96f489f8a9002c988f4648dba3b35506 |
| October21 Stress | 7a7c95c066ca54b4c4e8bc95b1d674af05f8e9b9 |
| October21 Alternatives | cfd34b84e906041b8a592e2b1aed593b2b108c58 |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |

Only this summary and appended EXP-20261021-01 change, in one expected-head/no-force direct-main commit. Readback and the exact two-file change scope are verified by the task receipt; no future commit is fabricated in this precommit file.

**Single next-day review item:** establish whether the actual original-format B/query capture interface and numerical profiles support strict query closure or require the sticky-query/full-scan route before approving removal of the post-use W scan.
