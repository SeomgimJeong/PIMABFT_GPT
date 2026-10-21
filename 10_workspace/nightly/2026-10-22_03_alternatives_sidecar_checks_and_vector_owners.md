# 2026-10-22 Alternative Search — sidecar checks and vector owners

- **Pass:** 03 Alternative Search; research date 2026-10-22, Asia/Seoul.
- **Input status:** COMPLETE. Both current-night predecessors were present and read from main.
- **Disposition:** PROPOSED alternatives and analytical deductions; no promotion to CONFIRMED.
- **Read snapshot:** main at `0e46ff164fbdfdbcbfaef0a08180a4265f5ef044`.
- **Competitive alternative found:** **yes, conditionally**. A narrow PuM data path with protected sidecar checks changes precision, allocation and the trusted boundary; a two-component vector code changes independent-owner requirements. Neither is a measured hardware winner.

## 1. Decision and governing scope

The useful alternatives change where reliability is paid for. **A** moves wide checksum arithmetic out of the exposed PuM computation, allowing actual W8 storage and an 8-bit PuM coefficient path. **B** spends four scalar checks and two execution phases to protect one owner that computes a specified pair of values, reducing required complete owners from G+2 to G/2+2. **C**, complemented stage checking with checkpoint replay, is a restricted detector worth testing against the new operation-level proxy; it is not a replacement for arbitrary owner-error correction.

This follows the Oct21 daytime handoff: analyze storage, copies, initialization, MAJ/NOT, carry/arithmetic, combining, transfer, checking, diagnosis and recovery separately, then derive the final error footprint and cost. It does not select PuM as the project architecture or silently add every primitive failure to the native fault catalogue.

The governing initial storage target remains one raw W/R cell/bit fault after correct encoding, including a distinct same-cell/same-polarity recurrence after a genuine correct rewrite. This is not permanent stuck storage. Shared x, encoding/reference metadata, retained state, verdict logic and mapping/control need healthy or separately protected boundaries. The desired MAC-lane protection remains a goal, not an established universal guarantee. Persistent computational forced-return faults below are explicitly **PROPOSED operation-level extensions**, separate from raw-cell faults. No RowHammer, arbitrary selector/address/control fault, broad burst, joint storage-plus-MAC event or multi-initiating-fault expansion is made.

Retain the FP8 research direction, checksum correction/retry, and one generous preselected metadata T. The exact integer construction here supplies no FP8 rounding, quality or threshold result. No runtime-statistics T, representative-input calibration, compulsory dual-T policy or GPU campaign is proposed. OD-ECC replacement/redundancy reuse remains unestablished; no free ECC, link or packet capacity is assumed.

## 2. What tonight's candidate actually guarantees

[Explore](2026-10-22_01_explore_pum_column_fault_footprint.md) maps G data outputs and P/Q checks into G+2 complete vertical computational owners. Canonical P=sum W and Q=sum iW are encoded from healthy original W. For the analytical signed W8/X4, K2 tile, uniform resident coefficient width B is 16 through G16 and 24 from G32. All physical bits of this proposed sign-extended image, including extension bits, are exposed; this is not unchanged W8 storage.

A safe full-raw coefficient-dot width is A=B+4+ceil(log2 K):21 or 29 at K2. The proposed serial schedule occupies KB resident source rows plus B working coefficient rows, 3A accumulator/term/next rows, four x-bit rows, two constants and unresolved destructive scratch q. Its ledger is **117+q16** or **165+q24** rows. The literal unoptimized full-adder schedule costs 4K(B+3A) MAJ and 9KA NOT nodes:632/378 or 888/522 at K2. These are row-vector logic nodes, not compiled native command counts; copies, initialization, preservation and transfers remain additional.

With syndrome H=[C|-I2], data columns are (1,i), check columns (-1,0),(0,-1). Exact singleton correction is justified only when one complete fault owner has final footprint contained in one augmented coordinate and all competing H columns are independent. The footprint includes every reuse, copy, carry, result buffer and transfer over the entire codeword lifetime. Known erasures require full rank of their current missing-coordinate columns. Unknown owner alternatives require full rank of every pairwise union of allowed footprints.

