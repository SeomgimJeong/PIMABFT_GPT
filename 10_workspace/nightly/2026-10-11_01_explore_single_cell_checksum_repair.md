# PIEC Explore — Two-checksum repair under the raw single-cell model

- Date: **2026-10-11, Asia/Seoul**; Explore pass.
- Repository / branch: **SeomgimJeong/PIMABFT_GPT / main**.
- Initial observed main head: **777fcae62e7dede22553a768ebf1b6a7e8126766**.
- Status: **EXPLORATORY**. New mechanisms below are **PROPOSED**, not adopted architecture or completed experiment results.
- Single primary question: **When can two checksums identify and repair one raw stored bit in W or R, and when must output correction instead lead to storage diagnosis, correct rewrite and bounded retry?**

## 1. Main result and relevance

**Derived conditional result:** in an exact signed-integer comparison model, two sum/weighted checksums suffice to reconstruct a single damaged W or R word from a trusted column audit, including a checksum-storage bit. The raw single-bit prior further identifies the bit to reverse. Generic arbitrary-row corruption and broad source/selector guards are unnecessary prerequisites for this narrow claim.

Ordinary workload residuals generally do not identify the damaged column and may be zero when its activation is zero. Distinct odd diagnostic inputs provide a compact integer locator: strip the power-of-two factor from a normalized error amplitude to recover the column code and bit index. This locator must not authorize storage writes without an independent storage audit, because an in-scope MAC error can mimic its output syndrome.

**FP8 remains the target.** The integer locator is a correctness/comparison candidate, not a datatype replacement. FP8 bit changes do not generally have the same power-of-two numeric error, and signed-zero flips can be numerically invisible. A narrower, analytically promising FP8 storage-code proposal is developed in Section 5; it needs an explicit encoding/zero policy and remains unimplemented. Neither integer nor FP8 storage reasoning establishes the safety of ordinary FP output correction or a numerical T.

**Temporal implication:** a correct rewrite can remove current corruption without removing weak-cell susceptibility. The repair/retry trace must retain cell identity and polarity, distinguish new retention exposure from another read, and stop after a declared budget. It must not simulate healing by flipping the bit again on every retry.

These results answer the freshly updated roadmap's first priority—raw W/R cell propagation and recovery—while preserving the separate unresolved realistic MAC catalogue.

## 2. Current source-backed boundaries

The [v0.6 context](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/RESEARCH_CONTEXT.md), [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/CURRENT.md), [roadmap](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/ROADMAP.md), [open questions](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/OPEN_QUESTIONS.md) and [cell-scope note](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-10_fault_model_cell_scope.md) now specify:

- Primary storage case: **one raw cell/bit in W or R after correct encoding**, without post-OD-ECC residual modeling.
- Temporal cases: one-time corruption remaining until repair; or the same weak/retention cell recurring after a correct rewrite and renewed exposure. Cell position and polarity remain fixed in a short modeled episode.
- MAC-only faults are also included. A full lane is a goal; its realistic modes, duration and data/checksum footprint remain open. Mixed cell+MAC coverage is not automatically adopted.
- Shared input x must be correct or separately protected. Metadata/scales/verifier and ordinary addressing/control operate correctly for the initial model; implementations of those trust boundaries remain open.
- Address/column-selector and arbitrary control faults are not primary targets. Permanent stuck cells and arbitrary row/burst damage are not substitutes for the selected retention case. RowHammer remains excluded.

**Daytime disposition takes precedence:** broad hash/version/identity guard work is **NARROW AND DEFER**; selector/consumer-binding EXP-20261010-01 is **STOP IN CURRENT SCOPE**. This report does not restart either direction. Independent pristine experiment references remain necessary for truthful classification, and original reference preparation must precede injection.

The [queue](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/QUEUE.md) still records EXP-20261008-01/02 DONE only for their integer/field software models, with EXP-20261009-01/02 and EXP-20261010-01 PROPOSED. Their historical HIGH priority is not current execution authorization. The [full results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) use ideal independent exact-wide checks in the lane propagation model and request rather than complete retry. They do not demonstrate raw W/R repair, faultable checksum execution, recurrence or FP safety.

**Preserved numerical policy:** one generous preselected metadata T, existing checksum correction, retry when uncertain. No runtime statistics, RangeGuard representative replacement or compulsory numerical/task dual threshold. FP profile calibration, task quality and correction validation remain user-deferred. No such campaign is run here.

