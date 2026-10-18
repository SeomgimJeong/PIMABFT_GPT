# PIEC nightly Alternative Search — raw-bit location and original-reference recovery

- **Date:** 2026-10-19, Asia/Seoul; heartbeat 2026-10-18T19:58:04.920Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `896693b70f6bf88da621146b6fc53c3c5237395e`.
- **Disposition:** analytical alternatives, all **PROPOSED**. No implementation, approval, campaign, native FP8 codec, calibration or canonical promotion.
- **Finding:** **yes, genuinely competitive conditional alternatives were found.** A protected binary location fingerprint can replace numerical storage localization with a representation-independent bit locator for 2–3 allocated reference bytes/group in the illustrated K32 layouts. A pristine-source raw-word/column query offers a different recovery path when that source actually exists. A two-bit count checksum is a smaller partial discriminator, with a concrete remaining ambiguity.

The relevant design choice is **what additional original information to retain or fetch**. Repeating a healthy computation on the same ambiguous received image cannot supply it. These alternatives retain the numerical checksum/correction/retry research direction and single static T; they change the storage-repair layer, not the task-tolerance policy.

## 1. Current candidate and the stress-pass decision

Tonight's [Explore](2026-10-19_01_explore_independent_parity_write_authority.md) qualifies one protected original whole-group parity bit p0, an independent original-byte witness, and an unavoidable fresh write gate. Odd parity establishes the cell branch only under a globally exclusive cell-or-MAC transaction. It then permits a **nominally correct** P/Q locator on otherwise exposed hardware. In MAC-only episodes d=0 blocks fabricated storage writes.

