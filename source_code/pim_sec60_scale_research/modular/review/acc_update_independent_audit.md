# Independent review: post-B8 ACC faults and signed32 wrap

2026-11-15 KST. Baseline main `1c0a71b71436c9019150b5ff86613404f388ef32`.
This is an independent arithmetic review of the proposed scaled extension,
not native UINT8-scale timing, an actual model trace, RTL/PPA, or a BER result.
All W/S fixtures below are synthetic and explicitly INT8/UINT8 encodable.

## Verdict and exact scope

The final-output two-bit theorem must not be applied automatically to an
earlier accumulator update. The new circular-error radius and strict interval
width certificate are sound, including all physical CHECK cases. They require
one XOR event on one physical lane, fault-free subsequent additions, exact
integer arithmetic on the normal path, trusted metadata, and the existing
complete physical-hypothesis decoder.

The reference kernel performs one uint32 update and then the ACC XOR per B8.
It does not implement UINT8 scaling. The fixtures apply the proposed
`S * sum(W*x)` update with scale constant inside every B8, then the same uint32
addition/XOR order. They establish counterexamples for those arithmetic
semantics, not a claim that a native scaled device has already been measured.

Let `Q=2^32`, `A` be the normal accumulator at the fault boundary, `A'` its
signed32 value after the XOR, and `T` the subsequent normal contribution.
The final signed error satisfies

