# 2026-10-24 — r3 conic width and migration gate

**04 Synthesis / Experiment Planner · COMPLETE current-night coverage · proposals only**

Repository/main read head:3ef7db54e32eb23771a42eb39ab5c72936cccbd7. All three October24 reports were present and read in full. Actual RESEARCH_CONTEXT is v0.12: D23 selects r=3 independent logical checks and13–17+ stored-R width study; D24 selects PIM prediagnosis symbol SECDED, then independently known e1 erasure correction plus rejection of up to two additional unknown symbols, and PuM corrected-event coverage for defined operation/migration faults. CURRENT's file-list v0.11 label is stale; its opening objectives agree with v0.12. The actual context/current explicit objectives govern; neither file is edited.

**Decision:** advance a checked, complete-owner comparison of the conic and modified-centered r3 profiles; separately gate raw-word migration coding on whether exact preservation of accepted native/rounded checkpoint bytes is required. The conic G29 profile fits16/16/17 exact coefficient bits, but does NOT automatically save byte/word allocation or total execution. The next-day priority is the actual format/owner/verifier receipt, not another unqualified decoder success rate.

No new code, simulator, server/native/FP campaign or empirical calibration ran. Two new queue items remain PROPOSED: EXP-20261024-01 (HIGH, coefficient/format/owner gate) and EXP-20261024-02 (MEDIUM, conditional accepted-checkpoint migration gate).

## 1. What survived the night

| Claim/assumption | Disposition |
|---|---|
| Three independent logical checksum rows imply SECDED | Insufficient. Require EVERY three columns of augmented H=[C|-I3] independent, exact declared representation, and complete physical support. Faultable checksum results count as symbols. |
| Positive(1,i,i²) and modified-centered(1,t,2t²+t+1), distinct nonzero integer t | Survive as characteristic-zero full-spark references, including check axes. No inside-premise failure found. Neither is a selected native/FP code. |
| Naively centering to(1,t,t²) is a free narrowing | Falsified with faultable checks: opposite locators give two-data syndrome proportional to a check column. Data-only Vandermonde rank misses the failure. |
| A balanced conic can fit the selected13–17-bit study range at G29 | Survives for the explicit profile:16/16/17 bits. This refutes a universal interpretation of the prior construction-specific common-width maxima; no global optimum is claimed. |
| Rational full-spark transfers to ordinary signed-word wrapping | Falsified. One sign-bit fault reused for two outputs produces exact nonzero syndromes wrapping to all0. Changing C does not remove ring aliases. |
| Three equations executed on one physical checker are three independent fault owners | Falsified. One persistent checker defect can damage all three check results, alias a healthy data value under SEC, or create zero syndrome if data shares it too. |
| No residual component exceeds T means acceptable | Not with nonfinite values in the demonstrated hypothetical port. NaN makes ordered >T predicates false. This is a predicate/bit-encoding control, not an identified native PIEC bug. |
| Postdiagnosis pure erasure fill rejects two additional unknown symbols | Survives with exact full-spark H, independently trustworthy current e1 and acceptance ONLY when s is in span(h_f). Projected SEC changes the policy and loses DED2. |
| A stale f automatically creates silent corruption under this r3 rule | False. With at most two actual errors outside f, pure erasure still rejects. Progress may fail; a silent example must exceed support/representation/acceptance assumptions. |
| More checkpoints or smaller groups automatically correct more PuM events | Unsupported. The real operation/migration graph must reduce q_g and retain independent reference/capture/recovery. ALL affected groups must recover for an event to count corrected. |

Preserve ONE permanently faulty physical MAC lane across all PUs, full M×K execution, data/check/limb/reset/recovery reuse. Whole-PU failure is not primary. The raw W/R sole-cell model remains separate: corruption after encoding persists until genuine rewrite, recurrence is the same cell/polarity after restoring rewrite, not a permanently stuck cell or XOR-on-read. Multi-symbol algebra tests are not approval of simultaneous physical faults.

PuM migration is now a user-selected STUDY objective; exact sites/persistence/catalogue and native guarantees remain OPEN. No blanket selector/control, burst, compound cell+MAC or RowHammer protection is added. Shared x, ordinary control, source/reference, metadata, retained state, verifier and final transfer retain explicit healthy/protected boundaries.

Initial FP8, checksum correction/retry and ONE generous preselected metadata T remain. No runtime statistics, representative replacement, compulsory second tolerance or empirical FP/T/quality calibration is introduced; those studies are user-DEFERRED.

## 2. Exact contracts and decisive failures