The exact integer instance remains valid: W8, P16/Q16 through G16, P16/Q24 from G32; each consistently captured column has distinct exact W/P/Q single-bit signatures. PE evaluates the wide locator alongside parity; PL does a parity-only scan and, after odd evidence, a fresh full locator scan. TW and two complete disjoint auditors DA remain comparisons. [Queue](../../30_experiments/QUEUE.md#exp-20261018-01--repair-authority-freshness-and-known-cell-recheck).

Tonight's [Stress](2026-10-19_02_stress_parity_locator_ambiguity.md) does not refute that qualified theorem. It demonstrates why an intended FP port cannot inherit the exact locator:

- Define a hypothetical correctly rounded E4M3FN W / FP32 R code with P=RN32(sum W), Q=RN32(sum iW). At G16/32/64, an original with W1=t=2^-9 and all other rows448 differs from the W1=0 original in exactly two physical bits: W1 bit0 and one P bit. Q is identical; protected whole-image parity is identical.
- Received Z has W1=0 and the larger original P. One history clears W1; another sets the P bit. Both are single-cell histories, give the same Z and p0, and have legal one-bit repairs. The naive P-axis repair is wrong in the first history yet passes parity and rounded-code revalidation.
- Exact numerical widening is not raw capture: E4M3FN0x00→0x02 changes one physical bit, but its exact FP32 representation0→0x3b800000 changes six. Parity of widened numerical words can miss the event.
- At G128/256 the reported t/448 family instead has unchanged rounded P and Q but different p0. Odd plus a numerically CLEAN locator must end DUE in the current policy. Do not claim the G16/32/64 ambiguity monotonically extends to those larger groups.

A wider or duplicated healthy evaluator cannot recover original identity absent from its inputs. Nor can a different numerical T turn overlapping one-bit neighborhoods into unique repairs. The alternatives below add information explicitly.

## 2. Alternative A — protected raw-bit location fingerprint

### 2.1 Known construction, newly decision-relevant comparison

**PROPOSED reassessment of an established binary-code construction.** Number every physical W/R bit by a fixed one-based label j=1,...,n, with n=8L for the declared raw image. Include all stored R sign/high bits. Freeze, during correct original encoding,

p0 = XOR of all original raw bits,
sigma0 = XOR of the binary labels j whose original raw bit is1.

Let m=ceil(log2(n+1)); sigma0 has m bits. The extra overall parity plus indexed parity checks are the familiar Hamming checking-number idea, not new coding theory. The current proposal places the reference fields in the declared protected metadata boundary and applies them to the existing W/R image.

This is a fresh comparison against **tonight's FP ambiguity**, not a claim to have invented a raw ECC sidecar. It makes the storage locator independent of rounded numerical-code validity and of an odd-parity inference that an exposed MAC engine is healthy. Actual protected reference capacity and the independent raw checker remain OPEN.

### 2.2 Independent capture, decision and write

From a complete trusted original-format raw capture Mhat compute

d = parity(Mhat) XOR p0,
s = XOR_{j:Mhat[j]=1} j XOR sigma0.

Use this exact structural decoder:

| Observed syndrome | Action |
|---|---|
| d0,s0 | Clean for the declared zero/single-bit storage slice; numerical MAC validation remains separate |
| d1 and 1<=s<=n | Supported sole changed raw bit is label s; reverse exactly that bit |
| Any other combination | Unsupported/DUE, no write |

One-based labels deliberately reserve s0 as ineligible for a data-bit repair. Finish the complete current scan before granting a write; do not act on a partial indexed sum. Consume the evidence after repair/abort. A clean fingerprint certifies historical storage operands only when every relevant operand capture precedes that location's raw audit capture and no restoring write erases the interval. A bit arriving after its audit capture may leave latent dirty storage without changing already captured operands; later reuse still requires validation.

Retain the located captured raw word and its expected corrected word, or perform the explicitly charged fresh raw read needed for the write unit. Preserve neighbors, perform the actual one qualified corrective write, read back the expected complete raw word and verify the repaired image under the chosen final-check policy. Never regenerate either reference from suspect data.

The direct proof is short. A sole changed raw bit c contributes exactly

(d,s)=(1,c),

regardless of whether it changed0→1 or1→0 and regardless of its numeric interpretation. Reversing c restores the original bytes. Two distinct raw-bit changes a,b give

(d,s)=(0,a XOR b), with a XOR b!=0,

so this decoder rejects every two-raw-data-bit change. This latter fact is a code boundary, not an expansion of the primary campaign.

For the Stress originals differing at W-label a and P-label b, their indexed references differ by a XOR b!=0. They therefore cannot share both p0 and sigma0. The additional metadata supplies the information the one-bit fingerprint lacks. A numerically invisible W change at G128/256 is also directly located.

The raw checker, reference fields, bit-label enumeration, write-inhibit and write primitive must remain outside the allowed MAC footprint. An exposed MAC summation masquerading as XOR is ineligible. Unlike the current parity-to-P/Q proof, **the storage-only authority argument does not need odd⇒healthy-MAC inference**: the protected binary checker determines the original raw bit directly. This observation supplies no simultaneous cell+MAC **output** guarantee. The numerical mechanism and the current separate fault slices remain unchanged.

### 2.3 Exact format coverage, reference limits and failure boundary

The locator does not decode FP8 or FP32, normalize signed zeros, interpret NaNs, subtract numerical deltas or round coefficients. It restores original raw bytes, including representation bits a numerical checksum may ignore. An originally exceptional numerical result does not thereby become publishable; preserve the existing conservative validity/output rules.

The references are **protected**, not arbitrary additional unprotected code coordinates. These standalone reference fields must not be advertised as a complete SECDED implementation covering data and all unprotected metadata. A conventional full-code encoding needs an appropriate check-coordinate allocation and its own decoder/protection account. Here reference protection, address/index state and transport are explicit costs.

With the one-based decoder a lone p0-reference flip would produce d1,s0 and be rejected; a lone sigma0-reference flip would produce d0,s!=0 and be rejected. Those isolated rejection controls do not prove universal metadata fault coverage or replace protection.

No guarantee beyond the stated raw-bit bound follows from a zero recheck. Raw errors at labels1,2,4 yield d1,s7. A single-error decoder flips healthy bit7, leaving four wrong bits with zero fingerprint. Labels1,2,4,7 are invisible together. Three/multiple bits remain out of the primary model.

### 2.4 Whole-group cost at each G

Use K32. The packed integer column has B_R=4 bytes through G16,5 thereafter; its L_i=(G+B_R)32. The **separately hypothetical** FP8/twoFP32-R image has L_f=(G+8)32. The FP layout is a capacity/raw-byte comparison, not adoption of its rounded numerical code or codec validation.

| G | Integer L_i bytes | Integer reference bits | FP image L_f bytes | FP reference bits | Allocated reference bytes |
|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 13 | 384 | 13 | 2 |
| 8 | 384 | 13 | 512 | 14 | 2 |
| 16 | 640 | 14 | 768 | 14 | 2 |
| 32 | 1,184 | 15 | 1,280 | 15 | 2 |
| 64 | 2,208 | 16 | 2,304 | 16 | 2 |
| 128 | 4,256 | 17 | 4,352 | 17 | 3 |
| 256 | 8,352 | 18 | 8,448 | 18 | 3 |

These are m+1 bits and ceil((m+1)/8) bytes **per group**, not per column. Compared with the existing one-byte parity allocation, the increment is1 byte through G64 and2 bytes at G128/256. Alignment and actual metadata protection can increase it.

Canonical R is retained. At G256 the integer R+reference payload is163B versus161B for P/Q plus allocated parity; the hypothetical FP R+reference payload is259B versus257B. This is not a claim that total reliability overhead is3B or that array redundancy is physically available.

All L raw bytes must still be observed. A straightforward independent implementation visits n bits, XORs the m-bit label for each set bit and maintains parity. Worst-case work is n bit tests plus at most n label-XOR updates, with trusted index/control state. Parallel masks/tables may change this cost but need their own implementation account. It is more work and a larger trusted checker than a single parity fold, while avoiding the storage layer's wide numerical P/Q evaluation and candidate search. Comparing bit operations with wide terms does not establish cycles or area.

**Eager indexed audit:** compute d/s from each original full scan. The current clean2L and late FULL3L array-read terms remain; indexed work I replaces storage P/Q locator work A. Advantage requires actual I<A plus reference/routing/protection costs.

**Lazy indexed audit:** preserve the parity-only clean scan and store sigma0 from original encoding. On fresh odd evidence, perform a full fresh indexed raw scan, recomputing both d and s before any write. Persistence/no intervening rewrite preserves the positive branch. It retains PL's extra L on that branch and its late FULL4L term; it removes rounded-localizer ambiguity and wide locator work, not the reread.

Holding the target word until complete scan end requires a retained word/unit or a fresh target read; charge it. A compact witness is not a hidden full W copy. Input/output retention and matching numerical replay remain as before.

**Competitive condition:** raw access and a protected small binary checker are feasible, and extra reference/check work is affordable relative to a qualified numerical locator. This is particularly meaningful where the FP numerical locator must abstain because of the demonstrated ambiguity. It does not improve an already valid integer locator's correctness for free.

## 3. Alternative B — fetch an original raw word/column instead of guessing a repair

**PROPOSED different recovery formulation:** retain the small independent detector and numerical code, but obtain repair authority from an independently pristine original backing image on demand. This exchanges additional steady-state reference bits/local decoding for source availability and recovery transport.

The source must contain the **same originally encoded raw W/R image**, with the intended format/scales/model and exact R words. It cannot be the same damaged array, a numerical copy that loses raw bits, a newly generated R from dirty W, or an unqualified source outside the stated protection boundary. If only pristine W is retained, regeneration of original R requires an explicitly matching encoding procedure; that capability is not assumed here.

No such backing facility is established by the repository. Its protection, storage, raw transport and latency remain OPEN. This is a conditional alternative to evaluate when the system already retains an authoritative model image; do not silently charge that copy as free.

### 3.1 A proposal can suggest addresses without being a nominally correct locator

After current complete independent odd parity and budget qualification:

1. Let the local code or a bounded search propose raw-word addresses. The proposals are hints, not storage-write warrants.
2. At each address obtain the authoritative **original raw word** and compare every bit of that word to a coherent fresh resident raw word from the declared image. The comparison and source transfer are independently protected; this proposal does not silently derive their correctness from a suspect P/Q result.
3. Equality grants no write; it only rules out that queried word. Failed hints consume source-query budget, not the repair allowance, and must neither clear odd evidence nor manufacture a new grant. An exact one-bit difference supplies a concrete original-value witness. A multi-bit disagreement or unqualified source ends DUE.
4. Finish the predeclared global qualification and permit the one supported repair. Capture, preserve and verify every physical write-unit neighbor; if an entire unit is copied from the source instead, fetch/compare/charge that full unit. Verify readback. Clear cell-induced owner diagnoses and invalidate all affected old values/operand captures.
5. Patch/replay matching native work with original x, then perform the existing ordered final validation within the same bounded budget.

There is no need to infer the last location by elimination. If the proposal list is incomplete, failed queries lead to DUE or a separately specified full-source comparison. **A wrong or incomplete rounded P/Q locator loses availability rather than authorizing a misrepair.**

Under the sole resident-bit model, an authoritative original/resident one-bit disagreement is the actual changed bit. In a MAC-only episode the independent parity gate gives no write permission, and resident/source equality cannot create such a warrant. Source/fetch/comparison/write authority must be outside the exposed MAC graph.

A full source-column comparison can avoid proving a complete bit-candidate list: compare every captured word of a genuinely suspect column with its authoritative original, require the unique one-bit difference, and repair it. A healthy canonical rounded-code scan can identify a changed column when its residual is nonclean, even if it cannot choose the bit within that column. If every column is numerically CLEAN, whole-group parity gives no column index; use a full source comparison or DUE. Do not charge a free one-byte lookup for all faults.

### 3.2 The exact Stress ambiguity and charged transport

For Z, first query original W1:

- If the original raw byte is0x01 while resident W1 is0x00, that one-bit difference proves the W repair.
- If original W1 is0x00, there is no warrant at W1. Query original P. The relevant raw FP32 bit differs and proves the R repair.
- If the source/evidence does not support either declared branch, abstain; do not choose an original from numerical preference.

The named two-history fixture needs1B original payload in its W branch and at most5B across two word queries in its P branch. These are **payload**, not actual bus traffic: request framing, address/latency, minimum read units, local resident reads and return protection add cost. At an illustrative16B source read unit, two separate word queries may cost32B before framing; adjacent/gathered access depends on the actual layout.

Alternatively fetch the full source column: FP8 plus twoFP32-R uses G+8 original bytes, giving24/40/72B at the three Stress sizes G16/32/64. That can be simpler than candidate enumeration. Full-source fallback costs L_f=(G+8)K payload and an additional trustworthy source image of at least that capacity. At G256,K32 that is8,448B before source protection.

A full-block **reload**, rather than comparison plus a single-word repair, is a distinct comparator with multiple physical writes and a larger invalidation cover. It does not inherit the current one-word write budget; specify one bounded reload transaction and all its writes before any proposed execution. The conservative word/column comparison above can retain the original one qualified word rewrite.

The local full raw detector scans remain. The source does not heal a recurring cell; a new same-cell exposure before/during patch is still caught or ends DUE at final validation. Original-source correctness also cannot validate a stale pre-repair operand buffer.

### 3.3 No fresh arithmetic can replace missing original information

Stress's two histories have identical resident Z, p0 and ordinary metadata. Every healthy probe using only that state receives identical operands. Its output is identical under both histories; this remains true for an adaptive sequence or a randomized scheme with the same random choices.

A supposedly discriminating x helps only if an independently original expected response is supplied. That expected response is the additional reference information, not a consequence of another PIM computation. Reset, higher precision, more identical captures or selecting a likely polarity cannot reconstruct the absent original identity.

**Competitive condition:** a trustworthy original raw source exists with acceptable access cost, especially if errors requiring it are rare in actual measured traces or reference metadata/local checker capacity is constrained. No error probability is assumed here. Compare actual source calls/bytes and DUE against A's extra protected bytes and indexed work.

## 4. Smaller two-bit comparators — useful filters, not general locators

These options change a meaningful small-metadata trade-off and supply discriminating controls. They are not ranked as universal solutions.

### 4.1 Split W/R parity

Replace global parity by protected pW=parity(raw W) and pR=parity(raw R), or equivalently keep global parity plus pW. A sole bit produces a one-hot sector discrepancy; candidate writes must target the odd sector.

This distinguishes the **two named** Stress originals, whose differing bits lie in W and P. It blocks the tempting P repair when only W is odd. It does not prove that the received image has exactly one compatible W candidate over the whole FP code universe. The reference adds one logical bit; actual allocation may remain one byte, with protection/check costs still charged.

### 4.2 Raw ones-count modulo four

An established modular-sum alternative stores

c0 = popcount(original raw image) mod4,
delta = (popcount(captured raw image)-c0) mod4.

For a sole observed bit, delta1 means a gained1 and a supported repair must clear a captured1; delta3 means a lost1 and repair must set a captured0. Delta0 gives no write authority, delta2 is unsupported. The low bit is ordinary parity. Two reference bits therefore add one logical bit over the present check.

The raw fold can maintain Boolean state (lo,hi) for each input bit b:
lo_new=lo XOR b;
hi_new=hi XOR(lo AND b), using the old lo.
Do not implement it through the suspect MAC accumulator.

The two named Stress originals differ by two added ones, so their modulo-four references differ. In the W-clear history, clearing P again cannot restore c0: the tempting wrong repair has the wrong direction. This separates those histories and blocks that candidate; it does **not** prove full candidate uniqueness without an independent complete decoder argument.

### 4.3 Concrete remaining same-sector, same-direction ambiguity

At G16 let all rows be448 except:
- original A: W3=t,W4=0;
- original B: W3=0,W4=t;
with t=2^-9.

Both have rounded P=6272+t, raw0x45c40004. Their weighted base is448(136-3-4)=57792. Adding3t or4t rounds to the same Q=57792+4t, raw0x4761c002.

The two images differ only in the W3/W4 bit0 locations. They have identical pW,pR and raw ones-count modulo4. Received W3=W4=0 is one allowed1→0 bit clear from either original. Thus sector parity **and known logical direction** still cannot select the original. A complete compatible-candidate decoder must abstain.

This is two possible single-fault histories, not two simultaneously injected cells. The indexed fingerprint separates the originals because their changed labels are distinct; an original-word query also distinguishes them. This supplies a concrete reason to compare more than one extra check bit.

Neither two-bit option fixes the raw-view problem. For example raw FP8 0x00→0x04 adds one stored1, while exact FP32 widening0→0x3c000000 adds four; a widened-word modulo-four checker can miss it. All checks must consume original stored bits.

## 5. Requested six-axis comparison

| Direction | Fault coverage | Miscorrection / SDC risk | Retry behavior | Precision / threshold | Storage / compute | Implementation complexity |
|---|---|---|---|---|---|---|
| Current parity + qualified P/Q (PE/PL) | Sole W/R bit with nominally unique code; independent raw witness blocks MAC-only false warrants under exclusivity | Exact integer case survives; hypothetical rounded FP code has overlapping neighborhoods and must abstain | PE late FULL3L; PL4L; bounded repair/patch, ambiguity DUE | Exact raw parity plus representation-specific numerical locator; T cannot resolve absent information | One allocated reference byte; wide P/Q work or positive-branch reread; R/input/output retention extra | Raw witness/gate independence, full nominal decoder and freshness needed |
| A: protected indexed raw fingerprint | Every sole raw W/R bit independent of numerical format; separate MAC protection remains | Unique raw coordinate under protected-reference assumptions; two raw-bit errors reject; triples can miscorrect | Can repair odd+numerically CLEAN/ambiguous cases; same budget and final validation; lazy still rereads | No FP decode or numerical tolerance in storage location; existing T/exceptional-output rules unchanged |2–3 allocated reference bytes at K32; full scans; added index-XOR work replaces storage numerical locator | Larger trusted binary checker/reference than one-bit parity; removes numerical-location proof, retains raw access/write/ordering duties |
| B: detector + original raw-word/column comparison | Sole resident bit when authoritative raw source is available; hints need not be complete | Only actual source disagreement authorizes write; incomplete search becomes DUE; wrong/unprotected source defeats proof | Additional source calls; full comparison/reload fallback separately costed; recurring cell not healed | Preserves actual original FP/R bytes; no T adjustment; does not validate native arithmetic | Tiny local detector plus original backing capacity, transfer/latency, local reads and patch costs | Correct raw source/profile/transport boundary and bounded search; new source availability is an OPEN prerequisite |
| Two-bit sector/mod4 filters | Full sole-bit detection with limited extra type/direction information | Blocks named cross-type candidate; same-sector/direction ambiguity remains | Requires complete compatible locator or DUE/reference fallback; repeats add no information | Raw structural predicates, no second task tolerance; rounded-code issue persists | Two logical protected bits may occupy same allocated byte; extra Boolean fold, full scans/locator remain | Small refinement, but cannot replace nominal-candidate proof |

A is a known binary-code reassessment justified by the new stress evidence. B changes the recovery source. The two-bit filters are deliberately limited controls. No candidate is selected from metadata size alone.

None provides MAC-result reliability merely by checking stored bytes. Preserve actual D2/checksum complete-owner requirements, matching native row functions and independent numerical validity. Direct raw restoration also does not prove fresh postwrite operands: invalidate every affected retained invocation and derived resident operand, recompute the matching original native F_i, hold outputs tentative, then use the existing ordered final check. One pre-audit repair spends the same write allowance; no second repair on recurrence. A late post-check event can leave correct current outputs and latent storage damage.

## 6. Literature facts and standards; proposal attribution

- **Hamming1950:** §3 constructs binary position checks and a checking number for single-error location; §4 adds overall parity to distinguish single from double errors. This is the established antecedent of A, not a new code claim. The protected-reference arrangement and its exact physical coverage/cost above are our proposed instantiation. [Original paper, §§3–4](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf), [publisher record/DOI](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x).
- **Containment Domains:** the SC12 paper discusses restoring naturally replicated inputs and explicitly preserving or refetching unique inputs from a parent; its detector support is an assumption. This supports reference/refetch as established recovery practice, not the particular raw-word proof or a PIM backing facility. [Primary paper, §§III.B–C](https://www.mbsullivan.info/attachments/papers/chung2012cds.pdf).
- **Saltzer, Reed and Clark:** the careful-file-transfer example checks the received stored copy against original endpoint information before commitment. It motivates validating the actual transfer/consumed object, not treating local copying or source existence as proof. No communication error rate is transferred here. [Primary paper, “End-to-end caretaking,” pp2–3](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf).
- **Modular sum codes:** counting ones modulo M, including two-bit modulo4, is prior art; the direction filter and limited PIEC comparison are deductions here. [Sapozhnikov et al., EWDTS2015, §2, author text](https://www.researchgate.net/publication/305287501_Modular_sum_codes_in_building_testable_discrete_systems), [DOI](https://doi.org/10.1109/EWDTS.2015.7493133). Indexed author text was available; direct document retrieval was unavailable, so no implementation/performance detail is attributed to it.
- **Format/arithmetic rules:** ONNX defines the E4M3FN raw finite encodings, minimum2^-9 and maximum448; NVIDIA explains FP rounding and operation-order effects. The code-image collisions are derived arithmetic, not source claims or native test results. [ONNX format](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2), [official floating-point guide](https://docs.nvidia.com/cuda/floating-point/index.html).

**Standards comparison:** SCTP separates checksum-based error detection/discard from reliable resupply by retransmission. This is a relevant detection-versus-recovery distinction, not a local bit-correction guarantee or a PIM protocol recommendation. [RFC9260, §§1.5.4,1.5.6,6](https://datatracker.ietf.org/doc/html/rfc9260). No network error probability, CRC residual rate or transport cost is imported.

The repository's LPDDR6/PIM documents remain dated context, including a proposal draft. No raw-read, indexed-check, original-source query, usable OD-ECC budget or final-standard feature is assumed from packet metadata or error-status reporting. Comparing a Hamming-style storage function does not adopt OD-ECC as PIEC's primary mechanism.

**New proposals are the architectural comparisons and bounded recovery protocols above.** Binary location checks, modular ones counts and refetch are established. This pass claims no coding novelty, calibrated quality benefit, physical lane coverage, hardware latency/energy/area or minimum total trusted hardware.

## 7. Lightweight checks actually performed

No repository experiment, native FP8 codec, decoder campaign, Monte Carlo, server/GPU job, T sweep or task-quality study was run.

1. **Raw indexed location identity:** serialized one-column scalar fixtures from Stress at G16/32/64 and a zero raw image at G256. Each original stored bit was toggled once in an independent copy; d/s were recomputed and the indicated bit reversed. Checked192+320+576+2,112=**3,200 static singleton changes**, zero wrong locations/restorations. This tests raw binary equations, not physical retention exposures or native FP execution.
2. **Stress histories:** the named G16/32/64 originals retain equal p0 but have different indexed references. Relative to Z, the W-history locations were1; P-history locations131/258/513 respectively in the one-column W-then-little-endian-P/Q layout. Whole-group layouts must use their actual declared labels.
3. **Two-bit limits:** all28 distinct two-bit combinations in an8-bit abstract payload gave d0/nonzero location syndrome and were rejected. The1/2/4→7 triple-alias and1/2/4/7 zero-syndrome boundary were checked separately.
4. **Smaller-filter boundary:** the G16 W3/W4 scalar construction above has equal P/Q bytes, pW,pR and modulo-four count, but different indexed references. It defeats any universal locator claim for those two-bit filters.
5. **Original-source decision:** the named W-history requires a real original/resident W-byte difference; the P-history first gives W equality and then the original P-word one-bit difference. The1B/5B figures are payload ledgers, not measured transfers.
6. **Seven-G metadata:** calculated both integer and hypothetical FP raw-image sizes, one-based label widths and allocated2/3B references. Existing R and transport/protection remain charged.

These checks use explicit scalar RN32 conversions/raw words and small bitwise arithmetic; no general FP8 codec or faultable MAC engine was built. Original reference values label/check the isolated algebra; no hidden gold is proposed as runtime authority except the **explicitly charged authoritative source** in Alternative B.

The completed campaign README still reports244,480 primary cell policy records, zero wrong publication/misrepair and5,376 recurrence DUEs, with separate Stage0/K32 MAC totals10,710 physical executions/19,725 paired outcomes. Those exact-integer observations are preserved; none validates these new reference paths or native FP recovery. The current queue items remain PROPOSED, not executed by this pass.

## 8. Discriminating next review — proposals, no execution approval

At G={4,8,16,32,64,128,256}, compare the supported exact integer baseline and the explicit rounded-code stress fixtures without choosing a new dtype/T or launching deferred empirical work.

- **Information/decoder gate:** preserve the two original histories with the same Z/p0. A must distinguish them only through their different pre-encoded sigma0; B only through an actually different original-source response. No healthy probe of Z alone may be labeled a discriminator. Two-bit filters must abstain in the W3/W4 same-direction control.
- **Raw representation gate:** deliver original FP8/FP32 bytes to the independent checker. A healthy widening converter feeding numeric-word parity/indexing must fail eligibility. Include sign/high/zero-representation bits as raw fixtures without extending exceptional output publication.
- **Authority and metadata gate:** document capture, label counter, references, comparison, write-enable and readback. Inject only reachable in-scope owner faults; no MAC may forge the independent binary record or source equality. Reference protection is costed and OPEN, not supplied by a variable name. Keep the triple-alias outside supported denominators.
- **Reference-path ledger:** for B compare bounded word proposals, complete source-column comparison and full-source fallback. Report source existence/capacity, exact raw/version equivalence, actual minimum transaction size, calls, returned bytes, latency and DUE. If no source exists, mark B unavailable; do not invent an external oracle.
- **Equal composition/cost:** compare eager/lazy A with PE/PL at identical original observations, one repair/patch budget and final FULL or separately eligible WATCH policy. Count indexed-XOR work versus wide P/Q work, full rereads, target-word rereads, neighbor preservation and all retained outputs/x. Fresh postwrite operand captures and matching patch granularity remain mandatory.

A is favored for further comparison only if the small protected binary field/checker is cheaper or more reliable than proving the actual numerical locator. B is favored only if real source access is available and its total on-demand cost is acceptable. The present evidence supports those conditional alternatives, not a native winner or a proposed experiment launch.

## 9. Read scope and pinned source ledger

Read from main: RESEARCH_CONTEXT, every enumerated00_core file, CURRENT and both complete current-night reports. The group-size handoff was the first additional research input. Further fresh repository reads were CURRENT-named AGENT_WORKFLOW, the complete new EXP-20261018-01 queue contract and the completed campaign README. Prior detailed run artifacts were not reexecuted or independently rehashed; their summaries retain their stated scope. No unlinked prior-night report body, source-tree rescan, unrelated meeting or reference-directory survey was opened.

Both current-night predecessors existed; no predecessor-missing PARTIAL status applies. Primary literature/official documents were browsed separately.

| Input path | Observed blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| 00_core/ROADMAP.md | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| 10_workspace/CURRENT.md | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | `f76965787673eabe286072f415fd53c2c9497490` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 30_experiments/QUEUE.md | `02bdb7f6e773670aef2d9ff5d9d5db9022b2ca8d` |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| Tonight01 Explore, independent_parity_write_authority | `8ff732d220119b2502c6e094bffdee403e83457e` |
| Tonight02 Stress, parity_locator_ambiguity | `56e7151da47678410b1240ee0f12c41ce8ff5624` |

Only this dated Alternatives report is added. RESEARCH_CONTEXT,00_core,CURRENT,QUEUE,prior reports and completed evidence remain unchanged. No proposal is promoted, branch/PR created or scheduler modified. The commit, single-file scope and exact main readback are verified after writing.
