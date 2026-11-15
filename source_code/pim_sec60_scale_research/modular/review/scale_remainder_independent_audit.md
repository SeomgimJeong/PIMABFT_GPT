# Independent audit: shared-remainder correlation gap

**PASS.** The synthetic L16/B8 fixture is corrected for all signed INT8
activations and every lane-local one-whole-block DATA scale-byte replacement,
for either DATA0 packing sign. The existing joint certificate returns
`NO_CERTIFICATE / joint_projection_unresolved` with exact remainder
reachability and no resource refusal. This is a completeness gap in a
sufficient offline certificate; no unsound certificate or runtime decoder
defect was found.

The reviewed source baseline is `3203cdb2487e40731d0a469549b1987fd56cc53d`.
Only DATA0 has nonzero weights: block0 `[127,126,0,0,0,0,0,0]`, scale1;
block1 `[1,0,0,0,0,0,0,0]`, scale129. Other weights/scales are zero.
Intended W/S, signs, CHECK precomputation/execution and normal range/GCD
metadata remain trusted. This is not a shared-scale, CHECK-scale, persistent
multiblock or control-fault result. All inputs are synthetic.

## Independent reconstruction and all-case proof

The review script imports neither the primary gap script nor its oracle.
It independently reconstructs signed-byte packing, all physical rows and
normal metadata, then solves the two defining equations by substituting one
unknown at each of 64 physical locations. The existing encoder, decoder
helper and certifiers are comparison targets only.

Write `u=127x0+126x1` and `z=x8`. For packing sign `s`, normal DATA0 is
`u+129z`; CHECK0/1 are `s(u-127z)` and `sz`. The modular pair repeats those
two rows. DATA0's normal interval is [-48896,48514], gcd1; positive CHECK0's
is [-48513,48387], gcd1, width96900. Negative CHECK intervals reflect the
positive ones. All 59 other DATA rows have singleton-zero metadata. The
other 13 activation coordinates have zero coefficients in every normal and
faulty physical computation, so the reduction to three coordinates is exact.

Since `p=63157=137*461`, `|u|<=32384<p`, and `S'-1` is in [-1,254], the
only nonzero blind block0 faults have `S'=138`, `u=461k`, `e=pk`, with
`0<|k|<=70`. A block1 fault has `|e|=|(S'-129)z|<=16512<p`; every nonzero
such error is nonblind. Faults on all other 118 lane/block positions are
masked. The only blind replacement is not a one-bit change; all scale-bit
faults are covered and both existing bit certificates pass.

For a nonblind error, every slope and every pairwise slope difference is a
unit modulo p. A wrong DATA location cannot satisfy both equations. An
exact CHECK replacement cannot change the nonzero modular syndrome, and a
modular CHECK replacement cannot change the nonzero exact syndrome.
The true DATA repair survives, so the DATA result is unique.

For a blind error, the 59 wrong DATA hypotheses require a nonzero value in
a singleton-zero row. Modular CHECK2/3 still cannot repair the exact
syndrome. Exact CHECK1 requires `256|pk`, hence `256|k`, which is impossible.
For `|k|>=2`, the CHECK0 shift exceeds its normal interval width. For the
remaining cases, the received target and alternate CHECK0 are respectively
`138u+129z` and `s(138u-127z)`:

| u | Legal support pairs (x0,x1) | Target-valid z | CHECK0-valid z | Shared z |
|---:|---|---|---|---|
| -461 | (-83,80), (43,-47) | 115…127 | -128…-119 | none |
| 461 | (-43,47), (83,-80) | -128…-118 | 120…127 | none |

Both separate projections are exact and nonempty. CHECK0's conditioned
support value depends only on u, so the unresolved possibility comes solely
from losing the common z between target and rival. For either sign, the
current certificate records 256 prefix trials, two support solutions and
one exact remainder bitset of 256 positions, with no fallback or refusal.
The explicit fallback control and a 255-trial support limit both fail closed
to `NO_CERTIFICATE`, with their respective expected bases.

## Bounded execution and accounting

The script enumerates all 65,536 support pairs, finding three zero-dot
pairs, 142 nonzero blind pairs and four critical pairs. Every blind pair is
tested with all 256 z values and both signs: **72,704 exhaustive blind
events**, including all 2,048 critical events. It also tests every byte at
both active positions, nine selected support pairs and nine remainder
values including the projection boundaries.

| Actually executed checks | Count |
|---|---:|
| Exhaustive nonzero blind events | 72,704 |
| Additional nonzero directed controls | 64,260 |
| Intentional S127 DUE controls | 2 |
| Total nonzero direct-oracle calls | 136,966 |
| Existing-helper comparisons of those calls | 136,966 |
| Unique correct DATA results | 136,964 |
| Intentional DUE results | 2 |
| Separate zero-error helper controls | 18,684 |

The directed controls include 64,188 nonblind events and 72 repeated blind
events. The DUE controls are blind as well; total executed blind calls are
72,778. These are execution counts, not counts of distinct events. There
were no unexpected DUEs or wrong-DATA outcomes.

Per packing sign, the analytical classification over `256^3` effective
activation representatives and 255 changed bytes at all 120 positions is
513,382,809,600 events: 8,539,472,640 nonzero events; 16,907,520 masked events
at active positions; 504,826,429,440 masked events at zero-weight positions.
Of the nonzero events, 36,352 are blind and 8,539,436,288 are covered by the
nonblind theorem. These large counts are **not decoder executions**. Each
effective activation represents all `256^13` assignments to inert columns.

Changing only block1's scale to127 preserves the intended genuine DUE:
at `(x0,x1,z)=(-43,47,-128)`, block0 S1→138 gives golden DATA0=-15795 and
received DATA0=47362. Both DATA0 and CHECK0 hypotheses survive with distinct
DATA tuples, for both packing signs. The oracle therefore retains CHECK
alternatives instead of treating a surviving DATA hypothesis as sufficient.

## Bounds, provenance and reproduction

All block0 byte replacements give DATA0 in [-8274432,8209788]; all block1
replacements give [-65024,64516]. The absolute error is at most8225536.
Physical MAC prefixes also fit these absolute bounds. Even a conservative
absolute-sum bound for candidate decoder equations and prefixes, using at
most two nonzero DATA words and maximum modular slope30, is495080321,
below signed32 maximum2147483647. No rounding, saturation or wrapping is
used in the proof or oracle.

The primary proof, source, trace and saved result were inspected. Its
classification, certificate output, 79,336 nonmasked executions and two
intentional DUEs agree. The JSON binds all reviewed files and the independent
audit source by SHA-256, including primary source
`e8028df3e778a1510726cc1c2d006cae0c63903150d45f1065719d7fcd66826f`
and primary results
`b354f04223252efee80c1189cb90312721735d04813be97b1cce9b5004a2e5b8`.

One initial audit run completed its event checks but failed a provenance
assertion comparing the entire trace object: the saved trace also has a
descriptive field. The harness was adjusted to compare the arithmetic input
fields and separately verify the full trace hash; the added primary oracle
hash was resolved in its review directory. No mathematical or decoder-event
assertion failed. The final complete rerun passed.

From repository root:

```bash
python3 source_code/pim_sec60_scale_research/modular/review/scale_remainder_independent_audit.py
```

This writes the neighboring JSON. No production source was modified, no
earlier large suite was rerun, and no general coupled-remainder certificate
was implemented. Actual W/S trace runs, additional runtime decoder operations
and additional PIM MAC rounds are all zero. Native scale placement/reset,
physical BER and RTL/PPA remain outside this synthetic arithmetic audit.
