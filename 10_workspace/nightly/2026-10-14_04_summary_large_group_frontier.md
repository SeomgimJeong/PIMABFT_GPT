# PIEC synthesis — large-group guarantees and total cost

- **Date:** 2026-10-14, Asia/Seoul; heartbeat 2026-10-13T21:31:09.360Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; read head 2b63d619708d8450bc9254f7d1ddb7ef6106d4cc.
- **Status:** synthesis and PROPOSED experiment planning; no new campaign, native FP validation or canonical promotion.
- **Handoff:** EXP-20261014-01, large-group owner/precision/guarantee-cost gate.

## Decision and what survived

**Large groups are credible low-coefficient candidates only when their complete fault domains and exact encoded precision support the stated guarantee.** Increasing G while reusing four lanes does not preserve an r2 lane-correction theorem. Rounded FP32 coefficient capacity cannot be attached to an exact code claim, even with perfect post-interface arithmetic.

The decisive uncertainty is the joint **available independent-domain D / actual coefficient and return representation / accessible redundancy budget** contract. A low-r large group can be structurally sound but physically unexecutable; a six-domain sparse code can be sound but cost approximately50% extra integer coefficient storage; signed guards can be much cheaper but offer a changed probabilistic detect/retry contract. None is selected.

This follows the new October13 daytime priority, superseding the historical G4/PQ practical ranking. G4 remains a useful exact reference, not an adopted inexpensive design. P/Q's8B outer checks do not remove its copy/compute/transfer obligations or its G256 field-direction problem.

## Inputs and current evidence

Read RESEARCH_CONTEXT, all three enumerated 00_core files, CURRENT, queue rules/current statuses and all complete current-night reports on main. The unchanged context/core were reconciled with their complete prior readings. The new [priority handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) was read before the substantive night synthesis.

| Night report | Blob |
|---|---|
| [Explore — guarantee/cost frontier](2026-10-14_01_explore_large_group_guarantee_cost_frontier.md) |9d2e99e09c441b737770792ce848274b8ea75520|
| [Stress — rounded-code collisions](2026-10-14_02_stress_large_group_code_collisions.md) |d68dbf1e016fdd94b0e8ebe2282ea8d07abfef5a|
| [Alternatives — code trade-offs](2026-10-14_03_alternatives_large_group_code_tradeoffs.md) |9a567b23de4a8b0588a149cbea8553fa4d06fcb9|

Additional reads stayed within CURRENT's named workflow and completed-campaign README, expressly linked analyses, validation report and manifests. No source/shard scan, unrelated historical report or meeting lookup was required. CURRENT blob:3efcf8300a89d410739c09082fb22be1c4c83d49; priority note:f76965787673eabe286072f415fd53c2c9497490; pre-write queue:84d709546e0fcd0481705ee967265e7135a4f21e.

**Completed evidence supersedes earlier PROPOSED snapshots:**
- EXP-20261011-01 is DONE for exact-integer K64/K128:244,480 primary policy records; zero reported wrong publication/misrepair;5,376 primary recurrence cases exhausted bounded recovery and ended DUE.
- EXP-20261011-02 is DONE for Stage0/K32:10,710 physical executions (90 clean,5,760 persistent,4,860 transient) and19,725 paired main outcomes; six supported candidates reported zero wrong publication/DUE/storage writes. The older K64 expansion did not run.
- These figures come from the current campaign README/queue; automatic analyses include gates/controls and therefore different totals. They are not independent hardware-rate samples.
- Manifests record base commit0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution state and source/binary hashes. The base commit alone does not freeze the executed implementation. This pass read provenance without rerunning/re-hashing the full source tree.
- EXP-20261008-01/02 keep their DONE model-specific evidence and ideal-check/requested-retry limits. EXP-20261013-01 remains PROPOSED; its historical HIGH priority does not supersede the larger-G handoff.

Preserve raw sole-cell W/R faults after correct encoding, persistent stored damage until real repair, and same-cell/polarity recurrence after correct rewrite and renewed exposure. MAC faults are separate; full physical lane coverage remains OPEN. Shared x, metadata/scales, verifier and ordinary addressing/control retain the declared healthy/separately protected boundary, with implementation OPEN. No selector/control, RowHammer, burst or joint cell+MAC target is introduced.

