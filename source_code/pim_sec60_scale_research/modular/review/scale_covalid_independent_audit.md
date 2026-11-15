# Independent audit of bounded target/rival co-validity

**PASS. No soundness defect found in the reviewed implementation.** The new
offline certificate closes the S129 target/CHECK remainder gap for both signs,
another target lane and a nonzero fault-block start. The nearby S127 physical
DUE and all retained physical-CHECK ambiguities remain uncertified.

## Soundness and API boundaries

For every blind nonzero scale error, the inherited exact support enumeration
retains all legal assignments to the nonzero **unscaled** faulty weights.
The new code retains target/rival offsets as ordered pairs; it never recombines
values from different support assignments. Every other global coordinate is
either shared by both rows, target-only, rival-only or zero in both. Shared
coordinates use one common INT8 activation. The two remaining coordinate sets
are disjoint, so their individually reachable values can be combined. Exact
bitsets and the interval/GCD fallback include every actual remainder value.
Therefore an actual valid target and rival always produces a surviving query;
excluding every rival proves unique DATA under the existing physical decoder.

The target shift is the actual error e. Rival DATAj shifts by
−sign(j)·sign(i)·e; exact CHECKr shifts by sign(i)·e/256^r when integral.
Every other DATA and every exact CHECK role remains in the proof. A modular
CHECK cannot explain the nonzero exact syndrome. The inherited prefilters only
exclude candidates through previously sound necessary conditions.

The public entry point validates trace dimensions, packing, modulus, fault
class and nonnegative integer limits. Internal helpers assume validated rows,
matching metadata and complete support solutions. Refused support/shared/pair
calculations return NO_CERTIFICATE, never partial exclusion. Exact budget
boundaries pass, including 65,536 assignments for two shared coordinates.
Budget knobs limit the named enumeration counts; they are not total walltime
or memory bounds. A surviving co-validity projection is not a full DUE witness.

## Independent evidence

- Fresh Cartesian joint-contribution oracle: 853,512
  activation assignments, 154 exact comparisons,
  154 fallback-safety comparisons. Includes
  support-pair anti-mixing, duplicate pairs, signs, nontrivial GCD, singleton
  zero rows, shared/target-only/rival-only coordinates and nonzero start.
- Strict-gap support classification is fresh: 65,536 pairs, 142 blind pairs,
  four critical pairs. Four lane/sign/block variants execute each critical
  pair at all 256 shared activations. Remaining blind magnitudes are excluded
  by the independent width/divisibility argument; the old large all-blind
  campaign is not repeated. Directed changed-byte controls cover both blocks.
- Independent all64 equation oracle and existing decoder each execute
  **8,196 nonmasked events =
  8,176 corrected + 20 deliberate DUE;
  wrong DATA0**. 16 masked/unchanged
  directed cases are counted separately. These are executions, not unique
  event or real-model coverage. Nearby S127, same-block W0 rival remainder,
  untouched-block rival remainder, another DATA rival and intended S0 with a
  nonzero other-block target are retained. Ten prior directed witnesses
  exercise every exact CHECK role for all four supported moduli.
- Signed word-unit shifts, all exact CHECK roles, modular-CHECK rejection,
  per-slice/global support bounds, per-query/global pair bounds, shared-count
  refusal, invalid limits, packing failure and zero-budget trivial cases pass.

Encoding/metadata and the physical all64-site oracle are explicitly reused
from `scale_joint_independent_audit.py`; the new co-validity oracle is constructed
here independently and does not call the reviewed decomposition or bitset.
The ten exact-CHECK witnesses are also attributed to that prior audit. This
review does not represent those inherited components as freshly implemented.

The primary proof and focused validation source were also reviewed. All eight
saved primary source hashes and aggregate event counts were verified: 31,711
helper calls, 31,708 separate-oracle calls, 31,700 corrected and 11 deliberate
DUE. The primary matrix was not rerun. Separate hashes bind the reviewed proof,
primary validation source and primary results JSON.

Scope remains synthetic signed W8A8/UINT8 arithmetic, one DATA execution scale
for one entire block, trusted intended metadata/CHECK computation and no normal
or faulty overflow. Shared/control/CHECK-scale/persistent faults are excluded.
Actual W/S trace runs0; native scale semantics, physical BER and RTL/PPA remain
OPEN. Runtime decoder operations and PIM rounds/lanes/replay/retry are unchanged.

During audit construction, one negative-sign directed DUE fixture initially
used the positive-sign rival-only activation and decoded correctly instead of
being ambiguous. The expectation failed; choosing the independently verified
negative-sign endpoint corrected only that audit input. No reviewed source
change or co-validity assertion failure was involved. The counts above report
the final completed run, not discarded development attempts.

Reproduce from repository root:

```bash
python source_code/pim_sec60_scale_research/modular/review/scale_covalid_independent_audit.py
```

The script writes its own JSON and Markdown; do not redirect stdout over the
JSON. Source hashes in the JSON bind the actual reviewed implementation,
inherited helpers/oracle and this audit. Source main: `670a8fc1016aac565876bf5bbd10ba854a6ca49d`.
