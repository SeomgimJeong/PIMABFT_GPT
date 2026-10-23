# 2026-10-24 Alternative Search — balanced conic widths and coded migration

- **Date/pass:** 2026-10-24, Asia/Seoul; 03 Alternative Search.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `4c8123eb131e62c727f93e5c1a6a691fb04f49f0`.
- **Required-input coverage:** COMPLETE; context, the complete three-file core inventory, CURRENT, and both current-night predecessors were read.
- **Disposition:** PROPOSED comparisons and conditional deductions; no promotion to CONFIRMED.
- **Competitive alternative found:** **yes, conditionally**. A bounded conic profile achieves exact G29 W8-derived checksum widths 16/16/17 instead of 13/16/21. A separate raw-word migration code addresses accepted-checkpoint byte preservation. Neither is a measured native winner.

## 1. Decision and governing objectives

Advance a **width-balanced r3 construction** as the strongest direct comparator. It changes the width bottleneck without weakening the exact augmented-code requirement. Compare a **raw-word outer migration code** only where exact preservation of accepted native/rounded checkpoint bytes is the actual goal. Retain **shared-checker qualification by extra observations** as a narrower physical-resource comparator; its extra execution and policy restrictions may outweigh its modest storage saving.

These use established coding/redundancy ideas. The concrete integer profiles and PIEC trade-offs are proposals, not claims of new coding theory. No alternative is offered merely to add another candidate.

Actual [RESEARCH_CONTEXT](../../RESEARCH_CONTEXT.md) is **v0.12**, including D23/D24. CURRENT's file-list v0.11 label is stale; its opening objectives agree with the newer context. This pass uses the actual objectives without editing either file:

- PIM: group-local symbol SECDED before reliable permanent-lane diagnosis; then **one independently known erasure corrected and up to two additional unknown symbols rejected**, using the same three logical equations.
- PuM: increase the fraction of completely recovered operation/migration events by controlling group-local data/check support and checkpoint boundaries, while charging storage, bit planes, movement and rollback.
- Three independent logical checks per applicable numerical group; compare stored R widths 13–17 and higher. Physical checker count, stored R bits, result/accumulator bits, syndrome width and FP exponent/mantissa are separate quantities.

One physical MAC-lane defect remains fixed across all participating PUs, the full M×K GEMV, checks and retries. Whole-PU failure is not added. Raw W/R sole-cell damage and same-cell/polarity recurrence after genuine rewrite remain separate from MAC episodes. PuM migration sites/persistence must be specified before a campaign; this objective does not adopt arbitrary selector/control/address faults, broad bursts, compound cell+MAC failures or RowHammer.

Preserve healthy/separately protected x, original-reference provenance, normal control, metadata, verifier and retained-state boundaries. Preserve the initial FP8 direction, checksum correction/retry and **one preselected metadata T**. Exact integer or GF checks below do not select a new numerical policy. FP/T/quality calibration remains user-DEFERRED.

## 2. Baseline and stress findings

[Explore](2026-10-24_01_explore_r3_faultable_checks_precision.md) correctly requires every three columns of H=[C|-I3] to be independent, including faultable checks. The positive moment code(1,i,i²) works over characteristic zero. Naively centered(1,t,t²) fails augmented check-column independence for opposite locators. Its proposed repair is

    h(t) = (1,t,2t²+t+1),  t distinct nonzero integers.

For G29 it needs exact W8-derived R widths 13/16/21; for G32,13/17/21. The two policies are also sound: unique radius-one correction before diagnosis; after independent diagnosis of f, accept **only** s in span(h_f), fill f, and reject any nonzero projected residual. Projected SEC is a different policy and does not retain DED2.

[Stress](2026-10-24_02_stress_r3_wrapping_and_checker_reuse.md) found no inside-premise flaw. It reached three unsafe ports:

