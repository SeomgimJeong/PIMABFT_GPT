# PIEC nightly Stress/Falsify — r3 wrapping and checker reuse

- **Date:** 2026-10-24, Asia/Seoul.
- **Pass:** 02 Stress/Falsify; **COMPLETE for this scoped analytical review**. Tonight’s Explore was present and fully read.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `291479f9bcaf38135a3e009747d44d6e300dda8c`.
- **Target:** [r3 faultable checks and precision](2026-10-24_01_explore_r3_faultable_checks_precision.md), blob `10a29c486c60563b8331664b9644c71adff041ed`.
- **Actual work:** symbolic proof review, small BigInt decoder checks, literal scalar MAC-state proxies and one FP bit-encoding/predicate control. No repository engine, native device, server/GPU job, empirical FP/T/quality calibration or benchmark ran.
- **Write scope:** this report only. Canonical files, CURRENT, queue, schedules and completed results are unchanged.

## 1. Verdict

**The strongest exact claim survives.** For distinct nonzero integer locators, the proposed columns

```text
h(t) = (1,t,2t²+t+1),    H=[C|-I3]
```

are augmented full-spark over characteristic zero, including faultable checksum coordinates. The specified radius-one SECDED and pure-erasure fill with rejection of two additional unknown symbols passed the targeted exact checks.

Three concrete port/mapping shortcuts fail:

1. **Wrapping syndrome arithmetic can turn two errors into zero syndrome.** One fixed accumulator sign-bit fault reused for two data outputs produces an exact syndrome (-65536,196608,-1179648) in a 16-bit example. All three components wrap to0. A wide exact decoder rejects; the wrapping port publishes wrong data without a trigger.
2. **Three logical check rows on one bad physical checker are not three isolated fault owners.** A product-zero fault on that one checker can corrupt all three check results. Generic SEC then deletes healthy data and passes H. Reusing it for that data coordinate too can make the received tuple all 0 with zero syndrome from the outset.
3. **An ordinary “any residual > T” trigger can miss a computed NaN.** A single product-result bit forced high in a hypothetical FP32 port converts 1.25 to NaN while sources remain clean. All ordered >T tests are false. This depends on the supplied predicate and nontrapping semantics; it is not an alleged bug in an existing PIEC FP implementation.

These are reached analytical negative controls, **not counterexamples inside Explore’s complete checked-width/exact-arithmetic/ownership premises**. The modified code remains PROPOSED. No native or FP guarantee is inferred.

## 2. Governing scope and what remains sound

The governing baseline is actual **RESEARCH_CONTEXT v0.12, D23/D24**: r=3 logical checksum rows per group; PIM prediagnosis symbol SECDED, then independently diagnosed e=1 erasure correction plus rejection of up to two additional unknown symbols; PuM corrected-event coverage for defined operation/migration faults. CURRENT’s file-list label still says v0.11/D15–D23, but its opening text states the newer objectives. The actual context and current explicit objectives govern; this report does not edit the label.

One physical MAC-lane defect remains fixed over the entire GEMV, all K updates, output groups, checks and retries. The raw W/R sole-cell model stays separate. No second faulty lane, mixed cell+MAC episode, whole-PU fault, RowHammer or arbitrary selector/control failure is introduced by the MAC proxies below.

Exact proof audit:

- All entries of h(t) are nonzero because t!=0 and q(t)=2t²+t+1>0.
- The three two-row minors for t!=u are (u-t), (u-t)[2(t+u)+1] and (u-t)(2tu-1). Their integer factors cannot vanish.
- Three-data determinants are twice the Vandermonde determinant. The identity check columns are covered by the entry/minor conditions.

Consequently a false one-coordinate correction of two errors would create a forbidden kernel vector on at most three columns. Pure-erasure acceptance requires s in span(h_f); one or two errors outside f cannot satisfy it. These arguments survive correlated/persistent visits across groups when each group has the stated complete support and exact representation.

**A stale erasure label alone is not a silent-corruption counterexample under the new policy.** Pure erasure still rejects up to two actual errors outside that label, although it may lose progress. Do not transplant an older r2 stale-mask witness into this r3 rule without checking the new outside-f budget.

## 3. Wrapping port: two corrupted outputs, no trigger

**Classification:** one persistent accumulator computation proxy and an intentionally unsafe finite-width verification port. This tests two-error rejection; q_g=2 is outside the one-error correction envelope. It violates Explore’s characteristic-zero/checked-width premise and is not a demonstrated native configuration.

Use G8 locators (-4,-3,-2,-1,1,2,3,4). In particular,

```text
h(-4) = (1,-4,29)
h(-2) = (1,-2, 7).
```

