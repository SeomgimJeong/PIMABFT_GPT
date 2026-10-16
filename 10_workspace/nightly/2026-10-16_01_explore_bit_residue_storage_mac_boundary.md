# PIEC Explore — bit-specific residue checks and the MAC boundary

- **Date:** 2026-10-16, Asia/Seoul; heartbeat 2026-10-16T04:26:54.670Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Initial read head:** dddeb5d726757220c14cefd60cca6f8ec6b76223.
- **Reconciled source head:** 867beed7ffc426ae173bce6e35916dd2d94c4fd8; permitted sources were checked again before writing.
- **Primary question:** Can a compact arithmetic residue checksum provide exact raw W/R single-bit repair at large G while preserving an honest, separate MAC guarantee?
- **Disposition:** Conditional derivation and architectural comparison. All new mechanisms and parameter choices below are **PROPOSED**, with native integration **OPEN**. No code, campaign, queue job, datatype or protection policy is adopted.

## 1. Result and priority

**Derived result.** Restricting the storage error alphabet to one actual physical bit permits much less redundancy than correcting arbitrary erroneous output words. A systematic arithmetic-residue construction can protect G256 raw W bytes and its own full 16-bit checksum with **two stored bytes per column, 0.78125% additional W8 payload**. Every manifested sole bit has a distinct signed syndrome under the stated modulus certificate. Recovery flips the identified physical bit; it does not subtract a centered field residue from an unrestricted integer.

That is a storage result. In the initial FP8 direction, these byte checks cannot replace numerical R=CW or native MAC checks. If existing numerical R occupies five bytes per column in the queue's integer Candidate D example, protecting the entire G256 W-plus-R image still needs two auxiliary bytes, but a different modulus; total extra payload is **seven bytes, 2.734375%**, not two. FP8 R widths and native execution remain unresolved.

A persistent multiplier-zero can also change an exactly bounded dot from 4,133 to zero while every mod-4,133 numerical checksum is unchanged. This actual operation-mode counterexample is inside the MAC scope. The storage theorem therefore supplies no universal MAC correction, detection, or safe-publication guarantee.

**Repository-backed priority.** [CURRENT](../CURRENT.md) and the [group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) prioritize G={4,8,16,32,64,128,256}, affordable larger groups, honest coefficient widths, and separate stored-state/output recovery. The latest [queue proposal EXP-20261014-01](../../30_experiments/QUEUE.md) compares low-r Candidate D with G+2 domains against sparse six-domain Candidate S. D's whole-byte integer check payload is 4–5 bytes/column; S's is 4,6,10,18,34,66,131. Both remain PROPOSED. During this run, a separately reviewable adaptive-S gate was appended to that same queue item; it remains PROPOSED and explicitly preserves the daytime larger-group total-cost priority. It proposes a conditionally healthy four-row replay rather than selecting a native implementation. S's roughly 50% large-G coefficient floor is a different reliability/cost objective from a bit-specific storage code.

The most useful unresolved affordability question is whether W/R storage really needs that numerical coefficient width, or whether it needs a separate compact representation-level check whose cost must then be added to MAC protection. This pass resolves the conditional coding part and exposes the integration cost. It does not select a new complete PIEC design.

**Preserved scope.** Raw single-cell/single-bit faults occur after correct encoding and persist until repair. Same-cell/polarity recurrence follows a correct rewrite and renewed exposure. Storage and MAC faults are separate slices. Shared x, metadata/scales, verifier and ordinary address/control are healthy or separately protected boundaries, with implementation OPEN. No selector, RowHammer, burst, permanent stuck-storage or simultaneous cell+MAC target is added.

Initial FP8, checksum correction/retry and one generous preselected metadata T remain. Exact raw-storage validation is not a second numerical/task tolerance. FP/T/quality/correction calibration remains user-DEFERRED. No server, GPU, native simulator or campaign was run.

Labels distinguish **repository facts**, **literature facts**, **derivations**, and **PROPOSED/OPEN** implementation.

## 2. The representation to protect must be explicit

Let a storage group contain N raw bytes U=(u0,...,u(N−1)), with each ui in [0,255]. For a W-only column, N=G. For protection of both W and existing numerical checksum coefficients, serialize their complete physical words and set

