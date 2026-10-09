# PIEC nightly synthesis — verified storage must reach the actual consumer

- **Date:** 2026-10-10, Asia/Seoul; scheduled 06:30 synthesis.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read snapshot:** a8a7abc36ae493df33db02ebeab409c073ebb0ba.
- **Status:** complete three-report synthesis; all new architecture choices and the new experiment remain PROPOSED. No server experiment was executed.
- **Decision:** test the verification-to-consumption boundary before treating reload plus readback as completed PIM recovery.

## What survived the night

Independent original-state reload, honest destination readback and version-consistent publication remain a credible **storage restoration** baseline. Stress did not break the complete contract when reference, verifier, mapping, publication, draining and subsequent consumption were all healthy and correctly bound. It did break the inference that correct stored bytes automatically imply correct PIM operands. A common column selector can make data and checksum computations consume the same wrong sequence, even after honest full readback. Reloading the same image through that persistent selector changes nothing.

The most consequential uncertainty is therefore architectural: **where can PIEC observe the actual operand after the last faultable selection, bind it to an independently expected position/version, and reach a genuinely different execution path after rejection?** Adding checksum rows or repeating the same reload cannot answer that question. Reference independence and observation placement must be charged as explicit resources, not assumed free.

Three correctness targets must remain separate:

1. Correct intended output for the original W and x.
2. Exact restoration of the original stored W/R image and its intended version.
3. Correct use of that image, input and ordering by the actual execution.

A corrected output establishes neither 2 nor 3. Internal checksum agreement establishes none of them against coherent shared-path faults.

## Inputs and evidence limits

Read RESEARCH_CONTEXT.md, every file in 00_core/, CURRENT.md, QUEUE.md and the three current-night reports on main:

- [01 Explore: persistent weight repair](2026-10-10_01_explore_persistent_weight_repair.md), blob d40c9e490b100e35f8c3226eece13640adceb437.
- [02 Stress: verified storage versus consumption](2026-10-10_02_stress_verified_storage_consumption.md), blob d720a5a3338c81926323143777a9224ddc436845.
- [03 Alternatives: consumer-path verification](2026-10-10_03_alternatives_consumer_path_verification.md), blob 05e6246f300c9ab20fd9d1acfa345407dc2c24d6.

CURRENT-linked workflow, October 7 handoff, October 8 audit/static-threshold review, four October 8 nightly reports, campaign README and its linked full-results synthesis supply the carry-forward evidence. CURRENT remains dated October 8; its historical scheduler statements do not establish today's scheduler configuration. No unrelated repository survey was used.

QUEUE records EXP-20261008-01/02 as DONE within exact software campaign scope. Their ideal independent checksum reference, retry requests and finite-field decoder tests do not demonstrate storage repair, actual retry completion, consumer-path integrity, native precision or hardware cost. EXP-20261009-01/02 remain PROPOSED with no execution evidence in the permitted inputs. The new job complements their lane/recovery and source/retention contracts; it does not silently replace or approve them.

The FP8 direction and the user's single generous preselected metadata threshold remain unchanged. No runtime statistics, representative replacement or compulsory second numerical/task tolerance is introduced. EXP-20261008-03 remains PROPOSED with scheduling DEFERRED by the user. Exact T=0 below is an integer protocol reference, not a selected FP threshold. OD-ECC is not restored as the primary mechanism; redundancy availability and physical mapping remain OPEN.

## Credible assumptions, falsified shortcuts and open boundaries

| Statement | Nightly disposition | Design consequence |
|---|---|---|
| Independent original W/R source plus truthful destination readback can restore bytes | Credible under the complete stated transaction contract; not physical validation | Retain as reference recovery; quarantine, drain, stage, read actual cells, publish one complete binding |
| An output correction reveals the damaged stored row | Falsified in general | Never authorize W writeback from one output syndrome alone |
| Repeated use of the same activation identifies arbitrary stored-row damage | Falsified | A row error d is seen only through dᵀx; independent full-rank probes or actual storage evidence are required |
| Consistent W/R checks prove the original model is restored | Falsified | Coherent wrong W/R is another valid codeword; require original-state evidence |
| Fresh controller readback proves what the PIM MAC will consume | Falsified without shared physical identity and consumer binding | Test actual selector/read path after the last checked boundary |
| Independent expected numerical checks detect every selector error | Falsified for deterministic C | Projection kernels remain; label misses, do not claim universal coverage |
| One augmented-row storage decoder is safe at arbitrary fault multiplicity | Falsified; bounded code theorem survives | Include checksum rows and enforce the bounded support contract; outside it abstain or verify against original bytes |
| Writing again repairs a permanent stuck cell or lane | Falsified as a progress assumption | Relocation/exclusion or a qualified different executor is needed; otherwise bounded DUE |
| Exact integer/GF results establish FP8 safety | Unsupported | Preserve raw lifting, rounding and threshold limitations; defer empirical FP work |

