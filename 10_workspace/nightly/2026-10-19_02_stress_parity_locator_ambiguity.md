# Stress / Falsify — parity detection versus repair authority

- **Date:** 2026-10-19, Asia/Seoul; heartbeat 2026-10-18T18:05:03.026Z.
- **Target:** [tonight's Explore — independent parity as storage-write authority](2026-10-19_01_explore_independent_parity_write_authority.md), especially its independent-witness theorem, eager/lazy composition and nominal-locator premise.
- **Read snapshot:** main, 85494dae1cf1d315001759469c5f9bc6e1eb4df7.
- **Status:** analytical Stress/Falsify; no proposal promoted to CONFIRMED.
- **Work performed:** scoped source review, independent mathematical/architecture reviews, primary format/rounding verification and isolated scalar calculations. No repository experiment, native FP8 codec, calibration, GPU/server campaign or hardware benchmark ran.
- **Write:** this report only, directly to main. Context, core, CURRENT, queue and schedules are unchanged.

## 1. Verdict

**The qualified independent-parity write-safety theorem survives.** No counterexample was found satisfying all of its independent raw observation, protected reference/gate, globally exclusive cell-or-MAC episode, correct unique locator and fresh transaction assumptions. The packed exact-integer P/Q instance is not refuted.

Two concrete limits matter for the intended FP direction:

1. **Even with correct independent raw parity, rounded FP checksum images can remain ambiguous.** At G16/32/64, two correctly encoded E4M3FN/FP32 P/Q images have the same frozen parity and are each one physical bit from the same received image. Parity detects damage but cannot choose the original. A naive numerical locator can write the wrong checksum, obtain even parity and pass rounded-code revalidation (§3).
2. **Independent XOR after exact numerical widening is not raw-byte parity.** One FP8 W-bit change can become an even number of changed FP32 bits. A lazy checker using that numeric view can miss the event, skip localization and accept two healthy computations that agree on dirty W (§4).

These are in-scope sole W/R-cell initiating faults in explicitly hypothetical FP ports. They violate, respectively, Explore's nominal-locator and raw-image premises; they do not falsify the complete theorem. Neither is an observed defect in a supported DONE implementation or evidence of task-quality harm. They falsify concrete shortcuts by which the conditional result might otherwise be overgeneralized.

The largest native uncertainty remains the **complete raw witness-to-write path**: actual PIM-equivalent bytes, XOR, protected p₀, retained verdict and unavoidable inhibit must all satisfy the stated independence. No physical implementation evidence presently establishes that path.

## 2. Fault scope and what the theorem actually supplies

The governing scope remains one raw W/R cell bit after correct encoding, persisting until genuine repair, with same-cell/fixed-polarity recurrence after a correct rewrite; MAC faults are evaluated separately. One physical fault may affect many arithmetic results. x, metadata/scales, ordinary addressing/control, verifier and retained state require the declared healthy/protected boundary. No selector/control, burst, RowHammer, permanent stuck storage or simultaneous cell+MAC target is added. [CURRENT](../CURRENT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

The proposed witness is one immutable p₀ bit for the **whole group**:
d = parity(captured original-format W/R bits) XOR p₀.
It grants permission only together with a complete, fresh, globally unique, supported locator record and remaining repair budget. A parity pass does not determine the damaged location, certify numerical computation or establish lasting clean storage.

In a MAC-only episode, untouched W/R and the independent witness force d=0. The exposed locator can invent any record; the unavoidable gate still prevents the first wrong write, and therefore prevents locator-created storage damage from manufacturing later evidence. In a cell-only episode, observed odd parity establishes the cell branch only because the **whole transaction** excludes a MAC episode. The locator must then be healthy **and mathematically correct for the actual stored representation**. Hardware health alone does not supply that second property.

No runtime branch may consult the injected fault-family label. A later independent MAC inside a cell repair transaction would violate the global exclusion premise; it is a boundary, not a new primary trial.

## 3. Main counterexample to a naive FP extension: odd parity does not resolve two legal repairs

### 3.1 Explicit rounded code, not the exact integer instance

Consider an analytical E4M3FN W / FP32 R port, K1, one-based checksum weights:
P = RN32(sum W_i), Q = RN32(sum iW_i).
Here sums are formed exactly and rounded once to nearest-even for canonical storage. This is a specified hypothetical rounded code, **not an adopted PIEC format**. A candidate is code-valid if recomputing these same canonical functions reproduces its P/Q words.

Let t=2^-9. Define two possible correctly encoded images:

- M_t: W_1=t, other G−1 weights448.
- M_0: W_1=0, other G−1 weights448.

E4M3FN stores t as 0x01, zero as 0x00 and 448 as 0x7e. The format facts and finite-value decoding are documented by ONNX; no FP codec was executed to generate them. [Primary format definition](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2).

The exact quantities before rounding are
P_t=(G−1)448+t and Q_t=(G(G+1)/2−1)448+t.
The corresponding M_0 quantities omit t.

| G | P_t raw FP32 | P_0 raw FP32 | Q_t=Q_0 raw FP32 | Changed P bit | p₀(M_t)=p₀(M_0) |
|---:|---|---|---|---:|---:|
| 16 | 0x45d20004 | 0x45d20000 | 0x476c4000 | 2 | 0 |
| 32 | 0x46590002 | 0x46590000 | 0x48669000 | 1 | 1 |
| 64 | 0x46dc8001 | 0x46dc8000 | 0x49636400 | 0 | 1 |

Each pair differs in exactly **two physical bits**: W_1 bit0 and one P bit. Consequently the whole-group parity is identical. The p₀ reference is correct and protected in both possible histories; reference corruption is not needed.

At G16, P_0=6720 and Q_0=60480. The Q increment t is exactly half an FP32 ULP and rounds to the even base word. At G32/64 it is below half an ULP. P retains t as a single changed raw bit in all three rows. These are own scalar derivations using documented nearest-even behavior, not values claimed by the literature. [NVIDIA rounding/format discussion, §§2.1–2.2](https://docs.nvidia.com/cuda/floating-point/index.html).

### 3.2 Two sole-bit histories produce the identical observable image

Let received Z have W_1=0, P=P_t and Q=Q_0, with all other bytes unchanged.

- **History A:** M_t was intended; the sole W_1 bit0 cleared0x01→0x00.
- **History B:** M_0 was intended; the sole P bit2/1/0 set from P_0 to P_t.

Both are allowed single-cell/single-bit histories after correct encoding. They have identical received W/R, p₀, scales, group definition and checksum coefficients. Both give **d=1**. Each proposed original is one raw bit from Z and is a valid canonical rounded codeword.

Thus no decoder using only this received code image and the same protected parity reference can always choose the correct original. The received one-bit neighborhoods overlap. More reliable XOR, another identical capture or another healthy locator invocation cannot supply the missing information. Abstention is required unless additional trustworthy original information is actually available.

### 3.3 A concrete wrong-write path

For Z, recomputing the rounded canonical functions from its W gives P_0,Q_0. The numerical residual is(-t,0). Carrying over the exact-code axis rule suggests “P is wrong by+t,” so a naive locator clears the P bit:
P_t→P_0.

If History A was the actual initiating episode, that writes healthy original redundancy incorrectly and leaves the actual W error uncorrected. The resulting image is exactly M_0:
- candidate has a legal one-bit change;
- independent raw parity is even again relative to p₀;
- complete canonical rounded P/Q recomputation passes;
- readback faithfully returns the requested wrong word.

The wrong write is algorithmic damage caused by **one initiating W cell event**, not a simultaneous second physical fault. With x=1, the true row1 output is t while healthy computation on the resulting W returns 0. This is an exact wrong-output/misrepair witness for the naive port; no model-quality consequence or harmful-acceptance rate is inferred.

A correctly specified raw decoder must mark Z ambiguous/UNSUPPORTED and withhold the write. Calling the numerical P-axis candidate UNIQUE would violate the nominal decoder premise. The exact packed INT8/P16/Q16-or24 instance has distinct exact signatures and is not affected by this rounded-code construction.

**What is falsified:** “one independent parity bit makes a numerically plausible FP P/Q repair safe.” The parity witness prevents a MAC-only fabricated warrant under its assumptions; it cannot repair a code-distance defect or turn an ambiguous healthy decoder into a correct one.

### 3.4 Preserve the nonmonotone G result

The same t/448 family was calculated at all seven handoff G values. At G4/8 the W/R images differ by three bits, so this particular distance-two witness does not apply. At G128/256 the rounded P and Q are both identical between M_t and M_0, but their protected p₀ values differ. Therefore those two histories do **not** give the same parity side information, and the three-case ambiguity must not be claimed there.

At G128/256 a W change can instead give odd raw parity with numerically unchanged checks. The stipulated safe response to odd plus CLEAN/unsupported locator evidence is DUE/no write. A failure to localize is not permission to change p₀ or guess a W/R bit. This family supplies no monotonic “larger G always worse/better” guarantee.

## 4. Missed alarm: exact numerical conversion can destroy raw parity coverage

**New representation counterexample to a numeric-view implementation.** Take any listed G, K1, all E4M3FN W and FP32 R bytes initially zero, p₀=0. Set sole W_1 bit1:
0x00→0x02, representing 2^-8.

The true physical raw-image parity becomes 1, so the required raw witness returns d=1. But suppose an otherwise independent checker first exactly decodes W into FP32 and folds those FP32 words instead of the stored FP8 bytes:

| Object | Before | After | Parity change |
|---|---|---|---|
| Actual FP8 W byte | 0x00 | 0x02 | One changed bit: odd |
| Exact widened FP32 value | 0x00000000 | 0x3b800000 | Six set bits: even |

All stored R words remain zero. The numeric-view checker therefore returns parity 0 and d=0, despite a real raw W bit error. Its XOR arithmetic and conversion are both healthy; **exact value conversion is not parity-preserving raw representation**.

Under PL, d=0 skips localization. Healthy D2 A/B calls can both read dirty W and return2^-8 rather than intended0, agree exactly and supply no MAC disagreement. If that ineligible parity view is used as the storage certificate, recovery never starts and the wrong exact result can be released. PE may instead reach its conservative even-parity/nonclean-locator DUE branch; do not attribute the PL shortcut to every authority policy.

A nonzero control gives the same conclusion without zero handling: G4, W_1=t=2^-9, other W0, P=Q=t. Protected raw p₀=1. Set W bit1: 0x01→0x03, t→3t. Correct raw parity becomes 0, hence d=1. Widened words change0x3b000000→0x3bc00000, a two-bit difference; the converted whole-image parity remains1 and falsely gives d=0.

Both controls use finite positive values and one physical W event, with no MAC fault, faulty converter, NaN, selector or compound event. They explicitly violate Explore's original-format raw-image premise. They do not show a defect in genuine raw-byte parity.

The required native evidence must identify the actual bytes delivered to the witness, not merely report that the returned numerical values are exact. No new protection feature is proposed by this observation.

## 5. Persistent MAC and shared-path attacks

**Existing queue witness rechecked conceptually.** For pristine W_1=P=Q=1, a P-sum accumulator bit0 stuck0 after reset/every addition reports P-sum0 while healthy Q-sum1 produces syndrome(-1,0). An unqualified locator can propose P:1→0 and pass its own rechecks.

With an independent original-byte witness, actual p₀ and observed parity are both1, so d=0 blocks the write. The gate has closed this path under the complete premise.

If parity is implemented as bit-counting on that same exposed accumulator, each bit-at-a-time sum is forced even. It can fabricate d=1 together with the false locator. That one persistent physical fault defeats the attempted shared mapping. It violates complete independence; reset and another call on the same owner do not heal it. [Queue, EXP-20261018-01](../../30_experiments/QUEUE.md#exp-20261018-01--repair-authority-freshness-and-known-cell-recheck).

DA also survives its qualified argument: at least one of two **complete disjoint** normalized audits is healthy; exact agreement equals that healthy record, and disagreement denies writes. Duplicated sums with shared exposed conversion, decoding, candidate validation or final record handling do not establish that premise. Two software owner labels or two invocations are not native separation evidence.

Parity-only checking of MAC output bits cannot replace the numerical protection mechanism. A pristine W/R image with W=x=1 and a product-zero MAC result 0 still has even storage parity. Missing/invalid numerical returns require the declared uncertain/DUE path rather than fabricated words. Full fixed-lane coverage remains a goal with an OPEN physical catalogue, not a consequence of p₀.

## 6. Temporal, recurrence and freshness attacks

No internal temporal counterexample remained under the complete transaction contract.

| Attack | Qualified outcome / reason |
|---|---|
| PE scans different locations at different times | With one persistent bit and no writes, the coherent logical image is pristine or differs at that bit. Same captured bytes feed parity and all locator equations. |
| PL parity is odd, then localization rereads | Odd proves the bit already manifested. A later full coherent locator sees the same dirty bit because it persists and no write intervenes. Same-capture identity is unnecessary for this ordered positive branch. |
| Cell arrives after its parity capture | That scan can miss it. Earlier operand captures can still be certified only if they preceded that capture; storage may be latent-dirty at scan return. No hidden gold-assisted repair. |
| Parity after a candidate write is even | Every one-bit proposal toggles parity, including a wrong one. Candidate correctness still requires the supported locator, as §3 demonstrates. |
| Pre-audit repair consumes the budget, then recurrence | A later dirty observation ends DUE; it cannot obtain another write simply by resetting the stage. |
| Recurrence before/during patch | With fresh postwrite operands and final ordered validation, persistence exposes it or the bounded recovery ends DUE. |
| Recurrence after the target's final read | Already completed current output can be correct while storage becomes latent-dirty. This is not retroactive output SDC or permanent repair. |
| Old odd authorization reused after abort/repair | Ineligible: d/q must be consumed/invalidated; a new transaction needs fresh evidence. A prior cell transaction must not license a later MAC-only write. |
| Patch resets but reuses pre-repair dirty operands | Ineligible: the repair write erased the history between that old capture and final audit. Fresh actual postwrite operand capture is required. |

The immutable-buffer witness is especially relevant: a healthy resident buffer can faithfully retain dirty0 after physical W has been repaired to1. A clean final scan of DRAM cannot certify a patch that keeps using that old0. All affected E values, derived operands and decisions need the declared dependency/freshness treatment.

A full raw scan is the default final check. The optional WORD/UNIT16 known-cell comparison remains separately PROPOSED under a fixed-site recurrence contract. A different cell after repair, hidden restoration, shared-x corruption or joint cell+MAC event would violate the relevant premises; none is imported as a new primary target.

## 7. FP/T and retry boundaries

The ambiguity in §3 occurs with exact raw parity and no tolerant comparison. Changing a recovery threshold cannot recover the lost location information. A numerical T pass must never be reported as proof that a raw storage repair is uniquely supported.

The queue also retains the fixed A=128,B=−2^-18,T=128 control: exact difference128+2^-18 exceedsT, but RN32(A−B)=128 can suppress a naive >T recovery trigger. It is an arithmetic boundary, not a calibrated T or model-quality finding. Pair-comparison and checksum-residual units are not interchangeable.

Raw parity can detect sign, high, zero or exceptional representation bits only if the original bits actually reach it. An FP locator must separately establish correct handling of all supported encodings, rounded references and ambiguous candidates. Numeric agreement or repeated execution on dirty W cannot heal storage. Repeating an ambiguous P/Q observation supplies no new original information, and repeating a persistent faulty path supplies no independence.

The user-confirmed single generous preselected metadata T, checksum correction/retry and DEFERRED empirical FP/T/quality work are preserved. No codec sweep, threshold selection, workload experiment or additional runtime threshold is introduced.

## 8. Cost and evidence audit

**No arithmetic or fair-baseline failure was found in Explore's exact-reference cost table.** At K32, B_R=4 bytes/column through G16 and 5 thereafter; L=(G+B_R)K. One allocated p₀ byte covers the whole group, not each column.

| G | R+p₀ allocated bytes/group | R+p₀ / W | One raw scan L, B | PE late FULL 3L, B | PL late FULL 4L, B |
|---:|---:|---:|---:|---:|---:|
| 4 | 129 | 100.7813% | 256 | 768 | 1,024 |
| 8 | 129 | 50.3906% | 384 | 1,152 | 1,536 |
| 16 | 129 | 25.1953% | 640 | 1,920 | 2,560 |
| 32 | 161 | 15.7227% | 1,184 | 3,552 | 4,736 |
| 64 | 161 | 7.8613% | 2,208 | 6,624 | 8,832 |
| 128 | 161 | 3.9307% | 4,256 | 12,768 | 17,024 |
| 256 | 161 | 1.9653% | 8,352 | 25,056 | 33,408 |

These are packed integer layout quantities, not the hypothetical FP32 R port's storage cost. Add parity protection/access, local write/readback/column/neighbor traffic, actual internal/external routing, buffers and numerical recovery.

PL's whole-group odd parity gives no column index; its full localization reread cannot be charged as one free target read. In the late FULL example N=3,H=1, its simplified advantage requires 2A_c>R_c before extra dispatch/retention costs. TW may already provide cheap complete trusted auditing, and DA must charge two complete evaluations and internal delivery. No area, latency, energy, usable OD-ECC capacity or best G follows from these byte/term counts.

The fair F1 baseline receives the same positive exclusive-cell evidence as selective repair. At G256,E4,K32, F1/S1/S4 use 32,768/128/512 recovery products; F2's 65,536 is base duplicated work, before possible query/failure-path extras. R-only D2 has zero data dependence for a dependency-aware full baseline too. Retained selected outputs 4,096 B plus x 128 B and potentially alternatives can exceed a 522 B two-column buffer; p₀ smallness is not total-state smallness.

**Completed evidence remains model-specific.** The campaign README and analyses still report:
- Cell K64/K128: 244,480 main primary policy records, zero wrong publication/misrepair; 5,376 recurrence DUE outcomes.
- Separate MAC Stage0/K32: 10,710 initial physical executions / 19,725 paired outcomes; six supported candidates with zero wrong publication/DUE/storage writes.
- Gate/control/paired aggregate records are not main independent physical-rate samples.

The manifests retain base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution state, source/binary hashes and commands. Reading them is not a rerun or independent source/binary rehash. No completed result covers the new parity authority or these FP ports. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

EXP-20261018-01 is **PROPOSED**, not executed: StageA plans 1,116 method episodes = 60 clean + 768 persistent + 288 transient; StageB 960 source exposures/4,800 method records; optional StageC at most 1,620 paired records before N/A classification. TW/PL have no reachable exposed wide-audit operation on pristine parity-clean StageA images; absence of an operation cannot be counted as a successful injection. Historical HIGH priority and these planned counts do not authorize a run.

## 9. What survives and what evidence is still missing

The strongest conditional result survives: **independent original-byte odd parity can gate an exposed but nominally correct locator under global fault-family exclusion**. The exact integer code supplies that nominal uniqueness; the rounded FP counterexample shows why the predicate cannot be omitted or assumed from dtype.

Before an implementation inherits the result, evidence is still needed for:
1. Original-format PIM-equivalent raw capture, complete physical-bit coverage and no hidden restoring view. Exact numeric data alone is insufficient (§4).
2. Complete witness/XOR/reference/retention/inhibit independence from every allowed MAC footprint, with no locator bypass. Same-owner bit-count parity is already an explicit rejected mapping.
3. Nominal decoder correctness/abstention for the actual stored code. The three distance-two FP cases in §3 must not be accepted as unique repairs merely because parity is odd and a candidate rechecks.
4. Fresh whole-transaction records, correct neighbor-preserving write/readback and actual postwrite operand capture for every invalidated invocation.
5. Matching native numerical kernels and actual scan/dispatch/buffer costs. The restricted one-bit-linear parity argument proves neither minimum total hardware nor self-testing or MAC-result protection.

These are falsification gates on the existing candidate, not adoption of a new code, a broader fault union, another mandatory snapshot or another campaign. If a current supported exact instance meets its premises, no weakness should be invented to reject it. If a native FP port cannot establish a unique locator or true raw capture, its safe disposition is ineligible/UNSUPPORTED or DUE, not a guessed repair.

## 10. Reproducibility and read discipline

The new arithmetic executions were isolated scalar calculations: the t/448 family at seven G values, raw FP32 words/popcounts and the two numerical-widening parity controls, plus seven exact-layout cost rows. Math.fround supplied explicit RN32 conversion; Float32Array/DataView inspected its serialized word, and integer bit counting checked parity. No file from a repository implementation was executed, no random trial or codec campaign ran, and there is no new empirical SDC rate/denominator.

A compact reproduction of the main family is:
```javascript
const t = 2 ** -9;
for (const G of [4,8,16,32,64,128,256]) {
  const P0 = Math.fround((G-1)*448);
  const Pt = Math.fround((G-1)*448+t);
  const Q0 = Math.fround((G*(G+1)/2-1)*448);
  const Qt = Math.fround((G*(G+1)/2-1)*448+t);
  // Inspect FP32 words; M_t/M_0 raw distance includes W_1 bit0.
  // All other W bytes are 0x7e, each with even parity.
}
```

Primary sources were used only for format and rounding rules; code-image distances, ambiguity and failure chronologies are deductions in this report. Three independent reviews checked temporal safety, FP/shared paths, and evidence/cost boundaries.

Required RESEARCH_CONTEXT, every current 00_core file, CURRENT and tonight's Explore were fetched on the read snapshot. The named group-priority note was read first among linked research handoffs. Unchanged required/context/scope/threshold/workflow/campaign contents were reconciled by exact blob identity against their prior full reads. QUEUE's 534-character EXP17 qualification insertion and full new EXP18 section were read; removing the insertion leaves the previously reviewed prefix byte-identical. Links from the queue into unlinked prior-night reports were not followed. No unrelated meeting, repository-wide tree/source scan, unlinked report body or run shard was read.

Exact input blobs follow. Main is rechecked before writing, then the resulting commit, only-added-file scope and exact main readback are verified by the task receipt; no future commit is invented inside this precommit artifact.

| Input path | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `02bdb7f6e773670aef2d9ff5d9d5db9022b2ca8d` |
| [10_workspace/nightly/2026-10-19_01_explore_independent_parity_write_authority.md](../../10_workspace/nightly/2026-10-19_01_explore_independent_parity_write_authority.md) | `8ff732d220119b2502c6e094bffdee403e83457e` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
