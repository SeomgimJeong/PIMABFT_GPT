# Four-lane exact correction at scale-homogeneous checkpoints

## Result

Two logical checksums stored in four signed INT8 MAC lanes can correct the DATA outputs after an arbitrary corruption of any one of the 64 physical lane outputs, even when the 60 data lanes have different UINT8 scales.
The checkpoint must end before any lane's scale changes, and its accumulator must start from zero or an explicitly removed known initial value.
This construction uses the existing unscaled coefficient matrix and signed-byte checksum encoding.
It adds exact small-divisor normalization to the decoder and additional checkpoint scheduling, not additional PIM MAC rounds.

This is a proved arithmetic construction, not a synthesized or timed implementation.

## Connection to the supplied LPDDR6-PIM draft

Source: `sources/tg426_9^20260317^1899.99^Micron^LPDDR6_PIM_Standard_DRAFT.pdf`.

- Page 17, Table 7 lists UINT8 scale with INT8 weights and block sizes 8, 16, 32, and so forth.
- Page 20, Table 8 gives the W8A8 representative operation as `O[k] = Sc[k] * sum_{i=0}^{B-1} A[i] W[i+k*B]`, with `B=8`.
- Page 21, Section 7.5.4 places multiplication by a scale factor after partial reduction and before accumulation into the output register.
- Pages 37-38 specify an output-register-only reset path (`RSTOREG`), while the scale factor registers are separate.

Accordingly, a checkpoint after one eight-product W8A8 LdMAC can meet the constant-scale requirement in the described architecture.
If a scale remains constant for multiple LdMAC rounds, a longer checkpoint can be used.
The document is a proposed draft with TBD fields and example implementations, so command latency, final device behavior, and any rounding/saturation require separate verification.

## L units and accumulation convention

The current repository's older reliability baseline defines `L` as the number of scalar inner-dimension terms, not the number of LdMAC rounds.
In `source_code/pim_reliability/baseline/src/kernel.cpp`, line 145 contains

```cpp
int segments=f.N/L,B=L/8,slots=f.g+3,P=64/slots;
```

`Fixture::accum` initializes its state to zero at line 69.
Each segment is evaluated independently and its corrected contribution is combined externally.
The current baseline accepts powers of two from L=64 to L=4096.
Using L=8 or L=16 requires changing that experimental configuration and exercising the new schedule.
This older baseline uses three logical checksums; its L convention must not be mistaken for evidence that the newer SEC60 RTL already implements the proposed normalization or checkpoint schedule.

Source URL:
https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/source_code/pim_reliability/baseline/src/kernel.cpp

## Arithmetic definition

Consider one checkpoint interval J of L scalar terms.
For each DATA row i, its known scale S_i is constant throughout J.
First assume all S_i are nonzero.
Let

\[
t_i=\sum_{j\in J}W_{i,j}x_j,\qquad y_i=S_i t_i.
\]

Use the existing 60-column coefficient table C with nonzero entries in both rows and distinct column slopes.
For each checkpoint column j, store the unscaled checksum weights

\[
R_{k,j}=\sum_i C_{k,i}W_{i,j}=r_{k,j}^{lo}+256r_{k,j}^{hi},
\]

where both digits are signed INT8.
They fit the same coefficient bounds as the current unscaled construction.
For example, the full worst-case bounds are no larger in magnitude than 27,392 and 28,160.

The four unscaled physical checksum outputs are

\[
u_{k,d}=\sum_{j\in J} r_{k,j}^d x_j,\qquad d\in\{lo,hi\}.
\]

Their logical reconstruction satisfies

\[
u_{k,lo}+256u_{k,hi}=\sum_i C_{k,i}t_i.
\]

Each physical checksum lane may itself use any known constant nonzero scale T_{k,d}.
Its normal physical output is T_{k,d}u_{k,d}.
Unity scales or scale bypass are therefore not mathematically necessary for this construction.

## Decoder

1. For every physical lane with known nonzero scale S, compute the Euclidean quotient and remainder of its received signed INT32 value:

   \[
   \hat v=S\hat q+r,\qquad\hat q=\lfloor\hat v/S\rfloor,\quad0\le r<S.
   \]

   Exact truncation toward zero also preserves the correctness argument if the implementation consistently computes its corresponding signed remainder.
   Floor division is used here to make the definition unambiguous.

2. Feed the 60 DATA quotients and four physical checksum quotients into the existing exact checksum reconstruction and SEC procedure.

3. Produce the DATA result as S_i times the corrected quotient, even when the syndrome is zero.
   This reconstruction removes a corruption that changed only the remainder.
   Preserve a nonzero-remainder indication for status reporting.

4. Accumulate the corrected scaled partial results externally using a width sufficient for the complete GEMV.

## Proof for all single-physical-output corruptions