$$
N=G+B_{R,\mathrm{num}},
$$

where B_R,num is the existing numerical R payload in bytes per column. This includes all physical sign, exponent, fraction, padding and unused high bits in those words. Bytes of numerical R are data for this audit; the new auxiliary checksum is called S to avoid treating it as a free replacement for R.

The audit uses the raw representation, regardless of whether W is INT8 or FP8. A changed FP8 sign/exponent bit is still exactly one changed storage bit. The proof restores the original bit pattern without interpreting NaN, signed zero or a decoded numerical amplitude. It does not authorize publishing nonfinite numerical outputs.

Encoding uses the intended image **before exposure**. Correct metadata fixes byte order, group dimensions, serialization, modulus and checksum width. A label from a pristine experiment oracle must never choose the runtime repair.

For comparison, applying the construction to signed INT8 values also works because the sign bit changes only the sign of its powers-of-two contribution. The primary definition here uses raw unsigned bytes, so no signed-overflow or floating-point decoding convention enters the storage theorem.

## 3. One residue can identify a physical bit

### 3.1 Construction and certificate — derived parameterization

Choose an odd prime p, checksum clean width b=ceil(log2 p), and **physical whole-byte width**

$$
B=8\left\lceil\frac{b}{8}\right\rceil,\qquad
L=8N+B.
$$

B is in bits. Store S as an unsigned B-bit word, canonically in [0,p−1], with coefficients

$$
a_i=2^{B+8i}\bmod p,\qquad
S=\left(\sum_{i=0}^{N-1}a_i u_i\right)\bmod p.
$$

Define the observed residual with exact modular arithmetic:

$$
h=\left(\sum_i a_i\widehat u_i-\widehat S\right)\bmod p.
$$

Decode the **whole observed B-bit S**, even if it exceeds p−1. Do not mask it to b clean bits, saturate it, sign-extend it as a signed integer, or reject it before diagnosis merely because it is noncanonical.

Require

$$
2^d\not\equiv +1,-1\pmod p
\quad\text{for every }1\le d<L. \tag{C}
$$

Then all signed signatures

$$
\{+2^t,-2^t\bmod p:0\le t<L\}
$$

are nonzero and pairwise distinct. This is a strong sufficient template, not a proof of globally minimum redundancy over all bit codes or canonical-state decoders. In particular it requires p−1 >= 2L; p>L alone is insufficient.

**Proof.** Equality of two same-sign signatures at exponents t>r implies 2^(t−r)=1. Equality of opposite-sign signatures implies 2^(t−r)=−1; at equal exponent, odd p excludes +2^t=−2^t. Condition (C) excludes all cases.

### 3.2 Error-to-bit mapping

A bit b of byte i has exponent t=B+8i+b. If it changes 0→1, h=+2^t; for 1→0, h=−2^t. A bit b of S has exponent t=b with the **opposite sign**, because S is subtracted: 0→1 gives h=−2^b, and 1→0 gives h=+2^b.

Thus one nonzero h identifies the physical bit and its change direction. The sign is not guessed from a centered integer lift.

A conservative repair protocol is:

1. Capture all current bytes and the full S word with a trustworthy audit computation.
2. If h=0 and serialization/canonical checks qualify, no storage repair is requested.
3. Otherwise require a unique allowed signed signature and direction consistent with the observed bit. An unlisted/inconsistent residual is uncertain, not a convenient approximate match.
4. Flip exactly that bit in the captured candidate. Require canonical S and exact h=0 afterward.
5. Authorize one actual write of the affected byte or checksum word, preserve all other bytes, then perform fresh readback and the declared post-audit.
6. On renewed failure, use bounded recurrence/retry/DUE handling rather than repeated unbounded writes.

**Conditional theorem.** Starting from a correctly encoded image, if at most one physical bit of U/S manifests corruption during the stable capture/repair interval, and the declared audit/controller boundary is healthy, the decoded candidate is the original full raw image, including S. Inactive retention exposure changes no bit and requires no write.

This is a mathematical storage-restoration theorem. Native access, atomicity/granularity, audit trust, recurrence timing and whether verified bytes remain the consumed operands are architectural obligations, not consequences of h=0.

