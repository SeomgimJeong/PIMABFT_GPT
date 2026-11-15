# Exact bounded affine-line compression of shared remainders

The new offline [certifier](scale_shared_compression_certificate.py) removes the
previous exponential activation enumeration for an important structured class
of shared remainders. It represents the **paired** target/rival reachable set as
an exact union of bitset-valued affine lines, then tests both rows at the same
line parameter. It does not change the runtime decoder or PIM computation.
Historical certifiers and completed evidence remain unchanged.

## Result and starting control

Start from the previously resource-refused but larger-budget-certified trace:
sole nonzero DATA0, three B8 blocks, W0=`[127,126,0,...]`, S0=1;
W1=`[1,0,...]`, S1=129; W2=`[1,0,...]`, S2=1; p=63157.
Both packing signs are tested. All INT8 activations and every lane-local
execution scale-byte replacement on every DATA block are covered by the
sufficient certificate, under the assumptions below.

The previous default certifier refuses two shared coordinates. Allowing two
coordinates completes **131,072 paired-assignment trials per sign** and
certifies. The new default completes **512 affine-line intersections plus 510
paired-offset DP transitions per sign**, with 512 support-prefix trials,
1,024 mask terms reserved and 540 actually executed. The reduction is in these
named offline operation counts; no wall-time, memory-speedup, PPA or energy
claim follows from comparing unlike operations.

The two shared coefficient vectors are (129,−127),(1,1), up to packing sign.
They are linearly independent, so all 65,536 activation pairs have distinct
paired outputs. Simple duplicate-output removal cannot reduce this control.
Affine-line storage retains its 256×256 points using 256 paired offsets and
one exact 256-bit scalar set, and tests each entire line algebraically.

[Focused validation](scale_shared_compression_validation_results.json) records
12 synthetic improvements: both signs, one/two/three added S1 coordinates in
one B8 block, or four/eight/sixteen coordinates in separate B8 blocks. The
largest has L144 and 17 shared coordinates; it still needs 512 line queries
and 510 offset transitions per sign, with a 4,081-position scalar bitset per
query. These are specific synthetic constructions, not model coverage.
The old larger-budget enumeration is executed only for the starting two-shared
control; no enormous activation campaign is claimed for the other examples.

## Arithmetic and fault scope

Keep 60 DATA plus four physical CHECK lanes, W8A8, raw UINT8 block scales,
ACC32, exact integer scaling, no rounding/saturation/normal overflow, trusted
intended metadata and CHECK precompute/execution, and CHECK scale1. The fault
changes one DATA execution scale for one entire block. Shared/control scale,
CHECK-scale corruption, persistent multiblock faults and unverified native
semantics are excluded. L counts scalar inner-product terms; B8 gives L/8
LdMACs. Packing and normal ranges are validated by the existing implementation.

For a blind scale event, support solutions fix the same nonzero fault-weight
activation assignment for both rows. Let its paired contribution be (a,b).
All remaining coordinates are partitioned into shared (both coefficients
nonzero), target-only, rival-only and irrelevant-zero coordinates. This
partition includes zero fault weights inside the fault block and every
untouched block. Private coordinates are never discarded.

## Exact shared representation

For each shared coefficient vector v_j=(A_j,B_j), take its canonical primitive
integer direction d, oriented with first component positive, and signed scalar
coefficient c_j so v_j=c_j d. Group collinear vectors. Select the group with
most coordinates; ties use lexicographic direction for determinism.

Let g=gcd(|c_j|) within this pivot group. Compute the exact GCD-compressed scalar
reachable bitset

    T = { sum_j (c_j/g) x_j : x_j in [-128,127] },
    D = g d.

The inherited bounded subset-sum routine preserves negative coefficients,
asymmetric INT8 endpoints and holes. It never assumes that the entire scalar
interval is reachable. The span cap is checked before construction.

Every other shared coordinate enters an exact paired-offset set U. Write
x_j=−128+sum_{k=0}^7 2^k b_jk. Initialize U to the sum of all −128v_j, and for
each binary digit replace U by U union (U+2^k v_j). This is exact by induction
on the processed digits. Only whole pairs are deduplicated. A state/transition
cap aborts construction; a partial set is never used to exclude a candidate.

The complete shared set is therefore exactly

    R = union_{(u,v) in U} { (u+D0*t, v+D1*t) : t in T }.

The pivot coordinates and offset coordinates are disjoint, so every displayed
combination is reachable. Conversely every activation has one such pair. The
representation also handles no shared coordinate as one zero-length line.
Collinear grouping can reduce many coordinates without approximating their
paired correlation; multiple independent directions can still exhaust budgets.

## Exact line queries and private supersets

For each paired support offset and shared offset, target validity requires

    lower <= offset + shift + D0*t + p <= upper,
    offset + shift + D0*t + p == 0 (mod row_gcd),

for a target-private contribution p. Rival validity has the same t and its own
private contribution q. The private coordinate sets are disjoint, so independent
existential choices of p and q are legitimate; independent choices of t are not.