Keep initial FP8, checksum correction/retry and one generous preselected metadata T. No representative replacement, runtime statistics or compulsory dual tolerance. Empirical FP threshold/quality/correction work remains user-DEFERRED. Old selector EXP-20261010-01 stays STOP IN CURRENT SCOPE; 09-02 stays narrowed/deferred,09-01 retained for revision. Context/core and all existing statuses remain unchanged.

## Exact guarantees that survived

For V=(y,z), H=[C|-I], and complete lane supports F:
- Detection or independently known-support recovery requires H_F injective.
- Unknown-owner correction requires H on every F union F' injective.
- Singleton correction with safe rejection of larger one-owner errors requires H on every F union {j} injective.

These conditions concern the full final word, including checks, all planes/partials, combines, reconstruction, conversion, return and publication. They do not follow from lane names or a zero post-repair syndrome. A reliably known erasure location is additional information, not a syndrome-derived guess.

For a full-spark exact code with r rows, reject-only detection covers weights<=r; correction covers floor(r/2); known erasures cover r. A SEC decoder safely rejects weights2..r-1, while weight r can alias a singleton and miscorrect. Thus r2's two-symbol visibility is not two-symbol safe rejection with SEC enabled.

### Group frontier: four reused primary owners and separately contained helpers

Let q=G/4. Under the declared unrestricted within-owner error envelope:

| G | q | Detection / known-lane r minimum | SEC-safe r minimum | Unknown-lane-correction r minimum | r2 singleton domains / four-lane PU lower bound |
|---:|---:|---:|---:|---:|---|
|4|1|1|2|2|6 /2|
|8|2|2|3|4|10 /3|
|16|4|4|5|8|18 /5|
|32|8|8|9|16|34 /9|
|64|16|16|17|32|66 /17|
|128|32|32|33|64|130 /33|
|256|64|64|65|128|258 /65|

The minima require the corresponding rank/code/support conditions; they are not a selected fault distribution. Sparse topology-specific codes can meet the SEC-safe objective without generic full spark. If all data/checks share four local owners, favorable balanced minima worsen to ceil(G/3),ceil((G+4)/3),G respectively: at G256,86/87/256 checks.

For disjoint blocks over D total independent domains, r>=2G/(D-2) is a necessary continuous unknown-owner-correction bound. With fixed coefficient width, the associated coefficient overhead floor does not vanish with G. Actual overlap/ranks/integer occupancy can worsen it. A narrower operation-mode theorem could change the envelope, but it needs a real proof; sampling zero SDC does not supply one.

## Precision/cost frontier — actual representations, not r/G

For INT8 W in[-128,127], moment coefficients require b_t=8+ceil(log2 sum_i i^t). For the r2 reference:

| G | Clean signed coefficient bits (sum,weighted) | Separate byte-packed R bytes/column | Integer extra/W8 | Exact finite unit-scale E4M3 fixed-point bytes/column | Exact standard-format example |
|---:|---|---:|---:|---:|---|
|4|(10,12)|4|100%|6|FP32+FP32,8B|
|8|(11,14)|4|50%|6|FP32+FP32,8B|
|16|(12,16)|4|25%|7|FP32+FP64,12B|
|32|(13,18)|5|15.625%|7|FP32+FP64,12B|
|64|(14,20)|5|7.8125%|8|FP32+FP64,12B|
|128|(15,22)|5|3.90625%|8|FP64+FP64,16B|
|256|(16,24)|5|1.953125%|9|FP64+FP64,16B|

