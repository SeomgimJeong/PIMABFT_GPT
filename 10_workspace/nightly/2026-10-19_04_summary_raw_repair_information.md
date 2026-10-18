# Synthesis — raw repair needs original-location information

- **Date:** 2026-10-19, Asia/Seoul; heartbeat 2026-10-18T21:31:06.563Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; read head `2cf27a9e20ddf1fda761d995a9e772269880fe32`.
- **Inputs:** all three complete current-night reports were available and read: [Explore](2026-10-19_01_explore_independent_parity_write_authority.md), [Stress](2026-10-19_02_stress_parity_locator_ambiguity.md), [Alternatives](2026-10-19_03_alternatives_raw_bit_location_and_reference_recovery.md). No missing-predecessor PARTIAL qualification is needed.
- **Status:** conditional analytical synthesis and PROPOSED experiment planning. No native implementation, campaign execution, design adoption or CONFIRMED promotion.

## Decision and most important uncertainty

**Separate storage detection, original-bit localization, and numerical-result validation.** Independent raw parity still blocks a MAC-only fabricated storage warrant under its complete assumptions. It does not make a rounded FP P/Q code uniquely decodable. Tonight's strongest new evidence is an explicit pair of legal original images with the same received image and protected parity, yet different correct repairs.

The next useful comparison is therefore an information-and-cost gate: can a protected indexed raw-bit fingerprint give the storage layer a representation-independent locator at a tolerable complete trusted-path cost, compared with the valid exact P/Q baseline or an actually available original raw source? The metadata arithmetic is small—2–3 allocated reference bytes per illustrated K32 group—but raw observation, independent checking, write authority, protected references and fresh recovery operands remain unestablished native capabilities. Small metadata alone does not establish a cheap implementation.