### Correct decoder policies

Before diagnosis, for nonzero s find a UNIQUE augmented column h_j and nonzero delta with s=h_j*delta; correct that coordinate and check ALL three equations. Invalid/ambiguous evidence is rejected. Full-spark forbids any two nonzero symbol errors from passing as a single error, but three errors can miscorrect; detect-only capability and correction-enabled rejection are different.

After independently trusted f, accept/fill ONLY s in span(h_f); reject any nonzero projected residual. For h_f=(1,t,q), the projection is(s1-t*s0,s2-q*s0). For a conic nonunit pivot use exact cross products/divisibility and all equations; check erasures are included. One or two outside-f errors cannot lie in the erased column's span. This does not diagnose hardware, supply missing values for free or validate a stale physical map. The selected policy is e1,t0,u2, not e1,t1,u0.

### Wrapping can eliminate the trigger

Modified-centered G8 includes h(-4)=(1,-4,29),h(-2)=(1,-2,7). With zero W/R,K2,x=(1,1), one reused w-bit accumulator forces its sign bit1 after reset/every zero MAC on those two outputs. Both return E=-2^(w-1):

s=E*(2,-6,36)=(-2^w,3*2^w,-18*2^w).

At w16 exact s=(-65536,196608,-1179648); at w32 it is(-4294967296,12884901888,-77309411328). Exact SECDED rejects; each component modulo2^w is0. A wrapping verifier publishes wrong data even at T0 without a recovery trigger. This violates the checked characteristic-zero premise, not the code proof, and tests q_g2 rejection rather than one-error correction.

The conic also has a reached ring witness: h(1,2)+h(1,4)=(-4,-14,6), with the same E giving all-zero wrapped syndrome. Narrower coefficients do not permit unchecked arithmetic. Healthy accumulator bounds do not bound faulty received values, weighted syndromes/projections or candidate products.

### A shared checker defeats the desired physical support

G8 modified-centered, basis data y1=1 at t=-4, x=(1,0), true checks(1,-4,29). One persistent product-zero checker:
- produces z0 only: exact correction restores it;
- produces z0/z1: two errors, SECDED rejects;
- produces ALL three checks: s=(1,-4,29)=h(-4); unqualified SEC deletes healthy y1 and passes wrong all-zero;
- produces that data AND all checks: wrong all-zero/s0 initially.

No dirty source, second bad lane or wrong selector is needed. The invalid map has q_g3/4; after physical diagnosis it has three/four erased coordinates, not the requested e1. Counting only the current instruction forgets the codeword lifetime.

### Finite-value handling is a publication obligation

Stress's hypothetical FP32 product path changes1.25,0x3fa00000, to NaN pattern0x7fa00000 by forcing bit30. In a nontrapping any(abs(s)>T) port, all ordered comparisons can be false; finite-aware acceptance rejects. This is a fixed encoding/predicate check, not a selected FP32 architecture or empirical FP8 safety result. A trapping or already finite-aware implementation may handle it. Preserve the single T while declaring invalid/overflow handling explicitly.

## 3. Ranked directions — two competitive paths

| Rank | Direction | Advantage | Trade-off / advancement gate |
|---|---|---|---|
|1|**Complete-owner r3 with width-balanced conic versus modified-centered/positive controls**|G29 conic reaches a common exact17-bit coefficient profile; retains the same augmented distance4 and both selected exact decoder envelopes.|G29 whole-byte/16-or32-word storage ties the centered code. It loses the all-ones verifier row and needs generic constants/nonunit pivots. Advance only if actual common-width/bit-plane/limb savings pay for changed Cy/decoder/format/protection work. |
|2|**Additional raw-word coding of an already accepted migration checkpoint**|Can preserve exact accepted bytes through a covered transfer, including bit changes not usefully classified by numerical T, without rerunning numerical GEMV.|Extra THREE outer parity words/block, GF operations, qualified frozen encode/commit and independent decoder. Redundant when existing exact numerical r3 at destination already supplies the same protection; retained-source compare/reload is a required comparator. |

Shared-checker qualification is a **screened, lower-priority frontier**, not a third baseline replacement or a queued job. A31-data/one-checker schedule can avoid initial generic SEC, recompute the whole check triplet on d, then at most one actually differing component on e outside{c,d}. It adds observations and can identify a correct triplet under its sole-owner/matching-profile premises. But it does not inherit arbitrary SECDED/DED2 during qualification. The6.34% R reduction versus29+3 is modest, a single checker serializes three rows, and every-group alarm can raise useful work to5027K. A30+2 map that shares only two checks gives q_max2 and ordinary rejection with only12K more clean useful terms than31+1. Do not trade away the user-selected policy silently.

