# Independent audit of the bounded joint scale certificate

**PASS. No soundness defect found in the reviewed implementation.** The new
offline certificate proves the strict W=[14,85], S=137 correlation-gap trace
for both packing signs and for target DATA0 and DATA1. The old interval/GCD
certificate remains `NO_CERTIFICATE` on all four variants. Runtime decoding
and PIM computation are unchanged.

## Mathematical review

The model is one DATA execution-scale replacement for one entire block, with
signed INT8 weights/activations and a UINT8 replacement scale. Intended W/S,
packing, CHECK computation, and normal range/GCD metadata remain trusted.
The pre-existing packing check runs before any certificate is issued.

For target lane i, let u be the fault-block dot and e=(S'-S)u. Masked errors
have no output effect. For a nonblind e, invertible slopes and pairwise slope
differences isolate the correct DATA hypothesis. Exact CHECK alternatives
require zero modular syndrome, while modular CHECK alternatives cannot change
the nonzero exact syndrome. This audit independently checks the slope facts
on its strict-gap fixtures and solves both defining equations at all64 sites
in its finite physical tests.

For nonzero blind e, every alternative DATAj proposes the normal row value
shifted by -sign(j)*sign(i)*e. Exact CHECKr proposes a shift sign(i)*e/256^r,
requiring divisibility by256^r. The implementation uses these signed physical
word shifts, includes every exact CHECK role, and excludes modular CHECK roles.

The new necessary condition is sound: every actual activation realizing u
restricts to one of the enumerated assignments on the nonzero W support in
the fault block. The pivot algorithm enumerates every remaining INT8 variable
and solves the last one exactly, so a completed slice loses no assignment.
For each competing physical row, its contribution on that support is retained
jointly with u. Every other coordinate is included in the independent
remainder, including zero-W coordinates within the fault block and every
coordinate in unaffected blocks. Those variables are independent of the
support equation. The GCD-compressed bitset is exact; when its span limit is
exceeded, interval/GCD replacement is a superset. The integer ceiling/floor
bounds and row-GCD tests preserve every possible shifted value.

The original target-validity relaxation and each competitor projection can
use different remainder activations. This only retains extra alternatives;
it cannot cause false certification. A certificate is issued only after
every blind replacement/dot pair has all alternatives excluded. An unfinished
slice returns `NO_CERTIFICATE`. A surviving projection also returns
`NO_CERTIFICATE` and is explicitly not a full DUE witness.

## Independent verification

The standalone audit reconstructs signed-byte CHECK packing and metadata and
uses a direct all64-location equation solver. Reviewed helpers are invoked
only for comparison; they do not produce expected encoding or oracle answers.

| Check | Count / outcome |
|---|---:|
| Full Cartesian assignments for selected support-slice tests | 16,908,800 |
| Exact support-slice comparisons, including negative pivots and three-coordinate support | 27 |
| Empty-support cases | 3 |
| Exact and fallback remainder-shift comparisons | 4,752 |
| Full joint-row projection comparisons | 180 |
| DATA/exact-CHECK shift and sign controls | 112 |
| Modular CHECK roles rejected | 24 |
| Strict-gap variants | 4 certified |
| Strict-gap blind events checked by all64-location oracle | 552 |
| Additional baseline oracle controls, all four moduli | 7,140 |
| Directed real DUE controls | 8 retained |
| All exact CHECK role controls | 10 retained |

Each gap variant visits all65,536 effective activation pairs, including138
blind events. The other six dimensions are zero in every physical row and
every faulty computation. Only S'=0 can produce a blind error; every other
changed scale has nonblind period63157, larger than the block dot range.
Thus all signed INT8 activations and all UINT8 replacements are covered by
the proof plus the exhaustive two-coordinate enumeration. The552 blind
oracle calls are direct decoder checks; the support-oracle assignment count
is a primitive enumeration count, not a decoder-call or BER denominator.

The directed controls include a supported two-coordinate DATA/DATA ambiguity,
prior CHECK0 ambiguities with both packing signs, small-modulus controls, and
the p65521 one-bit control. Adding a DATA2 coefficient127 at column2 or at
column8 of an L16 trace produces a real CHECK0 DUE from the strict gap. At
x0=124,x1=-15,extra x=127 and S'=0, u=461, e=-63157; normal CHECK0=29878
and hypothetical CHECK0=-33279 both fit [-48384,48006]. The new certificate
retains these cases as unresolved. They directly guard against dropping
same-block zero-W variables or unaffected blocks.

Every exact CHECK role is independently exhibited as a genuine DUE:

| Modulus | Physical alternative | Error e | Normal CHECK | Hypothetical CHECK |
|---:|---|---:|---:|---:|
| 239 | CHECK0 | 239 | -239 | 0 |
| 251 | CHECK0 | 251 | -251 | 0 |
| 63157 | CHECK0 | 63157 | -63157 | 0 |
| 65521 | CHECK0 | 65521 | -65521 | 0 |
| 239 | CHECK1 | 61184 | -241 | -2 |
| 251 | CHECK1 | 64256 | -253 | -2 |
| 63157 | CHECK1 | 16168192 | -63146 | 11 |
| 65521 | CHECK1 | 16773376 | -66026 | -505 |
| 239 | CHECK2 | 15663104 | -974 | -735 |
| 251 | CHECK2 | 16449536 | -1024 | -773 |

These ten controls exceed the default support budget and correctly return
`NO_CERTIFICATE / joint_resource_limit`; the independent physical oracle
establishes their real DUE, while the role-shift primitive tests directly
exercise their units/signs. The certificate itself does not claim to have
proved their DUE.

## Resource and scope limits

The strict gap requires two256-prefix slices. Total budgets0,255,256 and a
per-slice budget255 return `NO_CERTIFICATE`; total budget512 certifies.
Zero-support/coarsely certified traces remain certified with zero slice
budget. Forced remainder fallback preserves the real remainder DUE.
Unknown, negative, boolean and fractional limits are rejected, and failed
exact packing returns `NO_CERTIFICATE`.

The knobs bound slice-prefix work and each compressed remainder bitset span;
they are not a strict wall-time bound on all coarse scans or row queries.
The certificate remains sufficient, not complete. It adds zero runtime
decoder operations and zero PIM MAC rounds. This audit has zero actual UINT8
W/S trace runs and establishes no native scale-placement, rounding/overflow,
CHECK-scale1, shared/control-fault, persistent-multiblock, BER or PPA result.

Run from the repository root:

```bash
python source_code/pim_sec60_scale_research/modular/review/scale_joint_independent_audit.py
```

The script writes the adjacent JSON and this report. Its JSON binds the
reviewed source hashes and exact counts. Do not redirect stdout onto that JSON.
