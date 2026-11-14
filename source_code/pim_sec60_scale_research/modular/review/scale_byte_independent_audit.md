# Independent review: lane-local execution-scale byte

The new certifier passes this independent arithmetic audit. The model changes
one DATA lane's execution UINT8 scale for one complete block; intended W/S,
offline CHECK weights, and decoder metadata remain trusted. The induced error
is `e=(S'-S)u`, where `u=sum(W*x)` over that block. This is not a shared-scale,
CHECK-scale, metadata, or persistent multiblock guarantee. Packing must pass
before a correction certificate is issued. No runtime operation is added.

Actual UINT8-scale trace count remains **0**. BER, RTL, PPA, and native scaling
timing remain unmeasured. All witnesses below are explicitly synthetic legal
INT8/UINT8 arithmetic fixtures, not captures from a model or device.

## Independent classification

Trial division verifies `63157=137*461`, with both factors prime, and verifies
that 65521 is prime. For any nonzero legal byte difference `-255<=delta<=255`,
the exact condition for modular blindness is

`u != 0` and `u % (p/gcd(p,delta)) == 0`.

For 63157 the period is 461 exactly when `delta=+137` or `delta=-137`; otherwise
it is 63157. Such a replacement exists exactly for intended `S<=118` or
`S>=137`. Thus `119<=S<=136` avoids this factor-137 mechanism. For 65521,
every nonzero byte difference is a unit, so the period is always 65521.

A single-bit XOR changes the scale by exactly `+2^k` or `-2^k`. Both moduli are
odd; their bit-fault periods are therefore the original modulus for every
intended scale. This does **not** establish universal bit-fault correction:
a reachable nonzero block-dot multiple still makes the weighted syndrome
blind. Nonzero modular blindness alone is not necessarily decoder failure;
normal-range and GCD pruning may still correct some instances.

## Exact all-activation reachability

The independent implementation starts from the singleton sum zero. For each
weight it forms all 256 legal `W*x` values and ORs a shifted copy of the
current bitset for every value. Translation by the smallest term permits
nonnegative bit indices. By induction, the resulting set contains every and
only attainable dot product; no independence distribution or gap-free interval
assumption is used. It needs at most `255*sum(abs(W))+1` bits, instead of
enumerating `256^8` activation vectors. This differs from the reviewed
implementation's eight binary-choice updates per weight.

## Sharp universal B8 support/magnitude boundaries

The following is the **largest safe integer magnitude M**, for every legal
INT8 weight vector with at most k nonzero terms and `abs(W)<=M`, and every
INT8 activation vector. “Safe” means no reachable **nonzero multiple of q**.
Rows with fewer than eight terms can be zero padded. A value 128 covers every
signed INT8 weight; at 128 the allowed weights are `[-128,127]`, not a
symmetric extension. A value 0 allows only the zero vector.

| Maximum nonzeros k | q=461 | q=63157 | q=65521 |
|---:|---:|---:|---:|
| 1 | 128 | 128 | 128 |
| 2 | 2 | 128 | 128 |
| 3 | 1 | 128 | 128 |
| 4 | 0 | 127 | 128 |
| 5 | 0 | 100 | 104 |
| 6 | 0 | 82 | 86 |
| 7 | 0 | 71 | 73 |
| 8 | 0 | 62 | 65 |

Use the q=461 column for arbitrary-byte faults under p63157 when S lies
outside 119..136; use q=63157 for p63157 single-bit faults or central-scale
byte faults. Use q=65521 for either fault class under p65521. These are sharp
universal no-blind boundaries for the stated support/magnitude family, not a
global decoder or packing optimum. A particular vector can pass outside the
family bound. The table applies to one B8 scale block, not longer blocks.

Proof/certificate method: below `ceil(q/(128*k))`, the absolute dot-product
bound excludes every nonzero multiple. For subsequent candidate M, enumerate
the exact finite legal single-product set `P={W*x}`. To test target t, write
each term as `max(P)-d`. A k-layer bitset DP checks whether the nonnegative
deficits can sum to `k*max(P)-t`, retaining all deficits up to that target.
The audit checks all positive and negative nonzero q multiples within the
legal range; negative targets use the negated product set while retaining
the original legal W/x pairs. This handles the -128 asymmetry explicitly.
For k=1, q has a prime factor greater than128, which cannot divide either
factor of a nonzero INT8 product. The audit needs 31 remaining DP instances
to establish all table entries and constructs a witness at each first unsafe
M. The family is monotone in M, so smaller M are safe and the same witness
persists at every larger M.

In particular, the sharp full-B8 bounds **M<=62** and **M<=65** improve on the
simple `128*sum(abs(W))<q` sufficient inequality. The JSON preserves every
first-unsafe witness, including the less intuitive q63157 k=4 boundary at
M=128 and q65521 safety for all four-sparse signed INT8 vectors.

## Packing-certified full-decoder ambiguity

All three fixtures use two identical DATA rows, signs `(+1,-1)`, intended
scale1, and 58 zero DATA rows. The exact CHECK coefficients cancel; modular
CHECK coefficients are `2W` and fit the existing two signed-INT8 limbs.
The physical decoder retains exactly two distinct corrected DATA vectors.

| Modulus / event | W (remaining terms zero) | x | u | Changed scale | First two DATA candidates |
|---|---|---|---:|---|---|
| 63157 / byte | `[127,127,127,126]` | `[-43,0,0,47]` | 461 | 1 to138 | `[461,461]`, `[63618,63618]` |
| 63157 / bit0 | `[-63,-63,-63,-63,-63,63,-62,60]` | `[-128,-128,-128,-128,-128,127,-128,115]` | 63157 | 1 to0 | `[63157,63157]`, `[0,0]` |
| 65521 / bit0 | `[-66,-66,-66,-66,-66,-66,66,61]` | `[-128,-128,-128,-128,-128,-128,124,109]` | 65521 | 1 to0 | `[65521,65521]`, `[0,0]` |

The first event changes DATA0 by +63157. The latter two change DATA0 by -p.
They are legal L8 arithmetic with no normal or fault-path overflow. The
independent oracle solves each DATA/exact-CHECK physical hypothesis directly,
then tests both checksum equations plus every physical interval/GCD
constraint. A modular-CHECK fault cannot repair the nonzero exact discrepancy.
This oracle agrees with the reviewed helper on all three two-candidate DUE
results. These are decoder ambiguities under the existing rules, not claims
that every observation outside the table must fail.

## Reproduction and review result

From the repository root:

```sh
python source_code/pim_sec60_scale_research/modular/review/scale_byte_independent_audit.py --output source_code/pim_sec60_scale_research/modular/review/scale_byte_independent_audit.json
```

PASS: 343 miniature-domain vector checks against direct enumeration, 30 full
INT8 reachable-bitset comparisons, 130,560 byte-replacement classifications,
4,096 bit-replacement classifications, 840 block-certificate comparisons,
31 universal-boundary DP instances, and three packing-certified full-decoder
DUE fixtures. This is new targeted arithmetic validation; prior large suites
were not rerun. The JSON records both source hashes.

Review found no remaining arithmetic issue in dot classification, exact
reachability, multiple enumeration, packing validation, or nonzero-exact-
syndrome candidate logic. A certificate failure is correctly reported as
NO_CERTIFICATE; it does not request retry/replay or imply decoder failure.
