# Four-lane exact correction with scale normalization and certified verification intervals

This construction keeps 60 data lanes and four physical checksum lanes. It uses no modulo checksum, extra PIM MAC rounds, or retry. It adds scale normalization and final rescaling in the checker. Its guarantee is exact correction of an arbitrary corruption in one physical output, subject to the integer-arithmetic and single-output assumptions below.

In the current project implementation, `L` denotes scalar inner-dimension terms per verification segment. A lane performs eight terms per LdMAC round, so an aligned segment uses `L/8` rounds. The smallest full-width segment is `L=8`, not one scalar term. Reducing L increases verification and partial-output traffic even when the number of PIM multiplication rounds does not increase.

## Arithmetic model

For row i and scale block b, let S[i,b] be an exact UINT8 integer scale in 0..255. The signed INT8 weight W[i,j] and integer activation x[j] produce

\[
y_i=\sum_{j\in\text{segment}}S_{i,b(j)}W_{i,j}x_j.
\]

The reference sum, native scale operations, physical accumulators, decoder arithmetic, and final rescaling must be exact. Correct reference outputs must fit their intended output format. Rounding, saturation, fractional dequantization with information loss, or untracked wrap invalidates the proof. Encoding and decoding are fault free, and at most one of the 64 physical output values is corrupted. A common activation fault changing several outputs is outside this fault model.

## Factor the scale matrix

Choose nonnegative integer row factors g[i], block factors H[b], and integer residuals v[i,b] such that every active row and block satisfies

\[
S_{i,b}=g_iH_bv_{i,b}.
\]

A row whose scales are all zero has a known correct output of zero. Set its normalized output and effective weights to zero, and do not divide by g[i]=0. A block whose scales are zero for every active row contributes zero and may use zero checksum scale or an equivalent supported skip.

A simple valid factorization is

\[
g_i=\gcd_b(S_{i,b}),\qquad
H_b=\gcd_{i:g_i>0}\left(S_{i,b}/g_i\right),\qquad
v_{i,b}=S_{i,b}/(g_iH_b).
\]

Zero entries are handled by the ordinary gcd convention. For any nonzero contributing entry, H[b] is at most 255 and can be represented by UINT8. g[i] is also at most 255.

Define

\[
T_{i,j}=v_{i,b(j)}W_{i,j},\qquad
t_i=\sum_j H_{b(j)}T_{i,j}x_j.
\]

Then y[i]=g[i]*t[i] exactly. g[i] is constant across the entire chosen verification segment even when the native scale changes inside that segment.

## Store exact checksum weights in the original four lanes

Use the project's two-row, 60-column coefficient matrix C. Its column pairs are primitive, have C0>0 and C1 nonzero, and have distinct ratios C1/C0. The existing coefficient magnitudes are at most eight, with sums of absolute values 214 and 220.

Precompute

\[
R_{k,j}=\sum_i C_{k,i}T_{i,j},\qquad k\in\{0,1\}.
\]

**Mandatory certificate.** Every actual R[k,j] in the segment must lie in

\[
[-32896,32639].
\]

This is the complete contiguous range of `signed_INT8_lo + 256 * signed_INT8_hi`. If it holds, split each R into two signed-INT8 rows, giving four physical checksum lanes total. Apply native checksum scale H[b] to all four checksum rows in block b. This is an exact native scale operation, not an extra multiplication round.

The reconstructed logical checksums satisfy

\[
z_k=\sum_j H_{b(j)}R_{k,j}x_j=\sum_i C_{k,i}t_i.
\]

If H changes across blocks, **do not divide an aggregate checksum output by one H value**. The four physical checksum lanes already accumulated the required H-weighted quantities. Only the constant per-segment data factors g[i] are removed from received data outputs.

## Normalization and exact single-output correction

For each received data output, compute

\[
\hat t_i=\operatorname{trunc}(\hat y_i/g_i),\quad g_i>0.
\]

Truncation toward zero is one valid deterministic choice. A fault-free y[i] is exactly divisible by g[i], so its normalized value is exactly t[i]. An arbitrary fault in one data output can change at most that one normalized value. It may also leave the quotient unchanged while changing only the remainder.

Use the existing exact syndrome equations

\[
s_k=\sum_i C_{k,i}\hat t_i-\hat z_k.
\]

The original code's distinct syndrome directions identify and correct a nonzero error in one normalized data output. A fault in one physical checksum limb changes only one logical checksum, yielding an axis syndrome, so the valid normalized data remain unchanged. If both syndromes are zero, the normalized data are already correct under the model, including the case where a data-output fault changed only a division remainder.

Finally return

\[
y_i^{\mathrm{out}}=g_i t_i^{\mathrm{corrected}}
\]

for every active row, and zero for an all-zero-scale row. **Always reconstruct the output from the corrected quotient.** Returning the received y unchanged on zero syndrome would fail to remove a corruption that preserves the quotient but changes the remainder.

Thus every arbitrary single physical output corruption is handled with four checksum MAC lanes. No exceptional p-multiple error class remains. This guarantee concerns correct returned data, not physical repair of a faulty checksum register.

## Three useful cases

### 1. L stays within a constant-scale block

For each row, its scale is constant over the segment. Take g[i]=S[i] and H=1. Every active residual v is one. Then T=W, the original checksum weight bounds apply, and the original four-lane exact code works directly.

For signed INT8 activations, a 512-term segment is a conservative overflow-safe choice even at raw scale 255 because

\[
512\cdot128\cdot128\cdot255=2,139,095,040<2^{31}-1.
\]

