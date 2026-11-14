# Independent audit: all-activation correlation gap

**PASS.** The supplied synthetic L8/B8 window is correctly decoded for every
signed INT8 activation and every UINT8 replacement of its one DATA execution
scale, although the existing interval/GCD offline certificate returns
`NO_CERTIFICATE`. The gap is in a sufficient offline certificate; this audit
adds no runtime decoder operation and changes no production source.

The sole active row has W=[14,85,0,0,0,0,0,0], S=137. All other W/S are zero.
Signs are [1,-1] repeated 30 times; the audit checks DATA0 and an otherwise
identical DATA1 variant, giving both packing signs. Intended W/S, CHECK
precompute, and normal metadata are trusted. A fault changes one DATA scale
for one whole B8 block. This is not a shared, persistent, CHECK-scale, or
control fault claim.

## Independent reconstruction and proof

The audit reconstructs signed-byte packing, every DATA/CHECK row, and each
normal range/GCD without calling the implementation under review. For DATA0,
the intended coefficients are [1918,11645]. Exact CHECK0/1 coefficients are
[126,125] and [7,45]; the modular CHECK rows are the same. The DATA metadata
is [-1736064,1722501], gcd 137. CHECK0 is [-32128,31877], gcd 1, width 64005;
CHECK1 is [-6656,6604], gcd 1. The negative-sign exact CHECK rows and ranges
are reflected. All other DATA rows have singleton normal value zero.

Let u=14x0+85x1. Its range is [-12672,12573]. Since 63157=137*461,
S'-137 lies in [-137,118], and |u|<63157, a nonzero blind error is possible
only for S'=0 and u=461k, giving e=-63157k with 1<=|k|<=27. All remaining
nonzero faults have distinct DATA syndromes: every slope and every pairwise
slope difference is invertible modulo 63157. Exact CHECK alternatives require
zero modular syndrome; modular CHECK alternatives cannot repair a nonzero
exact syndrome. Thus nonblind errors uniquely restore the injected DATA row.

For a blind error, every other DATA hypothesis requires a nonzero value in
a singleton-zero row and fails. CHECK1 requires 256|63157k, hence 256|k,
which is impossible. CHECK0 fails its width bound when |k|>=2. Only k=+/-1
requires correlation between the activation and the original CHECK output.
The exhaustive signed INT8 solutions and hypothetical CHECK0 repairs are:

| k | x0 | x1 | original CHECK1 | hypothetical CHECK0 |
|---:|---:|---:|---:|---:|
| -1 | -124 | 15 | -193 | 49408 |
| 1 | -46 | 13 | 263 | -67328 |
| -1 | -39 | 1 | -228 | 58368 |
| 1 | 39 | -1 | 228 | -58368 |
| -1 | 46 | -13 | -263 | 67328 |
| 1 | 124 | -15 | 193 | -49408 |

Each repair equals -256*CHECK1 and lies outside CHECK0's normal range.
Negative packing signs negate these exact CHECK values and preserve the
exclusion. Therefore every nonzero fault has only the intended DATA result.
Masked or unchanged faults leave the golden words unchanged.

The interval/GCD certificate nevertheless permits CHECK0 at |k|=1 because
63157<=64005 and gcd=1. It does not condition that overlap on the same x that
realizes u=+/-461. Its unresolved witness is expressly not a full DUE witness.
The audit confirms `NO_CERTIFICATE` and a sole CHECK0 relaxation candidate for
both signs, without modifying that existing certifier.

## Reproducible bounded verification

`python3 source_code/pim_sec60_scale_research/modular/review/scale_correlation_independent_audit.py`

The standalone script writes its neighboring JSON and this review. It
enumerates 65,536 effective activation pairs and
all 256 replacements (16,777,216 tuples), classifies
138 nonzero blind tuples, and independently solves both
defining equations at all 64 physical locations for every blind tuple in
both sign variants (276 calls). The same oracle
also checks replacement S'=138 at every nonzero-dot activation in both sign
variants (131,066 calls). Every oracle result is
compared with the existing full physical-candidate helper. Nonblind coverage
for the other replacements follows the algebra above, not a claim that all
16,777,216 tuples ran through the decoder. Columns
2..7 are identically zero in every physical row, so all 256^8 full activation
vectors are covered by the 256^2 effective combinations. Faulty DATA remains
within [-3231360,
3206115], inside signed32.

The primary script and saved result were also inspected and hash-bound.
Their exact positive and negative DATA0 fixtures were independently rebuilt;
all 276 blind cases plus all 4,080 deterministic primary controls were rerun
through the independent oracle. Metadata, six correlation cases per sign,
and classification counts match the saved primary result. The primary code
was not imported to compute expected answers. Its negative variant flips
DATA0's packing sign; the main audit additionally covers active DATA1 with
slope -1 and the original alternating signs.

Two genuine prior CHECK0-DUE controls are preserved: W=[127,127,127,126,0,0,0,0],
S=1->138, x=[-43,0,0,47,0,0,0,0], for positive and negative signs. Each retains
two distinct DATA outputs (461 and 63618) under physical locations DATA and
CHECK0. This establishes that the independent oracle retains CHECK hypotheses.

All inputs are synthetic. There are zero actual UINT8 W/S trace runs, no
native scale-placement verification, no empirical BER estimate, and no PPA
measurement. Source hashes and exact counters are in the adjacent JSON.
