# 59+5 공동 표현 exact+mod p281581 후보

**후보로 보존 / 산술 검증 PASS / 최종 설계 채택·RTL/PPA 미확정.**
사용자 요청에 따라 기존 분리형 exact3+mod2와 함께 비교할 설계 후보로 기록한다.

- 59 DATA + 5 CHECK, 모든 signed INT8 W/x 및 UINT8 scale 0..255 지원. 입력 선별·clipping 없음.
- 이번 분석에서는 사용자 지시에 따라 정상 DATA 누산 overflow가 없다고 가정하며 wrap을 사용하지 않는다.
- 한 DATA INT32 출력의 오류량 e가 281581의 배수가 아니면 정정하고, 0이 아닌 배수이면 기본 디코더는 DUE로 표시한다.
- CHECK 한 출력 손상에서는 정상 DATA를 오정정하지 않는다. CHECK limb 자체의 완전 복구 보장은 아니다.
- CHECK scale=1, L=4096, 추가 PIM MAC pass·retry 없음. 공동 packing은 전처리이며 런타임 디코더가 packing 탐색을 다시 하지 않는다.
- [디코딩 비용 비교와 구현 선택](DECODER_COMPARISON.md), [재현 코드](verify_maxp.mjs), [결과](results.json).
- 이 값은 검증한 후보의 최대 소수이며 전체 설계 공간의 전역 최대 증명은 아니다.

# PIEC: all-input exact + modular checksum research

Date: 2026-11-15
Status: arithmetic construction and verification; no RTL/PPA claim.

## Result and precise meaning of maximum

The largest prime modulus constructed and checked in this investigation is:

| DATA | CHECK | Prime p | Nonzero DATA error amounts excluded from the universal correction guarantee |
| ---: | ---: | ---: | --- |
| 59 | 5 | 281581 | multiples of 281581 |
| 60 | 4 | 1069 | multiples of 1069 |
| 59 | 4 | 1097 | multiples of 1097 |

These are achieved values, not a proof of the global maximum over every possible encoding, reconstruction matrix, block-adaptive CHECK scale, or extra decoder side information.
For the selected 59+5 fixed reconstruction matrix, a packer that must support every exact sum in its entire interval and every modular residue independently has capacity exactly 281600. The largest prime not exceeding that capacity is 281581.
That independent-pair packing requirement is stronger than the set of actually reachable checksum pairs of a particular W/scale configuration. Do not convert it into an unrestricted impossibility theorem.

The conventional disjoint 3 exact limbs + 2 modular limbs has maximum prime 65521 under scale=1 and independent 2-byte residue representation. The analogous 3+1 split has maximum prime 251.
The larger results use the same physical outputs in both checksum reconstructions, without additional PIM MAC passes.

## Scope and assumptions

- Every signed INT8 W and x value is supported.
- Every UINT8 scale 0..255 is supported, with arbitrary lane-specific and block-specific choices.
- No input magnitude certificate, sign-pattern certificate, common scale, clipping, or input rejection is used.
- UINT16 scale is outside this result.
- Normal DATA arithmetic is exact and has no accumulator overflow, as requested by the user. Wrap, saturation, and rounding are not used to justify the construction.
- CHECK scale is fixed to 1. Every physical CHECK operand is signed INT8.
- The fault target is one arbitrary physical INT32 output substitution per protected group.
- DATA substitutions are corrected as specified below. A faulty CHECK is prevented from causing DATA miscorrection; this does not mean every CHECK limb itself is reconstructed.
- Preprocessing, decoding, coefficients, and shared input/control metadata are trusted.
- Longer L is not obtained by resetting, shortening, or retrying the GEMV.

Reference specification: tg426_9^20261007^1899.99^Advantest^LPDDR6_PIM_Standard_1.1.pdf.
Pages 17-19 describe scale capability and block sharing; pages 20-22 give the lane-specific scale and W8A8 B=8 example. The March draft was not used.
The specification is used to ground the operand and block model. The new checksum matrices below are research constructions, not specification-defined codes.

## Checksum definitions

For column j, absorb the original DATA scale into U_ij = S_i,block(j) * W_ij.
Define:

R_j = sum_i U_ij
T_j = sum_i (i+1) * U_ij mod p, with zero-based row index i.

Preprocessing chooses CHECK digits d_0j,...,d_(k-1)j in [-128,127] such that:

A dot d_j = R_j exactly
B dot d_j = T_j mod p.

The physical CHECK outputs are Z_r = sum_j d_rj * x_j, computed with CHECK scale=1.
Then C0 = A dot Z = sum_i y_i exactly, and C1 = B dot Z = sum_i (i+1)*y_i mod p.

| Configuration | A, exact reconstruction | B, modular reconstruction |
| --- | --- | --- |
| 59+5, p281581 | (1,256,60,15244,0) | (0,0,1,256,1100) |
| 60+4, p1069 | (1,256,61,15616) | (0,0,1,256) |
| 59+4, p1097 | (1,-256,59,15242) | (0,0,1,256) |

DATA slopes 1..59 or 1..60 are distinct and do not collide with the reserved CHECK slopes.

## Universal 59+5 packing

For 59 rows, all possible exact column sums lie in:

-1925760 <= R <= 1910715.

Let J=[-32896,32639], the range of d0+256*d1.
Use H=d2+256*d3, also in J, and f(H)=60*d2+15244*d3.