## 3. Exact propagation and a minimal storage decoder

### 3.1 One cell maps to one augmented stored symbol

**PROPOSED exact comparison configuration:** m=4; k columns; signed two's-complement W8 and R16; exact widened arithmetic. This includes the complete INT8 bit-pattern range \([-128,127]\), including a mutated −128; it does not clamp bit faults into the earlier \([-127,127]\) toy sampling interval.

Let
\[
C=\begin{bmatrix}1&1&1&1\\1&2&3&4\end{bmatrix},\quad
R=CW,\quad A=\begin{bmatrix}W\\R\end{bmatrix},\quad H=[C\mid-I_2].
\]
The six H column directions are
\[
(1,1),(1,2),(1,3),(1,4),(-1,0),(0,-1).
\]
They are nonzero and pairwise nonproportional over exact rational/integer arithmetic. A single bit at augmented row t and storage column j changes a numerical symbol by
\[
\delta=\pm2^b,\qquad
\widetilde A-A=e_t\delta e_j^\top .
\]
For sign bits, the logical and numeric directions reverse: a sign-bit 0→1 gives \(-2^b\), not \(+2^b\). The raw cell polarity is recorded separately.

The full storage syndrome is
\[
S=H\widetilde A=h_t\delta e_j^\top .
\]
For an ordinary computation,
\[
s=C\widehat y-\widehat z
=Sx+Cu-v=h_t\delta x_j+Cu-v,
\]
where u/v are data/check computation errors. Cell-only analysis sets u=v=0; MAC-only analysis has clean A and may have u/v≠0. These campaigns are distinct, not an unannounced simultaneous-fault guarantee.

**Cell-only consequences:**
- W bit: only one ideal data output changes, \(\Delta y_i=\delta x_j\).
- R bit: only one direct checksum result changes, \(\Delta z_q=\delta x_j\); data may already be correct.
- \(x_j=0\): no output effect and zero residual despite corrupted storage.
- A corrected task output does not change the bit in A. An unchanged-storage retry can reproduce the same error.

### 3.2 Trusted audit of the candidate column

Read all six stored symbols of column j through a trusted audit path and compute
\[
S_{:,j}=
\begin{pmatrix}
\sum_i\widetilde W_{ij}-\widetilde R_{0j}\\
\sum_i i\widetilde W_{ij}-\widetilde R_{1j}
\end{pmatrix}.
\]

| Exact nonzero syndrome | Decoded location | Numeric delta |
|---|---|---|
| \(S_0\ne0,\ S_1=iS_0,\ i\in\{1,2,3,4\}\) | \(W_{ij}\) | \(S_0\) |
| \(S_0\ne0,\ S_1=0\) | \(R_{0j}\) | \(-S_0\) |
| \(S_0=0,\ S_1\ne0\) | \(R_{1j}\) | \(-S_1\) |

Before writing, require a unique location, \(|\delta|=2^b\) with b inside the declared width, and consistency between the two reconstruction forms:
\[
v_{\rm original}=v_{\rm received}-\delta
=\operatorname{decode}\!\left(
\operatorname{raw}(v_{\rm received})\oplus2^b\right).
\]
Check the reconstructed column's ranges and both exact code equations. Under correct initial encoding, the single-cell bound and a truthful audit, this is the original column, including original R when a checksum bit failed.

This is **one-column validation**, not a claim that every column was scanned. Without a trustworthy locator, scan the protected columns. Under the stable sole-cell hypothesis there is exactly one nonzero column syndrome. A zero full audit in a MAC-only case authorizes no W/R writes.

The auditor must not use the potentially faulty MAC lane as its sole source of arithmetic evidence. Controller/host exact reads and verification are proposed resources within the explicit normal-verifier boundary, not a new address-binding mechanism or a claim that the hardware already supplies them.

### 3.3 Width and capacity are part of the guarantee

For four unrestricted signed INT8 weights:
\[
R_0\in[-512,508],\qquad R_1\in[-1280,1270].
\]
These require 10/12 signed bits; R16 is sufficient. The auditor must also handle a corrupted R sign bit and full raw values up to the R16 limits, not merely clean checksum magnitudes.