The fixed-point capacities use the2^-9 grid and finite maximum448 from [Micikevicius et al., Table1](https://arxiv.org/pdf/2209.05433v2). They are analytical storage capacities; no native signed24/34-bit multiplication or exact FP encoded-dot relation is established. Standard-format examples are sufficient constructions, not lower bounds. All physical padding/sign bits, damaged raw values, product/return bounds, packing/dispatch and assembly must be charged.

At G256, nominal two R32 rows are3.125% of W8; exact fixed-point example is3.515625%, exact two FP64 rows6.25%. The different guarantees cannot be compared as if they used the same encoding. Return width matters separately: clean large weighted INT8 checks can overflow an INT32 accumulator; a wider controller cannot restore bits already wrapped before return.

For ideal numerical checks, work=(G+r)K. Native operand lowering costs (G+sum legal streams)K plus resets/partial returns/combine. Full row-factor r2 instead costs3GK and, in its stored-copy version,+200% W images. Host assembly receives12G bytes of FP32 row returns; small retained checks do not erase that transfer.

A full raw coefficient scan costs A=K(G+B_R) bytes before access overhead; pre/post audits add2A/E per invocation over an E-invocation epoch, plus buffering, code arithmetic, rewrite/readback/replay. No safe physical E follows from this arithmetic. Accessible array redundancy remains OPEN; packet metadata/Link ECC is not automatically reusable OD-ECC array capacity.

## What was falsified and why it matters

| Enlarged claim | Minimal initiating fault / witness | Conclusion |
|---|---|---|
| r2 safe SEC for four reused primary lanes at G8 | One multiplier-zero owner, rows1/5 W=(1,1),K1,x1; s=(-2,-6) | Wrong row3 repair2 rechecks zero |
| r2 detects every reused-lane error at G16 | Same physical owner, rows1/5/9=(1,-2,1) | Zero syndrome; no retry trigger |
| r3/r4 detection boundary implies safe SEC | Rows1/5/9=(-3,-6,1), or rows1/5/9/13=(-5,-15,5,-1) | Wrong row3 repair-8 or-16 passes |
| More remote checks cure one shared helper | W1=1; all checks owned by one multiplier-zero helper | s=h1; decoder erases healthy row1; complete support invalid |
| p>G moment field automatically covers check faults | G256,r4,GF263; rows1/9/253=(19,-11,-8) | Mixed minor vanishes; one owner aliases a healthy check |
| Field restoration is original integer restoration | Integer output257 becomes0, both residue0 in GF257 | Unsupported lift; raw-word/extra information needed |
| Full raw R32 faults fit clean INT32 arithmetic | Allzero,R1 sign flip to-2^31,x=-128 | Exact product2^38 wraps to0; latent dirty R |
| Two rounded FP32 R rows preserve sole-bit storage distance at large G | W1=2^-9 vs0, others448 | G128/256 rounded code images distance1; single W bit becomes another valid codeword |
| Distinct owners plus exact verifier repair rounded-code loss | Same clean stored rounded layout, one row1 multiplier-zero | G128/256 residual zero; G16/32/64 can look like check0 corruption |

The rounded A/B pair has raw distances3,3,2,2,2,1,1 across the requested G values. At G16/32/64 it admits competing sole-bit W and R histories; safe abstention is possible, universal original restoration is not. At G128/256 no audit of that rounded code distinguishes the damaged A from healthy B. This is information loss, not a missing numerical precision in the verifier.

These cases do not refute the exact distinct-owner theorem or the completed exact integer reference. The FP examples establish analytical loss/collision, not task-quality harm or an empirical failure probability.

## Ranked directions — at most three, all conditional

| Rank | Direction | Guarantee / advantage | Cost and decision-changing outcome |
|---|---|---|---|
|1|Large G, low-r exact coefficients with one final coordinate per domain|Deterministic confined-owner correction with r2; no mandatory W copies; falling coefficient payload|Needs G+2 complete domains and executable exact check/return path. Reject feasibility when actual D/precision/traffic/budget cannot meet the contract |
|2|Sparse q stripe checks plus one lane-tag check|With six domains, deterministic one-owner detection, SEC and safe rejection; bounded tags avoid dense high-moment widths|r=q+1; at G256 packed integer131B/column=51.171875%, ideal321K work. Competitive with dense same-guarantee codes, not a low-single-digit-budget solution |
|3|Independent signed guards around all proposed publications|Lower coefficient cost for an explicitly probabilistic detect/retry comparison|Freshness/independence and exact native projections essential; cached patterns can stay blind. Review changed reliability contract before promoting or running empirical guard work |

Sparse code uses stripes with one row per primary owner, local P_j=sum4rows, global Q=sum a_l y_lj with a=(-2,-1,1,2); local checks share one foreign helper, Q another. H_{F union {singleton}} is injective, but v=(1,-1) on one owner gives identical nonzero syndromes for multiple owners: detection/safe rejection, not universal unknown-owner reconstruction. Actual persistent failures can end bounded DUE.

For fixed nonzero candidate error independent of signs, exact signed guards miss with probability<=2^-h over verification randomness. With one T, the reported interval bound needs a component strictly above T in the configured units; it is not a workload failure rate. Freivalds-style random verification is prior art, with finite precision separately addressed in [Ji–Mascagni–Li](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918706). At G256 the analytical fixed-point base+four-guard payload is25B/column=9.765625%; fresh encoding costs hGK preparation/transfer, while L cached banks multiply guard storage and reuse does not yield fresh independent trials. No numerical reliability target is selected.

**Raw storage sidecar is an orthogonal comparison, not a fourth MAC winner.** A shortened extended-Hamming raw code can restore one stable bit per audited block independent of x/numerical encoding, and reject two bits; it pays full observation/writeback/replay and provides no MAC coverage. Alternatives' tiny sidecar bytes exclude canonical R and compute protection. It is not adoption of primary OD-ECC, and does not make rounded R eligible for exact computational checks. Preserve this follow-up rather than queueing an unrelated full storage campaign tonight.

## Highest-information next job and scope

Add **EXP-20261014-01 — Large-group owner/precision/guarantee-cost gate**, PROPOSED/HIGH. It compares the requested seven-G frontier and then a bounded exact-integer operation pilot for G16/64/128/256:
1. Complete support/rank and storage/product/return capacity ledger for low-r distinct-owner and sparse six-domain candidates.
2. Actual faultable products/reset/updates, both data and check work, with direct reconstruction/SEC-safe rejection and bounded retry.
3. Deterministic reused-lane/shared-helper/overflow controls; full raw sole-bit column audit controls in a separate compute-healthy slice.
4. Joint symbolic domain/budget screens and total coefficient/stream/transfer/audit/recovery counts.
5. Small exact sign enumerations/cached counterexample only; no probabilistic policy adoption or large guard campaign.

The queue specifies exact mappings/code, signed storage bytes, INT32 data/INT64 hypothetical check execution, arbitrary-precision healthy verification, all persistent/transient sites, fixed seeds/fixtures, separate cell persistence/readback, metrics, stop criteria and output path. Wide checks are an explicit hypothetical CPU path; native hardware support stays OPEN. No existing campaign is rerun or relabeled; this is a separately approved future job. No native FP codec, empirical FP/T/quality validation or heavy execution runs tonight.

Favor the low-r direction only if both complete owner availability and the actual width/access cost are documented. If low-r topology fails, sparse SEC-safe remains a deterministic fallback only when its roughly50% integer payload and bounded recovery fit the budget. If neither fits, do not manufacture an affordable deterministic theorem; review additional information or an explicitly probabilistic contract separately.

## Work receipt and possible paper evidence

This synthesis independently recomputed seven-G r2 integer widths, exact fixed-point capacities, domain/helper minima and sparse coefficient bytes; scalar FP32 A/B witness words/distances; the2/8 fixed-sign miss count for (1,-2,1); and exact2^38 versus wrapped0 in the R32 control. These were isolated capacity/scalar identities, not codecs, operation engines, server jobs, physical rates or performance measurements.

A validated figure could plot guarantee versus G alongside actual coefficient bytes, complete domains, native streams, returned/checkpoint/audit traffic and completed recovery. It must distinguish reject-only, SEC-safe, known-location and unknown-owner contracts.

Potential claims require validated implementations and declared fault assumptions: complete-support low-r large-group correction; sparse deterministic SEC-safe one-owner rejection; or a quantified independent-sign detection bound with charged freshness. Numerical coefficient rounding collisions can be presented as explicit analytical counterexamples. Native FP correction/T/quality, physical full-lane coverage, available redundancy, safe retention cadence, hardware latency/area/energy and novelty remain unproved.

## Single next-day review item

Review **whether the large-group low-r candidate has the required complete independent domains and exact coefficient/return path within the real redundancy/traffic budget**, using EXP-20261014-01 before selecting G/r or a replacement guarantee.