## 4. Coefficient and cost comparison

Conic columns use h(u,v)=(u(u-v),v(u-v),uv), positive coprime u!=v and distinct ratios. Entries and all required two-row minors are nonzero; three-data determinants are products of nonzero pairwise ratio determinants. The NEW systematic H including -I3 is proved directly, not inferred from transforming old C then resetting check axes.

Explicit G29: all coprime u,v<=7 except(1,7),(7,1),(2,7),(7,2),(3,7). G32 excludes only(6,7),(7,6). Each code must freshly encode matching original R; output/profile mapping must be retained.

| G / code | Exact signed-W8 row widths | Ideal bits /group/K | Whole-byte bytes /group/K |16/32-word bytes /group/K|
|---|---|---:|---:|---:|
|29 positive|13/17/22|52|8|10|
|29 modified-centered|13/16/21|50|7|8|
|29 conic|16/16/17|49|7|8|
|32 positive|13/18/22|53|8|10|
|32 modified-centered|13/17/21|51|8|10|
|32 conic|17/17/17|51|9|12|

For M=K4096,W8=16MiB:
- G29,J142,r_total426: centered ideal R3,635,200B; conic3,562,496B. Both byte4,071,424B and16/32-word4,653,056B. Peak21→17 does not give a general byte saving.
- G32,J128,r_total384: centered/conic ideal both3,342,336B. Conic byte4,718,592 versus centered4,194,304; word6,291,456 versus5,242,880. Packing can reverse the attractive peak-width ranking.
- G29 useful dot terms4522K versus G32's4480K before limbs/verification/copies. Scalar rows are not actual native work.

For G29 conic, exact R ranges are[-32187,32073],[-30053,30127],[-58496,58039]. At K4096/X8 tight healthy accumulations need35/35/36 bits; all-pattern16/16/17 source envelopes need36/36/37. Centered full-source13/16/21 gives33/36/41. General received signed-word bounds, weighted sums/projections/candidate arithmetic are separate; checked overflow must reject rather than wrap. An exposed24/32-bit sign-extended numeric source uses that PHYSICAL width for fault bounds, even when its clean values fit17.

For G={4,8,16,29,32,64,128,256}, conic peak widths are12,13,15,17,17,19,21,23; modified-centered peaks13,15,18,21,21,24,27,30. These use the named bounded profiles, not universal minima or native availability. G larger than available complete owners is not made feasible by narrow coefficients. Store13,14,15,16,17 and wider candidates as the user requested, but reject full-W8 exact profiles that overflow rather than silently truncate or select a new FP profile.

Physical r3 mappings need recalculation: existing32 complete owners can support29 data+3 checks; added32+3 needs35 owners; an added32+8 pool can use distinct triads, with unused paths counted. Time-sharing32 data+3 checks on the original32 owners cannot supply35 disjoint producer sets. One owner may do many K updates/limbs of ONE coordinate without increasing q_g; a shared reconstruction or return may enlarge it. All source/copy/partial/merge/OR/return visits belong in the graph. Lane-count additions are not die-area/performance claims.

Smaller G means3ceil(M/G) numerical R rows and potentially more bit planes/reads/checkpoints/rollback. It improves PuM corrected-event coverage only when actual fanout/observation changes keep every affected group within its supported budget. Renaming groups does not isolate a shared source/reference fault.

## 5. Highest-information experiments — proposed, not run

### EXP-20261024-01 — HIGH, coefficient/format/owner receipt

[QUEUE](../../30_experiments/QUEUE.md) provides exact parameters and execution contract. Stage0 compares positive, modified-centered and conic C on the SAME physical mapping; proves augmented rank, endpoint representability and checked MAC/verifier bounds; emits complete limb/capture/retention/publication graph and physical packing/weighted-work ledger. Native details remain SOURCE-BACKED/MODEL/OPEN/UNAVAILABLE rather than invented.

A common/mixed R sweep includes13..17,18,21,22,24,32; invalid exact cases stay ineligible. The named G29/G32 profiles are fixed. Main model M65,K4,W8/X8 exercises repeated groups/tails under29+3,added32+3 and40-owner checker-pool layouts. Signed64 MAC state is a declared model; independent BigInt validation and explicitly bounded checked128 verifier candidate expose arithmetic-port obligations, not native INT64/128 support.

