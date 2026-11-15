# Strict gap from separate target and rival remainder projections

## Result and scope

There is a second strict gap in the sufficient offline certificates. The current `scale_joint_certificate.py` returns **NO_CERTIFICATE / joint_projection_unresolved** on the synthetic L16 trace below, while the unchanged complete 64-physical-location decoder restores normal DATA for **every signed INT8 activation and every lane-local one-block DATA scale-byte replacement**. Both DATA0 packing signs qualify. No support limit binds and the remainder reachability is exact; this gap is specifically the lost common remainder activation, not a large-bitset fallback or incomplete enumeration.

This is a fixture-specific proof and reproducible counterexample to completeness, **not an unsoundness finding**. The certificate correctly labels its unresolved projection as insufficient proof, not DUE. No certifier or runtime decoder is changed. This bounded investigation does not implement a general coupled-remainder certificate.

The conditional assumptions remain unchanged: 60 DATA + 4 CHECK physical lanes; W8A8; trusted intended W/S/sign metadata and CHECK precompute/execution; exact UINT8 scaling before block accumulation; CHECK scale1; no rounding, saturation or overflow; exactly one DATA execution scale changes for one whole B8 block. Shared/control, CHECK-scale and persistent multiblock faults are excluded. Native scale placement/reset semantics, genuine W/S, physical BER and RTL/PPA remain OPEN. There are no added PIM rounds, lanes, replay, retry or runtime decoder operations. Offline proof/enumeration costs and existing metadata/modulus/short-L transport/reset/check/external accumulation costs remain.

## One small trace

Use p=63157=137×461, L16 and block size8. DATA0 is the only nonzero row:

| Block | Unscaled DATA0 W | Intended S |
| --- | --- | ---: |
| 0, columns0…7 | `[127,126,0,0,0,0,0,0]` | 1 |
| 1, columns8…15 | `[1,0,0,0,0,0,0,0]` | 129 |

All other DATA weights and scales are zero. Packing signs are `[1,-1]` repeated30 times, with DATA0 sign also tested as−1. The portable positive-sign input is `scale_remainder_gap_trace.json`; these are invented synthetic arithmetic values, not a model capture.

Let `u=127x0+126x1` and `z=x8`. The other13 activation coordinates multiply zero in every normal and faulty computation, so removing them is exact. For sign+1:

| Physical row | Normal output | Existing normal interval | GCD |
| --- | --- | --- | ---: |
| DATA0 | `u+129z` | [−48896,48514] | 1 |
| DATA1…59 | 0 | [0,0] | 0 |
| Exact CHECK0 | `u−127z` | [−48513,48387] | 1 |
| Exact CHECK1 | `z` | [−128,127] | 1 |
| Modular CHECK0,1 | Same two outputs as exact CHECK0,1 | Same respective intervals | 1 |

The signed-INT8 packing of129 is `−127+256×1`; all CHECK coefficients are legal. For sign−1, each CHECK row and its interval are negated, with DATA unchanged. Both packing variants pass the existing full trace/packing validation. Even the largest substituted block0 path is bounded by `255×32384+129×128=8274432`, far inside signed32; a block1 substitution is smaller. Normal and faulty paths therefore have no overflow.

## All byte faults and every physical role

For a block0 change, `e=(S′−1)u`, with `S′−1∈[−1,254]` and `|u|≤32384<p`. The only nonzero difference sharing a factor with p is137. Thus every nonzero blind error must have

\[
S'=138,\qquad u=461k\ne0,\qquad e=63157k,\qquad 0<|k|\le70.
\]

For a block1 change, `e=(S′−129)z` and `|e|≤129×128=16512<p`; every nonzero error is nonblind. Any scale change on the other59 zero-weight DATA rows is masked. For a nonblind DATA error, the existing unit-slope/unit-difference argument excludes all wrong DATA locations and all CHECK hypotheses, leaving the true DATA repair. This covers every remaining byte, including all scale-bit substitutions, without executing a decoder for billions of nonblind combinations.

For the blind block0 events, preserve **every physical hypothesis**:

- Every other DATA row is singleton zero, so its required nonzero repair shift is invalid.
- Either modular CHECK hypothesis leaves the nonzero exact syndrome unchanged and is impossible.
- Exact CHECK1 requires256 to divide e. Since p is odd, this requires256 to divide k, impossible for `0<|k|≤70`.
- Exact CHECK0 has normal width96900. For `|k|≥2`, the shift is at least126314, so normal and shifted CHECK0 cannot both be valid. Target range also excludes those events.

Only exact CHECK0 at `k=±1` needs the remainder-correlation argument. The correct DATA repair always survives.

## Two exact projections with no common activation

For `u=±461`, the received target and hypothetical CHECK0 repair are