### 3.3 Seven-G W-only worked capacities

The table uses N=G. Every physical checksum bit is included in L. The order and first −1 exponent are scalar certificates of (C).

| G | p | Clean S bits | Physical S bytes | L | ord_p(2) | First d with 2^d=−1 | Additional W8 payload |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 83 | 7 | 1 | 40 | 82 | 41 | 25% |
| 8 | 149 | 8 | 1 | 72 | 148 | 74 | 12.5% |
| 16 | 293 | 9 | 2 | 144 | 292 | 146 | 12.5% |
| 32 | 547 | 10 | 2 | 272 | 546 | 273 | 6.25% |
| 64 | 1061 | 11 | 2 | 528 | 1060 | 530 | 3.125% |
| 128 | 2083 | 12 | 2 | 1040 | 2082 | 1041 | 1.5625% |
| 256 | 4133 | 13 | 2 | 2064 | 4132 | 2066 | 0.78125% |

The primes were checked as scalar constants with the recurrence v0=1, vd=2v(d−1) modp and the complete range 1<=d<L. No stored-image fault campaign, decoder implementation or physical fault-rate estimate is represented by this table.

The capacity is possible because the supported errors are restricted signed powers of two. There are not L arbitrary field amplitudes. It does not contradict rank lower bounds for arbitrary word/lane errors.

## 4. Protecting numerical R changes the length certificate

The previous table protects W plus auxiliary S, **not** W plus the numerical R used by a native ABFT design. Auxiliary S is unrelated to the queue's candidate name “Candidate S.”

For a concrete accounting comparison, retain the queue's exact-integer Candidate D coefficient words. Their whole-byte totals are 4,4,4,5,5,5,5 across the seven G. Treat those R bytes as additional raw data and recompute (C):

| G | Existing numerical R bytes | N=G+R bytes | New p | Auxiliary bytes | L | First signed repeat exponent | Total extra bytes | Total vs W8 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 8 | 149 | 1 | 72 | 74 | 5 | 125% |
| 8 | 4 | 12 | 211 | 1 | 104 | 105 | 5 | 62.5% |
| 16 | 4 | 20 | 359 | 2 | 176 | 179 | 6 | 37.5% |
| 32 | 5 | 37 | 647 | 2 | 312 | 323 | 7 | 21.875% |
| 64 | 5 | 69 | 1151 | 2 | 568 | 575 | 7 | 10.9375% |
| 128 | 5 | 133 | 2207 | 2 | 1080 | 1103 | 7 | 5.46875% |
| 256 | 5 | 261 | 4219 | 2 | 2104 | 2109 | 7 | 2.734375% |

“First signed repeat” means the smallest positive d with 2^d=+1 or −1; it must be at least L. Some rows have odd order and reach +1 first. These values were checked directly, not extrapolated from the W-only primes.

At G256, p4133 has its first −1 at d2066. It certifies W-only L2064, but **does not certify even one extra byte**: N257 gives L2072. Reusing its lookup/certificate after appending numerical R would be invalid. The longer p4219 example instead covers all 2,104 physical bits, including the auxiliary word's high bits.

The table is a payload comparison, not a selected combined implementation. Candidate D already has its own exact storage correction theorem in the queue; an added raw check is an orthogonal design choice whose purpose and benefit must justify its additional cost. It does not improve D's MAC rank or reduce its G+2 domain requirement.

For FP8, numerical R word widths/representation are OPEN. Substitute the actual full B_R,num, then verify a new modulus certificate. Do not copy the five-byte integer assumption into FP8. Metadata, alignment, access granularity, temporary buffers, encoding and native arithmetic are additional. If the handoff's illustrative 1/32 extra-payload point were actually available, the W-only check fits from G64 upward, while this integer D-plus-auxiliary table fits it only at G256. That is a coefficient-payload screen, not confirmed native feasibility or a measured resource budget.

## 5. A simpler two-residue alternative and what its lift requires

A useful comparison is

$$
P=\sum_{i=1}^{G}u_i\bmod p,\qquad
Q=\sum_{i=1}^{G}i u_i\bmod p.
$$

The syndrome columns are (1,i), (−1,0), (0,−1). With prime p>G, their directions are distinct, so a single nonzero-coordinate error modulo p is located, including either check word.

