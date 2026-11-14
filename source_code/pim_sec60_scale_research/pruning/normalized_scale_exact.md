# Exact scale normalization restores the original four-lane construction

## Main result

If each physical lane has one known, constant integer scale over an independently accumulated and checked interval, componentwise scale normalization reduces any single corrupted physical INT32 output to at most one corrupted unscaled output.
The original 60-data + 4-checksum-limb exact SEC decoder can therefore recover all data outputs for an arbitrary single physical output corruption.
No modulo reduction or extra PIM MAC multiplication is required.
The new cost is exact scale division in the checker, aligned checking/reset intervals, and selective output reconstruction.

This is a mathematical construction and is not a completed RTL/PPA result.
The actual scale instruction semantics and interval/reset support remain architectural prerequisites.

## Conditions

1. A protected interval contains scalar inner terms indexed by \(j\).
   The scale \(S_i\in\{0,\ldots,255\}\) is constant over all these terms for each data row \(i\).
   Different rows may have different scales.
2. All scale values used by the checker are known and correct.
3. A healthy physical output equals its scale times its unscaled integer MAC output exactly.
   There is no healthy rounding, saturation, or overflow that destroys this relation.
4. All four checksum-limb scales are nonzero and constant over the interval.
   Unity checksum scales are convenient, but not necessary if their outputs are also normalized.
5. At most one physical output among the 60 data and four checksum limbs is corrupted arbitrarily.
   The checker, coefficient metadata, and the trusted scale values are fault-free.
6. The accumulator starts a fresh partial sum at the interval boundary.
   A continuing sum of differently scaled blocks does not satisfy the factorization used below.

For signed INT8 weights and activations and raw UINT8 scale, an interval of at most 512 scalar terms is sufficient to keep every healthy scaled physical output within signed INT32.
Shorter native scale blocks may impose a smaller interval.
In the repository convention, \(L\) counts scalar inner terms and one LdMAC processes eight terms, so there are \(L/8\) LdMAC commands per interval.
Scale boundaries must be compatible with this command granularity to avoid additional MAC rounds.

## Encoder and zero scales

Define a mask \(m_i=1\) when \(S_i>0\) and \(m_i=0\) when \(S_i=0\), and virtual unscaled data

\[
t_i=m_i\sum_j W_{i,j}x_j.
\]

The correct scaled data output is \(y_i=S_it_i\), including the known-zero case.
The checksums must be encoded as

\[
\mathbf R=\mathbf C\operatorname{diag}(m_i)\mathbf W.
\]

Thus a zero-scale row is omitted from checksum construction.
It is not valid simply to normalize that row to zero while leaving its nonzero unscaled contribution inside \(\mathbf C\mathbf W\).
Without this mask, even a fault-free zero-scale row would break the checksum relation.

Each logical checksum is split as before,

\[
R_{k,j}=R_{k,j}^{\mathrm{lo}}+256R_{k,j}^{\mathrm{hi}},
\]

with both digits signed INT8.
The original coefficient magnitudes and weight-width bounds remain valid because masking rows can only reduce their worst-case absolute sums.
The original two logical checksums still require only four physical lanes.

## Normalization

For every data output with \(S_i>0\), compute Euclidean quotient and remainder

\[
\hat y_i=S_i\hat t_i+r_i,
\qquad 0\le r_i<S_i.
\]

For \(S_i=0\), set the virtual quotient to zero and ultimately return output zero.
For each checksum limb with physical scale \(T_\ell>0\), similarly compute

\[
\hat z_\ell=T_\ell\hat a_\ell+\rho_\ell,
\qquad 0\le\rho_\ell<T_\ell.
\]

The normalized checksum values supplied to the original decoder are

\[
\hat c_k=\hat a_{k,\mathrm{lo}}+256\hat a_{k,\mathrm{hi}}.
\]

Any exact integer division convention that returns \(t\) for a divisible input \(St\) works for the proof.
Euclidean division provides an unsigned, at-most-eight-bit remainder.
Signed truncation toward zero also works if its signed remainder is handled consistently.

## Proof of arbitrary single-output recovery

For a healthy physical output, division by its known nonzero scale recovers its exact unscaled integer output and has zero remainder.
The normalization map acts on each physical output separately.
Replacing one physical output by any other signed INT32 value can therefore change at most one normalized physical output.
It may also change only the remainder while leaving the quotient correct.

The existing exact SEC decoder receives either no normalized error or one normalized physical-output error.
Its original single-output guarantee recovers all 60 virtual unscaled data values \(t_i\).
A checksum-only normalized error leaves those data values unchanged.
Returning \(S_it_i\) then recovers every correct scaled data output.
For a zero-scale row, returning its known value zero directly handles any corruption in that row.

This proof does not restrict the integer error magnitude or the number of flipped bits in the corrupted physical output.
Fault-induced wrap on the faulty path is also harmless to the proof because the received physical output was already permitted to be any signed INT32 value.
The healthy path must still satisfy the exact scaling relation.

## Zero-syndrome remainder faults must be repaired

A corrupted physical output can retain the correct quotient.
For example, if the true output is \(10\cdot7=70\) and the received output is 73, the quotient is still 7 and the remainder is 3.
The original checksum syndrome is zero, but forwarding 73 unchanged would be wrong.
The output reconstruction or equivalent remainder repair is therefore mandatory even on the zero-syndrome path.

It is not necessary to implement 60 rescaling multipliers.

- On a clean path with zero syndromes and zero remainders, forward the original raw data outputs.
- If the SEC decoder identifies data row \(i\), reconstruct only that row as \(S_it_i^{\mathrm{corr}}\).
  Equivalently, if its normalized error is \(e_t\), use \(\hat y_i-r_i-S_ie_t\).
- If the syndromes are zero but a data remainder is nonzero, its quotient is already correct and \(\hat y_i-r_i\) repairs that row.
- Return zero for zero-scale data rows.
- Checksum-only errors require no data-output modification.

Under the single-physical-output fault model, only one nonzero remainder can be caused by a fault.
The checker can reject observations inconsistent with that model.

## Width and implementation consequences

Dividing a signed INT32 value by a positive integer scale produces a quotient within signed INT32.
The existing 41-bit exact syndrome width remains sufficient for the original coefficient sums 214 and 220 and two-digit checksum reconstruction.
The 49-bit requirement of a different three-digit exact-checksum design does not apply here.

If checksum scales are unity, 60 data divmods are required per interval, with zero and unit scales bypassed.
If they are arbitrary nonzero values, all 64 physical outputs are normalized.
Power-of-two scales permit shifts, while other scales require an exact divider or a verified reciprocal-and-correction implementation.
Only a corrected data row needs a scale multiplication, so a shared multiplier may suffice.
Throughput, divider area, and reset/checkpoint traffic must be evaluated.
No extra PIM MAC rounds does not imply zero total latency, area, or energy overhead.

## Cases not covered

- A scale changes within a continuing protected accumulation interval.
- Healthy scaling rounds, saturates, or loses information through overflow.
- A checksum limb has scale zero.
- The checker uses a corrupted scale value or inconsistent scale metadata.
- One fault affects more than one physical output.
- Scale-block boundaries cannot be observed/reset at the available LdMAC granularity without additional work.

If healthy scaling is a fixed-point format with an implicit exponent but retains the integer numerator exactly, this construction can still apply to that numerator.
If it performs a lossy shift or rounding, the factorization and normalization need a new proof.
