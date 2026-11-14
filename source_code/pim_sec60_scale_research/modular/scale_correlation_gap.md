# A strict correlation gap in offline scale certification

## Result and scope

**PROVED for the explicit synthetic trace below:** the unchanged complete
64-physical-location decoder restores normal DATA for every signed INT8
activation and every lane-local one-block scale-byte replacement, although
`scale_pruning_certificate.py` returns `NO_CERTIFICATE`. This is a strict gap
in the sufficient offline relaxation, not a decoder DUE and not a new runtime
decoding rule.

Use the previous model: 60 DATA + 4 CHECK, exact2 + mod63157(2), signed INT8 W/X,
UINT8 integer scale, L=8, block size8, exact no-rounding/no-saturation arithmetic,
and CHECK scale1. Exactly one DATA lane executes one entire block with S′ in
place of intended S. Intended W/S metadata, CHECK preprocessing/execution and
the external decoder remain trusted. Shared/control faults, CHECK-scale faults,
persistent multi-block faults and corrupted intended metadata are excluded.
Normal and substituted-UINT8 DATA paths remain inside signed32.

This report starts from main `797563310eae1fd21751fcbed04dd948f80dda71`.
No actual UINT8 W/S trace became available in that head; the prior absence was
not re-searched. All numbers below are synthetic arithmetic, not captured model
coverage, model accuracy, native timing, measured BER or RTL/PPA.

## Small portable trace

[Input JSON](scale_correlation_gap_trace.json) supplies all60 rows and signs.
Only DATA0 has nonzero weights:

| Quantity | Value |
|---|---|
| DATA0 W | `[14,85,0,0,0,0,0,0]` |
| DATA0 intended S | 137 |
| Other59 DATA W/S | all zero |
| Packing signs | `[1,-1]` repeated30 times |
| Exact CHECK0 coefficients | `[126,125,0,0,0,0,0,0]` |
| Exact CHECK1 coefficients | `[7,45,0,0,0,0,0,0]` |
| Modular CHECK coefficients | equal to the two exact rows in this fixture |

The encoded coefficient identity is

\[
137[14,85]=[1918,11645]=[126,125]+256[7,45].
\]

All packed coefficients are legal signed INT8. DATA0's normal metadata is
`[-1736064,1722501], gcd137`; CHECK0 is `[-32128,31877], gcd1`, and CHECK1 is
`[-6656,6604], gcd1`. The largest absolute substituted DATA0 is3,231,360.
Columns2..7 are zero in every normal physical row **and every possible faulty
DATA computation**, so enumerating all256² values of `(x0,x1)` covers all256⁸
full activation vectors exactly. A scale fault on any other DATA lane is masked.

Let

\[
u=14x_0+85x_1,\qquad c_0=126x_0+125x_1,\qquad
c_1=7x_0+45x_1.
\]

Then `137u=c0+256c1` and `-12672≤u≤12573`.

## Complete physical-hypothesis proof

For a nonzero fault `e=(S′−137)u` that is not divisible by63157, the existing
unit-slope and unit-slope-difference argument singles out the true DATA lane.
Every exact CHECK hypothesis requires zero modular syndrome; every modular
CHECK hypothesis requires zero exact syndrome. Neither can explain this
nonblind DATA error. The true repair is normal and all untouched CHECK words
are normal.

For a blind nonzero error, `63157=137×461` and `|u|<63157` imply
`S′=0`, `u=461k≠0`, and `e=-63157k`. The other possible scale difference137
would require S′274, outside UINT8. All other allowed differences are coprime
to63157. Thus it suffices to examine this one replacement, retaining all64
physical hypotheses:

1. **Other59 DATA:** each normal row is the singleton0. Repairing another lane
   by a nonzero error cannot satisfy its range/GCD metadata.
2. **Two modular CHECK lanes:** the exact syndrome is nonzero, so neither can
   explain the observation.
3. **Exact CHECK1:** its hypothesized correction needs `256|e`, equivalently
   `256|k`. But `0<|k|≤27`, so this is impossible.
4. **Exact CHECK0:** the normal width is64,005, smaller than `2×63157`.
   Therefore `|k|≥2` is impossible. The only remaining cases are `u=±461`.

For `u=461`, the full signed INT8 solution set is exactly:

| `(x0,x1)` | Normal c0 | Normal c1 | Hypothetical repaired c0 = c0−63157 |
|---|---:|---:|---:|
| `(124,-15)` | 13,749 | 193 | −49,408 |
| `(39,-1)` | 4,789 | 228 | −58,368 |
| `(-46,13)` | −4,171 | 263 | −67,328 |

