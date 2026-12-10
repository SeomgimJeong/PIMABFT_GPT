# Range-based candidate pruning for four checksum lanes

Historical universal-range analysis. The current [59+5 all-input requirement](../../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md) supersedes earlier priorities. No input is rejected or modified based on these bounds; unresolved error hypotheses become DUE. Short-L results are not the current full-word design target.

## Units and fault model

Here \(L\) is the number of scalar inner terms in one independently accumulated partial sum, matching the repository convention.
There are \(L/8\) LdMAC rounds.
Weights and activations are signed INT8, scales are raw integer UINT8, and healthy arithmetic has no overflow or rounding.
For a universal bound valid for arbitrary such inputs,

\[
I(L)=[-4145280L,\ 4177920L],
\qquad q(L)=|I(L)|=8323200L+1.
\]

For \(L\le512\), this interval lies inside signed INT32.
An unscaled signed-INT8 checksum digit has the smaller universal output interval

\[
J(L)=[-16256L,\ 16384L],
\qquad |J(L)|=32640L+1.
\]

Assume at most one arbitrary physical output replacement among the data and checksum outputs, with trusted bounds and checker.
Every healthy output must lie in its specified interval.
If exactly one received physical output lies outside its interval, its location is known without relying on the syndrome.
Multiple out-of-range outputs violate the single-output model.

## Two coprime 16-bit modular checks

Let the two moduli be \(p_0=65449\) and \(p_1=65479\), with \(M=p_0p_1=4285535071\).
All data coefficients must be invertible in their respective modulus.
For a known erroneous data location, the two syndromes determine its correct data value modulo \(M\).
If its valid interval has at most \(M\) integers, at most one candidate in that interval has the required residue.
The true value is such a candidate, so it is recovered exactly.
The interval condition holds for the universal range above for all \(L\le512\).

Thus every arbitrary data replacement outside the valid interval is corrected, including an error that is a multiple of \(M\).
The range check must precede a zero-syndrome pass decision, since the latter errors can have zero modular syndromes.

When all received data stay within their bounds, a decoder may test each possible location, solve its CRT candidate, and retain only candidates whose reconstructed value lies in the corresponding interval.
A unique candidate can be corrected only after including any feasible checksum-only fault hypotheses.
One nonzero modular syndrome may arise from a checksum fault or a data error divisible by the other modulus.
Two nonzero syndromes exclude a single-checksum-limb fault in this construction.

There is no positive distribution-free correction-probability claim from interval pruning alone.
The deterministic guarantee is a set of correctable received values.

## Uniform wrong-word coverage for dual-modulus erasure repair

Let \(Q=2^{32}\).
For a fixed correct data value in an interval of \(q\) integers, a uniformly selected different INT32 word falls outside that interval with exact probability

\[
P_{\mathrm{outside}}=\frac{Q-q}{Q-1}.
\]

This is a lower bound on correction coverage for a decoder that also attempts inside-interval candidate pruning.
It is not a prediction for physical bit-flip or stored-weight faults.

## Three exact digits plus one modulo-239 digit

For 60 data lanes, use an exact unweighted checksum in three signed INT8 digits and a modulo-239 weighted checksum with coefficients \(1,\ldots,60\) in one signed INT8 digit.
The exact checksum weights satisfy \(-1958400\le R_{0,j}\le1943100\), so they fit three digits after folding UINT8 scale into the weights.
The syndromes for a single data error are

\[
s_0=e,\qquad s_1=ie\pmod{239}.
\]

Every \(e\notin239\mathbb Z\) is corrected without an error-magnitude restriction.
If \(e\in239\mathbb Z\setminus\{0\}\), an out-of-range received data value reveals the lane, and the exact checksum supplies the complete error.
Ambiguity can therefore remain only when the error is a nonzero multiple of 239 and the received value remains inside its valid interval.

For a fixed true value \(y\in[a,b]\), the number of such wrong received values is exactly