Two R16 symbols consume four bytes per column beside four bytes of W. This is **100% checksum payload overhead** in the illustrative group, before alignment/metadata. Two R32 symbols would add eight bytes. No physical OD-ECC capacity availability follows from these counts, and “two checks” does not mean two native INT8 operands/products: widened R execution may require a supported wider path or split byte planes.

## 4. Integer diagnostic inputs that preserve column information

### 4.1 Why ordinary inputs lose it

The runtime residual only gives \(h_t\delta x_j\). With all-one inputs, the same row and bit at any column produce the same syndrome. Equal activations collide; activations differing by a power of two can also exchange their role with the bit magnitude. A zero activation masks the fault.

The single-bit prior is narrower than arbitrary damaged-row inference. It permits a designed test input, but does not establish that a normal task input has diagnostic information.

### 4.2 Distinct odd inputs: one pass for up to 64 columns

**PROPOSED integer locator:** use \(x_j=2j+1\), j=0..63. Normalize the nonzero syndrome direction to its amplitude a:
- W row: \(a=s_0\).
- R0: \(a=-s_0\).
- R1: \(a=-s_1\).

Then
\[
b=\nu_2(|a|),\quad
j=\frac{|a|/2^b-1}{2},\quad
\operatorname{sign}(\delta)=\operatorname{sign}(a).
\]
Here \(\nu_2\) counts powers of two. Each activation is distinct, positive, odd and fits INT8. The odd part identifies j; the binary factor identifies b. The H direction identifies the weight/checksum row. Validate width, j range and raw-bit direction before using the guess.