Indeed `x1=-1+14t`, `x0=39−85t`, with `t∈{-1,0,1}`. All three repaired
values are below CHECK0's normal minimum−32,128. The solutions for `u=-461`
are their negatives; repaired CHECK0 values49,408/58,368/67,328 exceed31,877.
Equivalently, after S′0 the candidate CHECK0 value must be `−256c1`, and
`|c1|≥193` on these six activation vectors. **No alternative CHECK hypothesis
survives**, while the true DATA repair always does.

Negating DATA0's packing sign negates both exact and modular CHECK rows.
Their normal intervals also negate. The same argument applies; the verification
explicitly includes this second packing sign rather than assuming it away.

## What the offline relaxation forgets

The current certifier correctly computes that `u=-461` is reachable, that the
received DATA0 value0 satisfies its normal interval/GCD, and that CHECK0's
unconditional interval admits two values differing by63157. It therefore
returns `NO_CERTIFICATE`, with a CHECK0 competitor, for both packing signs.

These facts do not share a necessarily common activation. For positive sign,
an error−63157 can fit the low CHECK interval only if its original value is in
`[31029,31877]`. Conditional on `u=461`, the actual possible c0 values are
`{-4171,4789,13749}`; none is in that interval. For `u=-461`, the permitted
original interval is `[-32128,-31280]`, while actual c0 values are
`{-13749,-4789,4171}`. Thus the precise lost information is the **joint
reachability of `(block_dot, CHECK0_output)` under the same activation**.
It is not a missing runtime CHECK test, an error in the conservative bound,
an intended-zero-row case, or a residual ambiguity of the actual decoder.

The runtime decoder already sees actual c0 and rejects the false CHECK0 repair.
Offline conditional reachability could prove this for more traces, but would
need a separate sound treatment of all shared activation correlations and
unaffected blocks. No such general extension or global completeness claim is
made here, and the existing certifier is deliberately unchanged.

## Reproduction and evidence accounting

From the repository root:

```bash
python source_code/pim_sec60_scale_research/modular/scale_correlation_gap.py > source_code/pim_sec60_scale_research/modular/scale_correlation_gap_results.json
python source_code/pim_sec60_scale_research/modular/scale_pruning_certificate.py --trace source_code/pim_sec60_scale_research/modular/scale_correlation_gap_trace.json --modulus 63157 --fault-class scale_byte
python source_code/pim_sec60_scale_research/modular/review/scale_correlation_independent_audit.py
```

[Primary result](scale_correlation_gap_results.json) PASS:

- 131,072 effective activation assignments: all65,536 per packing sign.
- 33,421,830 nonmasked changed-byte events **classified mathematically**:
  33,421,554 nonblind events covered by the slope theorem and276 blind events
  explicitly passed through the unchanged full physical candidate enumerator.
  These are not33million direct decoder calls or a BER denominator.
- Of 276 blind events,264 are excluded by CHECK0 width and12 require the joint
  activation argument (six per sign). All276 return unique normal DATA.
- 4,080 additional full physical oracle controls test every changed byte at nine
  deterministic activation pairs per sign; these overlap the all-activation
  domain and are not extra coverage.1,530 active-lane masked changed-byte
  assignments are counted separately.
- One genuine prior CHECK0/DATA0 DUE control is preserved: W`[127,127,127,126]`,
  S1→138, x`[-43,0,0,47]`, outputs461/63,618. This prevents treating every
  `NO_CERTIFICATE` as either correction or DUE. Wrong DATA0.

[Independent audit](review/scale_correlation_independent_audit.md) reconstructs
packing/metadata and uses direct full physical-location equation checks rather
than the primary candidate routine. Its own JSON binds the audited source
hashes. Its command writes the neighboring JSON/review itself; stdout is only
a summary and must not be redirected onto that JSON. Existing normalization,
ACC, and earlier scale campaigns are not rerun.

There is no added runtime decoder operation, lane, PIM MAC round, replay or
retry. This offline proof/enumeration costs host computation. Existing metadata,
short-L transfer/reset/check/external-accumulation and modulus-support costs
remain. Actual W/S qualification still requires native scale placement,
rounding/overflow/CHECK-scale1 semantics and the lane-local fault footprint.

## Next bounded task

If a genuine W/S interval becomes available, qualify it with those semantics
and existing packing certificates. Otherwise build a small-support offline
joint-reachability certificate that can retain `(block_dot, competing physical
row)` correlation, prove its soundness for unaffected blocks and all CHECK
roles, and distinguish any remaining relaxation from demonstrated DUE. Keep
the runtime decoder and PIM work unchanged; do not restart broad trace searches.