Every healthy lane has a physical output exactly divisible by its known scale, so its quotient is precisely the corresponding unscaled physical output and its remainder is zero.
A corruption of one physical output can therefore alter at most one normalized physical output.

### Corrupted DATA output with changed quotient

Suppose lane i has normalized error e = qhat_i - t_i != 0.
All checksum lanes are healthy.
The syndrome is

\[
(s_0,s_1)=e(C_{0,i},C_{1,i}).
\]

The existing distinct nonzero syndrome directions identify i and recover e exactly.
The corrected quotient equals t_i, and its reconstruction S_i*t_i equals the original physical DATA output.

### Corrupted DATA output with unchanged quotient

If qhat_i=t_i but the received output changed, its remainder is nonzero.
The syndrome is zero, but reconstructing S_i*qhat_i still restores the exact DATA output.
Returning the received scaled value unchanged on a zero syndrome would be incorrect; reconstruction is required.

### Corrupted checksum physical output

All DATA quotients remain correct.
If the checksum quotient changes, exactly one logical checksum changes, by either its quotient error or 256 times its quotient error.
The syndrome lies on a coordinate axis and cannot equal a nonzero DATA error direction.
The DATA quotients are left unchanged, and reconstruction preserves correct DATA results.
If only the checksum remainder changes, the syndrome is zero but the DATA results are again correct.

The construction guarantees correct DATA output for a checksum fault; it does not claim to locate and repair which of the two limbs of a logical checksum was corrupted.
Status must distinguish a detected remainder/checksum fault from a completely fault-free observation if that distinction is required.

These cases exhaust arbitrary single physical output replacement by any signed INT32 value.
No small-bit-flip or small-error-magnitude assumption is needed.

## Zero DATA scales

If S_i=0, the correct physical DATA output is known to be zero, but the original unscaled dot product cannot be recovered by division.
For each checkpoint block, define a preprocessing mask

\[
m_i=\mathbf1[S_i\ne0],\qquad W'_{i,j}=m_iW_{i,j}.
\]

Build the checksum rows from W' and set the normalized DATA value for a zero-scale row to zero, independently of its received value.
Then the checksum relation is over t'_i=m_i*t_i.
Every zero-scale DATA output is reconstructed as zero directly.
This also corrects any corruption of that physical zero output.
Masking rows cannot increase the conservative checksum-weight magnitude bounds.

Checksum scales must be nonzero because a zero checksum scale erases the corresponding check information.
They can be selected as any legal nonzero scale encoding whose arithmetic meaning is known.

## Sufficient overflow condition

For the raw integer interpretation of UINT8 scales, all physical lane inputs are signed INT8 weights and signed INT8 activations, and every scale is at most 255.
The product range is

\[
-4,145,280\le SWx\le4,177,920.
\]

Thus L<=512 guarantees no signed INT32 overflow in every physical lane, starting from zero.
For L=8 the range is only [-33,162,240, 33,423,360].
This bound applies to checksum physical lanes too, because their stored digits are signed INT8 regardless of the logical checksum magnitude.
Logical reconstruction and syndrome arithmetic must be wider than INT32, as in the current design.

## What reducing L does and does not achieve

Reducing L by itself does not reduce the per-coordinate checksum weight sum across the 60 DATA rows.
It therefore does not make scale-folded checksum weights fit two signed bytes in the general case.
The exact four-lane result comes from making scale a factorizable constant for each lane during one checkpoint and normalizing it out before decoding.

A cumulative checkpoint spanning different scales cannot use a single quotient to undo those scales.
The proposed proof applies to independent partial accumulators or an equally rigorous implementation that obtains and protects the same scale-homogeneous partial results.

## Costs and boundaries

- No extra PIM multiply-accumulate rounds or replay are required for the checksum computation.
- More frequent output capture, reset/initialization, normalization, checking, and external accumulation can add latency and energy.
- Up to 64 exact divisions by known UINT8 constants are required per checkpoint if every physical scale is normalized independently.
- The divisions may be parallel or time-shared; synthesis and throughput analysis are needed before claiming acceptable PPA or overlap.
- Multiplication by the DATA scale is needed only for output reconstruction; an implementation may preserve healthy received outputs after verifying zero remainder and patch only the identified DATA output.
- The 4096-term GEMV requires 4096/L checkpoint groups per set of DATA rows.
- Arithmetic exactness, trusted scale metadata, trusted normalization/decoder logic, and the single-output fault domain are assumptions.
- A fault in a shared input or scale source can affect multiple outputs and is outside the stated single-output guarantee unless separately modeled/protected.
- Rounding, clipping, saturation, or non-injective scale transformations need a separate analysis.

## Cheap range bounds for alternative modulo designs

For effective weights A_j=S_jW_j in one row and interval, precompute