The chosen segment must also align with scale boundaries. If the scale block is shorter, use its aligned length instead. The 512 bound assumes signed INT8 activations and an exact signed-INT32 output.

### 2. Scale profiles are separable across rows and blocks

If S[i,b]=g[i]*H[b], all residuals are one even when L crosses many scale blocks. For example, rows with scales g[i] times `[1,2]` can be checked over both blocks. Encode R=CW and apply native checksum scales `[1,2]`. Divide each data output by its row factor g[i], then apply the exact code and rescale.

This case avoids checksum input-width growth entirely. It includes every row having scales `[30,60]`, and also rows with different constant factors sharing the same relative profile.

### 3. A limited number of rows have residual growth

Let h[i]=max_b v[i,b]. A sufficient interval certificate can be obtained by replacing each residual with h[i]. For the all-positive first coefficient row,

\[
R_0\in\left[-128\sum_i C_{0,i}h_i,\ 127\sum_i C_{0,i}h_i\right].
\]

For the signed second row, let

\[
P=\sum_{i:C_{1,i}>0}|C_{1,i}|h_i,\qquad
N=\sum_{i:C_{1,i}<0}|C_{1,i}|h_i.
\]

Then

\[
R_1\in[-(128P+127N),\ 127P+128N].
\]

Compare these endpoints directly with [-32896,32639]. The simpler condition 128*sum(abs(C[k,i])*h[i])<=32639 is sufficient but unnecessarily conservative. Computing the actual R values is the definitive and usually less restrictive certificate.

As a concrete universal example, suppose 18 rows have scales `[30,60]` and the other 42 rows are constant. Row normalization leaves h=2 for those 18 rows and h=1 elsewhere. Assign the 18 varying rows to both signs of these nine existing anchors:

```text
(1,1), (1,2), (1,3),
(2,1), (2,3),
(3,1), (3,2),
(4,1), (4,3)
```

Their additional first-row coefficient sum is 42, and their additional second-row absolute sum is 34. Therefore the resulting worst-case bounds are

\[
R_0\in[-32768,32512],\qquad R_1\in[-32385,32385].
\]

Both fit two signed-INT8 digits for every signed-INT8 W. The interval may cross both scale blocks without any extra MAC lane or retry. Assigning larger residuals to smaller coefficient pairs is useful, but uniqueness of coefficient directions must be preserved.

## Select L and coefficients offline

1. Enumerate candidate intervals aligned to the eight-term MAC granularity and native scale boundaries where required.
2. Compute a valid g/H/v factorization. Constant and separable scale profiles are immediate successes.
3. Optionally assign existing coefficient pairs to rows based on residual growth, then construct the actual checksum weights.
4. Accept the interval only if all actual R values fit the two signed digits, every ordinary accumulator is overflow-safe, and output normalization/rescaling are well defined.
5. If the certificate fails, shorten the interval before deployment. This is an offline schedule choice, not a runtime retry. Larger L reduces verification and partial-result traffic, so select the longest certified interval subject to implementation constraints.

The simple two-stage gcd factorization is valid but is not globally optimal. For example, scales `[[1,128],[8,8]]` give row-first residuals `[[1,128],[1,1]]`. Taking g=`[1,1]` and H=`[1,8]` instead gives residuals `[[1,16],[8,1]]`, which can have a smaller checksum cost. For more thorough optimization, enumerate promising H[b] divisors of the column gcd of S, recompute g[i]=gcd_b(S[i,b]/H[b]), and evaluate the actual R certificate. Do not claim the largest feasible L without such a complete search.

## Costs and limits

The lane count remains exactly four and there are no additional PIM MAC rounds. The checker gains divisions by known positive UINT8 row constants and final multiplication by those constants. These can be implementation-optimized, but their latency and area are not established by this algebraic proof. Coefficient permutations and factor/schedule metadata may be needed if the interval or assignment changes.

This method protects integer outputs before lossy rounding. A native scale interpreted as a fractional number, an exponent with different semantics, or a saturating conversion requires a separate proof. Native per-block checksum scale control and checkpoint visibility are hardware requirements, not consequences of the UINT8 type alone.

Run the accompanying dependency-free checker from the project root:

```text
node research_four_lane_l/exact/verify_gcd_normalization.js
```

The command was executed successfully. It checks the 18-row universal interval certificate and 21,221 end-to-end planted faults across four synthetic arithmetic scenarios (constant scales, separable profiles, 18 residual-growth rows, and zero rows/blocks). The fault tests include all 8,192 one-bit cases across 64 physical lanes in those scenarios, 12,800 arbitrary signed-INT32 replacements, and 229 deliberately quotient-preserving remainder faults. These are arithmetic tests, not model-workload coverage or hardware PPA measurements.

## 한국어 요약

scale이 포함된 최종 출력에서 체크 구간 전체에 공통으로 곱해진 row별 정수 인수를 먼저 나눈다. 남는 scale 변화 중 모든 row에 공통인 block별 인수는 네 checksum MAC lane의 기존 scale 기능으로 처리한다. 마지막으로 남는 residual만 checksum weight에 포함한다. 이 실제 checksum weight가 signed INT8 두 조각에 들어가는지를 구간마다 미리 검사하면, 기존 60+4 exact code를 그대로 사용할 수 있다. 정정한 quotient에 row 인수를 다시 곱해 반환하므로, quotient를 바꾸지 않은 작은 출력 오류도 제거된다. 조건이 성립하면 modulo 배수 예외 없이 임의의 단일 출력 오류를 정정한다.