For W̃=W+ΔW and R̃=R+ΔR, stored consistency sees S=CΔW−ΔR, and a clean input execution sees Sx. A single faulty row d produces a scalar dᵀx. With d=(1,−1), x=(1,1) is blind while x=(1,0) is not. Transient compute corruption and persistent stored-row corruption can also produce the same output syndrome. Neither a zero syndrome nor a successful output correction licenses permanent stored-model edits.

Explore's GF257 reconstruction distinction survives: INT8 intended bytes in [−127,127] have a unique residue lift, but the centered **error** residue need not equal the raw error. Original −127, stored 127 gives raw delta 254 ≡ −3; subtracting −3 yields 130, whereas intended residue 130 lifts to −127. Raw r=2 checksum values exceed the field's injective range. Separate field-code residues from raw numerical R, and regenerate raw R only from independently verified intended W. A field-correct codeword is not necessarily the correct raw model/output.

The bounded H=[C|−I] storage-row reasoning remains conditional on independent observation, arithmetic, support and lifting assumptions. Stress's three-augmented-row r=3 misrepair does not refute a one-row-correct/two-row-reject theorem. It shows why an unbounded decoder plus self-consistency readback is unsafe.

## Decisive constructions and lightweight checks

This synthesis independently rechecked five tiny exact constructions in JavaScript integer arithmetic, including one exhaustive 257² coefficient-pair enumeration. These are analytical receipts, not execution of a queued campaign:

- G=4, K=2, C rows (1,1,1,1) and (1,2,3,4), W rows (1,0),(0,1),(0,0),(0,0), x=(1,0). A shared column swap gives wrong y=(0,1,0,0), z=(1,2), and ordinary residual (0,0). An independent original R x gives residual C y−R x=(0,1).
- e=(1,−2,1,0) satisfies C e=(0,0). With W=[0,e] and the same x/swap, the independent expected projection also passes a wrong output.
- For fixed field displacement u=(−1,1), exactly 257 of 66,049 uniformly enumerated GF257 coefficient pairs give a·u=0. This illustrates 1/257 for this fixed nonzero field displacement, independent of coefficient choice. It is not a hardware fault rate or an FP bound.
- r=2 wrong storage candidate (4,0,0,−1) has checks (3,0), exactly the corrupted R in Explore's misrepair witness.
- r=3 wrong candidate (1,−2,1,0) has checks (0,0,2), exactly the corrupted R in Stress's three-row witness.

Other results remain attributed to their reports rather than claimed as synthesis reruns. In particular, Stress's D/D′ construction uses a controller that truthfully checks physical D′ while PIM consumes a coherent wrong image at D. That is a mapping disagreement plus preexisting corruption, not proof that a single storage bit necessarily creates it. Its FP8 cancellation witness and Alternatives' FP32 signature absorption/reduction-order witnesses remain specified arithmetic counterexamples, not measured application harm, chosen FP formats or threshold calibration.

Increasing numerical checksum rank does not remove C W P x = C(W P x) under a shared selector. An independent projection moves the failure boundary but retains ker(C). A selector signature sees u=F(x)−x, not all weight corruption, arithmetic faults or reduction-order changes when u=0. These are different coverage contracts.

## Ranked directions — research priority, not adoption

| Rank | Candidate | Why competitive | Trade-off / rejection condition |
|---|---|---|---|
| 1 | **Actual-consumption byte/coordinate binding**, layered over staged original-state reload | Deterministic reference for selected address, ordering, image and epoch faults if checked at the true MAC operand boundary | Requires an independent expected ordinal/reference, inseparable data identity and quarantined partial results. Full byte comparison may require O(N) protected reference traffic; tags/CRC alone need a separate fault contract. Reject the claimed boundary if a covered pre-tap fault publishes wrong data or actual tap placement cannot be justified |
| 2 | **Independent expected projection**, using original cached q=CW and original x outside the suspect selector | Immediately exposes the simple shared selector witness without a full execution replay; matches the existing host/cached-weight comparison question | rK trusted coefficients/group, external input/output movement and trusted arithmetic; deterministic projection kernels remain. Favor it only for an explicitly narrower acceptable fault contract and measured movement advantage |
| 3 | **Weight-independent selector signatures** on the same actual selection path, with independent expected evaluation | Targets selector displacement even when W hides it from C; small h permits a quantified exact-field fixed-fault trade-off | Signature must experience the same fault state as data. h GF257 rows require 9-bit coefficients and field operations. Static/adaptive, temporal and field-alias cases break a blanket probability claim; native FP integration remains open |