1. One sign-bit-stuck accumulator reused for two outputs gives a nonzero exact syndrome whose components all wrap to 0 at 16/32 bits. No trigger occurs.
2. One physical checker executing all three logical checks can corrupt all three. Generic SEC can erase healthy data and pass the same H. If it also produced that data value, a wrong codeword can have zero syndrome before decoding.
3. In a hypothetical FP32 result path, a bit fault changes1.25 to NaN; an any(abs(s)>T) predicate can fail to trigger. This is a supplied-predicate countermodel, not an identified PIEC implementation bug.

The alternatives must therefore preserve checked representation, qualified source/observation provenance and complete physical ownership. A different coefficient family alone repairs none of these ports. Retrying without a trigger, or retrying the same permanently faulty computation, is insufficient.

## 3. Prior work and standards boundary

**Source-backed facts.** [Beelen–Glynn–Høholdt–Kaipa, introduction/§2](https://arxiv.org/pdf/1611.04341) describe GRS matrices through distinct normal-rational-curve points, homogeneous parameters and projective transformations, including an arbitrary-field formulation. This establishes the conic/GRS precedent; it does not give our signed integer placement, stored widths or native costs.

[Plank, §2](https://library.eecs.utk.edu/storage/files/ut-cs-05-569.pdf) describes systematic identity-plus-Cauchy coding over binary extension fields, its invertible-submatrix property, and XOR-based implementation. Those operations are not ordinary integer/FP GEMV, and its storage-erasure setting does not establish a PIEC silent-error decoder or hardware benefit.

[RFC5510 §8.4](https://datatracker.ietf.org/doc/html/rfc5510#section-8.4) specifies componentwise encoding of multi-element symbols. Its packet-erasure model assumes known missing locations and correct received packets. The whole-word unknown-error rejection rule proposed below is our deduction, not a claim supplied by the RFC.

All following algebra, profile choices, policy adaptations and comparisons are PROPOSED deductions. No prior-work performance or fault rate is copied into PIEC.

## 4. Alternative A — a width-balanced systematic conic code

### Construction and complete augmented proof

Work over characteristic zero with exact integer operands and checked arithmetic. Choose distinct reduced positive ratios u/v, with u!=v, and define

    h(u,v) = (u(u-v), v(u-v), uv)^T,
    H = [ C | -I3 ].

Each coefficient is an integer. Let a_i=u_i-v_i and D_ij=u_i*v_j-u_j*v_i. Nonzero u,v,a and distinct ratios give nonzero entries and all three two-row minors:

    a_i*a_j*D_ij,   u_i*u_j*D_ij,   v_i*v_j*D_ij.

Moreover h=A(v²,uv,u²)^T for

    A = [ 0 -1  1
         -1  1  0
          0  1  0 ],   det(A)=-1.

Three-data determinants are, up to sign, the product of the three pairwise D terms. Thus every augmented triple, including one/two check axes, is independent. The three axes are themselves projective conic points at ratios infinity,0,1. This is not the unsafe argument that a row transform plus a newly reset -I automatically preserves old check-symbol distance: the new systematic H is proved directly.

The exact code has distance4. Unique radius-one decoding corrects one unknown data/check symbol and rejects two. With trusted erasure f, **pure erasure fill only** rejects up to two additional errors outside f. A false acceptance would create a dependence on at most three augmented columns. This changes neither the one-symbol correction ceiling nor the three-error miscorrection boundary.

Encode matching R=CW from the healthy original for the selected profile. The old R is not reused under a decoder-only relabeling.

### An explicit G29 profile fitting the selected width range

Take all coprime positive u,v<=7 with u!=v, excluding exactly

    (1,7),(7,1),(2,7),(7,2),(3,7).

There are 29 data columns. The output/profile map must retain their unambiguous association.

| Row | Positive / negative absolute coefficient sums | Exact signed-W8 R range | Bits |
|---|---:|---:|---:|
| u(u-v) | 183 /69 | -32187…32073 | 16 |
| v(u-v) | 81 /155 | -30053…30127 | 16 |
| uv | 457 /0 | -58496…58039 | 17 |

Against tonight's13/16/21 profile, this uses **16/16/17**. It achieves a common 17-bit exact coefficient representation at G29; the predecessor's common-width maxima were construction-specific, not universal lower bounds.

For M=K4096,J=ceil(M/29)=142, both profiles have426 R rows and 4522K useful coefficient terms before limbs. They differ as follows:

| Storage/width measure | Modified centered baseline | Conic G29 |
|---|---:|---:|
| Ideal bits per group/K-column | 50 | 49 |
| Ideal R bytes | 3,635,200 | 3,562,496 |
| Ideal R / W8 | 21.6675% | 21.2341% |
| Independent whole-byte packing | 7B;24.2676% of W | Same |
|16/32-bit coefficient-word packing | 8B;27.7344% | Same |
| Common exact coefficient width | 21 | 17 |

The direct benefit is the **peak-width bottleneck**, not a general storage win. A true bit-plane engine may save four coefficient planes when its actual common path is 17 instead of 21 bits. A common byte-rounded24-bit format or 32-bit format saves nothing at this G. Allocated rows, scratch, copies and commands do not follow from the ideal bit count.

The new code loses the cheap all-ones row: all three observed Cy reductions use general constants. Their maximum absolute coefficient is 42 here, and decoder amplitudes may need exact nonunit-pivot division/divisibility plus all-three-equation checks. Protected coefficient/profile lookup, cross-products, weighted reduction and conversion work must be charged.

For K4096/X8, tight healthy check accumulation needs 35/35/36 bits. A conservative bound allowing every signed 16/16/17 stored-operand pattern is 36/36/37, versus baseline33/36/41. Peak width falls, but the formerly cheap first row widens. Faulted syndrome, projection and candidate products require separate bounds or checked-overflow rejection. These source-corner widths assume exactly the declared signed bit format: a sign-extended24/32-bit physical value exposed as numeric data needs wider bounds; padding/masked bits need an explicit decode/audit contract.

### Larger groups and packing reversals

For G other than 29/32, define a reproducible bounded profile: choose the smallest B with at least G coprime positive u,v<=B,u!=v, order by |h0|+|h1|+h2 then(u+v,u,v), and take G. For G32 use all eligible B7 points except(6,7),(7,6); its row L1 sums are 344/344/436.

| G | Conic R widths | Modified centered widths |
|---:|---|---|
| 4 | 12/12/12 | 10/11/13 |
| 8 | 13/13/13 | 11/13/15 |
| 16 | 15/15/15 | 12/15/18 |
| 29 | 16/16/17, explicit profile | 13/16/21 |
| 32 | 17/17/17, explicit profile | 13/17/21 |
| 64 | 19/19/19 | 14/19/24 |
| 128 | 21/21/21 | 15/21/27 |
| 256 | 23/23/23 | 16/23/30 |

At G32 the ideal total51bits ties, but conic byte packing costs 9B instead of 8B and 16/32-word packing12B instead of 10B. At G128/G256 the ideal totals again tie and independent byte packing ties at 9B;16/32-word conic packing still loses12B versus10B. A hardware interface requiring one common byte-rounded checksum width could instead use 24 rather than 32 bits there. Establish the actual format before ranking.

These are algebraic profiles, not availability of G+3 independent complete owners. Large G does not fit a32-owner device merely because coefficients are narrow. G4 remains a reference, not a cheap adopted design.

### Stress weakness not cured

Included columns h(1,2)=(-1,-2,2) and h(1,4)=(-3,-12,4), each corrupted by E=-2^(w-1), give

    s = E*(-4,-14,6) = (2^(w+1), 7*2^w, -3*2^w).

Exact SECDED rejects this two-error pattern; every component vanishes modulo2^w. Shared three-check ownership also retains Stress's h_i alias. Narrower coefficients therefore do not authorize wrapping, a shared checker or inherited FP/T margins.

## 5. Alternative B — raw-word coding of an accepted migration checkpoint

### Different protected object, with additional redundancy

After numerical acceptance, freeze the actual checkpoint bytes: k=G+3 data and numerical-check result words. Append three **outer runtime parity words**. This preserves an accepted byte object through a subsequent covered migration. It does not establish that the earlier numerical acceptance was correct, replace R*x, or make rounded GEMV linear over GF256.

For equal w-byte words, use the same systematic distance4 code on each byte position:

    H_raw = [ C_raw | I3 ],
    C_raw[a,i] = inverse(x_a XOR y_i) in GF(256),

with all x/y field elements distinct. For example choose x={0,1,2}, y={3,...,k+2}, and a declared field polynomial. The same code applies to every byte plane.

Any three H_raw columns are independent. The vector/whole-word distance is 4: any nonzero word-codeword supported on at most three words would have a nonzero byte plane of weight at most3, contradicting scalar distance4.

The decoder must select **one common word coordinate j across every byte plane**, satisfying s_b=h_j*delta_b for all b, then XOR the error vector into that word and fully recheck. Two word errors cannot be one word from another codeword. With an independently known erasure f, fill only if every byte syndrome is in span(h_f); up to two other word errors cannot pass.

Independent byte correction is a different policy. Errors in word0/byte0 and word1/byte1 can each be corrected by separate byte decoders; the common-word policy rejects two words. That example is a policy expansion, not wrong output. Keep the chosen word-level SECDED/rejection denominator explicit.

### Where it is competitive—and where it is redundant

If the checkpoint is already an exact integer numerical H codeword, checked at the destination with proved nonwrapping arithmetic, existing numerical r3 already corrects one changed coordinate and rejects two. An outer code then adds cost without stronger in-model coverage.

The competitive case is **exact byte identity for an accepted native/rounded checkpoint**, including migration corruption that creates a nonfinite bit pattern or numerical changes below T. A source value accepted by the existing numerical policy is preserved exactly; no second numerical tolerance is introduced. A finite-value/publication policy is still required for the numerical computation itself.

Freeze the source through qualified encode/commit. Never regenerate parity from suspect destination data. Source-copy release is possible only when no other rollback obligation needs it; if the source is already retained, compare against direct comparison/reload instead of claiming copy elimination.

Qualify the actual migration site, persistence and final word footprint. One arbitrary corrupted word, including an outer parity word, is supported. Three words can alias a one-word correction; four coordinated changes can be another codeword. One bus/primitive fault touching many words is not automatically corrected. Shared payload/parity generation corruption can be coherent and invisible. Encoder, retained association and decoder need independence/protection; three numerical R rows supply none of this for free.

### Runtime cost and group limits

For uniform w-byte words, the extra parity is 3w bytes:

| G | Payload words k | Extra parity / payload |
|---:|---:|---:|
| 4 | 7 | 42.86% |
| 8 | 11 | 27.27% |
| 16 | 19 | 15.79% |
| 29 | 32 | 9.38% |
| 32 | 35 | 8.57% |
| 64 | 67 | 4.48% |
| 128 | 131 | 2.29% |

Twelve parity bytes assumes w4. Stored R coefficients are not the migrated result words. In Explore's G32/K4096/X8 example the three check accumulators need 33/36/40 bits. Data32 plus three packed5-byte checks is 143B payload with 15B parity (10.49%);64-bit alignment may instead use 24B parity. Declare padding and validate it on recovery.

Uniform G32/w4 encoding requires 420 constant GF byte multiplications and 408 byte XORs before optimization, plus syndrome/decode/full recheck, state, transport and native primitive costs. No speed or area benefit follows.

Use a conservative RFC-style n=k+3<=255 profile, hence G<=249. This is a chosen profile limit, not a universal GF256 maximum; Cauchy sets can algebraically use 256 coordinates. G256 can use two migration blocks and six parity words. If original-group SECDED is required, a global radius-one gate must allow at most one correction across both blocks; pure erasure may fill only f while other blocks remain syndrome-zero. Independently publishing two corrected blocks changes the original-group policy. Six-word overhead is 6/259=2.32% for uniform words, not three free parity words.

This is an extra migration code layered on the numerical r3 groups. Its parity cannot be charged to unproved OD-ECC/link redundancy capacity. All affected groups must recover before a PuM event counts corrected.

## 6. Alternative C — qualify a shared checker before using its syndrome to correct

This is a physical-resource/recovery comparator, **not** a drop-in implementation of the baseline SECDED protocol.

Reserve31 data owners and one distinct checker owner c among32. The checker computes all three R rows serially. Data producer sets remain disjoint from c; all old data are retained before alternate check work. One globally fixed faulty owner causes either one data error or up to three check-only errors.

Apply the declared finite/overflow validity and numerical trigger, but **never initial generic SEC**. Exact raw detection cannot miss a nonzero error in that restricted family: all-data errors have one nonzero H column; three check-only errors appear directly in the three syndrome components. If the exact syndrome is zero, current data are correct under those premises.

On alarm:

1. Recompute the whole triplet Z_d on another complete owner d!=c, using fresh matched R/x, profile and protected retention.
2. If Z_c=Z_d exactly/bitwise, their common triplet is correct because at least one complete producer is healthy. Agreement does not diagnose both owners.
3. If they differ, the one bad owner lies in{c,d}. Select an actually differing component and recompute it on e outside that pair. Its healthy result identifies which entire triplet is correct. Matching neither endpoint means DUE.
4. Use the qualified triplet and appropriate r3 final policy. Retire the entire c triplet if c is bad; three bad check symbols are not one erasure. A qualified data-owner diagnosis may supply its current one-symbol erasure, with the required independent evidence/validity.

The proof allows arbitrary correlated invocation-dependent bad values, masking and a fixed permanent defect; it assumes no independent retries. It relies on extra observations rather than improved distance. It does not prove general SECDED/DED2 for arbitrary additional corruption **during qualification**. Those promises remain attached to the qualified current codeword and its stated erasure/outside-error budget. Diagnosis here is model-specific evidence, not universal gate-catalogue/permanence characterization.

For a fair cost comparison, retain the modified centered code, not a combination of unrelated profile savings. At G31 use locators -16,…,-1,1,…,15; its widths are 13/16/21, the same as G29. With M=K4096:

| Quantity |29+3 baseline |31+1 qualification |
|---|---:|---:|
| Groups / stored R rows |142 /426 |133 /399 |
| Clean useful terms |4522K |4495K |
| Ideal R bytes |3,635,200 |3,404,800 |
| Whole-byte R bytes |4,071,424 |3,813,376 |
|16/32-word R bytes |4,653,056 |4,358,144 |

R capacity falls 6.34%. Each alarm adds3K useful check terms and at most another K query, so every-group alarm can raise work to 5027K. A single checker serializes all three rows; R/x routing, wide limbs, captures, resets and phases can make latency much worse despite slightly lower clean useful work. FP healthy replicas need matching arithmetic/order/profile; a benign disagreement invalidates the owner inference. Raw equality is not a second numerical tolerance.

A stronger-policy frontier control is 30+2: two checks share c, the third uses q. Its q_max2 lets ordinary exact r3 SECDED reject the double-check error without an initial three-check alias. It needs 137 groups,411 R rows and 4507K clean work—only12K more than 31+1. This may outweigh31+1's small capacity advantage. Neither is a selected recovery mapping.

## 7. Six-axis comparison against tonight's complete-owner r3 baseline

| Axis | A: conic profile | B: coded migration | C: qualified shared checker |
|---|---|---|---|
| Fault coverage | Same exact symbol envelope; no new physical containment | One whole-word migration mutation of an accepted checkpoint; no earlier-compute repair | Global one-data-owner or three-check-only fault family with extra observations |
| Miscorrection / SDC | Same distance4 limits; wrapping/shared checker/nonfinite ports remain | Rejects two word errors; coherent encode/reference damage and >=3 words remain boundaries | Avoids initial shared-checker SEC alias; qualification errors outside its model remain OPEN |
| Retry | Same bounded correction/erasure/replay policy | Can repair one transferred word without rerunning GEMV; rejection needs valid reload/rollback | One triplet replay plus at most one differing-check query; no blind same-owner retry |
| Precision / T | Peak17 at G29, changed row scales; no inherited FP margin | Bit-exact migration; numerical one-T policy unchanged, no FP-linearity claim | Same numerical code/T; replica arithmetic and safe trigger must match |
| Storage / compute | G29 packing ties; ideal1bit saving, lower peak, more general weighted Cy work | Extra3w parity plus GF/state/transport; exact numerical r3 may already suffice |6.34% less R in the example, extra alarm work and serial critical path |
| Complexity | New profile/map, generic checked decoder/divisibility and bounds | Frozen encode/commit, byte representation, common-word decoder and final transfer coverage | Whole-triplet authority, alternate-owner routing, retained data/provenance and retirement |

A is the strongest direct comparison for the selected width study. B is worth testing only for its distinct migration object. C should advance only if real owner constraints make checker sharing attractive enough to pay for its qualification protocol;30+2 is a required control.

## 8. Discriminating work and recovery obligations

**Proposed review artifacts only; no new EXP ID, queue mutation or campaign launch:**

- At G29 compare the two named exact C profiles under identical complete owners, faults and source gates. Count actual bit-plane/word packing, weighted aggregation, coefficient access, limb/reconstruction and decoder width. The conic advances only if a real width bottleneck changes; generic multiplications or packing may erase its advantage.
- For migration compare destination numerical r3, retained-source compare/reload, and the extra outer code on the SAME frozen checkpoint. Include one data/parity-word mutation, two words in disjoint byte planes, known f plus two outside words, corruption before encoding and coherent payload/parity changes. Define physical event strata before claiming corrected-event fractions.
- For shared checking keep one bad lane fixed through initial data, three checks, triplet replay and selected query. Include the Stress zero-product checker alias, a data owner dormant on its check replay, checker masking, mismatched-profile comparisons and the30+2 control. Verify no initial SEC and no injected-label/gold authority.

A minimal future graph/decoder job could use G8 or 29,K2 and fixed small word formats with a 120s/512MiB/10MiB/one-worker stop cap, runtime UNKNOWN. This is a proposal for review, not server/native/GPU execution approval. Native source/transfer graphs, physical precision and deferred FP/T/quality still need separate evidence.

For every option, keep original W→R preparation, independent raw source authority and conservative PRE/POST/full post-repair FINAL validation. Numerical output/check repair does not rewrite W/R. A qualified source repair invalidates old data, expected checks, query authority and copied operands; use fresh affected-E replacement, neighbor-preserving write/readback and the existing bounded one-write/one-patch/recurrence budget. R is numerically consumed, so repairing it requires fresh dependent check work.

Keep finite/invalid-state and checked-overflow semantics explicit before applying the single T. Do not infer correctness from a post-correction H check alone. A corrected group is not a corrected PuM event until every affected group and final publication are correct. Physical independence, packing, timing, area/power, available redundancy and first diagnosis remain OPEN.

## 9. Work actually performed

Only isolated arithmetic/support checks ran in memory. No repository engine, native PIM/PuM command program, device, server/GPU job, FP8 quality/T calibration or benchmark ran.

**Conic:** evaluated 3,288,933 augmented three-column determinants over G={4,8,16,29,32,64,128,256}, using the explicit G29/G32 profiles and bounded sorted family elsewhere. All were nonzero; integer intermediates were checked safe for exact JavaScript integer evaluation. Independently computed signed endpoint ranges and the displayed storage/width values. Recomputed the w16/w32 conic wrapping witness: exact syndromes(131072,458752,-196608) and(8589934592,30064771072,-12884901888), both wrapping to all 0. This corroborates the symbolic proof, not native coverage.

Reproduce the profiles by enumerating coprime pairs as specified, evaluating h, appending the three -I columns, and checking every triple with the usual3×3 determinant. For each coefficient c accumulate min(-128c,127c) and max(-128c,127c), then choose the least signed representable width. These are full-W8 endpoints, not fitted tensor statistics.

**Raw migration scalar model:** G8,k11,n14,w4, GF256 polynomial0x11d, x={0,1,2}, y={3,...,13}. The364 augmented field determinants were nonzero. On one correctly encoded byte checkpoint:

- 56 single-word mutations (four error-vector patterns per coordinate) restored the original.
- 182 two-word mutations were rejected, including disjoint byte planes.
- 14 erasure-only controls were fillable;182 erasure-plus-one and 1,092 erasure-plus-two outside-word controls were rejected.
- A raw bit mutation changed little-endian[0,0,160,63] to[0,0,160,127] (FP32 representation1.25 to a NaN pattern); the raw decoder restored the original bytes without numerical interpretation. This is a bit-encoding control, not FP calibration.

The runtime decoder uses actual byte syndromes and one common coordinate, with per-byte amplitudes; original payload serves evaluation only. Reproduction uses C_ai=inverse_GF(a XOR(i+3)); standard shift/XOR field multiplication with polynomial0x11d; full syndrome/recheck; payload byte(i,b)=(17i+19b+7) mod 256 except word0 above. Singleton error vectors are(1,0,0,0),(0,2,0,0),(3,4,0,0),(255,0,1,128); pair controls use disjoint-byte or dense vectors. These are deterministic logical mutations, not physical error rates, an actual migration engine or a measured corrected-event campaign.

C's qualification proof/cost and positive/negative controls were independently reviewed; no native qualification protocol or physical diagnosis test ran. Historical DONE software evidence stays preserved within CURRENT's original scope; it is not rerun or pooled with these new mathematical checks.

## 10. Source ledger and main handoff

All repository fetches used main. Required sources and the two current-night predecessors were read in full. Optional inputs were CURRENT-linked active notes; older unchanged workflow/group handoffs were reconciled with already read bodies. Hardware accounts in the lane explanation are attributed records; its earlier PDF and external engines were not newly audited. No whole-repository/history/meeting sweep or queue-body scan was used.

| Source | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.12 | dee7cf52550e2028729cf93469b6861b49f1b264 |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30 |
| 00_core/ROADMAP.md | ced269605c77d3ae6440e3e07d46d7b69d7970dc |
| 10_workspace/CURRENT.md | 9080731550111d87fb7f92009bb9552b2acb64b4 |
| 10_workspace/nightly/2026-10-24_01_explore_r3_faultable_checks_precision.md | 10a29c486c60563b8331664b9644c71adff041ed |
| 10_workspace/nightly/2026-10-24_02_stress_r3_wrapping_and_checker_reuse.md | 5c9255a50ee7f06a43c9d9f04edbf2b763861dc0 |
| 10_workspace/active/2026-10-23_checksum_precision_partial_verification.md | 318347cb790f743335648d810088f3efedc1b269 |
| 10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md | 05e8e5e03f96612c19ab3a92fabfae8ca047f336 |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse.md | 73014537aa3810fa233d674dea896055c5752b8c |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |

This pass adds only this report directly to main. Context/core, CURRENT, queue, completed artifacts and schedules remain unchanged. The task records and verifies the resulting commit, sole added report and exact main readback before reporting completion.