\[
e=\operatorname{signed}_{32}(A'+T)-(A+T)
  =\delta-qQ,\qquad \delta=A'-A,\quad q\in\{-1,0,1\}.
\]

The bound on q concerns the difference between the two signed32 error
representatives. It does not count wrap events during the faulty trajectory.
The XOR difference δ is a signed sum of distinct bit powers; e need not be.
Subsequent additions can also increase the Hamming distance without wrapping.

## Independent radius derivation

The review enumerates every one/two-bit signed XOR difference, realizes it as
an actual pair of signed32 words, and considers `δ-qQ` for all three q.
There are 2,048 signed representations. For p239 the only absolute nonzero
blind final errors are:

| Absolute final error | Positive initial difference that wraps |
|---:|---:|
| 3,759,144,960 | `2^29-2^20 = 535,822,336` |
| 4,009,754,624 | `2^28+2^24 = 285,212,672` |
| 4,160,749,566 | `2^27+2^1 = 134,217,730` |
| 4,260,364,288 | `2^25+2^20 = 34,603,008` |
| 4,290,772,736 | `2^22+2^8 = 4,194,560` |

No single-bit or unwrapped p239-blind case exists. Consequently the original
syndrome-only claim remains valid for final-word two-bit flips, but not for
arbitrary earlier ACC updates with subsequent wrap.

For the five-bit p63157 result, this review independently enumerates all
68,004 positive multiples below Q. For each e, it minimizes the number of
signed digits for the **integer** targets e and e−Q separately, requiring
zero remaining target after 32 divisions. Since signed digits at positions
0…31 sum to an integer strictly between −Q and Q, these are the only two
integer lifts. This differs from the primary implementation's bitwise residue
DP with discarded final carry. Exhaustive ternary expressions at widths1…8
check 1,012 integer targets and agree with the recurrence.

| Modulus / maximum flipped bits | Minimum blind error | Positive blind errors | Universal B8 length bound |
|---|---:|---:|---|
| 239 / 2 | 3,759,144,960 | 5 | L≤448 |
| 251 / 2 | 33,554,433 | 9 | General diameter condition certifies no B8 length |
| 63157 / 5 | 2,950,695,040 | 28 | L≤352, conditional on exact2+mod2 packing |
| 65521 / 2 | 4,293,984,256 | 1 | L≤512, conditional on exact2+mod2 packing |

The p251 L8 final-only theorem remains valid. The general diameter certificate
does not exploit that its only post-B8 fault site is already the final output.
The p63157 bound is sufficient; this review does not supply an L360 DUE or
claim that352 is sharp for that configuration.

## Why the physical CHECK lanes are covered

For a nonblind DATA error, distinct nonzero prime-modulus coefficients locate
the DATA lane. For a blind error, `|e|≥rho`; a normal interval whose diameter
is strictly below rho cannot contain both the original and corrupted value.
Its invalid physical lane excludes every competing location hypothesis.
Equality is deliberately rejected by the sufficient-condition certifier.

An exact CHECK limb error is multiplied by `−256^r` in the exact syndrome.
This radix factor is invertible modulo each tested modulus, so the same
physical-error divisibility criterion applies. Nonblind exact CHECK errors
exclude all DATA hypotheses; blind ones are eliminated by the CHECK interval
diameter. Every physical CHECK diameter is at most `32640L`, hence16,711,680
throughL512, below every radius above. Modular CHECK faults leave the exact
syndrome zero and preserve DATA. This is a DATA-return guarantee, not a
guarantee to reconstruct or detect every damaged CHECK value.

Actual row gcd constraints only remove candidates and do not weaken these
proofs. The new trace certifier correctly checks all64 physical intervals,
the existing exact2 packing signs when needed, and coefficient/unit conditions.
It rejects scales that change inside a native B8 by requiring `block_size`
to be a positive multiple of8.

## B8 counterexamples and sharp p239 cutoff

For p239/L456, all60 rows use W127/S255 for the first448 terms. The final B8
uses S253 and W`[127,127,127,127,127,127,127,126]`. Every activation is127.
The DATA0 fault flips bits20/29 immediately after the first B8.

| Quantity | Value |
|---|---:|
| Initial normal ACC | 32,903,160 |
| ACC after XOR | 568,725,496 |
| Initial signed difference | 535,822,336 |
| Final normal DATA | 1,875,189,925 |
| Final faulty DATA | −1,883,955,035 |
| Final error | −3,759,144,960 = −239×15,728,640 |
| Final Hamming distance | 6 |
| Actual DATA interval/gcd | [−1,889,955,200,1,875,189,925], gcd1 |

There is exactly one surviving DATA correction hypothesis, DATA0. However,
the alternate exact CHECK limb2 original value1,678,984 also satisfies its
physical metadata, compared with observed1,736,344. It explains the same
syndrome while leaving the corrupted DATA untouched. Thus the complete
decoder correctly returns DUE. Treating a zero modular syndrome as CHECK-only
would silently return wrong DATA in this case.

The analogous L448 fixture corrects the same two-bit event because its
corrupted DATA leaves the valid interval. Padding the L456 witness with zero-W
and zero-x B8 blocks preserves its outputs, metadata, and DUE for every B8
length456…512. Therefore448 is a **sharp universal B8 cutoff for the existing
decoder and these assumptions within L≤512**. This is not an information
theoretic impossibility for decoders using extra input information, and does
not prevent trace-specific certification beyond448.

For p251/L16, all60 rows use W`[-128]×15+[-127]` and both block scales251.
Only activation index8 is nonzero, equal to100. Flipping bits0/25 in ACC0 after
the first B8 produces33,554,433. After the second B8, normal DATA is−3,212,800
and faulty DATA30,341,633. The final Hamming distance is8, although only two
bits were flipped at the first update. There is no faulty-path wrap here;
the blind error33,554,433 leaves all60 DATA hypotheses valid and yields DUE.
This witness requires no fault site inside the scalar reduction of one B8.

## Reproduction and results

```bash
python source_code/pim_sec60_scale_research/modular/review/acc_update_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/acc_update_independent_audit.json
```

The script checks the first and final B8 boundaries in five synthetic
fixtures: p251/L8, p251/L16, and p239/L448/L456/L512. At each boundary it injects
all528 nonempty one/two-bit masks into every one of64 physical lanes. It
compares every result with an independent physical-location oracle, including
the modular CHECK's congruence and interval/gcd feasibility.

- **304,128 nonmasked events:** 284,940 CORRECTED, 19,008 DATA_SAFE,180 DUE,
  zero wrong DATA returns. All19,008 physical CHECK events preserve DATA.
- **17,728** events have final error different from the initial signed XOR
  difference because of wrap. These are arithmetic case counts, not BER.
- All p239/L448 and p251/L8 events correct; every DUE belongs to a deliberately
  retained longer-length DATA counterexample fixture.
- Eight separately checked zero-padded lengths456…512 retain p239 DUE.
- Seven trace-interface checks cover p239448/456, conservative p251L8 failure,
  a narrow p251L512 trace, p63157 packing with352/360, and p65521L512.

The JSON records the exact reviewed primary/reference source hashes and the
full synthetic witnesses. The new review adds no runtime decoder operation,
PIM round, lane, or replay. Offline certification still costs computation;
actual native scale semantics, real traces, and hardware cost remain open.