Let K2, W=0, R=0 and x=(1,1). The literal schedule really executes reset and both zero-valued MAC updates. One physical resource d is reused for the data coordinates at t=-4 and t=-2. On d, bit w-1 of the signed w-bit accumulator is forced 1 after reset and every update. All other data/check paths are healthy.

Each faulty invocation returns E=-2^(w-1); reset does not heal it. This is state injection at executed operations, not an arbitrary replacement of the final syndrome. If a deployment optimizes these operations away, this particular trace is not reached there.

The exact error syndrome is

```text
s = E*(h(-4)+h(-2))
  = (-2^w, 3*2^w, -18*2^w).
```

| Port width | Both bad data values | Exact syndrome | Signed-w wrapping syndrome |
|---:|---|---|---|
| 16 | -32768 | (-65536,196608,-1179648) | (0,0,0) |
| 32 | -2147483648 | (-4294967296,12884901888,-77309411328) | (0,0,0) |

At w16 the exact decoder’s apparent locator is s1/s0=-3, but q(-3)=16. Its third-equation residual is -131072, so exact SECDED rejects. It does not publish a one-error repair.

A port that computes/compares H*v only modulo2^w instead sees zero before any correction. Wrong data is accepted even at T=0, and numerical retry never starts. Independent raw W/R checks stay clean because no stored bit changed. Identical re-execution on the same persistent resource repeats the trace.

This is also a single-error location ambiguity in the wrapping representation: E*h(-4) and E*h(-2) both wrap to (-2^(w-1),0,-2^(w-1)). Their integer columns are distinct, but their relevant parities coincide. Ordinary power-of-two wrapping is not the prime-field construction discussed in Explore; rational full-spark does not establish invertibility in that residue ring.

Minimal reproduction of the faulted state and comparison:

```javascript
function visit(w) {
  const force = a => BigInt.asIntN(
    w, BigInt.asUintN(w, a) | (1n << BigInt(w-1)));
  let a = force(0n);              // actual reset
  for (const product of [0n,0n])  // actual MAC updates
    a = force(a + product);
  return a;
}
for (const w of [16,32]) {
  const E = visit(w);
  const exact = [2n*E, -6n*E, 36n*E];
  const wrapped = exact.map(x => BigInt.asIntN(w,x));
  // exact is nonzero; wrapped is [0n,0n,0n].
}
```

This does not establish that a particular larger verifier width is sufficient. A real profile still needs bounds on every faulted input, weighted sum, projection and candidate product, or explicit checked-overflow rejection. The narrower stored-R goal cannot supply those bounds.

## 4. One checker reused for three equations can induce miscorrection

**Classification:** one persistent product-zero MAC proxy on the same resource during all assigned data/check visits. Arithmetic is exact; the deliberately shared map violates q_g<=1. No native checker schedule is claimed.

For the same G8 code, set data at t=-4 to1 and all other data to0 using W[:,0]=(1,0,...), x=(1,0). Correctly encoded checks are (1,-4,29).

| Coordinates assigned to the single bad resource | Received checks / relevant data | Syndrome | Exact generic SEC result |
|---|---|---|---|
| None | y1=1; checks(1,-4,29) | (0,0,0) | Correct acceptance |
| z0 only | y1=1; checks(0,-4,29) | (1,0,0) | Correctly restores z0=1 |
| z0,z1 | y1=1; checks(0,0,29) | (1,-4,0) | Rejects two errors |
| z0,z1,z2 | y1=1; checks(0,0,0) | (1,-4,29)=h(-4) | **Deletes healthy y1; wrong all-zero tuple passes H** |
| y1,z0,z1,z2 | All received values 0 | (0,0,0) | **Wrong acceptance without a trigger** |

Each zero is produced by the fault on actual coefficient/input products. R is prepared from pristine W before execution; it is never regenerated from the bad output. All source storage remains clean.

The two-check control demonstrates the actual benefit of r3: exact SECDED rejects two check errors. It does not justify safe rejection of three errors with correction enabled, or detection of the four-coordinate kernel case. A raw detect-only policy would detect the nonzero three-check syndrome, whereas an unqualified SEC policy can miscorrect it.

This matters to physical32+8 comparisons: one added local checker executing all three logical rows sequentially can have q_g=3 despite there being three independent equations. The historical local/pair/global r2 tables neither select that schedule nor prove it safe for r3. Complete owner sets, including all limbs and later reconstruction/return visits, must be counted over the entire codeword lifetime.

After reliable diagnosis of that shared checker, the support would contain three erasures, not the requested e=1. Its identity does not make the e1+DED2 policy eligible.

## 5. IEEE nonfinite boundary: ordinary threshold comparisons are insufficient