The packer searches for 1100 consecutive H values h0,...,h0+1099 such that R-f(H) lies in J for every value of that run.
Such a run exists for every integer R in the entire interval above.

This is verified exhaustively over all finite interval boundaries, not by random sampling:
for each possible run, its admissible R interval is

[max(f over run)-32896, min(f over run)+32639].

The union of those intervals covers the entire required R interval (and extends to 1910771 on the right).
The script also counts all feasible H values for each R via interval-change events; its minimum is exactly 1100.

For such a run, H+1100*d4 takes every integer in an interval of length 1100*256=281600 as d4 ranges over signed INT8.
Consequently, every residue modulo 281581 can be represented.
After choosing H,d4, encode R-f(H) as d0+256*d1.

At R=-1925760 there are exactly 1100 feasible H values. Because d0,d1 uniquely encode their exact remainder, this fixed A permits exactly 1100*256 physical digit tuples at that R.
This proves the stated independent-pair packing capacity for this fixed matrix.

The simple formula f(H)=60H-116*floor((H+128)/256) has small backward steps at byte carries.
The supplied implementation handles this with intervals for consecutive runs; a monotone binary-search implementation must not be substituted without adjusting the coefficients.

## Universal 60+4 packing

Let L=d0+256*d1 and H=d2+256*d3, both in J.
Set R=L+61H and T=H mod1069.

All exact sums satisfy -1958400 <= R <= 1943100.
For every integer R in this interval, feasible H values form a consecutive interval of length at least 1074.
Thus every residue modulo1069 is available.
1069 is the largest prime at most1074.
A wider affine search raises the guaranteed interval length to1080 but does not reach the next prime1087.

For 59 DATA and only 4 CHECK, the alternative matrix in the table admits 1099 consecutive H values, supporting p1097.

## Error correction and uncorrectable condition

Let e = received_DATA_value - correct_DATA_value, using signed integer interpretation.
For one DATA error at row i:

s0 = sum(received DATA) - A dot received CHECK = e
s1 = sum((i+1)*received DATA) - B dot received CHECK = (i+1)*e mod p.

If p does not divide e, invert e modulo p to locate i+1, then subtract the exact e from that output.
No bound e<p is needed.
For example, in the 59+5 construction, e=281582 is corrected; e=281581 loses the modular location information.

If e is a nonzero multiple of p, the syndrome is (e,0), independent of the DATA position.
The exact checksum detects the error, but the two-checksum decoder cannot universally identify its location.
The supplied decoder conservatively returns DUE and no corrected DATA.
Additional valid range information might resolve some instances, but it is not part of the universal guarantee.

The possible signed INT32 difference magnitude is at most2^32-1.
The numbers of positive excluded error magnitudes are15253,4017743,3915193 for p281581,1069,1097 respectively.
These are counts of magnitudes, not measured failure probabilities.
Single-bit flips have error +/-2^b and are never a multiple of these odd primes.

For a CHECK fault in lane r, the syndrome is (-A_r*delta,-B_r*delta mod p).
When the exact component is invertible modulo p, its reserved slope is B_r/A_r mod p.
The reserved slopes are:

| Configuration | Finite CHECK slopes |
| --- | --- |
| 59+5,p281581 | 0,276888,118366 |
| 60+4,p1069 | 0,701 |
| 59+4,p1097 | 0,595,830 |

The fifth lane of 59+5 has A_r=0, so it affects only the modular checksum.
These signatures do not collide with DATA slopes.
If the exact syndrome is a nonzero multiple of p, DUE is the safe policy.
A CHECK-only modular multiple can be invisible while DATA remains correct.

## L and implementation cost

The construction does not require a smaller L.
At L=4096, each CHECK output has absolute value at most4096*128*128=67108864, including every partial prefix; hence CHECK ACC32 overflow is impossible.
DATA overflow is excluded by the user-specified arithmetic assumption; this is not a claim that every physical all-input L4096 DATA calculation fits INT32.

Costs:
- New preprocessing that jointly packs the two checksums.
- New constant-coefficient reconstruction and reserved-CHECK-signature decoding.
- A wide decoder arithmetic path; signed46-bit exact syndrome arithmetic suffices for these configurations even with one arbitrary CHECK INT32 replacement.
- Optional preprocessing lookup/binary-search implementation for feasible runs.
- No extra CHECK lane, PIM MAC pass, shortened-L reset, or retry.
RTL area, timing, energy, and real-model error probabilities were not measured.

## Verification

Run with Node.js:

node verify_maxp.mjs

Only standard Node modules are required.
The script validates primality, full exact-sum interval coverage, all-residue representability by the interval construction, reserved CHECK slopes, integer packing, L4096 arithmetic, all32 single-bit output substitutions, boundary INT32 substitutions, random INT32 substitutions, and deliberately chosen p-multiple faults.
It writes results.json.

Observed arithmetic tests:
- 59+5:45056 single-physical-output fault cases;40356 guaranteed DATA cases corrected.
- 60+4:45056 cases;41003 guaranteed DATA cases corrected.
- 59+4:44352 cases;40334 guaranteed DATA cases corrected.
- Total134464 fault cases, zero incorrect returned DATA.
- 361440 tested packed columns, in addition to the finite-boundary full-range proof checks.
The universal guarantee follows from the encoding and syndrome algebra, not from fault-sample counts.

This candidate is published at the user's explicit request. Existing baselines and RTL are retained; this publication does not select a final implementation.