Separately approved Stage1: three codes*three fixtures*six modes*(32+35+40 fixed owners)=5,778 whole-GEMV candidate episodes,27 clean controls. The sole defect persists through ALL groups/check/reset/update/recovery visits; no final-y/s substitution. Given-erasure logical tests are19,899 conditional checks, not an independent physical diagnosis. Primary operation pilot stays prediagnosis absent a separately qualified diagnosis catalogue/current-map certificate. Fifteen separate raw W/R controls preserve original-source authority/repair/freshness; they do not establish full cell-space coverage.

Mandatory controls reproduce wrapping zero-syndrome, shared-checker alias, unsafe centering, projected-SEC policy escape, and invalid/nonfinite predicate semantics. Native OPEN prevents native benefit claims; supported exact correction must work, not hide behind blanket DUE. Require ZERO supported wrong publication/misrepair/numerical-only source writes.

Stage0 target<=120s CPU,one worker,512MiB,10MiB; separately approved Stage1<=600s,one worker,1GiB,50MiB including validators. Implementation/runtime unknown, caps are stop bounds. Preserve exact partial/missing counts, no scaling.

Run root:
30_experiments/2026-10-24_r3_format_owner/runs/EXP-20261024-01_checked_profile_gate/<unique-run-id>/

**Decision change:** advance conic only if a real peak-width bottleneck changes and full weighted verification/packing/ownership costs retain a benefit. Otherwise retain centered/positive references or leave hardware undecided. No FP/T calibration or first-diagnosis capability is inferred.

### EXP-20261024-02 — MEDIUM, conditional migration object gate

First establish whether accepted native/rounded BYTES need independent protection. If exact numerical r3 at destination already does the job, the additional code may be redundant; record that gate instead of automatically adding protection.

Freeze the SAME32-word accepted checkpoint and compare numerical destination verification, protected retained-source compare/reload, and an extra GF256 whole-word code. Migration block sizes B8/16/32 give12/6/3 extra parity words for the object; widths4/8 bytes are separate. This separates numerical group size from outer raw migration grouping. GF256 polynomial0x11d and Cauchy coefficient sets are fixed in the queue. Decode ONE common word coordinate across all byte planes, not independently chosen byte locations.

The finite logical matrix is13,936 word/policy records, separate from1,368 encoded-stream W transfer events and372 N or R path windows each. The transfer proxy forces the SAME channel bit0 high for L1/2/3 consecutive destination-word writes, including cross-block windows; exact sites/persistence are specified BEFORE running. Different path lengths are not iid/common-rate samples. Common payload-mutation controls, parity-target strata, masking and global versus per-block policy are explicit.

Two changed words in one block must reject; >=3 has no general correction-enabled safe-rejection guarantee. Per-block independent correction can restore two words in different blocks but changes the original-object rejection policy; the global comparator allows at most one corrected word over the object. An event counts corrected only if EVERY affected block and final published object are correct. A DUE in one block means event not corrected.

Include source corruption before encode, parity regenerated from suspect destination, coherent valid-codeword changes, after-check damage, disjoint-byte two-word errors and NaN-producing raw-bit change as boundaries. The outer code does not certify prior numerical acceptance or unprotected encode/reference/last transfer. Extra runtime parity/GF/protected state is charged separately from canonical R and any unproved OD-ECC budget.

Gate<=120s CPU/one worker/512MiB/10MiB; separately approved model<=300s/25MiB with same worker/RAM. No native migration simulator or physical-rate claim. Required future root:
30_experiments/2026-10-24_migration_checkpoint/runs/EXP-20261024-02_common_word_gate/<unique-run-id>/

**Decision change:** prefer existing numerical r3 when sufficient; retained-source compare/reload when it is already required/cheaper; outer code only when exact accepted-byte preservation/source release adds useful coverage at justified full cost.

Both jobs preserve genuine source repair versus output correction, independent raw PRE/POST/full post-repair FINAL, neighbor preservation, stale operand/expected-check invalidation, one-write/one-patch budget and same-cell recurrence. R is numerically consumed; repairing it requires fresh affected checks. No numerical/migration alarm alone authorizes canonical W/R writes. Older EXP22/23 remain PROPOSED at their historical r2/other-object scopes; the new baseline does not silently rewrite their results or launch them.

## 6. Evidence limits and possible paper material

Explore reports6,588,778 exact augmented triples over two families; Stress reports11,811 targeted exact decoder checks and reached scalar/bit-predicate controls; Alternatives reports3,288,933 conic triples and a small GF raw-word model. They corroborate their conditional proofs and named profiles; their different denominators are NOT pooled as physical fault trials or native performance.

