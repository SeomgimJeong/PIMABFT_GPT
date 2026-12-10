# Exact shift error reconstruction in the v2 corrector

`sec60_corrector` adds `parameter integer SHIFT_ERROR=1`. Its ports, verdict
encoding, logical patch index, raw-word handshake, range check, and stalled
response contract are unchanged. `SHIFT_ERROR=0` retains the original two-state
Bézout reconstruction as the baseline. The old source tree is not modified.

The two cross products and the binary search are unchanged: at most five
unsigned43 comparisons, each evaluated in two cycles using one shared small
coefficient shift/add engine. PASS and CHECK-candidate requests still respond
without searching. A nonmatching slope still produces DUE without reading DATA.

## Integer proof

Let `(a,b)` be the positive anchor and let `lambda` be the lane sign, chosen as
`+1` when syndrome signs agree and `-1` when they differ. For a nonzero exact
cross-product hit,

```text
b*abs(S0) = a*abs(S1)
b*S0 = a*lambda*S1
gcd(a,b) = 1
```

Therefore `a` divides `S0`. For the integer `e=S0/a`, the second equation gives
`lambda*S1=b*e`. Every one of the thirty authoritative anchors has at least one
coefficient in `{1,2,4,8}`. If `a` is in that set, v2 selects signed `S0`; otherwise
it selects signed `lambda*S1`. For the selected coefficient `2^k`, the selected
signed syndrome is exactly `2^k*e`, so arithmetic right shift by `k` returns `e`.
The fixed table selects the a axis for 18 anchors and the b axis for 12 anchors;
both signs of each anchor are covered by the regression.

The implementation reconstructs the signed axis from its stored unsigned41
magnitude and sign after extension to signed44. For the b axis, it applies the
lane sign explicitly; a negative-b lane must use `-S1`, not `S1`. Both axis
magnitudes are below `2^40` in the legal syndrome domain, so signed44 sign
application is exact. The error remains signed44 through the existing
`raw_DATA-e` subtraction and signed32 fit check.

Arithmetic right shift rounds a nonmultiple negative number toward negative
infinity. Such rounding must never create a candidate. Before accepting the
shift, v2 requires the selected magnitude's low `k` bits to be zero. Divisibility
by `2^k` is unchanged by taking absolute value. This guard is guaranteed to pass
for every legal exact hit by the coprimality proof above; a failed guard returns
DUE with no raw DATA read or patch. It also rejects an unsupported selected
coefficient if a future table violates the current power-of-two contract.

The existing syndrome bounds remain `|S0| <= 471*2^31` and
`|S1| <= 477*2^31`. Thus all cross products still fit unsigned43. The baseline
Bézout proof and signed44 intermediate bounds remain valid for `SHIFT_ERROR=0`.
No division, saturation, absolute-value rounding, or modular arithmetic is used.

## Elaboration and cycles

The generated `g_bezout` block contains the hit-rank register, stored lane sign,
Bézout lookup calls, term-u register, and term addition. It elaborates only for
`SHIFT_ERROR=0`. The common coefficient include may still contain unused
Bézout function definitions; those definitions instantiate no shift-mode ROM.

In shift mode, the signed shift and remainder check run in parallel with the
found comparison. On a hit, `SEARCH_A` captures `e` and transitions directly to
`READ_REQ`. This skips `ERROR_U` and `ERROR_V`: an exact candidate, including an
eventual out-of-range DUE candidate, saves two cycles when the raw interface
does not stall. PASS, CHECK candidate, and no-match DUE cycle counts are unchanged.
Backpressure can independently delay either implementation's raw response.

The standalone `proc; opt` elaboration audit measured 279 register bits for the
baseline and 229 for shift mode. It found zero `g_bezout`/u-ROM/v-ROM datapath
names in shift mode and one signed arithmetic-shift cell. These are elaborated
graph counts, not mapped area or timing claims.

## Independent verification

```sh
python3 source_code/PIM/pim_sec60_max8_rtl_v2/verification/corrector/run.py --output <fresh-directory>
python3 source_code/PIM/pim_sec60_max8_rtl_v2/verification/corrector/audit_elaboration.py --output <another-fresh-directory>
```

The direct regression enumerates all sixty logical columns with Python
`Fraction`; it does not consume sorted slopes, Bézout coefficients, RTL shifts,
or the state-machine schedule. It runs both parameters with and without random
raw-interface stalls and checks stable held requests/responses and reset
cancellation. A separate compile of the immutable pre-v2 corrector must match
v2 `SHIFT_ERROR=0` function and unstalled cycle trace exactly.

Seed 20261110 passed 24,190 cases per run: the unchanged 11,454-case original
suite, 10,200 exact signed-error/INT32-boundary cases, and 2,536 nonzero-remainder
neighbours around small errors and legal-domain bounds. Negative-b columns and
negative errors are included. The original suite's vector SHA256 remains
`5c3e048d7948de41ddba17c8d7e35a629a5345b8676fa14b58dd360ce76537d9`.

The oracle classes were 182 PASS, 136 CHECK candidates, 11,026 corrected, and
12,846 DUE. Both modes matched all answers and comparison counts. All 13,492
exact candidates saved two unstalled cycles; the other 10,698 cases saved zero.
This direct syndrome proof complements full-top integration and mapped PPA.
