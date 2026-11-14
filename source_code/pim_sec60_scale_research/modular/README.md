# Four-lane audit: scale normalization and conservative modulo fallback

## Unit convention

L is the number of scalar inner-product terms per checkpoint. A lane evaluates8 terms per LdMAC, so a checkpoint contains L/8 LdMAC rounds. The current kernel uses this convention. L=8 is a proposed one-round checkpoint, not necessarily an already-supported evaluation configuration.

## Exact four-lane construction

Assume every row's scale is a known, exact nonnegative integer and is constant over the checkpoint. Different rows may have different scales. For nonzero scales, the healthy output is y_i=S_i*t_i, where t_i is the unscaled integer dot product.

Use the existing two unscaled logical checksum rows, each represented by two signed INT8 weight digits. Normalize each received physical output by its known nonzero scale using integer quotient and remainder. A single arbitrary physical-output corruption alters at most one quotient. Apply the existing unscaled single-output correction to these quotients, then reconstruct the data output as S_i times the corrected quotient.

A corruption that changes only the remainder is repaired by this final reconstruction even when both original syndromes are zero. Status logic must include nonzero remainders if it distinguishes a corrected event from an error-free pass.

For a zero-scaled data row, set its contribution to both precomputed checksum rows to zero and define its virtual unscaled output as zero. Merely setting its decoder quotient to zero while retaining its original W contribution in the checksums is incorrect. Return zero for that row, including when its received output is corrupted. A checksum row must use a nonzero known scale. Configuring checksum scales to one is simplest.

The proof covers an arbitrary change to one signed INT32 physical output. It does not impose a bit-flip-count restriction. Fault-free scale metadata, quotient/remainder logic, and the existing decoder are assumed.

## Necessary limits and cost

- Multiplication by scale must be lossless. A right shift with discarded bits, rounding, saturation, or unaccounted accumulator overflow invalidates the inverse operation.
- The checkpoint must stay within a constant-scale block for every participating row. At least one8-product hardware round must fit within such a block.
- If scale changes inside a checkpoint, there is no general normalization of the final scalar output. With scales[1,2], unscaled contributions[2,0] and[0,1] both produce scaled output2 but have unscaled sums2 and1.
- Checksum weight widths remain unchanged. Additional decoder work includes60 divisions by UINT8 scale and reconstruction multiplications when checksum scales are one, or64 normalizations when all physical scales are nonunit.
- More frequent checkpoints can increase output movement, accumulation outside the checkpoint, decoder traffic, and stalls. No additional LdMAC rounds does not imply no latency cost.

## Verification

Run:

```
node research_four_lane_l/modular/verify_normalization.mjs
```

The verifier constructs actual INT8 W and x, uses the existing60 coefficient pairs, excludes a zero-scale data row from checksum encoding, and splits checksum weights into signed digits. Data scales include0,17,255 and checksum scales are1,17,239,255. It checks47360 arbitrary replacements and bit flips across all64 physical outputs, including signed INT32 extrema. All restored data outputs match. The cases include7298 remainder-only data corruptions. These are algebraic regression tests, not a workload reliability estimate.

## Conservative modulo fallback when normalization is unavailable

Three physical lanes can hold an exact unweighted checksum after folding integer scales into W. The fourth holds a weighted checksum modulo239, with distinct nonzero weights1..60. The exact syndrome gives e, and every e not divisible239 is locatable. This guarantees every one- and two-bit data error.

For signed INT8 W and x and UINT8 scale, a healthy L-term data output lies in:

I_L=[-4145280*L,4177920*L].

Each unscaled INT8-checksum physical MAC output lies in:

J_L=[-16256*L,16384*L].

If one received data output is outside its valid interval, the single-physical-fault model identifies that location even when239 divides e, and the exact checksum repairs it.

If all data remain in range and the modular syndrome is zero, data candidates must be compared with checksum-fault candidates. For exact-checksum limb r=0,1,2, a candidate exists only when256^r divides s0 and its corrected output hatA_r+s0/256^r lies in its healthy interval, with all other physical outputs healthy. A unique DATA candidate alone is insufficient when a checksum candidate remains. Ambiguity must return DUE.

Under the explicit model in which a faulty data output is replaced uniformly by one of the2^32-1 other signed INT32 values, a conservative unresolved-probability bound is:

floor(8323200*L/239)/(2^32-1).

This bound counts every in-range modulo-blind fault as unresolved and is therefore independent of additional candidate pruning. It is not a guarantee for arbitrary adversarial error distributions.

| Scalar L | LdMAC rounds | Guaranteed correction probability lower bound |
|---:|---:|---:|
|8|1|99.993513338%|
|16|2|99.987026653%|
|32|4|99.974053283%|
|64|8|99.948106566%|
|128|16|99.896213110%|
|256|32|99.792426219%|
|512|64|99.584852415%|

The exact normalization construction is stronger whenever its assumptions hold. Modulo fallback is useful for comparing the cost of normalization with probabilistic coverage.

## Optional input-dependent optimization

For a known effective-weight block, offline sign balancing may find a_i in{-1,+1} such that every checksum weight sum_i a_i*S_ij*W_ij fits the two-signed-byte interval[-32896,32639]. If so, use two lanes for this exact checksum and two for modulus63157, with modular weights a_i*(i+1). The syndrome relation s0=a_i*e preserves the other team's five-bit guarantee and broad arbitrary-error coverage in only four physical lanes. This is conditional on a verified bound for the actual block, requires coefficient metadata, and is not a universal guarantee for arbitrary weights. No workload success rate has been measured.