Location alone does not restore a byte when p<256. For the identified W/raw byte, select among the eight candidates obtained by flipping one bit of the **received** byte. Two such neighbors differ by +/-2^a +/-2^b. They are distinct modulo p for all observed bytes exactly when

$$
2^d\not\equiv+1,-1\pmod p,\qquad d=1,\ldots,7.
$$

This local eight-neighbor condition is weaker than (C). For a faulty P or Q word, all data are healthy: recompute its canonical unsigned residue, and require the XOR with the complete received word to contain exactly one set bit. This covers high/padding bits without an extra order condition on the check word.

| G | Worked p | Two residue bytes total | Extra vs W8 | One-residue bytes from §3 |
|---:|---:|---:|---:|---:|
| 4 | 19 | 2 | 50% | 1 |
| 8 | 19 | 2 | 25% | 1 |
| 16 | 19 | 2 | 12.5% | 2 |
| 32 | 37 | 2 | 6.25% | 2 |
| 64 | 67 | 2 | 3.125% | 2 |
| 128 | 131 | 2 | 1.5625% | 2 |
| 256 | 257 | 4 | 1.5625% | 2 |

Thus one positional residue saves a physical byte at G4/G8 and two bytes at G256, but saves none at G16–G128. Two residues offer straightforward coordinate localization and an eight-neighbor lift; one residue uses a larger modulus and a signed-power map across the full image. Payload alone does not establish the better controller implementation.

At p257, all unsigned raw bytes [0,255] (and signed INT8 values) embed injectively, so the two-check storage code can even recover one arbitrary erroneous W8 coordinate. That stronger W-word property is **not** claimed for the smaller-p bit-neighbor variants or the one-residue code. Check-word canonical states and raw faults still require their own complete-word rules.

**In-scope insufficiency of p>G alone.** At G4,p5, pristine W byte0 and byte5 at the same position have identical P/Q and differ by two bits. A received byte1 is one bit from either. Both are allowed sole-bit histories; no decoder can know which original to restore. Larger field-space location capacity is not a bit-lift proof.

These constructions are arithmetic storage-code comparisons. They do not adopt OD-ECC, a raw sidecar, or a new FP8 runtime checksum format.

## 6. Minimal witnesses and the exact guarantee boundary

### 6.1 Checksum padding is a real target — in scope

Use N256,p4133,B16, all raw data zero, correctly encoded S0. One physical auxiliary bit15 changes 0→1, so the observed word is 32768. Correct auditing gives

$$
h=-32768\bmod4133=296\ne0.
$$

It identifies the checksum's bit15 and restores S0. Masking to the 13 clean bits first returns zero and hides this sole fault. “Checksum width 13 bits” therefore never authorizes discarding the other three physical bits.

Canonical unsigned interpretation is equally important in the two-check alternative: healthy residue128 at p131 is not signed INT8 −128. Width, signedness and full-word decoding are part of the code.

### 6.2 A poorly chosen positional modulus has two valid originals — in scope

Use G4,p19,B8 in the one-residue construction. Since 2^18=1 mod19, the following two pristine raw images have the same one-error received image:

- Image A: all data0, S0; a single W byte1 bit2 flips to make that byte4.
- Image B: W byte1=4, S1; the checksum's bit0 clears to0.

The common received image has W byte1=4,S0. Both histories change one physical bit. A unique correction is impossible. The p19 used safely in §5's **two-row** code must not be copied into the different one-row code.

### 6.3 Two-bit miscorrection remains possible — outside the primary guarantee

At G4,p83,B8, all-zero data/S is valid. Two data bits, byte0 bits2 and3, change 0→1, making that byte12. Its expected checksum is

$$
256\cdot12\bmod83=1.
$$

With observed S0, h=1 looks exactly like checksum bit0 having cleared from1. That direction is consistent with observed S0. A single-bit decoder flips S to1 and reaches a valid but wrong image W0=12,S1.

This is a two-cell boundary, not a refutation of the sole-bit theorem or a new primary target. A zero recheck is not independent evidence when the supported alphabet was exceeded. SECDED/double-error rejection would need a separate code/contract and cost.