**Primary literature precedent:** *FLARE*, arXiv:2605.08594v1 (2026-05-09), Sections 3–4, uses algebraic test inputs for permanent integer weight-register faults; its single-bit remark uses odd-prime divisibility. It assumes precomputed expected outputs, at most one faulty PE per column and exact wider accumulation. Its bounded-error assumption excludes the full sign-bit magnitude. [Original preprint](https://arxiv.org/pdf/2605.08594v1).

**Inference/proposal here:** for a strictly power-of-two error, stripping that factor directly permits all distinct positive odd codes, without pairwise coprimality. Combining that factorization with H also distinguishes fallible R rows. This is an adaptation of established diagnosis algebra, not a novelty or performance claim, and FLARE's permanent PE model is not the adopted retention model.

For k=64, \(\sum_jx_j=4096\). Conservative pristine bounds using \(|W|\le128\) are
\[
|y_i|\le524288,\quad |z_0|\le2097152,\quad |z_1|\le5242880.
\]
A W bit adds at most 16,256 to one data dot; an R16 bit adds at most 4,161,536 to one check dot. The listed computations and comparisons fit signed INT32. Different group sizes, k or representations need new bounds.

### 4.3 Larger k: encode column digits across probes

For this positive-odd alphabet, use
\[
p=\max(1,\lceil\log_{64}k\rceil),\qquad
x_j^{(q)}=2\big(\lfloor j/64^q\rfloor\bmod64\big)+1,\ q=0,\ldots,p-1.
\]
The same stored bit persists through the probes. All normalized amplitudes are \(\delta x_j^{(q)}\); their odd parts recover base-64 column digits. Two probes suffice for k=128, and up to 4096 columns algebraically. The pass bound is for this alphabet, not a universal minimum among all possible diagnostic vectors. Width limits still apply.

**Write boundary:** a probe result is only a location hypothesis. Audit the candidate column independently before flipping any storage bit. If a MAC-only fault fabricated a valid-looking probe amplitude, healthy storage yields no matching column syndrome. Never convert an output correction into a W edit.

### 4.4 Lightweight exact checks executed here

These are in-memory signature/arithmetic checks, not a queued simulator campaign, physical trial or device rate.

| Enumeration | Algebraic cases | Distinct signatures | Collisions |
|---|---:|---:|---:|
| k=64, all-one input | 8,192 | 128 | 8,064 |
| k=64, distinct odd input | 8,192 | 8,192 | 0 |
| k=128, two base-64 digit probes | 16,384 | 16,384 | 0 |
| k=64 odd input, signatures reduced mod 257 | 8,192 | 1,536 | 6,656 |

Each case enumerates t=0..5, j, every W8/R16 bit b and both numeric delta signs. These are possible signature labels; both signs are not two independently manifested faults on the same fixed stored bit/polarity. They include W/R sign-bit magnitudes.

A modulus can discard the needed bit information. For the same W row, \(16\cdot15=240\) and \((-1)\cdot17=-17\equiv240\pmod{257}\), so columns 7/8 and different bit/direction labels collide. The exact locator does not use modular reduction.

A separate one-fixture raw-bit column audit used
\[
W_{ij}=((71i+13j)\bmod256)-128,\quad i=0..3,\ j=0..63,
\]
with R exactly encoded in signed16. Every targeted bit was XOR-mutated once, decoded as the actual signed value, and audited independently: **4,096 raw-bit cases, zero ambiguous locations and zero wrong numeric reconstructions**. This checks one deterministic fixture, not all matrices, retention timing, actual writeback, or FP8. No probability estimate is attached.

Reproduce signature enumeration by forming \(h_t(\pm2^b)x_j\) (or concatenating probe pairs), deduplicating exact integer tuples, then repeating with each coordinate reduced mod257. Reproduce the fixture audit by recomputing its six-entry column syndrome after one raw-bit mutation and applying Section 3's direction decoder. JavaScript integer values stayed below its exact-integer limit.

## 5. A conditional bridge to FP8 storage repair

### 5.1 The integer locator is not an FP8 locator

**Source-backed format facts:** the FP8 paper specifies E4M3 and E5M2 bit fields, signed zeros and special values; finite E4M3 reaches 448 with minimum subnormal \(2^{-9}\), while E5M2 reaches 57344 with minimum subnormal \(2^{-16}\). [Micikevicius et al., v2, 2022-09-29, Section 3/Table 1](https://arxiv.org/pdf/2209.05433v2). Distinguish these formats from other FP8 variants; [ONNX's official format descriptions](https://onnx.ai/onnx/technical/float8.html) include E4M3FN and unsigned-zero variants.

**Derived limits:** a finite sign flip gives \(\delta=-2w\), not generally a power of two. Sign flips of 3 at activation 1 and 1 at activation 3 both produce amplitude −6. The same diagnostic residual therefore need not identify the FP8 column. An exponent bit can change scale or create a nonfinite value. A +0→−0 sign-bit upset changes raw storage with zero numerical delta. These are in-scope raw-cell consequences, not address/control examples.

Also, an arbitrarily corrupted finite FP32 R can be so large that subtracting it loses the intended small checksum in FP32 or even FP64. Merely widening the verifier does not establish exact corrupted-state diagnosis.

### 5.2 Exact clean checksum encoding for one specific E4M3 group

**New analytic proposal; no FP fault campaign:** consider the signed-zero, finite/NaN E4M3 variant described above, four finite weights per column, C=(1,i), and **binary32 R**. Fix scale=1 for the derivation; any shared power-of-two scaling needs its exponent/underflow bounds verified separately. Per-row arbitrary scales or another quantizer are not covered.

Every finite E4M3 value is an integer multiple of \(2^{-9}\). Therefore
\[
|R_0|\le1792,\quad |R_1|\le4480,\quad
2^9|R_1|\le2293760<2^{24}.
\]
Each term and partial sum has the same dyadic lattice and stays within that conservative magnitude bound. Binary32's 24-bit precision can represent these clean products/sums exactly, provided no flushing or intervening requantization changes them.

This proves an **exact clean per-column encoding contract**, not exact runtime GEMV dot products. E5M2 has no corresponding blanket binary32 result: \(57344+2^{-16}\) loses its smaller term at binary32 spacing \(2^{-8}\). Larger groups, other C coefficients, different scales or R widths need separate proofs.

### 5.3 Raw-bit candidate decoding avoids arithmetic on damaged FP values

**PROPOSED restricted clean codebook:** adopt finite original E4M3 weights with a fixed **canonical +0** representation, and deterministic canonical +0 for zero R. Store the two exactly generated binary32 R values. Canonicalization, R32 and this variant are not selected project decisions. If original signed-zero identity must be preserved without such a policy, the following raw-bit guarantee does not apply.

One column is four weight bytes plus two R32 words: **96 bits / 12 bytes**. Define its clean encoding B(W). Different canonical finite encodings denote different numerical values.

**Derived conditional theorem:** this raw codebook has minimum Hamming distance at least three. Suppose two distinct clean column images differed in at most two raw bits. They would differ in at most two numerical symbols, by injectivity of the canonical finite encodings. Their nonzero numerical difference d would satisfy Hd=0, contradicting independence of every H column pair. Therefore radius-one raw-bit neighborhoods do not overlap.

A candidate decoder can:
1. Capture a stable 96-bit column snapshot.
2. Enumerate the unchanged image and each of its 96 one-bit flips: **97 candidates**.
3. Reject candidate images with nonfinite or noncanonical original encodings.
4. Generate R from each candidate W using the fixed exact clean recipe.
5. Compare both generated R **raw bit patterns** to the candidate R; accept exactly one valid image, otherwise abstain.

Generated candidate checks never overwrite received R or the pristine classification reference during search. They test a hypothesized original codeword; only singleton validation can authorize the repair.

The observed image itself can contain NaN, infinity or negative zero after an upset. Do not discard it before enumeration: it may be one bit away from a valid original. The decoder never subtracts a huge damaged FP32 coefficient. The unchanged candidate handles no fault or exposed cells with no manifested change.

This gives an **analytic at-rest, at-most-one-bit recovery result under the restricted codebook**. It does not cover arbitrary clean NaNs, noncanonical signed zeros, rounded R generation, faulty metadata or two-cell corruption. It does not decide whether runtime residuals trigger diagnosis, select a threshold, establish application quality or validate an implemented decoder.

**Architecture consequence:** before adopting extra rows or full-model integrity guards, evaluate whether a fixed exact FP8 checksum recipe can provide the intended storage code. This candidate retains the two numerical checks, but makes their representation and clean-encoding rules explicit. It needs no model-sized hash/reference mechanism under its stated single-cell bound. A pristine reference is still retained by the experiment classifier and charged if a runtime reload uses it.

R32 storage adds eight bytes to four weight bytes: **200% checksum payload overhead** for this group. Candidate enumeration and exact encoding have controller/host work and read traffic. Availability inside reused OD-ECC redundancy and existing high-precision checksum execution are open, so this is not a low-cost hardware claim.

**Verification scope:** Sections 5.2–5.3 are mathematical derivations reviewed independently, not executed FP8 correction tests. All FP calibration/quality/correction campaigns remain deferred. No codec, canonicalization or precision is promoted to an adopted design.

## 6. Rewrite and retry without mis-modeling recurrence

### 6.1 Minimal in-scope recovery procedure — PROPOSED

Keep diagnosis, storage repair and output recovery as distinct outcomes:

1. The ordinary single metadata T governs task output acceptance. A residual above T initiates recovery; an optional scheduled storage audit has a separately declared cadence.
2. Discard or hold the failed task's outputs, preserve its normal input and stop consuming the affected repair unit.
3. Use a trusted storage audit to find/confirm the corrupted column. An integer odd probe can suggest a column, but it does not replace that audit.
4. If the audited storage is clean, make **no W/R writes**. In a MAC-only case, restore accumulators and attempt the qualified compute-recovery policy.
5. For a uniquely valid single-bit storage candidate, rewrite the corrected logical word using the ordinary correct write path. Keep the other coefficients intact; do not broadly regenerate R from suspect W.
6. Read back the destination word as raw bytes and revalidate the column. Record physical write/read granularity. A larger write unit requires preserving and checking its unaffected bytes.
7. Reset **all data and checksum accumulators/affected partial state**, then retry with the original normal input. Adding MAC work atop old partials is not retry.
8. Bound diagnosis/rewrites/retries. Repeated failure ends in explicit uncertainty/failure or an independently specified supported fallback, not a fabricated correction success.

Under the sole-bit model, the checksums carry restoration information; an independent immutable model image or full publication framework is not automatically required. Reload of original content remains a comparator/fallback if exact local reconstruction is unsupported, but its source, traffic and correctness assumptions must be explicit.

This protocol assumes truthful raw reads, writes, metadata and audit arithmetic, and a stable captured unit. Those assumptions are the current boundary, not additional primary fault modes. Permanent stuck cells, arbitrary selectors and broad source corruption are not used to force new hardware requirements.

### 6.2 Fixed-polarity retention events are sets, not repeated XORs

**Primary literature facts:** BEER explains true cells' charged logical 1 and anti cells' charged logical 0, with retention charge loss yielding different raw logical directions. Its tested LPDDR4 layouts varied among vendors; no universal LPDDR6 layout follows. [BEER v1, 2020-09-17, Sections 3.1–3.2 and 5.1.1](https://arxiv.org/pdf/2009.07985v1).

AVATAR shows VRT cells switching high/low retention states and a changing active pool; some cells stay vulnerable for long periods. Its ECC/scrub plus refresh policy is a reference, not PIEC's chosen recovery. No measured rate, scrub interval or refresh margin is transferred. [AVATAR, DSN 2015, Sections III and VI](https://www.istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf).

**Model proposal:** for a chosen cell, retain its raw coordinate and logical charge-loss destination d. A retention event sets the bit to d only when the currently stored state is vulnerable. Reads do not randomly choose a new cell and do not XOR the bit again. A correct rewrite restores the intended state; later exposure may set the same bit to d again.

For example, word 10 with bit0 susceptible to 0→1 follows:
\[
10\xrightarrow{\rm exposure}11
\xrightarrow{\rm read}11
\xrightarrow{\rm read}11
\xrightarrow{\rm correct\ rewrite}10
\xrightarrow{\rm no\ new\ exposure/read}10
\xrightarrow{\rm renewed\ exposure}11.
\]
This tiny state receipt was checked in memory as event values. It is not a measured VRT schedule. An exposed cell already at the discharged logical state can have **no manifested mutation**; preserve that denominator.

A rewrite/readback success is evidence of current restoration, not elimination of weakness or a guaranteed future retention interval. Absence of recurrence during a finite episode does not identify a one-time upset conclusively. Log exposure, time since rewrite and whether recurrence happened before readback, between readback and retry or after successful reuse.

Recurring retention differs from permanent stuck-at: immediate correct write/readback can succeed, then charge loss recurs. The initial scope does not require a permanent-cell retirement scheme. If recurrence repeatedly defeats the chosen bounded schedule, record exhaustion/failure; any changed placement/refresh/fallback is a separately specified candidate, not an automatically selected mechanism.

### 6.3 Detection remains distinct from repairability

A cell with \(x_j=0\) may produce the correct current output while remaining damaged. Residual at or below T can also avoid repair. Nothing here changes the confirmed task acceptance policy or says every raw cell initiates recovery.

At-rest code membership/raw candidate validity is a structural decoder condition, not a second numerical/task tolerance. Storage-audit cadence and coverage remain open. Whole-storage checks on every task are not assumed free. MAC-only persistent failures need their own faultable-checksum schedule/restore design; the cell decoder does not prove full-lane recovery.

## 7. Secondary two-cell stress: bit plausibility is not a broader guarantee

**Scope classification:** the following initiates two independent stored-cell faults. It is a permitted later stress candidate, outside the one-cell primary guarantee. It does not refute Section 3's theorem or require restarting hashes/selector protection.

Original column:
\[
W=(0,2,2,0),\quad R=(4,10).
\]
Flip W row1 bit2, 0→1, and R0 bit1, 0→1:
\[
\widetilde W=(4,2,2,0),\quad \widetilde R=(6,10),\quad S=(2,4).
\]
A one-cell decoder identifies row2 delta +2. Changing its received value 2 to 0 is itself a plausible one-bit repair:
\[
W_{\rm wrong}=(4,0,2,0),\quad
CW_{\rm wrong}=(6,10)=\widetilde R.
\]
The wrong matrix passes both exact parity and raw-bit plausibility. This tiny integer witness was evaluated in this pass.

**Implication:** a single-cell prior has operational content. If later coverage includes two independent cells, assess abstention or a suitable stronger code under that revised contract. Do not relabel this compound initiation as one physical cell, use it to invalidate bounded decoding, or automatically adopt a third checksum.

## 8. Decision-oriented next experiment — PROPOSED only

The next useful software experiment is **actual single-cell repair plus completed retry**, not more sampling of an ideal output-check oracle. This report records the plan; it neither changes QUEUE nor approves/executes a job. It reconciles prior source/recovery suggestions with the current narrower scope.

### Exact integer Stage A

- m=4, k=64; the deterministic W fixture from Section 4.4, exact R=CW stored signed16, data/check accumulators signed32, independent classifier signed64 or arbitrary precision.
- C sum/weighted rows. T=0 is the exact-reference comparator, not the FP threshold. Do not clamp −128.
- Enumerate all **4,096 W/R raw bit locations**. Run fixed 1→0 and fixed 0→1 exposure cases separately. Across the two controlled runs there are 8,192 exposed cases, of which 4,096 manifest a change for this initial image. This constructed symmetry is not a physical polarity mixture.
- Task inputs: all ones; one-hot at column0; all zeros. Keep no manifested mutation, manifested-but-no-output-effect and affected-output cases separate. Add the positive-odd diagnostic only in its comparator.
- Start each independent trial from pristine W/R. Carry the selected cell, direction and changed value throughout that trial's reads/reuse/retry. Correct reference images classify outcomes but never manufacture a runtime alarm or repair.

Compare:
1. **Output-only correction/reset-retry:** preserve corrupted storage; record output recovery separately from persistent raw-bit damage.
2. **Trusted full storage audit and local rewrite:** find the corrupted column, apply the single-cell decoder, fresh word readback plus column verification, reset and retry.
3. **Odd locator plus trusted candidate-column audit:** run the integer diagnostic, validate the suggested column independently, then use the same write/readback/reset budget.

For each method use **at most one corrective word rewrite and one reset computation retry** after the first alarm. Verification failure or a second task alarm terminates the case as uncertain/repeated failure. A non-alarmed task receives no oracle-triggered repair. A MAC-only clean-storage case may use one reset/retry, never a storage write.

### Temporal event cases

Use named exposure points, with no unmeasured time-to-failure distribution:
- One-time manifested fault before the first task, remaining across repeated reads.
- Recurrence after correct rewrite but before verification.
- Recurrence after verified readback but before retry consumption.
- Recurrence after a successfully recovered task, during later reuse.
- Exposed cell already at the retention destination, with no bit change.

Set the cell to the direction's destination; do not XOR on reads. Keep the same position/polarity through each recurrence episode. The simplified event placements are controlled timing stresses, not a calibrated VRT model.

Add a **separate MAC-only diagnostic control**: on clean storage, invert one product sign in row1 at an explicit operation where the product is 2, producing an output delta −4. It can resemble a W bit signature, but independent storage auditing must produce no W/R write. Label it a current operation-level proxy, not the final MAC catalogue or a full-lane guarantee. Any persistent lane comparator later needs its own faultable-checksum footprint.

Preserve the two-cell Section 7 witness as a separately labeled boundary test, not part of the primary success denominator.

### Outcomes, pass criterion and decision

Record raw cell/bit/polarity; manifested mutation; current and later intended-output correctness; W versus R diagnosis; exact word restoration/readback; storage still damaged after output correction; requested/completed retry; recurrence count; repeated failure; budget exhaustion; bytes read/written; diagnostic products; audit work; and exposure ordering.

**Success for the stable single-cell repair contract:** every correctly detected/stably audited manifested bit has exact decoded location and restoration; MAC-only controls make no storage writes; verified restoration precedes reset/retry; recurrent cases either complete within the declared event/budget contract or terminate explicitly. Zero wrong output acceptance cannot be obtained by secretly using the classifier to trigger repair. An inactive/no-alarm storage fault is retained as such, not labeled repaired.

A supported misrepair rejects the decoder/representation/audit implementation. Recurrence after verification is recorded as renewed corruption, not proof that the prior snapshot was wrong. Failure to trigger for zero activation is expected and exposes the unresolved audit-cadence question.

**Design-changing comparison:** if probes require more local computation and movement than a direct trusted scan, keep full audit as the recovery baseline. If they substantially reduce constrained host-link reads while preserving independent validation, retain the locator as an optional recovery accelerator. Decide from counted traffic/work and later realizable commands, not a presumed “one-pass” latency advantage.

This is a bounded CPU correctness scaffold proposed for future review; no large sampling/server/GPU/RTL campaign is launched here. The FP8 raw-code candidate requires a separately reviewed encoding choice and future validation consistent with the existing deferral. It is not silently added to this integer job.

## 9. Cost, assumptions and unresolved risks

For the integer comparison group, a full audit reads \(8k\) payload bytes: four W8 and two R16 symbols per column. The candidate-column audit reads eight bytes; a probe still evaluates the group and reads its operands locally. With p full probes, there are \(p(m+r)k\) logical dot-product terms before projection/audit work. For k=128 and p=2 that is 1,536 terms. Native execution of R16/R32 and any byte planes must be charged.

Logical repair writes one W8 or R16 word and reads it back; physical granularity may be larger. The FP8 candidate snapshot is twelve bytes and has 97 raw candidate images; full storage discovery still requires knowing or scanning the column. No free trustworthy snapshot buffer, control command, extra parity capacity or hardware latency is assumed.

| Assumption | Exact implication / unresolved risk |
|---|---|
| Correct original encoding; at most one manifested raw bit in the repair unit | Local code reconstruction restores original; two-cell misrepair lies outside this bound |
| Trusted x, metadata, format/scales and audit/write path | Matches the initial boundary; protection implementation remains open |
| Stable stored image during diagnostic capture | Probe/audit refers to one state; recurrence/exposure during capture must be logged |
| Exact integer widths or the restricted exact FP8 clean codebook | Saturation, modulo alias and rounded checksum encoding cannot inherit the theorem |
| Canonical finite FP8 policy if the raw-bit theorem is used | Signed-zero/NaN freedom can invalidate its injectivity; policy is not adopted |
| MAC fault does not contaminate authoritative storage audit | Prevents a computation alarm from damaging healthy W/R |
| Correct rewrite/readback and accumulator reset | Establishes current restoration and a genuine retry, not healing of a weak cell |
| A declared recovery budget and terminal state | Repeated failure remains visible; no independent retry-success probability is assumed |

The remaining architectural decisions are representation/scale/zero policy, physical W/R layout and accessible redundancy, independent audit feasibility, normal and diagnostic checksum execution widths, storage-audit cadence, retry/recurrence exposure policy, and realistic MAC modes. Actual recurrence rates, LPDDR6 polarity layout, refresh/temperature behavior, FP quality and hardware costs remain unmeasured.

**Explore recommendation, still PROPOSED:** use exact local single-cell storage reconstruction as the narrow recovery baseline, with an original-reload comparator where needed. Keep the integer odd locator optional and investigate the restricted FP8 raw-bit codebook analytically before selecting a precision or canonicalization. Continue separate MAC work on realistic faultable-checksum footprints. Broader identity/selector mechanisms remain deferred/out of current scope.

## 10. Read ledger and execution receipt

All repository reads used **main**. Required context/core/CURRENT were read first; further reads were limited to CURRENT's named active notes, workflow, queue, two synthesis reports, audit and campaign README with its expressly named full synthesis. No unlinked meeting, source-code, PDF directory or whole-repository scan was performed.

| Input | Observed blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/RESEARCH_CONTEXT.md) | 7df777ec77efa1fc7e958581a52be5166415d90b |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/CURRENT.md) | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/CLAIMS_EVIDENCE.md) | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/OPEN_QUESTIONS.md) | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/ROADMAP.md) | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/AGENT_WORKFLOW.md) | 86c5bc87d58db1a2bc6a126fd1e437f909fe1b41 |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | e13238bfd0ad9bdee66ab3dc9f2171ca882583cb |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | 5a20848ea3391d35ee2a68120b32428d60564f4c |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/QUEUE.md) | 3df8903eb1edc6c028517b0a1aded9b19a53c391 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | 992d021ea4ba65873099c846c7b4903810307e68 |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | 7239785db0a0786115711972f49600c47bdc76cc |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | eb4c230325364014f813d012fd3c0688bd7b5013 |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-08_repository_audit.md) | a4f24487719f43c6320b2c46e25f3fd82b5b8cc7 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94 |

Unchanged linked inputs were verified by fresh blob identities against previously read contents. The first 42,322 characters of QUEUE exactly matched the previously read queue; the new 22,623-character addition and both newly linked synthesis reports were read. Their historical priorities were reconciled with CURRENT's later daytime disposition.

**Executed in this pass:** narrowly scoped reads, primary-source literature verification, exact algebra/signature enumeration, the one-fixture 4,096-bit audit, a tiny retention-state receipt and the two-cell boundary witness. No repair protocol implementation, queued campaign, actual retry execution, FP fault validation/calibration or hardware measurement was performed.

**Write scope:** only this dated Explore report, directly on main with exact readback and a single-file commit check. Context, core, CURRENT, QUEUE, existing reports and scheduler settings are untouched.