For a fixed p, solve an integer interval and the linear congruence in t, making
one mask. Congruences use gcd(D0,row_gcd), divisibility and a modular inverse on
the reduced coprime equation. Negative slopes, zero slopes and modulus-zero
zero rows are handled explicitly. Union masks over exact private values. Then
intersect target mask, rival mask and the **same exact T bitset**. A nonempty
intersection is unresolved; only an empty intersection excludes this rival.

Private sets use the inherited exact GCD-compressed bitset when bounded and
when their number of values is at most `max_private_values`. Otherwise the
private set is replaced by its full interval/GCD superset, explicitly counted.
For private interval [pl,ph] and gcd pg, a necessary mask is

    lower-offset-shift-ph <= D0*t <= upper-offset-shift-pl,
    D0*t == -(offset+shift) (mod gcd(pg,row_gcd)).

Every real private value satisfies these conditions. Their use may retain a
spurious survivor and return NO_CERTIFICATE, but cannot cause a false exclusion.
This fallback does not claim exact private reachability. Shared reachability
remains exact; shared construction is never replaced by independent intervals.

## Complete physical hypothesis proof

The inherited coarse and joint checks first eliminate candidates that already
violate necessary conditions. For each remaining blind event, the new query
checks every other DATA candidate and every exact physical CHECK limb retained
by `possible_competitors`. Modular CHECK limbs cannot explain a nonzero exact
syndrome. An actual alternate physical hypothesis must satisfy the target and
its rival validity at the same support and shared activation, and thus must
survive its affine-line query (including any private superset).

If all rivals are excluded for every blind event, the true DATA result is the
only surviving result in the unchanged complete physical decoder. Nonblind
events retain the previous certificate. Every DATA block must pass. Therefore
CERTIFIED is sufficient for the stated complete fault class. It is not necessary:
a survivor, an unfinished computation or a budget refusal all mean
NO_CERTIFICATE, **never a DUE proof or a reconstructed full witness**.

The nearby S127 control and same/next/third-block private W127 controls retain
real DATA0/CHECK0 ambiguity. The independent all64 oracle confirms their DUE.
Adding a second W1 to the S129 block remains unresolved. Four nonzero W1 values
in one added fault block can require the old support enumeration to exceed its
budget, even though the shared-remainder query on the original fault block
finishes. The new feature does not pretend to solve that separate bottleneck.

## Resource contract

Defaults include inherited support caps 65,536 prefixes/slice and 1,000,000
total, and private exact bitset span 1,000,000. New limits are:

| Resource | Default |
|---|---:|
| Pivot scalar bitset span | 1,000,000 |
| Paired offset states per construction | 65,536 |
| Offset DP transitions per query / total | 1,000,000 / 4,000,000 |
| Affine-line queries per query / total | 65,536 / 1,000,000 |
| Exact private values per row model | 4,096 |
| Private mask terms per query / total | 1,000,000 / 4,000,000 |

DP reserves each complete next stage's transitions before starting it. A state
cap can terminate that stage early, preserving reserved/executed distinctions.
Line and mask budgets reserve the complete query before evaluating it, even if
an early survivor stops execution. Private value/span overflow chooses only a
safe superset. Other unfinished work returns `compressed_resource_limit` or
`compressed_support_resource_limit`; a surviving projection returns
`compressed_unresolved`. Exact-cap and cap-minus-one controls are recorded.
These are named offline limits, not a global wall-time or memory guarantee.
Inherited coarse work, integer sizes and bitset arithmetic have real costs.

## Validation, provenance and reproduction

Primary focused PASS: **28,682 nonmasked full64 events = 28,674 corrected +
8 intentional DUE + 0 wrong DATA**, 86 masked/unchanged separate. Every
nonmasked event is compared between the existing helper and the inherited
independent physical-location oracle. Of these, 6,764 are blind events;
directed controls may overlap. The 12 fixture certificates cover every INT8
activation by proof; the finite physical checks do not enumerate all those
activations. Another 5,000 signed interval/congruence mask comparisons and
65,536 exact sparse-collinear assignments (1,782 distinct pairs) pass.

The independent review and its exact counts are in
[review/scale_shared_compression_independent_audit.md](review/scale_shared_compression_independent_audit.md).
The review independently implements joint-set reconstruction and mask oracles;
reuse of the older full64 physical oracle is explicitly attributed. Research
and review were requested with Astra/ultra configurations; this is not a claim
about hidden runtime model metadata. Source SHA256 manifests bind evidence.

From the repository root:

```sh
python source_code/pim_sec60_scale_research/modular/scale_shared_compression_validation.py > source_code/pim_sec60_scale_research/modular/scale_shared_compression_validation_results.json
python source_code/pim_sec60_scale_research/modular/scale_shared_compression_certificate.py --trace source_code/pim_sec60_scale_research/modular/scale_shared_compression_trace.json --modulus 63157 --fault-class scale_byte
python source_code/pim_sec60_scale_research/modular/review/scale_shared_compression_independent_audit.py
```

Actual W8/UINT8-S trace runs remain zero. Native scale/checkscale/reset semantics,
physical BER, model quality, RTL/PPA and total runtime remain OPEN. No PIM
round, lane, replay, retry or runtime decoder operation is added. Offline
certification and existing metadata/modulus/short-L costs remain. Earlier large
campaigns are not rerun, and no global design optimum is claimed.