### 6.4 A realistic MAC fault aliases the modulus — in scope

Even grant an ideal exact-integer modular numerical ABFT path with all checks healthy. At p4133,K2, choose one primary row

$$
W=(32,69),\qquad x=(127,1),\qquad
f=32\cdot127+69=4133.
$$

All operands fit signed INT8. Set other primary rows to zero. A persistent multiplier-zero on this row's lane returns0; the numerical error is −4133. For every modular linear check coefficient c,

$$
c(-4133)\bmod4133=0.
$$

All residuals can remain zero, so there is no alarm, correction or retry trigger for any nonnegative T. The stored bytes and their raw audit are completely healthy. Rechecking storage cannot repair this computation.

This uses one actual operation-mode initiation, healthy x, independent check work and no selector/shared-control fault. It is not merely an unrestricted synthetic final-word mutation. It also demonstrates why the stored-bit error alphabet does not survive multiplication by arbitrary x or accumulation.

Adding more checksum rows **with the same modulus** does not expose a single-coordinate error that is a multiple of p. Additional residues or lift information need a bound covering the actual numerical error and add cost; none is selected here.

## 7. FP8 numerical checks and physical MAC ranks remain separate

**Literature fact.** FP8 E4M3 is a sign/exponent/fraction representation, with signed-zero and NaN encodings. The interchange format does not fix all rounding/conversion/arithmetic choices. [Micikevicius et al., *FP8 Formats for Deep Learning*, v2, §§2–3, Table1](https://arxiv.org/pdf/2209.05433v2).

**Derived representation counterexample.** In E4M3, raw0x40 represents2 and raw0x48 represents4. Unsigned representation addition gives64+64=128=0x80, which represents negative zero, not4. Therefore a check linear in raw byte integers is not automatically linear in decoded FP8 arithmetic.

The auxiliary S may protect the stored bytes of FP8 W and of a chosen numerical R. It neither defines a correct native Rx nor makes rounded Rx equal C times the healthy primary function. Matching call shape, product precision/FMA, accumulation/reduction order, resets, scale, conversion, epilogue and trustworthy independent work remain required wherever numerical ABFT relies on them. No higher-precision label alone proves this.

The one generous static T still governs the proposed numerical output acceptance/correction policy. Exact storage-code checking supplies a distinct integrity question; it does not select a second task tolerance, generate runtime statistics, replace outputs with a representative, or measure below-T quality. Raw restoration of an original NaN/zero encoding does not settle numerical publication policy.

### 7.1 Bit-specific coding does not reduce the arbitrary-owner check count

With four reused primary lanes and q=G/4 output coordinates per lane, universal detection of arbitrary numerical errors confined to one complete owner support F requires rank(H_F)=|F|, hence at least q independent checks. SEC-safe rejection against a singleton explanation generally requires at least q+1; universal unknown-owner correction needs competing-support ranks and at least 2q for disjoint primary supports.

For two nonaliasing exact numerical moment checks on independent helpers, the reference boundary is:

| G | q | Known-primary-owner recovery with r2 | All nonzero one-owner detection with r2 | Unknown-owner correction / SEC-safe guarantee with r2 |
|---:|---:|---|---|---|
| 4 | 1 | Yes, qualifying exact profile | Yes | Yes for singleton supports |
| 8 | 2 | Yes, qualifying exact profile | Yes with full-rank lane supports | No universal guarantee |
| 16 | 4 | No universal guarantee | No universal guarantee | No universal guarantee |
| 32 | 8 | No universal guarantee | No universal guarantee | No universal guarantee |
| 64 | 16 | No universal guarantee | No universal guarantee | No universal guarantee |
| 128 | 32 | No universal guarantee | No universal guarantee | No universal guarantee |
| 256 | 64 | No universal guarantee | No universal guarantee | No universal guarantee |

These are arbitrary-final-error bounds under the complete code/support model. They do not assert that every rank-null vector is produced by each selected physical proxy. Actual operation traces must still test the chosen modes, including check planes, reset/update, partials, reconstruction, conversion, returns and publication.

There are actual multiplier-zero witnesses in the queue's moment reference. At rows1,5,9 of the same lane, healthy values (1,−2,1), x1 become allzero. Their error has zero sum and zero position-weighted sum, so r2 misses it at G16 and above. A smaller (1,−1) same-lane pair has zero sum but nonzero weighted residual and can imitate a faulty weighted check. The finite-field modulus adds the single-output alias in §6.4 even when support rank otherwise qualifies.

The queue's sparse Candidate S uses q+1 checks to obtain a different one-owner detection/SEC-safe objective and costs many more coefficient bytes. Its original same-owner reset/retry baseline can exhaust a persistent fault as DUE. The concurrent queue refinement proposes adaptive four-row replay under an exact healthy-owner certificate; it is not implemented or approved. A bit-residue storage check neither supplies those additional MAC observations nor creates that replay-owner certificate.

## 8. Architecture and a complete cost ledger — PROPOSED

### 8.1 The audit must be trustworthy before it can authorize storage writes

Storage-only evaluation assumes compute-healthy capture/audit arithmetic. In an actual design, the initiating slice is not known in advance. A raw audit on the same exposed faulty MAC path cannot authorize a W/R rewrite merely because it produced a nonzero syndrome.

One eligible implementation candidate is independent controller/host integer auditing of freshly captured raw bytes, within the declared healthy verifier boundary. That boundary is an assumption whose routing, access and cost remain OPEN. If the audit truly has healthy storage inputs and healthy arithmetic, a MAC-only fault leaves the stored code valid and cannot cause a storage write. A fallible PIM audit would need an additional ownership/verification argument before claiming the same property.

No gold buffer, pristine experiment label, or historical host weight image may substitute for observing current PIM storage. Correct old data at the host does not prove that the current W/R/S cells are intact.

### 8.2 Computation is bounded, but not a free native FP8 command

The dense audit uses N coefficients a_i, exact integer products/sums and one reduction. At N256,p4133,

$$
\sum_i a_i u_i\le255N(p-1)=269736960<2^{29}.
$$

A signed INT32 controller accumulator suffices for this bound; the complete unsigned S16 subtraction also fits. This does not document a native PIM mixed-width instruction.

Alternatively let X be the unsigned integer whose base256 digits are the raw bytes in the specified order. Evaluate X modp by a bytewise Horner recurrence from byte i=N−1 down to0, then apply the B-bit shift and subtract the full S. Reducing after every byte bounds each Horner intermediate by

$$
256(p-1)+255=1058047
$$

at p4133, requiring 21 bits. Apply a B16 shift as two more reduced byte shifts if avoiding a wider intermediate. The calculation never needs to materialize a 2,048-bit integer.

Arithmetic modulo 2^B is **not** a drop-in optimization: then all a_i=2^(B+8i) vanish and W is unobserved. Constant odd-prime reduction needs a real implementation. The report claims neither native instruction support nor cycle counts.

### 8.3 Storage, metadata, traffic and publication

| Resource | Required accounting |
|---|---|
| Persistent checks | K times auxiliary bytes, plus all retained numerical R, padding/alignment and physical access allocation |
| Initial encoding | Full intended U read and modular encoding before exposure; correct numerical R is prepared first if included |
| Coefficient metadata | Up to N stored constants a_i if used; N256 UINT16 constants alone are512B/profile, or use a Horner implementation |
| Syndrome decoding | Signed-power lookup or bounded search; a simple p4133 table with2B/entry is8266B/profile, before controller overhead; not per-column, but not zero |
| Full audit traffic | K(N+B/8) bytes/scan before burst/transport overhead; a controller audit requires those current bytes delivered |
| Repair | Actual byte/check-word write at supported granularity, target readback, full post-audit and preserved unaffected bytes |
| Buffers | Current capture, candidate repair, metadata and any verified operand snapshot retained until consumption |
| Runtime MAC path | Existing numerical checks/copies/streams, dispatch, native widths, return objects, reconstruction and retry remain charged |
| Timing | Collection/audit/release delay, clean scans, fault-path repair and repeated failure; no event probability or hardware latency inferred |

External packet metadata and Link ECC are not assumed to be reusable array storage. Coefficient and lookup tables may be shared across columns or tensors using a compatible profile. Their actual amortization, storage location, bandwidth and protection are OPEN. No table allocation, code generator or decoder was implemented here.

The W-only G256 scan is258K bytes. The illustrative W256+R5+S2 scan is263K bytes. Pre/post scans per E reuses give a nominal 2K(N+B/8)/E byte ledger. E is an accounting variable, **not** a safe retention interval. Transfers, cache effects and DRAM command granularity can dominate two saved checksum bytes.

### 8.4 Recurrence and consumption limit the temporal claim

A successful raw decode/restoration is distinct from later storage health and correct output publication. Preserve the same cell and polarity across the declared short interval; reads neither redraw nor XOR the fault. A real correct rewrite occurs before renewed retention exposure.

An in-scope temporal failure is: repair a weak W bit correctly, pass readback/post-audit, then the same cell discharges again before the next MAC reread. That later read can consume damaged W. An earlier clean audit never proves all later reuse is pristine.

Possible contracts include consuming the audited retained operand snapshot, or a separately justified stable interval between audit and use. Their buffering/traffic and physical timing remain OPEN; neither is selected here. A recurrence observed before completion exhausts the declared write/retry budget and may end DUE. Recurrence after the last observation cannot be claimed detected by that earlier observation.

This is a same-cell temporal boundary, not a new address/selector fault or an invented adversarial control mechanism. Shared x and the trusted audit/controller still retain their stated healthy/separately protected assumptions.

## 9. Literature position and evidence limits

**Literature facts.** Arithmetic storage checking predates this project. Parhami–Avizienis describe separate residue checks and the invisibility of error sums that are multiples of the modulus; their storage devices and failure assumptions are different from this project. [*Detection of Storage Errors in Mass Memories Using Low-Cost Arithmetic Error Codes*, IEEE TC, April1978, §I](https://web.ece.ucsb.edu/~parhami/pubs_folder/parh78-ieeetc-errors-mem-arith-codes.pdf).

Manzhosov et al. explain systematic residue coding, the signed powers-of-two error model, and the requirement that allowed errors map to unique nonzero remainders. Enlarging the error class can introduce collisions. Their PIM discussion is an illustrative HBM2 use case, not LPDDR6/FP8 integration evidence. [*Revisiting Residue Codes for Modern Memories*, MICRO2022, §§II,III.B,VI.B](https://www.cs.columbia.edu/~mtarek/files/preprint_micro22_muse.pdf).

**Our derivation/proposal.** The specific seven-G positional moduli, complete physical-word certificates, longer W-plus-R images, comparison with the two-residue bit-neighbor lift, counterexamples and PIEC cost/authority contracts above were developed analytically here. The underlying residue-code family and bit-specific correction principle are established work; no novelty claim is made. The cited papers' ChipKill, metadata, RowHammer, failure-rate, bandwidth, area and performance results are not imported into PIEC.

**Repository evidence.** Current completed cell/MAC evidence remains DONE. The cell campaign reports244,480 primary records, zero wrong publication/misrepair and5,376 bounded-recurrence DUEs. The Stage0/K32 MAC campaign reports10,710 physical executions and19,725 paired outcomes, with supported wrong publication/DUE/storage writes zero. The current README and linked analyses govern; older synthesis snapshots saying PROPOSED do not override later results.

Those campaigns tested their exact-integer models, not these new residue-storage constructions or native FP8. Their run manifests record a base commit plus dirty/untracked source state and hashes; the base commit alone does not identify the executed source tree. This pass inspected provenance but did not rerun engines, rehash binaries or independently reproduce their measurements. Gate/control aggregate totals remain distinct from primary/pilot counts.

## 10. Decision and remaining risks

**PROPOSED decision.** Retain one positional residue and the two-residue bit-neighbor construction as compact **storage-only** comparisons. The parameter proof demonstrates that raw sole-bit repair need not inherit the width of numerical moment coefficients. It does not establish that a separate storage service is preferable to a shared exact code, affordable on the actual platform, or a replacement for numerical R or MAC protection.

The next decision is architectural: is independently trustworthy fresh raw-byte audit/repair available at a cost lower than retaining the wider shared numerical code? Evaluate that before promoting a smaller byte count to a complete PIEC candidate. At G16–G128, the one- and two-residue examples have equal whole-byte payload, so decoder/audit cost is especially decision-relevant.

| Assumption / risk | What is established | What remains OPEN |
|---|---|---|
| Sole raw W/R/S bit | Conditional original-byte restoration theorem with eligible p/B | Physical mapping, actual access granularity and stable capture |
| Full checksum word | High bits included in proof and padding witness | Native unsigned read/serialization implementation |
| Trusted audit | Arithmetic widths are modest in the examples | Independent controller placement, fresh raw delivery and write authority |
| Correct reference | Encoding must precede exposure | Model update/normal re-encoding protocol; no damaged-W reference regeneration |
| Recurring cell | Correct rewrite and later exposure are separate events | Physical cadence, retention timing, audit-to-use interval and bounded retry implementation |
| Native FP8 | Raw bytes can be protected without numerical decoding | Numerical R representation, matching native functions, nonfinite publication and quality |
| Persistent MAC | Actual mod-alias witness and owner-rank limits remain | A complete affordable check/recovery graph under the selected realistic catalogue |
| Budget | Explicit payload and scan/metadata ledgers | Available array redundancy, controller resources, traffic, latency/area/energy |

A later reviewed analytical/implementation gate could verify the declared bit-direction map on complete captured words, all physical checksum padding bits, raw FP8 bit representations without executing FP8 arithmetic, the two valid-original collisions, no MAC-only storage writes under the trusted audit contract, actual write/readback and same-cell recurrence. It must reverify p/B whenever protected length changes. Such a new implementation or campaign requires its own review; none is approved, queued or executed by this Explore report.

### Checks actually performed

Only small isolated scalar arithmetic checks and independent mathematical/architecture/literature reviews were performed:

- Seven W-only primality, signed-power/order and payload certificates.
- Seven W-plus-existing-integer-R length/modulus certificates and total byte counts.
- Local two-residue bit-neighbor conditions for the listed primes.
- Exact scalar identities for padding h296, the p19 positional collision, the p83 two-bit boundary and the K2 multiplier-zero modulus alias.
- Controller accumulator/Horner width and metadata/payload arithmetic.

These receipts are not a native codec/decoder, an exhaustive stored-image fault campaign, a simulator, quality validation, physical-rate samples or performance measurements. All new mechanisms remain PROPOSED. Canonical/context/core/current/queue files and completed evidence remain unchanged.

## 11. Read scope and pinned source ledger

The required research context, all three files in 00_core/ and CURRENT were read first on main; only 00_core/ was listed to enumerate the required files. The priority group-size handoff followed. Additional repository retrieval stayed within CURRENT's named active/workflow/queue/synthesis inputs and its explicit campaign-analysis/provenance delegation.

The required/context/core/CURRENT and other linked file versions match their earlier complete readings; all were freshly retrieved and reconciled by blob SHA. Substantive review focused on the scope/priority handoffs, current queue proposal, completed campaign README/results and provenance.

Main advanced during this Explore run with concurrent nightly reports and a queue amendment. At reconciled head 867beed7ffc426ae173bce6e35916dd2d94c4fd8, the queue retained its entire original 152,649-character text (blob `5fc71f5aac77053709fae75d476e2d575e21b7e8`) and appended 14,508 characters, reviewed completely. The appended adaptive-S gate remains PROPOSED, with the total-cost priority preserved. Earlier PARTIAL handoff statements describe predecessor availability at their own observation time; this report does not mark those passes complete or claim they reviewed this Explore output. The source snapshot below includes the new queue version.

The queue's new historical/nightly links were not followed. No relevant meeting is linked; no meeting/reference directory, source-tree or repository-wide scan was performed. The unlinked October15 report and concurrent nightly report bodies were not reopened as new sources.

These links pin the observed main snapshot, not a newly verified executed binary/source tree.

| Input path | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/QUEUE.md) | `84002b2cea480682540d8443a05ca1f574c2056e` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/867beed7ffc426ae173bce6e35916dd2d94c4fd8/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |

Only this dated Explore report is to be added. RESEARCH_CONTEXT, core files, CURRENT, queue, previous reports and completed run artifacts remain unchanged. No branch, pull request, automation/schedule change, implementation, campaign rerun or deferred empirical FP/T/quality work is part of this pass.