\[
P=\sum_j\max(A_j,0),\quad N=\sum_j\max(-A_j,0).
\]

For all signed INT8 activations, the exact interval enclosure is

\[
-128P-127N\le y\le127P+128N,
\]

whose number of integers is 255(P+N)+1.
The uniform worst-case bound is 8,323,200L+1.
Runtime activation min/max can tighten this to [P*x_min-N*x_max, P*x_max-N*x_min] without recomputing the dot product.
This supports candidate pruning but is unnecessary for the exact scale-normalized construction above.

## Executed arithmetic validation

`verify_scale_normalized_exact.mjs` generated 49 synthetic fixtures across L=8,16,32,64,128,256,512.
Fixtures include mixed DATA scales, independent nonunity checksum scales, positive and negative arithmetic extremes, all-zero DATA scales, one active DATA row, and all-unity DATA scales.
Every fixture exercises all 64 physical output locations using all 32 single-bit flips, all 496 two-bit flips, signed INT32 endpoints, local changes including remainder-only changes, and 128 deterministic random replacement values per physical location.
Duplicate and unchanged replacement values are removed.

All 2,078,758 changed-output tests returned exactly the 60 correct scaled DATA outputs.
The cases comprise 1,346,771 changed DATA quotient tests, 42,721 remainder-only DATA tests, 559,300 zero-scale DATA tests, and 129,966 checksum-output tests.
The output is recorded in `scale_normalized_validation.json`.
These are synthetic correctness tests, not an OPT-model performance or fault-rate evaluation.
The guarantee for every signed INT32 replacement follows from the proof above, not from claiming that this finite test enumerates all replacements.

## Divider-free normalization variants

The normalization only needs to recover each healthy unscaled physical value exactly and map a single corrupted physical value to at most one corrupted normalized value.
It need not return the ordinary integer quotient for a faulty input.

Write each nonzero scale as

\[
S=2^v u,\qquad u\text{ odd},\quad0\le v\le7.
\]

For the full-width variant, let n=32-v and precompute the inverse of u modulo 2^n.
Normalize by arithmetic-right-shifting the received signed word by v, multiplying by that inverse modulo 2^n, then interpreting the n-bit result as signed.
Every healthy scaled output S*t fits INT32, so t fits signed n bits and is recovered exactly.
For this variant, unchanged normalized values can only hide changes in the discarded low v bits.
A healthy raw output may be forwarded after clearing/checking those low bits, while a corrected DATA quotient must be multiplied by S.

For a smaller multiplier, choose a fixed width w that contains every valid unscaled physical partial result.
Signed INT8 multiplication gives

\[
-16256L\le t\le16384L.
\]

A sufficient width is

\[
w=\lfloor\log_2(16384L)\rfloor+2.
\]

For L=8,16,32,64,128,256,512, this is respectively 19,20,21,22,23,24,25 bits.
Since w+v<=32 throughout this range, define

\[
\hat q=\operatorname{signed}_w\!\left(
  \left\lfloor\frac{\hat y}{2^v}\right\rfloor
  u^{-1}\bmod2^w
\right).
\]

For a healthy output, the shift gives u*t exactly and multiplication by its odd inverse recovers t modulo 2^w.
The signed-width bound uniquely identifies t, proving exact recovery.
For a faulty output, only its own normalized value can change.
The same single-output SEC proof therefore applies.

At L=8, this replaces division with a shift, a 19-bit low-product multiply, truncation, and sign extension.
Inverse constants can be precomputed for the 255 nonzero scale encodings.
Unlike the full-width variant, the bounded-width variant can hide changes in discarded upper bits too.
It must reconstruct/compare S*q for every DATA output, or implement an equivalent exact consistency check; merely clearing the low v bits is insufficient.
The reconstruction is a w-by-8-bit multiplication.

Both modular-inverse variants were executed on every one of the same 2,078,758 corrupted-output tests and passed.
Together with ordinary division, the verifier performed 6,236,274 decoder evaluations.
The modular operation here inverts scale on the bounded valid partial-output domain; it does not replace the two exact logical checksums with finite-modulus checksums.
No guarantee is derived from a probabilistic residue collision assumption.

Because every bounded-width normalized physical input is signed w bits, conservative syndrome arithmetic can also be narrower.
The DATA coefficient absolute sums are at most 220, while one logical checksum reconstructs with coefficient absolute sum 257.
Therefore a bound is

\[
|s_k|\le(220+257)2^{w-1}<2^{w+8},
\]

so signed (w+9)-bit syndrome arithmetic is sufficient for these normalized inputs.
This is 28 bits at L=8 and 34 bits at L=512.
Direction comparisons using coefficients of magnitude at most eight need corresponding additional product width.
This arithmetic bound does not establish an area or timing improvement without implementation and synthesis.
