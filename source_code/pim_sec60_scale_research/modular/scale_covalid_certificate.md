# Bounded offline target/rival remainder co-validity

## Result and unchanged scope

`scale_covalid_certificate.py` strengthens the existing offline sufficient
certificate. It does **not** change the physical decoder, its normal interval/GCD
metadata, the PIM program, or the 60 DATA + 4 CHECK layout. The new step preserves
both the same fault-support assignment and the same shared remainder activation
when asking whether a rival physical fault hypothesis could coexist with a valid
received target. Every other coordinate is retained in an exact remainder set or
a conservative superset.

This closes the [S129 strict gap](scale_remainder_gap.md) for both packing signs:
`scale_joint_certificate.py` says `NO_CERTIFICATE`, while the new certifier says
`CERTIFIED`. For each sign it uses **512 support-prefix trials, four support
solutions, two distinct conditioned offset pairs and 512 co-validity trials**.
The nearby S127 genuine DATA0/CHECK0 DUE remains `NO_CERTIFICATE`. This is an
offline sufficient-condition improvement, not a new correction algorithm.

Assumptions are unchanged: W8/A8, supplied raw UINT8 intended block S, exact
integer multiplication/addition without rounding or saturation; one DATA lane
uses a changed UINT8 scale for one entire block; intended metadata and all CHECK
precompute/execution are trusted, CHECK scale1. L is the number of scalar terms,
L/8 the LdMAC count, with 8≤L≤512 and complete B8-aligned scale blocks. Signed32
normal CHECK ranges and the original exact packing are validated first. Normal
and substituted-UINT8 DATA paths fit signed32 at this L. This is not a shared
scale/control, CHECK-scale, preprocessing, or persistent-multiblock guarantee.
Native scale semantics, RTL/PPA, physical BER and genuine model W/S are OPEN.

The historical source and results are unchanged. New code imports the previous
certifiers, so earlier strict-gap results retain their original interpretation.

## Physical hypothesis condition

Let \(A_i\) be the full intended scaled DATA coefficient row, \(C_r\) an exact
physical CHECK limb row, and \(s_i\in\{-1,1\}\) its packing sign. For one block,