\[
B(y)=\left\lfloor\frac{y-a}{239}\right\rfloor
    +\left\lfloor\frac{b-y}{239}\right\rfloor
\le\left\lfloor\frac{q-1}{239}\right\rfloor.
\]

Consequently, under uniform replacement by a different INT32 word, a correction-coverage lower bound is

\[
P_{\mathrm{hybrid}}\ge
1-\frac{\lfloor8323200L/239\rfloor}{2^{32}-1}.
\]

This bound is worst-case over the original correct value and uses no independence assumption between lane candidates.
It counts all remaining ambiguous values as failures, so further valid pruning can only improve it.

| Scalar terms L | LdMAC rounds | Dual-modulus range-only coverage | Exact + mod239 + range coverage lower bound |
|---:|---:|---:|---:|
| 8 | 1 | 98.4496831890% | 99.9935133383% |
| 16 | 2 | 96.8993663781% | 99.9870266532% |
| 32 | 4 | 93.7987327561% | 99.9740532832% |
| 64 | 8 | 87.5974655122% | 99.9481065664% |
| 128 | 16 | 75.1949310245% | 99.8962131096% |
| 256 | 32 | 50.3898620490% | 99.7924262192% |
| 512 | 64 | 0.7797240980% | 99.5848524150% |

The prime 239 has \(\operatorname{ord}_{239}(2)=119\), and no nonzero signed sum of at most two distinct output-bit powers is a multiple of 239.
Therefore the exact + mod239 construction also guarantees up to two flipped bits in one physical output.
Choosing 251 slightly improves uniform-word coverage but loses that **syndrome-only** two-bit guarantee, since \(2^{25}+1=133683\cdot251\). The subsequent [p251/L8 audit](../modular/p251_l8_range_certificate.md) proves that physical-range pruning restores the guarantee for up to two bits in one **final physical output** at L8, including CHECK faults. This is not an arbitrary-timing intermediate-ACC guarantee; valid L16 and intermediate-ACC counterexamples are preserved there.

## Checksum-only faults

An exact-checksum-limb error \(\delta\) produces \(s_0=-256^r\delta\), \(s_1=0\).
If \(\delta\) is not a multiple of 239, no data coefficient in \(1,\ldots,60\) can explain this axis syndrome, so data are retained.
If the faulty checksum output falls outside its normal interval, its location is also directly known and data are retained.
A modular-checksum-only fault has \(s_0=0\) and cannot require data correction.
Ambiguous axis cases must not be automatically declared checksum-only.

If the faulty physical location is uniformly selected from 64 lanes and its replacement word is uniformly selected among the other INT32 words, a conservative lower bound on correctly classified/corrected cases for the hybrid is

\[
1-\frac{60\lfloor8323200L/239\rfloor+3\lfloor32640L/239\rfloor}
        {64(2^{32}-1)}.
\]

This joint probability assumes the stated physical-location distribution in addition to uniform wrong words.

## Limitations and useful tighter bounds

The probability numbers do not apply directly to stored-weight errors.
For example, scale \(S=239\) makes every resulting weight-induced error a multiple of 239.
Moreover, a corrupted INT8 weight remains a valid INT8 weight, so its computed output remains inside the universal valid-input interval when arithmetic does not overflow.
Universal interval pruning does not rescue these cases.

Trusted per-row bounds from the intended weights may be much tighter.
For \(T_j=S_jW_j\), let \(P=\sum\max(T_j,0)\) and \(N=\sum\max(-T_j,0)\).
With arbitrary signed INT8 activations, a valid row-specific interval is

\[
[-128P-127N,\ 127P+128N],
\qquad q=255(P+N)+1.
\]

Use the intended fault-free weights and scales to generate this metadata.
Input-specific norm bounds may tighten it further at additional checker cost.
The same coverage formulas apply with the corresponding interval size.

Changing L can increase checkpoint, output-read, reset, and partial-reduction work even when the number of PIM MAC multiplications does not change.
These costs must not be described as zero overhead.