New [EXP-20261019-01](../../30_experiments/QUEUE.md#exp-20261019-01--original-information-and-raw-bit-repair-gate) is **PROPOSED HIGH**, with static opaque-byte ambiguity gates, bounded exact-integer comparisons and a small separately approved chronology slice. Existing EXP-20261018-01 stays PROPOSED with its exact-integer/full-final-audit contract. A qualification note prevents treating that result as permission for an unproved rounded FP locator. No native FP codec, T/quality calibration, heavy simulation or server job ran.

## What survived the night

| Proposition / assumption | Verdict | Practical consequence |
|---|---|---|
| Independent original-byte parity can deny the first MAC-only wrong write | **Survives conditionally.** Protected reference, complete independent capture/XOR/gate, fresh evidence and unavoidable inhibit are required. | A pristine image gives d0 regardless of the exposed locator's false record. No write means the locator cannot manufacture later storage evidence. |
| Positive parity can establish a healthy exposed locator | **Only under global cell-or-MAC exclusion for the entire transaction**, and only its hardware health. | Mathematical decoder correctness for the actual representation is an additional premise. A later independent MAC inside that transaction is outside this guarantee. |
| Packed INT8/P16/Q16-or24 locator is unique for one manifested physical bit | **Remains credible exact-code deduction.** Exact signatures/ratio, all physical bits, coherent column capture and legal reconstruction remain mandatory. | Do not invalidate completed integer evidence because a different hypothetical FP code has collisions. |
| Raw parity plus a numerically plausible FP candidate and recheck yields safe repair | **Falsified for the named rounded port.** At G16/32/64 two one-bit histories share received bytes and p0. | A nominal UNIQUE record is wrong there; abstain or supply extra original information. Readback and even parity after a write cannot resolve identity. |
| Exact numerical widening preserves raw parity | **Falsified.** FP8 byte0x00→0x02 is one bit, while its exact FP32 value0→0x3b800000 changes six bits. | A healthy XOR after conversion may miss the stored bit. Original-format raw access is necessary, not merely exact numeric values. |
| Repetition or higher precision of a healthy computation on the same received state resolves ambiguity | **False as an information claim.** The two histories supply identical state to such probes. | An original expected response would itself be the additional reference; it cannot be supplied for free. |
| Two logical check bits or known direction are enough for a universal repair locator | **Falsified by the G16 W3/W4 construction.** Sector parity and modulo-four count can both be identical. | They are useful filters/negative controls, not additional ranked general solutions. |
| Ordered validation and selective replacement remain sound | **Survive their complete persistence, no-erasure, dependency and freshness premises.** | Storage repair erases old evidence; reset with an old dirty operand buffer remains ineligible. Final FULL scan is the default; known-cell WATCH remains separately proposed. |

The primary fault remains one raw W/R cell, after correct encoding, persisting until genuine repair; recurrence is the same cell and polarity after correct rewrite/renewed exposure. MAC faults are separate episodes. No simultaneous cell+MAC, arbitrary control/selector, burst, RowHammer or permanent stuck-storage coverage is introduced. Shared x, scale/metadata, verifier/control and declared retained state remain healthy/protected boundaries whose realization is OPEN.

## The decisive ambiguity, with exact limits

Consider the explicitly hypothetical K1 code with E4M3FN weights and FP32 references:
P=RN32(sum W_i), Q=RN32(sum iW_i), exact sums followed by one nearest-even rounding. Let t=2^-9. Original M_t has W1=t and all other rows448; M_0 has W1=0 and the same other rows. These formats and canonical functions are fixtures, not a selected PIEC encoding.

| G | P_t / P_0 raw words | Identical Q raw word | Distance between originals | Same p0? |
|---:|---|---|---:|---|
| 16 | 45d20004 /45d20000 | 476c4000 | 2 bits | yes |
| 32 | 46590002 /46590000 | 48669000 | 2 bits | yes |
| 64 | 46dc8001 /46dc8000 | 49636400 | 2 bits | yes |

Received Z has W1=0, P=P_t and Q=Q_0. It can result from either M_t's W bit clearing or M_0's P bit setting. Both allowed sole-cell histories give odd parity and identical resident state plus p0. A naive numerical P-axis repair converts Z to M_0. Under the W-history it changes healthy R, leaves W wrong, restores parity and passes rounded-code revalidation. With x1 the exact row result remains0 instead of t. This is one physical initiating fault followed by algorithmic damage; it is no task-quality or measured failure-rate claim.

The same family is nonmonotone across G: G4/8 originals differ by3 bits and different p0; at G128/256 P/Q are identical but the originals' p0 differ. Do not transplant the three equal-parity ambiguity cases to all larger groups. At the two largest groups an odd signal with numerically CLEAN code must still abstain under the old locator contract.

A second G16 construction defeats direction/sector filters: all rows448 except originals A:(W3=t,W4=0) and B:(W3=0,W4=t). Both have P raw45c40004 and Q raw4761c002, equal W/R sector parity and equal raw ones count modulo4. The same received W3=W4=0 is a single1→0 event from either original. Two different single-fault histories are enough; there is no simultaneous two-cell injection.

ONNX documents the relevant finite E4M3FN encodings; NVIDIA explains rounding/order behavior. The distances and identical-information arguments are deductions here, not claims attributed to those documents or native codec results. [ONNX float8 definition](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2), [NVIDIA floating-point guide, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html).

## Three ranked candidate directions

Ranking is next-review value, not adoption or execution priority inherited by every historical proposal.

1. **Protected indexed raw fingerprint for storage repair, retaining separate numerical checksum/MAC protection.** Freeze p0=parity(M0) and sigma0=XOR of one-based labels of set original raw W/R bits. A complete independent scan gives d and s. Under the declared sole-bit model, a manifested bit c yields(d,s)=(1,c); reverse that physical bit. The decoder need not interpret FP8/FP32, numerical deltas or rounded code validity. It distinguishes the Stress histories through different sigma0 values. Cost: a larger trusted binary checker/reference than one parity bit, full raw reads, index state and actual target-word reread/write/readback. Reference protection and native support remain OPEN. This is most informative where a numerical locator must abstain.
2. **Independent parity plus an actually qualified numerical locator, with TW/PE/PL/DA authority baselines.** The existing exact integer instance survives and may be cheaper if a trusted wide controller already exists. PE shares capture and pays wide work on every scan; PL saves clean wide work but rereads the whole group on an odd branch. DA doubles complete audit work/internal delivery and may DUE on mismatch. Duplication cannot repair the information defect of an otherwise healthy rounded code. FP ambiguity/unsupported cases must end DUE; no representative substitution or T adjustment can supply missing identity.
3. **Independent detector plus original raw-word/column comparison, conditional on a real authoritative backing source.** A numerical candidate proposes an address only. Original/resident equality gives no write; a genuine uniquely qualified one-bit raw difference supplies authority. Wrong/incomplete hints cost queries/DUE instead of misrepair. It can be attractive if a protected original model image already exists. No such exact raw source/transport is established here; without it this is unavailable, not an implicit gold oracle. Preserve source storage, framing, minimum transaction units, resident reads and latency in the ledger.

Sector parity/modulo-four count remain filters/controls within these comparisons. Extra timing probes, unchanged-state repeats, arbitrary selector guards and a mandatory whole-W snapshot are not additional ranked directions.

The binary construction is established coding theory. Hamming's original paper develops position checking numbers and an added parity distinction; the protected-reference arrangement here needs its own cost and fault account. It is not a new code, a complete unprotected-metadata SECDED implementation, or automatic reinstatement of conventional OD-ECC as PIEC's primary mechanism. [Hamming1950, §§3–4](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf).

## Group-size guarantee and cost frontier

For an image of L bytes, n=8L raw W/R bits and labels1..n, set m=ceil(log2(n+1)). The proposed protected fields have m+1 logical bits; allocated payload is ceil((m+1)/8) bytes/group. With protected references:
- d0/s0 is clean for the zero/single-bit storage slice;
- d1 with1<=s<=n identifies the sole changed bit;
- all other combinations abstain.
Every distinct two-raw-data-bit change has d0 and nonzero label XOR and is rejected by this structural decoder. This is an algebraic boundary, not expansion of the primary fault campaign. Three bits1/2/4 can mimic bit7; flipping7 then gives a wrong zero fingerprint. References are outside the protected-image fault target; their physical protection is not proved by calling them metadata.

At K32, integer image L_i=(G+B_R)K with B_R4 through G16 and5 thereafter. A separate hypothetical W8/two-R32 byte layout has L_f=(G+8)K; that layout table does not validate its rounded code.

| G | L_i / L_f bytes | Integer / hypothetical FP reference bits | Allocated reference bytes | Integer R+reference bytes | Indexed eager / lazy late FULL raw bytes |
|---:|---:|---:|---:|---:|---:|
| 4 | 256 /384 | 13 /13 | 2 | 130 | 768 /1024 |
| 8 | 384 /512 | 13 /14 | 2 | 130 | 1152 /1536 |
| 16 | 640 /768 | 14 /14 | 2 | 130 | 1920 /2560 |
| 32 | 1184 /1280 | 15 /15 | 2 | 162 | 3552 /4736 |
| 64 | 2208 /2304 | 16 /16 | 2 | 162 | 6624 /8832 |
| 128 | 4256 /4352 | 17 /17 | 3 | 163 | 12768 /17024 |
| 256 | 8352 /8448 | 18 /18 | 3 | 163 | 25056 /33408 |

Compared with current allocated parity, indexed references add1 byte through G64 and2 bytes at G128/256. At G256 the integer R+indexed reference is163B versus161B with parity, about1.98975% versus1.96533% of8192 W bytes. Hypothetical R32 totals259B versus257B. Those are payload components, not all reliability overhead or accessible OD-ECC capacity.

All unknown-location bits still need observation. A simple indexed checker visits n bits and XORs an m-bit label for each set bit; an optimized implementation needs an independently qualified equivalent. Do not compare those operations with P/Q contributions as if they were equal cycles. G256/K32 has66816 integer raw bits to visit per indexed scan versus16384 mathematical P/Q terms; this is a work ledger, not a speed ranking.

Eager indexed audit uses the original2L clean/3L late-FULL array-read terms and replaces storage-localization work. Lazy indexed uses parity-only clean scans, then one full fresh indexed scan on odd evidence:4L late-FULL. Both need a located captured word or an explicitly charged target reread; no hidden full-image buffer. Common local column/neighbor/write/readback and metadata traffic are additional. The optional WATCH modifier, if separately qualified, gives eager2L+b/lazy3L+b; it does not remove the locator reread or become the default here.

Original-source recovery of the named ambiguity needs1B original payload on the W branch or up to5B over W/P hints on the P branch. At16B minimum units two calls can cost32B before framing/local reads. Full source column payload isG+8 bytes (24/40/72B at G16/32/64); full source group at G256 is8448B, plus source protection. A full reload is a different multiword-write protocol and does not inherit the one-word repair budget.

MAC-result protection is unchanged by any storage locator. Exact H=[C|-I] rank conditions must apply to complete physical data/checksum footprints, not one-symbol assumptions for a reused lane. Four reused owners can affect q=G/4 data rows; r2 is not generic whole-lane correction. A distributed low-r mapping needs enough independent complete domains; sparse stripes trade roughly half-W checksum payload for fewer owners under prior qualified exact comparisons. D2's matching remaps can require2GK clean products, actual raw alternatives/transfers/copies and legal recovery granularity. None of these native choices was established tonight.

The fair post-cell F1 comparator gets the SAME positive evidence and healthy-arithmetic premise as S1/S4: at G256,K32,E4, recovery products are32768/128/512, with audits and retained state still charged. R-only D2 dependency is zero for a dependency-aware full baseline too. Output retention alone is4096B for selected E4 raw32 rows, x128B plus alternatives/metadata/protection. Neither small reference size nor zero sampled SDC selects G. G4's withdrawn cheap-design recommendation remains withdrawn; physical array redundancy stays OPEN and is not packet metadata/Link ECC.

## Highest-information next validation

EXP-20261019-01 is specified fully in the queue. It is a bounded raw-byte/reference and exact-integer proposal, not a deferred FP campaign:

1. **Information gate:** freeze literal byte images for the equal-observation histories. Parity-only cannot uniquely repair both; sector/mod4 must abstain on W3/W4; indexed references must differ and locate the proper bit. An original-source comparison is credited only when explicitly supplying/charging different original bytes; its real integration is OPEN/unavailable pending evidence.
2. **Exact static comparison:** all seven G at K1 with five correctly encoded integer fixtures (zero, high magnitude, deterministic pattern and seeds20261019/20). Expose every physical W/P/Q bit in each fixed logical direction once. Planned43200 exposures (21600 manifested/21600 inactive), paired over PE, indexed-eager and indexed-lazy =129600 policy records. No rate interpretation.
3. **Small optional chronology comparison:** G16/64/256,K32,E1/E4, three W/P/Q sites and four original cuts, fixed directions, PE/indexed eager/lazy and S1/F1. Preserve the one-write/one-patch budget, all-E freshness, original numerical gates and default FULL final scan. Same-site recurrence is a separately enumerated bounded matrix; no full MAC campaign or FP codec.
4. **Native feasibility ledger:** actual original-format path, reference protection, independent index/XOR/gate, read/write unit and fresh operand evidence. If absent, mark OPEN; do not manufacture a native result.

Success means zero supported unauthorized write/misrepair/wrong release, exact original raw restoration or bounded DUE, correct inactive/latent classifications, no MAC-only storage write, and exact accounting of every actual scan/target reread/work/state. A supported failure stops further execution and preserves its trace. Target<=600s CPU execution, <2GiB aggregate RAM, <100MiB compact outputs, <=4 workers after explicit daytime approval; implementation/runtime unknown.

Decision changes: retain the numerical locator where it is qualified and cheaper; prefer indexed storage repair for further study only if its larger independent trusted path and protected references are feasible and total cost compensates for numerical ambiguity/DUE. Prefer source comparison only if a real authoritative raw source exists and its total traffic/availability is competitive. Otherwise abstain rather than invent a repair. No result automatically selects FP8 code/T/quality, storage budget, hardware performance or canonical claims.

## Evidence, actual checks and possible paper output

The completed campaign README was fetched again unchanged. It reports244480 main primary cell policy records, zero wrong publication/misrepair and5376 recurrence DUEs; the separate Stage0/K32 MAC pilot has10710 initial executions/19725 paired outcomes, six supported candidates with zero reported wrong publication/DUE/storage writes. It does not validate tonight's mechanisms. Earlier reviewed provenance includes dirty/untracked execution sources and hashes; no rerun or independent rehash occurred. [Completed README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

This synthesis performed only isolated scalar checks: seven t/448 RN32/raw-word families, their parity/index fingerprints, the literal G16 W3/W4 filter collision, the six-bit widening popcount, triple1/2/4→7 alias, seven metadata/traffic rows and planned-denominator arithmetic. No random fixture or experiment engine ran. At G16/32/64 the received indexed syndromes were1 for the W history and131/258/513 for the P history in the K1 W-then-little-endian-P/Q layout. W3/W4 raw labels17/25 had equal parity/mod4 but indexed references153/145. These are small mathematical receipts, not campaign successes, fault rates or pooled predecessor denominators.

**Only if validated**, potential paper material includes a model-qualified storage-location/output-verification separation, a table of ambiguous numerical repairs versus exact raw restoration/DUE, and a G/reference-bit/read-work/recovery-cost frontier with real protected-path evidence. Known Hamming-style indexing, parity, modular counts and refetch are not novelty claims. Native FP8 safe correction, quality, full-lane universality, cadence, speed/energy/area and novelty need additional evidence. Numerical static-T calibration remains user-DEFERRED; exact structural predicates are not a second task tolerance.

## Read/write provenance

Required RESEARCH_CONTEXT, all three enumerated core files, CURRENT and queue rules were fetched from main. Required unchanged bodies/old queue text were reconciled against their previous full reads by exact blob identity. The group priority was the first additional linked research handoff read. All current-night reports were read in full; other fresh reads were CURRENT-linked workflow and completed README only. No unlinked old report body, source tree sweep, meeting survey or unrelated reference traversal occurred. External source checks used the original coding paper and official format/rounding documents cited above.

| Input | Main blob |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| Group-priority note | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| QUEUE.md before amendment | 02bdb7f6e773670aef2d9ff5d9d5db9022b2ca8d |
| October19 Explore | 8ff732d220119b2502c6e094bffdee403e83457e |
| October19 Stress | 56e7151da47678410b1240ee0f12c41ce8ff5624 |
| October19 Alternatives | 77c97aaa7436f0dae00b89850c511f35d6ac8d42 |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |

Only this dated summary and QUEUE.md are written in one expected-head/no-force direct-main commit. Context/core/CURRENT and prior results are untouched. The task verifies the resulting commit, two-file scope and exact main readback; no future commit is invented in this precommit artifact.

**Single next-day review item:** assess whether a costed independent raw-bit checker plus2–3 protected reference bytes/group is feasible enough to compare with the qualified numerical locator, while keeping numerical MAC protection separate.