This synthesis independently checked ONLY G29/G32 conic and centered endpoints, packing and23,010 augmented triples (zero singular triples). It recalculated finite future matrix counts. No repository engine, native PIM/PuM program, Monte Carlo, heavy/long simulation, RTL, server/GPU benchmark, FP8 codec or empirical T/quality study ran. The conic widths/packing are analytical receipts, not measured command/area/latency savings.

The CURRENT-linked completed README remains scoped integer evidence:244,480 primary cell policy records,5,376 recurrence DUE; MAC10,710 initial/19,725 paired outcomes, six supported candidates with reported zero wrong publication/DUE/source writes. It was read, but individual runs/manifests were not rehashed/rerun. Those campaigns do not validate r3 codes/native independence/FP safety/migration. Historical PARTIAL chronology and October21 inventory snapshot remain unchanged.

Potential paper claims/figures **only if validated**:
- A code/format/packing frontier showing17-bit conic peak versus total weighted verification, limb and protected allocation costs. One-bit ideal saving or fewer rows is insufficient for a native low-cost claim.
- An explicit whole-codeword owner diagram plus exact SECDED/pure-erasure rejection proof, with wrapping/shared-checker wrong-valid counterexamples. Established conic/GRS and distance theory are not novelty by themselves.
- A migration event diagram/plot separating per-group correction from whole-event publication, bytes preserved, parity/retained-source/reload/rollback costs and support budgets. Fixed catalogue coverage is not a physical event probability.
- A representation/publication boundary table distinguishing coefficient bits, faulted accumulator/verifier bounds, finite/invalid handling and deferred FP margins. No validated numerical profile or quality claim exists yet.

## 7. Sources and read ledger

Primary-source checks: [Beelen et al., introduction/§2](https://arxiv.org/pdf/1611.04341) provides normal-rational-curve/projective GRS precedent; the concrete signed profiles/widths here are conditional deductions from tonight's reports. [Plank, §2](https://library.eecs.utk.edu/storage/files/ut-cs-05-569.pdf) supplies systematic Cauchy/GF storage-code context. [RFC5510](https://datatracker.ietf.org/doc/html/rfc5510#section-8.4) treats componentwise symbols in a packet-erasure setting with correct received packets; it does not supply the proposed unknown-word SECDED acceptance rule. No source timing/reliability figures or native feature support is imported.

All PIMABFT_GPT repository reads used main. Required context, all three core files, CURRENT, queue handoff rules/status headings, all three current-night reports and the two current linked October23 active notes were read in full where stated. Workflow and CURRENT-linked completed README were read. The active note's earlier PDF/native sources were treated as attributed records, not newly audited reference artifacts. No unlinked history/meetings or full-repository source sweep. Current context v0.12 resolves the stale file-list label without canonical edits.

| Input | Git blob SHA |
|---|---|
|RESEARCH_CONTEXT.md v0.12|dee7cf52550e2028729cf93469b6861b49f1b264|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30|
|00_core/ROADMAP.md|ced269605c77d3ae6440e3e07d46d7b69d7970dc|
|10_workspace/CURRENT.md|9080731550111d87fb7f92009bb9552b2acb64b4|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|30_experiments/QUEUE.md pre-update|85fd91b9874546c0314042f0b33afed881e50a71|
|10_workspace/active/2026-10-23_checksum_precision_partial_verification.md|318347cb790f743335648d810088f3efedc1b269|
|10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md|05e8e5e03f96612c19ab3a92fabfae8ca047f336|
|30_experiments/2026-10-11_single_cell_mac_recovery/README.md|ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|
|2026-10-24_01_explore_r3_faultable_checks_precision.md|10a29c486c60563b8331664b9644c71adff041ed|
|2026-10-24_02_stress_r3_wrapping_and_checker_reuse.md|5c9255a50ee7f06a43c9d9f04edbf2b763861dc0|
|2026-10-24_03_alternatives_conic_width_and_migration_codes.md|9d064e8719975f48bab6ec264c5597ed96d47327|

Only this summary and two append-only PROPOSED queue entries are changed in one expected-head/no-force main commit. The task records the resulting commit and verifies exact two-file readback/diff. Context/core/CURRENT, older reports/results/statuses, scheduler and branches/PRs remain unchanged. Proposed output paths are requirements, not fabricated results.

**Single next-day review item:** review/approve or revise EXP-20261024-01 Stage0's actual coefficient packing, complete checker/limb ownership and checked-verifier receipt to decide whether G29 conic's17-bit peak is a real implementation advantage.