**Classification:** a hypothetical FP arithmetic/predicate port with one permanent product-result bit fault. The gate/format are not a supplied PIEC implementation. This is an encoding and control-flow check, not empirical FP/T/quality calibration.

Take one active data coordinate t=-2, W=1.25 and x=1. Both are exactly representable in E4M3FN: bytes 0x3a and 0x38 under its documented bias/normal-value formula. Correct wider checksum coefficients/results are (1.25,-2.5,8.75). [ONNX float8 format definition](https://onnx.ai/onnx/technical/float8.html).

Suppose the data MAC has an IEEE FP32 product-result path, with bit 30 permanently forced 1. Its clean result

```text
1.25: 0x3fa00000
fault: 0x7fa00000 -> NaN
```

has an all-one exponent and nonzero significand. Later arithmetic may quiet or change its NaN payload; the final capture need not retain exactly 0x7fa00000. The bit is forced at the computation result, not in W/R. In the nontrapping scalar control, every syndrome component becomes NaN.

The following hypothetical trigger never enters recovery for this result, for any finite nonnegative T:

```javascript
const needsRecovery = syndrome.some(s => Math.abs(s) > T);
// [NaN,NaN,NaN] -> false
```

A finite-aware acceptance predicate rejects it; even all(abs(s)<=T) is false here. Thus “no component exceeded T” is not equivalent to “all components are within T.” IEEE-style NaN propagation and ordered-comparison behavior are documented in NVIDIA’s primary floating-point guide; that source is not a PIEC hardware measurement. [NVIDIA special-value semantics](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).

The isolated JavaScript/DataView control decoded those two FP32 bit patterns and returned:
- faulted value/syndromes: NaN;
- any(abs(s)>1): false;
- all(isFinite(s) && abs(s)<=1): false.

Source audits cannot detect this computational fault. Replaying unchanged operands on the same product path can reproduce it. A trapping implementation, a finite-aware policy, or another declared supported format may already reject it, so this is **not** evidence of an existing PIEC NaN bug. It identifies a required representation/publication semantic that exact real-number rank cannot establish.

The one static metadata T policy is retained. No second tolerance, runtime statistics, chosen FP32 architecture or numerical T is adopted.

## 6. Exact policies and storage controls that survived

Fresh in-memory BigInt checks used the proposed locator rule, including the odd-G extra negative locator. These are deterministic algebra/decoder checks on a zero codeword, not physical fault trials:

| Check | Parameters | Count / observed failures |
|---|---|---:|
| Singleton correction, including checks | G4,8,29,32; every augmented coordinate; amplitudes{-127,-2,-1,1,2,127} | 510 / **0** |
| Two-error rejection | Same G; every pair; each error±1 | 4668 / **0** |
| Pure erasure fill | G8, every f including checks; erased error{-2,0,2} | 33 / **0** |
| Erasure plus one outside error | Every f/outside location; outside±1; erased{-2,0,2} | 660 / **0** |
| Erasure plus two outside errors | Every f/outside pair; each outside±1; erased{-2,0,2} | 5940 / **0** |

Total: **11,811 targeted exact checks, zero failures**. The d=0 erasure cases include a dormant or stale designated coordinate; one/two actual errors outside it still reject. The symbolic proof covers arbitrary exact amplitudes; this finite receipt alone is not that proof.

The pure-erasure rule must not be replaced by projected SEC. For example, designate f=z2, with extra errors+1 at t=-3 and t=-1 in G8. The syndrome is (2,-4,18). Pure erasure rejects. A two-equation projected SEC subtracts2 at t=-2, leaving third residual4; filling z2 with4 then returns a wrong augmented codeword with zero full syndrome. This is a symbol-policy negative control for the specified rejection goal, not adoption of a simultaneous multi-physical-fault campaign.

Five separate source-only scalar controls changed exactly one stored coefficient bit after correct encoding, with no MAC fault. For W1,0=1, x=(1,0), corresponding R=(1,-4,29):
- W bit0 clear: s=(-1,4,-29), correct data recovery.
- R0 bit0 clear: s=(1,0,0), correct check recovery.
- R1 bit0 set, -4->-3: s=(0,-1,0), correct check recovery.
- R2 bit0 clear,29->28: s=(0,0,1), correct check recovery.
- W bit0 clear with x=0: s=0 and correct current output0; latent storage damage remains.

All five raw source comparisons disagree with the original reference at the changed site. Output/check correction does not repair that stored bit. No XOR-on-read, fault redraw, corrupted-W re-encoding or compound source+MAC episode was used. Native raw-authority, actual rewrite/readback and weak-cell recurrence were not implemented or rerun here. R is numerically consumed, so any qualified R repair must invalidate its retained check consumers.

## 7. Precision, packing and physical evidence still missing

The independent range/cost audit found no error in the new exact reference:

| Profile | Positive moments | Modified centered code |
|---|---|---|
| G29 exact R row widths | 13/17/22 | 13/16/21 |
| G32 exact R row widths | 13/18/22 | 13/17/21 |
| Largest G at common 13/14/15/16/17 bits, specified locator families | 4/5/6/8/11 | 4/6/8/10/13 |

The common-width maxima are construction-specific, not universal bounds for every r3 code. At G29 the modified rows have extrema [-3712,3683],[-28680,28695],[-579072,574548]; the third row still needs 21 bits. G32’s healthy K4096/X8 magnitude envelopes require 33/36/40 bits for the check accumulations. Faulted syndrome/projection bounds are larger and separate.

All four reported packing rows also match. At M=K4096, modified G29 ideal/byte/16-or32-word R payload is 21.6675% /24.2676% /27.7344% of W; modified G32 is19.9219% /25% /31.25%. The ranking can change with packing. No native interface, bandwidth saving, PuM command reduction or available redundancy capacity is established by those percentages.

The unsafe symmetric (1,t,t²) shortcut is correctly rejected by Explore: augmented check-column independence matters, not just data-only Vandermonde rank. The modified polynomial repairs that exact degeneracy. It does not prove a prime-field port safe at an arbitrary p, a power-of-two wrapping port safe, or a normalized FP residual well separated from false candidates.

For physical29+3 versus added32+3, the full owner/limb/merge/return graph and independent permanent-lane diagnosis remain OPEN. Time-sharing on only32 complete owners cannot provide35 disjoint nonempty producer sets for32 data+3 checks. More equations on paper do not make a shared checker healthy or supply a trusted lane diagnosis.

For PuM, no concrete migration catalogue or corrected-event fraction was measured. A check before a destination migration does not certify the later moved value; coherent data/reference corruption can preserve every equation. Those are boundaries to qualify for the user-selected migration objective, not automatic adoption of arbitrary control faults. Every affected group must recover correctly before an event is counted corrected; group-success fraction alone can overstate event success.

## 8. Disposition for synthesis

**Retain** the modified exact coefficient construction and both correctly specified decoder policies as conditional results. No inside-premise serious counterexample was found.

**Reject these unsupported transfers:** characteristic-zero full-spark => wrapping-word SECDED; three check equations => three independent checker owners; and no ordered residual above T => finite acceptable output.

The highest-information missing evidence is a bounded arithmetic/publication specification coupled to one actual native owner trace: stored R, every MAC/limb/conversion, faulted result bounds, syndrome/projection/candidate operations, nonfinite/overflow handling, check capture and final publication. Check it against the reached countermodels before claiming SECDED/erasure+DED on native PIM or corrected-event coverage on PuM.

These are falsification gates, not a new feature selection, EXP ID, heavy experiment approval or an obligation to add a new guard architecture. Preserve the one static metadata T, user-DEFERRED FP/T/quality work, original W/R authority and bounded recovery. A missing numerical trigger cannot be repaired by retry that is never invoked; an identical retry cannot heal the persistent proxy.

## 9. Read and provenance ledger

Required bodies were read in full at the pinned main snapshot: RESEARCH_CONTEXT, CURRENT, tonight’s Explore and the complete three-file 00_core inventory. The optional active-note reads below were CURRENT-linked. The linked lane explanation’s hardware-source accounts were read as attributed records; its PDF and native source engines were not newly audited. No queue body, unlinked historical report, meeting directory or whole-repository sweep was read.

| File | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.12 | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| 00_core/ROADMAP.md | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| 10_workspace/CURRENT.md | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| 10_workspace/nightly/2026-10-24_01_explore_r3_faultable_checks_precision.md | `10a29c486c60563b8331664b9644c71adff041ed` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 10_workspace/active/2026-10-23_checksum_precision_partial_verification.md | `318347cb790f743335648d810088f3efedc1b269` |
| 10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md | `05e8e5e03f96612c19ab3a92fabfae8ca047f336` |

Parallel reviewers independently verified the full-spark/policy proofs, wrapping witness, finite-value boundaries and the width/packing arithmetic. The source report’s 6,588,778 determinant enumeration was **not** rerun or claimed as a new receipt; the smaller checks above and the symbolic proof supply this pass’s corroboration.

Historical completed software evidence remains DONE within the scopes described by CURRENT/context, including MAC Stage0/K32 only. No completed campaign was rerun, rehashed or reclassified, and no historical PARTIAL chronology was changed. The mathematical comparisons and native/FP/migration evidence gaps remain distinct.

**Handoff:** exact r3 survives; wrapping arithmetic and shared-checker reuse can still eliminate safe rejection or the trigger itself.