\[
u=\sum_{j\in B}W_{ij}x_j,\qquad e=(S'-S)u.
\]

Only nonzero blind errors \(e\equiv0\pmod p\) require this extension. The existing
unit/invertible-difference slope theorem excludes every competing physical role
for nonblind errors. For blind errors the original coarse certificate still
runs first, including intended-zero rows, target range/GCD and rival shift bounds.

For each remaining rival, both of these conditions are necessary:

\[
 A_i x+e\in V_i,\qquad R x+d\in V_R,
\]

where \(V_R\) is exactly the decoder's interval/GCD allowed-value set. The rival
coefficient row and repair shift are:

| Physical rival | Row \(R\) | Shift \(d\) | Additional prerequisite |
|---|---|---|---|
| DATA j≠i | \(A_j\) | \(-s_j s_i e\) | Existing width/GCD overlap |
| Exact CHECK r | \(C_r\) | \(s_i e/256^r\) | \(256^r\mid e\), existing width/GCD overlap |
| Modular CHECK | — | — | Impossible: it cannot repair the nonzero exact syndrome |

All 59 other DATA locations and every exact CHECK limb are considered. There
are two exact plus two modular limbs for p63157/65521, three exact plus one
modular limb for p239/251. The actual fault's DATA repair is always a valid
candidate. If no rival can coexist with the received target at any legal
activation, the original decoder has unique correct DATA. Checking only the
set of possible DATA locations would be unsound; exact CHECK rivals are essential.

## Pair-preserving construction

The nonzero fault-weight support \(F\subseteq B\) is solved exactly using the
previous pivot method: enumerate n−1 INT8 activations and solve the final integer
coordinate for the specified dot u. Each complete support assignment produces
one **paired** offset

\[
 (a,b)=(A_{i,F}x_F,R_Fx_F).
\]

Only duplicate pairs are removed. Separate target and rival offset sets may not
be recombined. This matters independently of remainder correlation.

Partition **all global coordinates outside F** by their two row coefficients:

- H: both coefficients nonzero (shared activation).
- T: target coefficient nonzero, rival coefficient zero.
- Q: rival coefficient nonzero, target coefficient zero.
- Z: both zero, contributing exactly zero.

This includes zero fault-weight columns inside the fault block and every
untouched block. A rival-only column must not be silently discarded because its
faulty DATA weight is zero. T and Q use disjoint activation coordinates and are
independent of H and F.

For each paired offset and every complete INT8 assignment \(z\) to H, query

\[
\exists t\in\widehat{\mathcal T}: a+A_{i,H}z+e+t\in V_i,
\quad
\exists q\in\widehat{\mathcal Q}: b+R_Hz+d+q\in V_R.
\]

The two existential queries must succeed for the **same** pair and z. Private
remainder sets use the previous GCD-compressed exact reachable bitset when its
span is within the configured limit; otherwise use interval/GCD supersets.
Both sets include every legal contribution. With exact private sets the two
queries exactly characterize this pairwise condition because T and Q are
disjoint; with supersets they can only leave extra unresolved possibilities.

If every pair/z fails, that rival is excluded. If any survives, the block is
`NO_CERTIFICATE / covalid_unresolved`. This result is never advertised as a
full activation witness or a DUE proof. If a complete calculation is refused by
its limits, the block is `NO_CERTIFICATE` with a resource basis. A whole trace
certifies only if every lane/block certifies.

**Soundness argument.** Suppose an actual legal activation admits a competing
physical hypothesis. Its support assignment appears in the complete support
slice, hence its paired offsets appear. Its shared activation appears in the
complete H enumeration. Its two private contributions belong to the exact sets
or their supersets, so both necessary normal-value queries succeed. The rival
therefore cannot be excluded by the new test. By contraposition, exclusion of
all rivals proves unique correct DATA under the unchanged decoder. A budget
refusal never supplies such an exclusion.

## Resource bounds and cost

| Parameter | Default | Meaning |
|---|---:|---|
| `max_trials_per_slice` | 65,536 | Complete n−1 support-prefix assignments per dot slice |
| `max_slice_trials` | 1,000,000 | Reserved support-prefix assignments across the trace |
| `max_remainder_span` | 1,000,000 | Compressed exact-bitset span; larger sets use safe supersets |
| `max_shared_coordinates` | 1 | Number of shared remainder coordinates per pair query |
| `max_pair_trials_per_query` | 65,536 | Paired offsets × \(256^{|H|}\) |
| `max_pair_trials` | 1,000,000 | Reserved pair trials across the trace |

A query reserves its entire calculated trial count before enumeration, even if
an early survivor ends evaluation. `pair_trials_reserved` and
`pair_trials_executed` are reported separately. A limit failure is never handled
by enumerating a truncated prefix and treating it as complete. The query may
skip the new step if a previous sound projection has already excluded the rival.

The defaults directly handle at most three unresolved fault-support weights and
one shared remainder coordinate; denser blocks can still pass earlier tests.
Limits may be raised explicitly. A two-shared-coordinate L24 control (S129
fixture plus DATA0 W16=1, Sblock2=1) refuses under default shared=1 but certifies
with shared=2 and **131,072 complete pair trials** for each sign. Thus resource
refusal does not imply DUE. Another two-shared variant adding a second W1 inside
the S129 block stays unresolved even when 65,536 trials are admitted.

These are bounds on specified enumeration work, **not** a total wall-time,
query-count, byte-memory or native-performance guarantee. Coarse blind-dot
construction, previous row projections, exact bitsets and metadata still cost
offline work. There is no new runtime decoder operation, PIM round/lane,
replay/retry or fallback recovery. Existing modulo/metadata costs and short-L
transfer/reset/check/external accumulation costs remain.

## Focused evidence and reproducibility

All fixtures are synthetic and actual W/S trace runs remain zero. The new
[primary suite](scale_covalid_validation.py) and [saved results](scale_covalid_validation_results.json)
show **eight default-limit configurations** improving from old NO_CERTIFICATE:
both packing signs of the S129 gap, and an additional other-DATA W1/S1 at
column2 (same block),9 (next block) or16 (third block). For each configuration,
all four critical support assignments and all 256 shared activations are
executed; added private remainder coordinates use three directed values. Every
byte replacement is also checked at every active lane/block on two directed
inputs. The certificate proof, not these directed samples, covers all remaining
INT8 activations.

Primary counts: **31,711 nonmasked events =31,700 corrected /11 intentional DUE
/0 wrong DATA**. Existing decoder-helper calls31,711; independently implemented
64-location oracle calls31,708. The difference is three inherited DATA/DATA DUE
controls whose helper is called by their fixture generator. Masked/unchanged44
are separate. The decisive shared-remainder sweep is20,480 events, not a rerun
of the earlier72,704-event blind campaign. There are20,507 blind events across
the new matrix and controls, including overlapping directed cases.

DUE controls include the nearby S127 case for each sign and other-DATA W127/S1
at all three placements for each sign, plus the three prior DATA/DATA cases.
The W127 additions are important: discarding their private remainder would
incorrectly exclude a genuine CHECK0 rival. One example has support x0=−83,
x1=80 (u=−461), shared x8=115, and the private coordinate−128 for sign+1 or127
for sign−1. The full physical decoder retains roles DATA0 and CHECK0.

The suite also checks paired-support anti-mixing, disjoint versus shared
activation extremes, empty support, signs/GCD/zero rows, exact budget boundaries,
forced safe fallback, a nonzero fault-block start, input rejection and failed
packing. The first run failed a hand-written W127 DUE assertion because its
private activation sign was reversed. The independent full64 oracle correctly
returned only DATA0; the test input was corrected to the sign-dependent extreme
above. No certifier source or mathematical condition was changed by this fix.

The [independent audit](review/scale_covalid_independent_audit.md) supplies
separate co-validity enumeration and physical-role checks. Its report and JSON
state their own execution counts and bound source hashes. Historical large
normalization/output/ACC/scale campaigns are not rerun.

From the repository root:

```bash
python source_code/pim_sec60_scale_research/modular/scale_covalid_certificate.py --trace source_code/pim_sec60_scale_research/modular/scale_remainder_gap_trace.json --modulus 63157 --fault-class scale_byte
python source_code/pim_sec60_scale_research/modular/scale_covalid_validation.py > source_code/pim_sec60_scale_research/modular/scale_covalid_validation_results.json
python source_code/pim_sec60_scale_research/modular/review/scale_covalid_independent_audit.py
```

Next: qualify a supplied genuine W/S interval with native scale/fault semantics.
Without one, the remaining offline bottleneck is exponential support/shared
coordinate enumeration. Investigate one bounded exact compression of multiple
shared coordinates, preserving paired target/rival reachability, every private
coordinate and every physical CHECK role. A denser unresolved input remains
NO_CERTIFICATE; do not infer coverage, DUE, BER or global optimality from it.