[Stress](2026-10-22_02_stress_shared_check_owner_erasure.md) did not refute those conditional rank/containment statements. It refuted convenient substitutions for their premises:

- With pristine W/R, a single computational owner forcing accumulator bit0 low after reset and each term update can corrupt both P and Q. For G4,K2,x=(1,0), only W1=(1,0) nonzero, received tuple (1,0,0,0;0,0) has syndrome (1,1). Generic singleton SEC deletes healthy y1 and passes the same checks. This particular misrepair requires a detection trigger; the report's exact case uses T0.
- Reusing the same bad owner for y1,P,Q returns an all-zero wrong codeword with zero residual. No numerical T triggers that event. Clean source audits do not detect a computation-only fault.
- Remembering an old logical erasure mask after an ordinary legitimate remap can restore a different valid codeword. Stress's old footprint {1,3} and current footprint {2} produce the same syndrome in its explicit construction. Range, integrality and all existing parity checks do not authenticate a stale mapping.

These are one initiating computational fault causing several logical errors, not multiple independent faults. Their location/persistence is an extension under investigation, not evidence that the original raw-cell model was false.

## 3. Literature facts and standards boundary

The following are source-backed facts; the designs and quantitative ledgers in Sections4–6 are our proposals/deductions.

| Primary source | Relevant fact | What does not follow |
|---|---|---|
| [SIMDRAM, ASPLOS2021, §§4,5.1,5.6](https://arxiv.org/html/2105.12839v1) | CPU/PuM instruction coexistence and vertical/horizontal object conversion are described. A vertical object access fetches the relevant multi-cache-line object slice. Its discussion supports integer/fixed-point computation and lacks a free horizontal bitline shuffle/reduction. | Compact useful bytes are not physical transfer bytes; a host sidecar or pair mapping still needs allocation and conversion. No FP8 or physical isolation proof follows. |
| [Ambit, §§3–5](https://arxiv.org/html/1905.09822v3) | Triple-row activation overwrites the participating source cells, motivating preservation/scratch. Ordinary ECC cannot simply be applied unchanged to in-DRAM Boolean transformations. | Neither nondestructive copies nor an inherited ECC wrapper are free. |
| [Schmidt–Sidorenko–Bossert, interleaved RS decoding, introduction](https://arxiv.org/pdf/cs/0610074) | Interleaving treats errors at corresponding positions of several component codewords as column errors. | The paper does not establish this PuM owner's physical footprint, our integer arithmetic implementation or an FP guarantee. No collaborative decoding performance is imported. |
| [RFC5510 §8.4](https://www.rfc-editor.org/rfc/rfc5510.html#section-8.4) | The Reed–Solomon FEC specification encodes vector-sized symbols componentwise. Its erasure decoding assumes known erased locations and uncorrupted received packets. | Unknown computation errors or stale support do not become valid erasures. This is a standards comparison, not a native PuM implementation. |
| [Count2Multiply, HPCA2026, §VII and Fig.11](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf) | Its checking/restart mechanism assumes on-die ECC error reporting and discusses data-dependent silent intermediate errors and errors spanning checking work. | Repeated checking under that model does not cover an arbitrary persistent shared owner. Its ECC interface and performance are not adopted here. |
| [Barge and Mary, 2024, RECO](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0316012) | Recomputing with complemented operands/self-dual checking has prior art. | Its cryptographic fault coverage and overhead do not transfer to this MAJ/NOT program. |
| [PuDGhost, ISCA2026, §§5–7](https://arxiv.org/pdf/2606.19119) | Measurements include nonactivated-row/concurrent-column interference on tested DDR4 devices; the explanatory model is qualified. | A logical column is not a demonstrated independent fault domain. No LPDDR6 rate, containment radius or expanded target fault scope follows. |

## 4. Alternative A — compact W PuM with protected sidecar P/Q

### Construction and coverage

Keep actual compact W8 in PuM. Store canonical compact P16 and Q16-or 24 separately, and compute z=R*x in a protected sidecar/host path. R remains exposed raw stored data; its conversion, arithmetic, accumulation and return become part of the healthy/protected computation boundary. The existing verifier already needs such a boundary; this alternative enlarges its work and must state that cost and assumption.

Never compute z=C times received y, which reproduces a potentially damaged answer. Never regenerate canonical R from unverified W.

Under the declared mutually exclusive initiating models:

1. A sole W bit can affect its one data result.
2. A sole R bit can affect its one sidecar check result.
3. A complete confined PuM computational owner can affect its one assigned data result.

Thus the existing exact r2 singleton argument still applies, but only after proving the complete data path, including copying and return, remains confined. Cross-column interference or a shared damaged data formatter can still cause unsupported multi-coordinate errors.

Moving P/Q removes their **exposed PuM** shared-accumulator witness. It does not manufacture hardware independence. If sidecar arithmetic is included in the exposed computational-fault catalogue, Stress's shared P/Q witness returns unchanged. A label saying “host” is insufficient; the entire check path must be explicitly healthy/protected. This is a material fault-placement trade-off, not universal MAC coverage.

### Analytical cost, not native measurement

For K2, B8 data coefficients require A13, because W=-128 and x=-8 twice can produce +2048, outside signed 12. The PuM ledger becomes 16 source rows +8 working coefficient +39 accumulator/term/next +4 x +2 constant = **69+q8 rows**; literal nodes become **376 MAJ/234 NOT**. Distinct q8/q16/q24 allocations cannot be assumed equal or cancelled.

The sidecar adds **2K wide MACs** (four at K2), R/x delivery, synchronization, conversion and state. Full raw R24×X4 dots require A29 at K2 and A33 at K32; signed 64 is a sufficient illustrative host container for those cases. Verifier syndrome arithmetic also needs width for the full residual/error range.

| G | Baseline owners / B | Baseline uniform useful W/R bytes | A compact total W/R bytes | A separate R bytes |
|---:|---:|---:|---:|---:|
| 4 | 6 /16 | 24 | 16 | 8 |
| 8 | 10 /16 | 40 | 24 | 8 |
| 16 | 18 /16 | 72 | 40 | 8 |
| 32 | 34 /24 | 204 | 74 | 10 |
| 64 | 66 /24 | 396 | 138 | 10 |
| 128 | 130 /24 | 780 | 266 | 10 |
| 256 | 258 /24 | 1,548 | 522 | 10 |

K2 useful source bytes are shown, not allocated row capacity. Baseline is KB(G+2)/8. At G256, A's PuM W payload is 512B, with an additional separately allocated10B R payload. If R is in ordinary memory with S bits per physical row, its capacity alone needs at least ceil(8 times R-bytes/S) rows before allocation granules; host memory must likewise be charged. Logical10B delivery does not imply a10B physical read.

Physical PuM row reduction requires removing the wide R planes from that tile. Empty extension positions beside resident wide R do not reclaim those rows. A returns G PuM result words:1,024B rather than1,032B in INT32 containers at G256. Total retained augmented state still has G+2 words including sidecar checks.

| Comparison axis | A versus the complete-singleton PuM baseline |
|---|---|
| Fault coverage | Retains raw W/R singleton coverage conditionally; uses G exposed complete PuM data paths and a protected check path rather than G+2 exposed PuM paths. |
| Miscorrection/SDC | Avoids shared PuM P/Q corruption under that boundary. Existing multi-data-output ambiguity remains; sidecar exposure reinstates the witness. |
| Retry | Same one-repair/bounded-retry policy. R repair requires fresh z computation for every affected E; the earlier zero-R-replay shortcut does not apply to numerically consumed R. Persistent computation faults need an actually healthy route or DUE. |
| Precision/T | B8 narrows PuM working arithmetic; wider R arithmetic moves to the sidecar. Exact proof only; mixed-precision FP8 agreement and one-T behavior remain OPEN. |
| Storage/compute | 69+q8 versus 117+q16/165+q24 PuM rows analytically, plus separate R allocation, 2K sidecar MACs and transport. Different physical fault targets forbid pooled denominators or a failure-rate inference from bytes. |
| Implementation complexity | Simpler PuM width path; larger trusted computation boundary, separate layout and synchronized delivery/retention. Native transfer and protection interfaces remain OPEN. |

**Why competitive:** unlike merely changing checksum coefficients, A can remove the cause of uniform W widening while preventing check-owner reuse inside PuM. It should lose if trusted check arithmetic or physical movement costs dominate, or if protecting that path is unavailable.

## 5. Alternative B — two-component vector P/Q with complete pair owners

### Construction and exact guarantee

Let N=G/2 and pair data as u_g=(y_(2g-1),y_(2g)), for g=1..N. Encode componentwise P=sum u_g and Q=sum g*u_g from healthy original W. There are four scalar R rows: P0,P1,Q0,Q1.

One complete owner computes both components of a single u_g in two phases. A separate owner computes P0/P1; another computes Q0/Q1. This gives **G/2+2 owners and G+4 scalar coordinates**. Sharing is within the designated vector; arbitrary pairs are not permitted.

The four-scalar parity-check blocks are:

- H_g = vertical stack [I2; g I2].
- H_P = [-I2; 0].
- H_Q = [0; -I2].

Each block has rank2 over the rationals. Every two-owner union has rank4: data/data determinant (g-h)^2; data/P determinant g^2; data/Q and P/Q determinants are units up to sign. Consequently one arbitrary nonzero error in an allowed owner is detectable, and two alternative single-owner histories cannot produce the same syndrome. This is our exact-integer deduction, not a claim of a new coding theorem.

For residual vectors sP=sum received u - received P and sQ=sum g*received u - received Q:

- sP nonzero and sQ=g*sP for one legal g identifies data owner g. Every nonzero component must agree on the same g.
- sP nonzero, sQ=0 identifies P; its error is -sP.
- sP=0, sQ nonzero identifies Q; its error is -sQ.
- Both zero means no error only within the qualified one-owner family. Inconsistent/nonintegral or nonunique explanations are DUE.

Retain the received tuple, subtract the unique allowed error, and validate all four equations and numerical/range conditions. Decoding/verification must use sufficiently wide exact arithmetic. This is not a scalar MDS code or correction of arbitrary two scalar errors: three first-component data columns already have a kernel proportional to (1,-2,1). Its relevant distance is between allowed **owner blocks**.

A trustworthy known current owner is a rank2 erasure. Two known complete owner blocks also have rank4 when all remaining coordinates are healthy, but trustworthy localization is additional information; this is not initial two-error identification. Two unknown owner errors can imitate a third and miscorrect. Keeping all four checks yields no automatic R storage saving. Removing checks would require a separate first-diagnosis and redundancy argument.

### Allocation and compute trade-off

For signed W8/X4, K2 and the same byte-rounded uniform preparation rule:

| G | B complete owners | Tight P/Q coefficient bits | Uniform B/A | Compact W/R bytes | Uniform useful source bytes | Rows before q/retention |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 9/10 | 16/21 | 24 | 32 | 149 |
| 8 | 6 | 10/12 | 16/21 | 32 | 48 | 149 |
| 16 | 10 | 11/14 | 16/21 | 48 | 80 | 149 |
| 32 | 18 | 12/16 | 16/21 | 80 | 144 | 149 |
| 64 | 34 | 13/18 | 24/29 | 148 | 408 | 213 |
| 128 | 66 | 14/20 | 24/29 | 276 | 792 | 213 |
| 256 | 130 | 15/22 | 24/29 | 532 | 1,560 | 213 |

The two P coefficients each use16-bit storage; Q coefficients are16-bit through G32 and 24-bit from G64. Uniform useful source volume is KB(G+4)/8, but **resident source depth is 2KB rows**,64 or 96 at K2. Reusing the work window gives 2KB+B+3A+6+q =149+q or 213+q rows. Read phase1 out into protected tentative retention and charge its transfer, or add A in-array retained rows. Destructive preservation remains additional.

Two phases cost1,264 MAJ/756 NOT nodes at B16/A21, or 1,776/1,044 at B24/A29, excluding copies and control. At G32, B16 avoids baseline B24, but source depth remains64 versus 48 and serial node work exceeds baseline888/522. No timing win follows from the width alone. G256 INT32 augmented transfer is 1,040B versus 1,032B. Useful source bytes there increase1,548→1,560; compact W/R increases522→532.

Fewer useful owner columns are not half the physical memory. With fixed full-width DRAM rows, depth can increase while unused columns remain allocated. B becomes attractive only if demonstrated owner capacity, packing or an allocation threshold offsets additional depth/phases. No free horizontal move is supplied.

| Comparison axis | B versus the complete-singleton r2 baseline |
|---|---|
| Fault coverage | Corrects arbitrary corruption of one specified two-coordinate owner; required complete owners fall from G+2 to G/2+2. The entire two-phase footprint must remain within that block. |
| Miscorrection/SDC | Pair-union rank removes ambiguity inside this family, including a P0/P1 owner failure. Cross-block reuse can still miscorrect and pass all four checks. |
| Retry | Supported output errors can be corrected in retained state; source repair and recurrence retain their separate policy. Unsupported/persistent computation failures require qualified rerouting or bounded DUE. |
| Precision/T | Coefficient growth depends on N, with four scalar checks. The guarantee is exact integer only; FP8 residual geometry, correction and one-T behavior need separate study. |
| Storage/compute | Approximately halves complete-owner demand; adds two scalar R rows, doubled source depth and two phases. Physical savings remain conditional on allocation. |
| Implementation complexity | Requires two-component ownership, retained first-phase results and a current full footprint map; coefficient degree stays linear. It cannot be substituted into an arbitrary existing pair schedule. |

### Discriminating positive and negative controls

These are analytical witnesses using Stress's proposed bit0-low-after-every-update proxy and pristine sources, not newly measured device events.

**Within-family positive:** G4,K2,x=(1,0), u1=(1,1),u2=0,P=Q=(1,1). A single bad owner for P0/P1 returns P=(0,0), yielding sP=(1,1),sQ=0. B restores P without deleting healthy data.

**Same code, outside-family negative:** u1=(1,0),u2=0,P=Q=(1,0). One bad owner reused for P0 and Q0 returns both0. Now sP=sQ=(1,0) imitates data owner1. Deleting healthy u1 produces a wrong zero-syndrome tuple. Four checks alone do not fix arbitrary shared check ownership.

**Mapping boundary:** for a nonzero error confined to one current designed block, remapping whole designated blocks does not reproduce Stress's old wrong-valid single-block erasure-mask witness: a different single-block mask is inconsistent under all four checks, by pair-union rank. This is not a guarantee for arbitrary wrong two-block masks. However, remapping that makes a single current owner straddle designed blocks violates the family. For G8, u2=u4=(1,0), others0, P=(2,0),Q=(6,0), clearing those two first components yields sP=(-2,0),sQ=(-6,0), imitating error(-2,0) in block3. Inserting u3=(2,0) passes all four checks incorrectly. This is a legitimate remap plus one computational fault, not an added control fault.

No output decoder result alone authorizes a physical W/R write or establishes a persistent physical diagnosis.

## 6. Alternative C — complemented stage checking and checkpoint replay

MAJ and NOT are self-dual: MAJ(~a,~b,~c)=~MAJ(a,b,c), and NOT(~a)=~NOT(a). COPY also preserves complement relations. Therefore a fixed network using these operations, with **every primary bit, constant, mask, initial carry and accumulator complemented**, produces complementary corresponding outputs. Merely running ordinary GEMV on complemented W and x is not this construction.

Check a primitive or complete update before its output feeds later work. The same exposed owner forcing a returned bit constantly0 or 1 in both executions violates complementarity. This targets the persistent returned-bit proxy before shared check results reach unsafe SEC. The checker and transfer into the next stage must be outside that exposed path; a same-owner XOR is not independent validation.

This detector is deliberately narrow. A faulty primitive that inverts its correct answer in both executions is itself self-dual and passes. Do not infer which rail is correct, authorize output SEC, or write W/R from a complement alarm.

| Comparison axis | C versus the complete-singleton baseline |
|---|---|
| Fault coverage | Detects the declared constant-return proxy locally even under temporal reuse; does not cover arbitrary owner errors. |
| Miscorrection/SDC | Detection-only; self-dual wrong behavior escapes. It cannot replace the baseline's conditional arbitrary-error guarantee. |
| Retry | Restore a verified checkpoint and retry a bounded stage on a qualified healthy route; reset does not heal persistent computation faults. Otherwise DUE. |
| Precision/T | Exact Boolean validity predicate, separate from numerical checksum T. No FP8 implementation result. |
| Storage/compute | Roughly doubles protected Boolean work plus complement creation, preservation, checks and checkpoint traffic. No reduced source-width claim. |
| Complexity | Dualized microprogram, independent checking and complete restart state are required, including destructive-operation copies. |

A complete-update checkpoint needs the verified accumulator, current sources/x/masks, k and signed-term position, references and mapping. An inside-ripple checkpoint also needs carry and every live temporary. Restore state rather than adding the contribution again. Keep original W/R separate from destructive working copies.

Duplicating Explore's B24/A29/K2 network already gives 1,776 MAJ/1,044 NOT nodes before checking. A naive host check of both complete augmented results after all eight term updates transfers2×8×1,032=16,512 result bytes at G256, against one 1,032B final tuple. A smaller native alarm needs an actual independent interface. C is a useful restricted experiment, not a low-overhead winner established tonight.

## 7. Recovery and representation obligations common to every option

Keep original preparation references, full raw PRE/POST, and default full post-patch FINAL validation unless a separate sound capture-reuse proof changes that policy. Correcting a retained output does not repair W/R or a damaged computational owner.

A physical repair needs a uniquely warranted raw target and the existing one-write/one-patch budget. After a genuine write, verify storage and freshly recompute all affected E from correct current state. R is numerically consumed here, so repairing it recomputes affected z; no zero-R-replay shortcut is inherited. Same-cell recurrence after verified restoration is counted separately, with bounded DUE rather than unlimited resets/retries. Persistent computation faults likewise need a demonstrably unaffected route, not the assumption that replay heals them.

Maintain physical-owner identity **and current complete mapping**, with explicit validity across codewords/phases/remaps. A stale logical mask is not diagnosis. Treat copy, conversion, return, sidecar interfaces and checkpoint restoration as fault-propagation edges when defining that mapping. Native protection for each remains OPEN.

Uniform extended storage, compact W8 plus sidecar R, and paired vector storage have different exposed bits and physical layouts. Compare corresponding logical fault roles, then enumerate each representation's actual physical targets separately. Do not pool trial denominators or claim a lower SDC rate from a smaller payload.

## 8. Proposed next experiment and decision rules

**Report-only proposal; no campaign executed or queue item created.** The latest linked queue heading EXP-20261021-01 remains PROPOSED. Its operation-coverage/geometry uncertainty remains relevant. The following is a focused comparator specification for the next synthesis/daytime review, not approval to launch server work.

1. **Compile one G4,K2 allocation for baseline, A and B.** Fix signed W8/X4, exact wide checking and all source/reference boundaries. Emit row assignments, MAJ/NOT and copy/preservation commands, both B phases, R delivery units, result retention and every dependency through publication. Record q separately per implementation. A must show wide R planes genuinely removed from the PuM tile; B must show each owner remains within its designated pair throughout both phases.
2. **Use matched logical fault roles, then representation-specific physical bits.** Separate initial raw W/R sole-bit faults, recurrence after correct rewrite, and proposed persistent computational proxies. Include high coefficient/sign-extension bits where they actually exist, P/Q R faults, copy/carry/return sites, and raw audits. Include shared-P/Q and shared-data/check negatives, explicitly unsupported sidecar failure, the B positive/cross-block controls above and ordinary remapping. Do not inject arbitrary address/control faults.
3. **Measure coverage and cost together.** Record final descendants of each initiating site, permitted decoder family, residuals before/after correction, actual true answer, publication/SDC, invalid-family handling, persistent retry/DUE, physical-write warrants, freshness of every E, occupied rows, useful bits, commands, retention, transfer units and trusted work. A zero post-correction residual alone is not a success metric.
4. **Decision-changing outcomes.** A advances only if an actual protected sidecar path and full physical allocation/transfer ledger retain its width benefit; exposed sidecar check reuse reinstating the witness defeats an arbitrary-computation claim. B advances only if the pair-owner graph is implementable and owner/packing benefit offsets depth/phases; any within-family ambiguity refutes its implementation, while a cross-block failure only validates the boundary. C advances solely as a restricted detector if constant-return detection survives the destructive schedule/checker path and its checkpoint/traffic cost is worthwhile; inversion must remain a recorded negative.

Start with algebra and a small deterministic CPU allocation model. A possible bounded future job has a hard 120s,512MiB,10MiB output, one-worker cap; runtime is not measured and reaching a cap means stop and report incomplete. Native fault campaigns, FP8 threshold/quality work and large sweeps remain deferred for explicit review/execution. The G4 illustration is not a recommendation that G4 is low cost: any later comparison must retain G={4,8,16,32,64,128,256} and full storage/compute accounting.

Screened but not advanced: a third scalar duplicate-sum check can distinguish a constrained shared P/Q owner, but adds a check without reducing the baseline G+2 complete-owner requirement. Width-class execution likewise saves no physical rows merely by leaving unused bits in a maximum-depth allocation. Neither currently offers the clearer decision-changing trade-off of A or B.

## 9. Checks actually performed and evidence limits

Only lightweight exact arithmetic checks ran in this pass; no repository experiment, physical fault campaign or native command simulation ran.

- Recomputed the seven group-size cost rows above from the stated K2 widths, source-depth and literal node formulas.
- Evaluated 11,310 actual4×4 determinants for every two-owner block union over the seven G values; all were nonzero.
- Checked 1,072 abstract one-block decoder cases: four nonzero error vectors (-2,0),(0,3),(1,-1),(-32768,32768) for each of 268 owners over the G grid. Each had the expected unique owner/error and exact reversal. These use a zero codeword plus additive errors; they do not exercise the destructive PuM program or prove physical containment.
- Exhausted the eight MAJ input tuples: eight healthy duality checks, sixteen constant-low/high detection checks, and eight deliberately wrong inversion cases that still pass complementarity. All matched the stated expectations. These are primitive truth tables, not device coverage rates.

The determinant count is sum over G of choose(G/2+2,2)=11,310. Decode count is 4 times sum(G/2+2)=1,072. The proofs and negative controls explain what these finite checks do and do not establish.

Context/progress summarize earlier completed campaign evidence (244,480 primary cell records, no wrong publication/misrepair there,5,376 recurrence DUE records; MAC counts10,710 initial and 19,725 paired Stage0 K32). Those are carried-forward summaries, not fresh campaign provenance review or execution in this pass, and are not pooled with tonight's mathematical checks. They do not validate new PuM operation footprints.

## 10. Read ledger and handoff

All repository reads used main. Required context, all three files in 00_core, CURRENT and both Oct22 predecessors were read in full. Additional research inputs were CURRENT-linked active handoffs and targeted latest-queue/status material; AGENT_WORKFLOW was read as the workflow explicitly referenced by context. No historical nightly-body sweep or unrelated source scan was used. External primary sources were targeted to the new sidecar, vector and complemented-check questions.

| Input | Blob SHA at read |
|---|---|
| RESEARCH_CONTEXT.md, v0.7 | 8a632cb1e0a6921050299ad665699e5ffae17458 |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | 0e94f5ab19be3d149d4cd7f380efd204da671a17 |
| 00_core/ROADMAP.md | 34365362179ec65cabece75a0d42387817a2ed9f |
| 10_workspace/CURRENT.md | 58dfb2e7f64de27f35c5fce926c7e128a758bac5 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md | 0242cab5d7eefde128060961e0256f57f00d626b |
| 10_workspace/active/2026-10-21_nightly_progress_review.md | 90bd9d1919bb54cd0a72b7c84328ca050d5b85f9 |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | f76965787673eabe286072f415fd53c2c9497490 |
| 30_experiments/QUEUE.md, targeted latest/status sections | 525793830b11cb39ce3547c1c865a09a78821915 |
| 10_workspace/nightly/2026-10-22_01_explore_pum_column_fault_footprint.md | 7aa28218185f3254680f704fdbe2a95dcfbc5464 |
| 10_workspace/nightly/2026-10-22_02_stress_shared_check_owner_erasure.md | 1b1e208132e35c3b444fc751b03e6132269ebe99 |

This pass writes only this dated report directly to main. Canonical context/core, CURRENT, queue, scheduler, branches and pull requests receive no changes. Completion requires the resulting main commit and exact file readback to be verified by the task.
