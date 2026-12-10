# Corrector arithmetic and interface

This retained Bézout proof describes v2 `SHIFT_ERROR=0`. The v2 default
`SHIFT_ERROR=1` and its exact shift/divisibility proof are documented in
[corrector_shift.md](../../docs/corrector_shift.md). The direct regression now
checks both modes plus the immutable pre-v2 baseline.

`sec60_corrector` accepts one signed41 syndrome pair. The parent retains group
identity and all original DATA until the final response handshake. The corrector
requests exactly one logical DATA index after finding a matching slope; it has
no group DATA buffer. A failed candidate produces DUE with `patch_valid=0`.

The legal input domain follows from arbitrary signed32 DATA and CHECK limbs:
`|S0| <= 471*2^31`, `|S1| <= 477*2^31`. Both magnitudes are below `2^40`.
The unsigned41 absolute-value storage therefore loses no bit, and every
coefficient product is at most `8*477*2^31 < 2^43`. Shifts take place after
extension to unsigned43. The complete representable signed41 space is broader
than this legal domain; in particular `8*abs(-2^40)` is outside unsigned43.

The generated minimal-L1 Bézout coefficients have maximum absolute coefficient
3 and maximum `|u|+|v|=5`. Each product is extended from unsigned43 to signed44
before its sign is applied. Consequently all signed sums have magnitude at most
`5*477*2^31 = 2385*2^31 < 2^43`. Including the raw signed32 word gives the safe
subtraction bound `2386*2^31 < 2^43`. No saturation or modular arithmetic occurs.

On a positive-slope hit, `b*abs(S0)=a*abs(S1)`. The lane sign is negative exactly
when the syndrome signs differ. Thus `b*S0=a*sign_lane*S1`. Since `gcd(a,b)=1`,
integer `e` exists with `S0=a*e` and `sign_lane*S1=b*e`. The generated relation
`u*a+v*b=1` makes the computed signed44 Bézout sum exactly this `e`. A successful
patch therefore clears both syndromes. Range acceptance requires bits 43:31 of
`raw-e` to equal thirteen copies of bit31, exactly the signed32 fit condition.

Binary search uses the half-open interval `[0,30)`. A comparison either finds
the unique slope or discards the midpoint and at least half the interval.
Thirty entries require at most five comparisons. Two cycles per comparison
allow the same selectable shift/add engine to evaluate both cross products.
That engine is then reused for the two Bézout terms. There are no variable
multipliers or dividers. The PASS and CHECK-candidate classes skip the search.

Request ready is asserted only while idle. Candidate request valid/index remain
stable until granted; raw response ready follows grant and allows arbitrary
response delay. Response status, patch, and comparison count remain stable
under output backpressure. Reset cancels an in-flight transaction.

Run the direct independent Fraction regression with:

```sh
python3 source_code/PIM/pim_sec60_max8_rtl/verification/corrector/run.py
```

The regression uses only the authoritative anchor list, enumerates all logical
columns, and does not consume sorted search or Bézout tables. It covers all
sixty signed slopes, ACC32 extremes and negative values, out-of-range patches,
legal-domain syndrome extremes, small integer direction enumeration, random
syndromes, delayed candidate reads, stalled responses, and reset cancellation.
This direct corrector test complements the separate full-group decoder tests.