Storage reload/publication is a common recovery substrate, not a fourth competing detector. Bounded local storage code or XOR chunk repair may later reduce source traffic, but tonight it adds support/parity dependencies before the decisive consumer-path question is settled. Asymmetric scaled checksum encoding is not ranked: Alternatives supplies a concrete wrong-output pass despite distinct scales. No cost or coverage evidence presently justifies choosing it ahead of the three above.

Byte/coordinate checks are proposed digital protocol checks, not a second floating-point numerical threshold. They do not replace checksum correction for supported compute faults. For broad selector alarms, do not apply a blind single-symbol decoder: discard affected partials and use one qualified different execution path or terminate safely. A complete MAC-lane failure remains a protection goal; none of tonight's three candidates alone establishes it.

## Highest-information next experiment

Append **EXP-20261010-01 — Verified image to actual operand consumption** to [QUEUE](../../30_experiments/QUEUE.md), status PROPOSED, priority HIGH. This is one bounded CPU protocol/operation experiment with a deterministic correctness gate and a matched, small follow-up, for Linux execution only after daytime approval.

Compare ordinary same-selector ABFT, independent expected projection, final-latch exact byte/coordinate binding, and h={1,2} same-selector GF257 signatures. Include deliberately misplaced checks and signatures on a healthy bypass as negative controls. Use operation-level selected indices, not injected final-output deltas. Primary parameters are exact INT8 W/x, INT16 stored r=2 R, INT32 ordinary outputs and INT64 validation, G=4 and K={2,128}; no FP threshold sweep.

Stage A reproduces the swap/kernel/D-D′ witnesses, rejects unsafe storage writeback, and exercises interruption, stale work, stuck destinations and persistent lane retry. Stage B uses 150 matched tiles with recorded five seeds, three input families and ten tiles/seed/family. The queue specifies exact index maps, injection persistence, paths, recovery budget, RNG, metrics, cost ledger and required artifact names. Stop on a Stage A implementation error or the explicit campaign time budget; report actual denominators.

The most important distinction in the measurement is between an **online independently protected checker/reference**, which is charged and may authorize recovery, and a **classification golden oracle**, which cannot trigger the simulated runtime policy. Otherwise the experiment would manufacture the very independence it is supposed to evaluate.

Decision-changing outcomes:

- A wrong publication for a supported pre-latch fault with healthy B references/tap rejects that implementation or stated observation boundary.
- A safe B implementation with excessive full-reference movement motivates a narrower independently projected or signature contract; it does not prove B is low-cost hardware.
- A projection-kernel miss must be retained and stratified. If that fault class is in scope, A alone cannot satisfy a deterministic zero-wrong-publication contract.
- Exact-field signature misses must follow the declared fixed-fault/independent-coefficient experiment; repeatable blindness under healthy bypass, late activation or field alias rules out broad selector coverage.
- Failure of a qualified independent fallback to recover the original word rejects the recovery contract. Safe bounded failure is DUE, not successful repair.
- Readback-valid but consumer-wrong traces make verified reload insufficient on its own. If actual architecture cannot expose the final boundary or a different path, the honest next result is an unresolved implementation dependency.

Existing EXP-20261009-01/02 stay PROPOSED. Stage A here is independent of their execution; integrated lane/checksum correction requires their eventual validated APIs. No deferred GPU/FP campaign is requested.

## Possible paper claim / figure, only after validation

A useful figure would separate storage correctness, consumer identity, ordinary residual, independent residual, final-latch rejection and publication outcome for identical faults. A second panel could plot counted bytes/MACs/metadata versus exact covered-contract failures for the three candidates; no inferred area, energy or native PIM latency.

A defensible future claim could be: within a specified software fault and observation contract, final-consumption binding plus quarantined partials and a qualified recovery path prevents unintended publication, while ordinary ABFT admits a constructed shared-selector failure. It would require independent engine validation, complete traces and preserved negative controls. Physical implementation, universal MAC-lane coverage, FP numerical/task safety, random hardware failure rates and native cost would remain unclaimed.

## Single next-day review item

Review the **actual post-selector observation boundary, independent expected-reference provenance and qualified fallback path** in EXP-20261010-01; approve or revise that concrete contract before claiming that verified storage reload repairs PIM execution.