\[
\widetilde y_0=138u+129z,\qquad
z_0^{\rm alt}=138u-127z
\]

for packing sign+1. Negating CHECK rows and repair shift for sign−1 gives exactly the same validity conditions on z.

| u | Legal `(x0,x1)` support pairs | Target-valid z | CHECK0-rival-valid z | Common z |
| ---: | --- | --- | --- | --- |
| −461 | `(−83,80)`, `(43,−47)` | 115…127 | −128…−119 | none |
| 461 | `(−43,47)`, `(83,−80)` | −128…−118 | 120…127 | none |

All intervals include their integer endpoints. Both projected sets are nonempty, but no **single z** makes the received target and the CHECK0 hypothesis valid together. Therefore CHECK0 is impossible at every actual received vector, and normal DATA is the sole decoded result.

This isolates the information loss. The target's independent remainder is exactly `{129z:−128≤z≤127}`; interval/GCD represents this set exactly. The rival's independent remainder is exactly `{−127z:−128≤z≤127}`, and its compressed bitset is exact. CHECK0's conditioned support output is just u for either legal pair, so no support correlation is being lost here. What is omitted is the coupled set

\[
\{(129z,-127z):-128\le z\le127\},
\]

replaced implicitly by the Cartesian product of its two projections. Selecting one z to satisfy the target and a different z for CHECK0 creates the unresolved offline possibility. The runtime decoder already receives both values and rejects the CHECK candidate without new work.

For either sign, the existing certificate stops at u−461/S′138, reports CHECK0 only, and records256 support-prefix trials, two support solutions, and one exact remainder bitset of256 positions. No support refusal or interval fallback occurs. Increasing existing limits cannot remove this structural gap. A forced interval fallback still returns NO_CERTIFICATE; a deliberately insufficient support budget returns `joint_resource_limit`, separately and safely.

## Nearby actual DUE control

Change only the second block's intended S from129 to127. Its coefficient now packs into CHECK0 as+127 with CHECK1 zero. At `x0=−43,x1=47,z=−128`, the block0 change S1→138 gives:

| Quantity | Value, packing sign+1 |
| --- | ---: |
| Normal DATA0 and CHECK0 | −15795 |
| Received DATA0 | 47362 |
| Alternative CHECK0 repair | 47362 |
| DATA0/CHECK0 normal interval | [−48640,48260] |

DATA0 and CHECK0 hypotheses both survive with distinct DATA results: a genuine DUE. The same DATA ambiguity holds for sign−1, with CHECK values negated. The existing certificate rejects both cases, while separate full physical decoder calls establish the DUE. Thus the correlation argument does not erase real CHECK ambiguity or infer correction from a single surviving DATA location.

## Validation and reproduction

The primary verifier enumerates65,536 `(x0,x1)` pairs once, finding142 nonzero blind pairs, four of them at u±461. It executes the full physical decoder for **all256 z values at every blind pair and both signs:72,704 blind events**. This includes2,048 critical events needing the shared-z argument. It additionally executes6,630 directed every-byte controls over both active block positions and both signs, plus two nearby intentional DUE controls.

Primary total: **79,336 nonmasked event executions =79,334 corrected +2 intentional DUE; wrong DATA0**. Each event is checked with both the existing helper and the pre-existing independent all64-location equation oracle, so each implementation is called79,336 times. Some directed controls overlap the exhaustive blind set; these are executions, not unique-event coverage. The1,562 masked/unchanged directed cases are separate. The JSON also gives an analytical count over two active block positions and all256³ effective activations per sign; those large classified counts are **not decoder executions, physical-event samples, actual-model coverage or BER estimates**. Zero-row faults are masked and excluded from that two-active-block count.

The all-activation/all-byte guarantee follows from the complete blind classification and the preceding proof for all remaining cases. No earlier large validation campaign is rerun. Independent review/code/results are in `review/scale_remainder_independent_audit.*` and bind reviewed source hashes.

From repository root:

```bash
python source_code/pim_sec60_scale_research/modular/scale_remainder_gap.py > source_code/pim_sec60_scale_research/modular/scale_remainder_gap_results.json
python source_code/pim_sec60_scale_research/modular/scale_joint_certificate.py --trace source_code/pim_sec60_scale_research/modular/scale_remainder_gap_trace.json --modulus 63157 --fault-class scale_byte
python source_code/pim_sec60_scale_research/modular/review/scale_remainder_independent_audit.py
```

The second command is expected to return NO_CERTIFICATE with `joint_projection_unresolved`; this is the proved strict gap, not a DUE witness. Actual W/S trace runs0. A next bounded extension can retain target/rival remainder co-validity under explicit offline limits, preserving all physical candidates and failing closed whenever the coupled calculation is unfinished. That general extension remains unimplemented here.
