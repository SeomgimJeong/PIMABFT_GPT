# PIMtegrity UINT8 scale 연구 인계

## 목표와 사용자 제약

저장소는 https://github.com/SeomgimJeong/PIMABFT_GPT 이다. 사용자는 매시간 연구를 계속하고 진행 결과를 GitHub에 기록하도록 승인했다. 요청 모델은 Astra Ultra지만, 실제 scheduler가 그 모델/effort를 지정하는지는 별도로 확인해야 한다. 확인되지 않은 모델 실행을 약속하거나 기록하지 않는다.

목표는 UINT8 block scale을 포함하면서 **60 DATA + 4 CHECK physical MAC lanes**, L과 계수 최적화로 최대한 강한 single-output correction을 구현하는 것이다. 최신 지시인 **“추가 계산 빼고”**를 우선한다. 주 연구 경로는 기존 MAC에서 계산 가능한 modulo checksum, L, 계수, decoder 후보 제거다. 추가 PIM MAC round, replay, retry, fallback은 주해법에서 제외한다. 아래 scale normalization은 강한 수학적 후보이지만 **decoder 계산을 추가**하므로 비용과 사용자 제약을 확인하기 전 주해법으로 채택하지 않는다. 짧은 L도 출력 전송·reset·검사·외부 누산 비용이 있다.

## 현재 no-replay modulo 경로

Exact scaled sum 3 lanes + mod239 weighted checksum 1 lane에서 s0=e, s1=(i+1)e mod239다. e가 239의 배수가 아니면 위치와 정확한 오류량을 복원한다. 정상 출력 범위를 벗어난 유일한 lane은 알려진 오류 위치로 처리하여 239 배수도 정정할 수 있다. DATA 후보뿐 아니라 checksum-limb fault 후보를 함께 검사하고, 남은 모호성은 DUE로 둔다.

L은 **scalar inner-product term 수**, L/8은 LdMAC 수다. 현재 kernel의 `segments=f.N/L, B=L/8`과 일치한다. L=8은 한 LdMAC이며 기존 허용 sweep에 추가해야 하는 설정이다. Segment는 zero-initialized partial sum이고 정정 후 외부 합산한다. 최신 논문은 K/8 updates 후 한 번 검사하며 blocking 10 ns host check를 가정하므로, 더 잦은 검사는 별도 schedule 변경이다.

Raw UINT8 integer scaling에서 정상 L-term data 범위는 [-4145280L,4177920L]다. 고정된 정상값이 다른 INT32 word로 균일하게 교체되는 모델에서 정정률 하한은

\[
1-\frac{\lfloor8323200L/239\rfloor}{2^{32}-1}.
\]

L=8이면 99.9935133%, L=64이면 99.9481066%다. 이는 실측 BER 정정률이 아니다. 특히 scale=239이면 weight/product의 단일 bit fault가 구조적으로 239 배수 오류를 만들 수 있다. 실제 W/X/S와 저장·곱셈·누산·출력 fault 모델로 다시 평가해야 한다. 알려진 x와 scale로 더 좁은 정상 범위를 얻는 비용도 측정한다. 다른 modulo/계수 구성을 계속 탐색하며 전역 최적이라고 주장하지 않는다.

## 2026-11-15 후속: p251 + L8의 범위 보완

[증명·비용·반례와 재현](modular/p251_l8_range_certificate.md): 기존 complete physical-CHECK 후보 검사와 범위 pruning을 유지하면 **p251도 L8에서 최종 physical 출력의 임의 2-bit 반전을 정정**한다. Syndrome만 보면 예외인 `2^25+1`이 L8 정상 범위 안에 머물 수 없기 때문이다. CHECK fault까지 포함한다. L16에는 합법적인 B8 2-bit DUE 반례가 있으며, 중간 ACC fault 뒤 추가 덧셈이 있는 모델로 이 보장을 확대하지 않는다.

Prime `128<p≤251`에서 active S≠p이고 intended W∈[128−p,p−129]이면 비영 **단일 DATA weight-byte 치환**도 정정한다. p251은 W[-123,122], p239는 [-111,110]이다. 이는 p 배수 오류를 배제하는 인증이며, 실패가 전체 decoder의 정정 불가능성을 뜻하지 않는다. 임의 CHECK/scale-byte나 shared input 보장도 아니다.

새 검증은 102,289 nonmasked faults와 독립 physical hypothesis oracle 비교, 40,320 universal-range bit 교차 검사, 255개 one-limb syndrome-only modulus 한계 witness를 포함한다. 모두 PASS이며 실제 trace·RTL/PPA는 미측정이다. 재현 코드와 실제 W/S 입력 certifier는 `modular/one_limb_fault_certificate.py`, 독립 검토는 `modular/review/`에 있다. 기존 큰 normalization suite는 재실행하지 않았다.

## 2026-11-15 후속: B8 중간 ACC와 uint32 wrap

[B8 timing 증명·반례·재현](modular/acc_update_timing_certificate.md): 기존 기능 kernel은 **B8 합 → uint32 ACC 갱신/wrap → XOR → 다음 B8** 순서다. 이 순서에 raw UINT8 scale을 적용한 조건부 모델에서, 한 physical lane의 한 update 뒤 최대2bit event를 **p239+기존 physical-range pruning으로 L≤448까지 정정**한다. 네 CHECK lane까지 포함하여 정상 DATA를 반환한다. L456에는 합법적인 합성 W/S 반례가 있으며, 오류 경로의 wrap 뒤 최종 오류량이239 배수가 되어 DATA와 exact CHECK limb2 가설이 함께 남는다. 정상 경로에는 overflow가 없다.

L8에서는 한 B8 뒤 event가 곧 final word여서 **기존 p251/L8 보장은 유지**된다. L16의 첫 B8 뒤에는 p251 2bit DUE 반례가 있다. 기존 packing 인증을 통과한 exact2+mod63157(2)의 중간 ACC5bit 충분조건은 universal range로 L≤352이며, 더 긴 실제 trace는 좁은 행별 범위로 추가 인증할 수 있다. 이 한계의 전역 최적성은 주장하지 않는다.

새 offline [ACC certifier](modular/acc_update_certificate.py)는 wrap을 포함한 circular signed-digit 오류량을 정확히 열거하고 실제 W/S와 필요 시 기존60개 packing signs를 받는다. 새 runtime decoder/PIM round/lane/replay는 추가하지 않는다. Offline 검사 비용과 짧은 L의 전송/reset/검사/외부 누산 비용은 남는다. 실제 OPT capture는 raw W/X와 별도 후처리 a/b를 제공하며 **UINT8 block S의 근거가 아니므로 실제 trace 인증은0회**다. Native scaling timing·RTL/PPA·BER는 미측정이다.

## 2026-11-15 후속: lane-local 실행 scale-byte의 정확한 인증

[새 증명·반례·재현](modular/scale_byte_certificate.md)은 **한 DATA lane의 한 block 실행 scale만 S→S′로 손상**되고 intended metadata·CHECK precompute는 신뢰하는 별도 조건부 모델이다. Shared scale/control·여러 block 지속 손상은 포함하지 않는다. p63157=137×461은 ΔS=±137에서 blind dot 주기가461이 되며, S119…136에서만 이 차이가 불가능하다. Single scale-bit은 ΔS=±2^k라서 주기가63157이다.

기존 exact2+mod2 packing을 인증한 B8에서 |W|≤62이면 p63157 single scale-bit을, prime65521에서는 |W|≤65이면 arbitrary scale-byte를 모든 INT8 activation에 대해 인증한다. 각각63/66에서 **L8인데도 complete physical range/GCD pruning 후 DATA 후보2개가 남는 DUE 반례**가 있다. 65521은 기존 ACC/output-bit 보장이63157보다 약하므로 전역 우위가 아니다. [Offline certifier](modular/scale_byte_certificate.py)는 실제 W/S의 정확한 reachable-dot bitset을 검사하며 새 runtime/PIM 연산을 추가하지 않는다. 실패는 전체 decoder 정정불가 판정이 아니다.

새 합성 검증184,110 nonmasked faults:184,104 정정/6 의도 DUE/잘못된 DATA0. 독립 구현은840 block 인증 비교와 전체 B8 희소도·크기 경계,3개 full physical DUE 반례를 확인했다. 실제 UINT8 W/S runs0, native scale semantics·BER·PPA는 여전히 미확인이다. 이전 큰 검증은 반복하지 않았다.

## 2026-11-15 후속: 기존 range/GCD로 scale 인증 강화

[새 offline 인증](modular/scale_pruning_certificate.md)은 blind 오류라도 기존 complete physical range/GCD decoder가 반드시 복원하는 구간을 추가 인증한다. Intended-zero 행은 비영 오류가 정상값0을 벗어나므로 모두 복원한다. 일반 행은 fault block과 나머지 block의 범위/GCD를 함께 보거나, 다른59 DATA와 모든 exact CHECK 후보의 이동량이 정상 범위/GCD와 양립할 수 없음을 증명한다. 모든 INT8 activation의 reachable dot와 **모든 실제 S′**를 검사하며 runtime decoder/PIM 연산은 추가하지 않는다.

합성 fixture×modulus×fault-class **13개 조합**이 기존 no-blind NO_CERTIFICATE에서 CERTIFIED로 개선됐다. 실제 trace coverage 수치가 아니다. 새 **DATA0/CHECK0 DUE 반례**는 가능한 DATA 위치가 하나여도 CHECK 후보를 빼면 안 됨을 보인다. 새 인증도 충분조건이며 NO_CERTIFICATE 자체는 DUE 증명이 아니다. [주 검증](modular/scale_pruning_validation_results.json)40,800 faults와 [독립 검토](modular/review/scale_pruning_independent_audit.md)62,228 faults에서 잘못된 DATA0, 의도된 DUE1/8을 보존했다. Offline 비용은 있으며 genuine W/S runs0, native scale semantics·BER·PPA는 계속 OPEN이다.

## 2026-11-15 후속: offline 인증의 activation 상관관계 한계

[작은 합성 trace와 증명](modular/scale_correlation_gap.md): p63157, L8에서 DATA0만 W=`[14,85,0,0,0,0,0,0]`, S=137이면 **모든 INT8 activation과 모든 lane-local scale-byte 치환을 기존 complete physical decoder가 복원**한다. 하지만 기존 offline interval/GCD 인증은 CHECK0 가능성을 남겨 `NO_CERTIFICATE`를 반환한다. Blind 오류의 block dot와 실제 CHECK0 값이 같은 activation에서 나와야 한다는 상관관계를 offline 완화가 잃기 때문이다. 실제 decoder는 이미 받은 CHECK0 값으로 해당 후보를 제거한다.

두 packing sign의 131,072개 유효 activation 조합과 전체 blind event 276개를 확인했다. 33,421,830개 nonmasked byte event는 수학적으로 분류한 수이며 그 전체에 decoder를 실행했다는 뜻이 아니다. 직접 complete decoder 검사는 blind 276개와 추가 control 4,080개, 보존한 DUE 1개다. 독립 구현은 packing/metadata를 재구성하고 별도 64-location 방정식 oracle로 교차 검증했다. [재현 코드](modular/scale_correlation_gap.py), [입력 JSON](modular/scale_correlation_gap_trace.json), [독립 검토](modular/review/scale_correlation_independent_audit.md)에 근거와 정확한 횟수를 구분했다. 이 결과는 fixture별 완전 증명이며 일반 certifier 개선이 아니다. Runtime/PIM 연산 변경, 실제 W/S·BER·PPA 측정은 없다.

## 2026-11-15 후속: 작은 support의 joint-reachability 인증

[새 offline certifier와 증명](modular/scale_joint_certificate.md)은 blind block dot와 경쟁 physical row의 실제 activation 상관관계를 유지한다. 비영 fault-weight support에서는 한 activation을 정수 방정식으로 풀고, 나머지 모든 column·block 기여는 GCD 압축 exact reachable set 또는 안전한 interval/GCD 상위집합으로 포함한다. 다른59 DATA와 모든 exact CHECK limb를 검사하며 modular CHECK는 비영 exact syndrome으로 제외한다. Runtime/PIM 연산은 바뀌지 않는다.

앞선 W=`[14,85,0,…]`, S137 strict-gap fixture는 **두 packing sign 모두 CERTIFIED**로 개선됐다. Sign별512 prefix 검사와6개 합법적인 support 해로 충분하다. 작은 비영 remainder를 더한 경우까지 합성6개 구성이 개선됐으며 실제 trace coverage가 아니다. 기본 unresolved support 한도는3개 비영 weight이고, 자원 한도나 남은 projection은 `NO_CERTIFICATE`로 둔다. 이것은 DUE 판정이 아니다.

반대로 다른 DATA의 W127/S1을 faulty W=0인 같은 block column이나 다음 untouched block에 추가하면 실제 CHECK0 DUE가 다시 생긴다. 새 인증은 그 기여를 빠뜨리지 않고 거부한다. [집중 검증](modular/scale_joint_validation_results.json)28,378 faults에서27,046 정정/1,332 의도 DUE/잘못된 DATA0을 확인했다. [독립 검토](modular/review/scale_joint_independent_audit.md)는 별도 exact support/remainder 계산, full64 oracle, 모든 exact CHECK 역할과 자원 제한을 검증했다. Offline 비용은 있으며 실제 W/S runs0, native semantics·BER·PPA는 OPEN이다.

## 2026-11-15 후속: target/CHECK remainder의 공통 activation 한계

[두 번째 strict-gap 증명](modular/scale_remainder_gap.md): p63157/L16에서 sole DATA0의 첫 B8을 W=`[127,126,0,…]`, S1로, 다음 B8을 W=`[1,0,…]`, S129로 두면 **모든 INT8 activation과 모든 lane-local scale-byte 치환을 기존 complete physical decoder가 복원**한다. 하지만 최신 joint certifier도 두 packing sign에서 `NO_CERTIFICATE / joint_projection_unresolved`를 반환한다. 자원 제한이나 interval fallback 없이 exact remainder를 사용해도 남는 한계다.

Blind S1→138, u461에서 received DATA가 정상 범위에 있으려면 나머지 activation z≤−118이어야 하지만, 경쟁 CHECK0가 유효하려면 z≥120이어야 한다. 각 projection은 가능해도 같은 z에서는 불가능하다. u−461도 반대 방향으로 분리되며 다른 모든 DATA/CHECK 후보와 byte 치환은 증명으로 배제한다. 이는 기존 offline 인증의 충분조건 한계이고 runtime 연산 변경이나 일반 certifier 개선이 아니다.

다음 block S를129→127로만 바꾸면 실제 DATA0/CHECK0 DUE가 생긴다. 이 대조군도 보존했다. [집중 검증](modular/scale_remainder_gap_results.json)은 전체 blind72,704개와 directed6,630개, 의도 DUE2개를 실행해 **79,334 정정 /2 DUE /잘못된 DATA0**을 확인했다. 큰 analytical 분류 수는 decoder 실행 횟수가 아니다. [독립 검토](modular/review/scale_remainder_independent_audit.md)와 재현 코드를 포함하며 실제 W/S·native semantics·BER·PPA는 계속 OPEN이다.

## 2026-11-15 후속: target/rival 공통 remainder 인증

[새 offline certifier와 증명](modular/scale_covalid_certificate.md)은 blind fault support의 **같은 activation 배정**과 target/rival이 공유하는 **같은 remainder activation**을 함께 유지한다. 공유 좌표는 자원 한도 안에서 완전히 열거하고, target-only/rival-only 좌표는 모든 column·block을 포함하는 exact reachable set 또는 안전한 상위집합으로 검사한다. 다른59 DATA와 모든 exact CHECK를 포함하며 modular CHECK는 비영 exact syndrome으로 제외한다. Runtime decoder/PIM 연산은 바뀌지 않는다.

앞선 S129 strict gap은 **두 packing sign 모두 CERTIFIED**로 개선됐다. Sign별512 support-prefix 검사와512 co-validity 검사면 충분하다. 다른 DATA의 작은 remainder를 같은 block·다음 block·세 번째 block에 넣은 경우까지 기본 한도에서 **합성8개 구성**이 개선됐다. 가까운 S127과 큰 rival remainder의 실제 CHECK0 DUE는 계속 거부한다. 기본 공유 좌표 한도1을 넘거나 검사가 끝나지 않으면 `NO_CERTIFICATE`이며 DUE 판정이 아니다.

[집중 검증](modular/scale_covalid_validation_results.json)은 **31,711 faults =31,700 정정 /11 의도 DUE /잘못된 DATA0**, [독립 검토](modular/review/scale_covalid_independent_audit.md)는8,196 full64 cases에서8,176 정정/20 의도 DUE/잘못된 DATA0을 확인했다. 자원 한도와 실제 불확실성을 구분했고 기존 큰 캠페인은 반복하지 않았다. Offline 비용은 남으며 실제 W/S trace runs0, native scale semantics·BER·PPA는 OPEN이다.

## 2026-11-15 후속: 여러 shared remainder의 exact affine-line 압축

[새 offline certifier와 증명](modular/scale_shared_compression_certificate.md)은 target/rival 공통 기여를 **같은 scalar parameter를 쓰는 affine-line들의 exact union**으로 표현한다. Collinear 좌표는 GCD 압축 reachable bitset으로, 다른 방향은 paired-offset DP로 보존한다. 두 행의 validity mask를 같은 bitset에서 교차하며 private 좌표는 exact set 또는 명시적인 안전 range/GCD 상위집합으로 포함한다. 모든 다른 DATA와 physical CHECK 후보를 유지하며 runtime/PIM 연산은 바뀌지 않는다.

이전 기본 한도에서 거부됐던 S129/L24 두-shared 대조군은 두 packing sign 모두 **CERTIFIED**다. Sign별 기존 큰 한도의131,072 paired-assignment 검사 대신 **512 line 검사 +510 paired-offset DP transition**을 수행한다. 이는 서로 다른 연산 단위의 횟수이며 측정된 실행시간/PPA 향상 주장이 아니다. 같은 방향을 늘린 L24…144의 **합성12구성**, 최대17 shared 좌표도 기본 한도에서 인증한다. 실제 model coverage는 아니다.

[집중 검증](modular/scale_shared_compression_validation_results.json)은 **28,682 full64 events =28,674 정정/8 의도 DUE/잘못된 DATA0**, [독립 검토](modular/review/scale_shared_compression_independent_audit.md)는162 physical events에서144 정정/18 의도 DUE/잘못된 DATA0이다. Exact paired-set·signed mask·private-set holes·모든 CHECK 역할·한도 경계를 검증했다. 공유 압축의 미완료나 기존 fault-support 한도 초과는 계속 `NO_CERTIFICATE`이며 DUE 증명이 아니다. 실제 W/S runs0, native semantics·BER·PPA는 OPEN이고 이전 큰 캠페인은 재실행하지 않았다.

## 추가 decoder 계산을 허용할 때의 exact 4-lane 후보

각 row의 scale이 검사 구간 내 상수이면 t_i=Σ_j W_ij x_j, y_i=S_i t_i다. Row마다 S_i가 달라도 된다. Unscaled R=CW를 기존 계수로 만들면 절댓값 합 214/220과 기존 two-signed-INT8 packing이 유지되어 네 checksum lanes로 충분하다.

각 받은 physical output을 신뢰할 수 있는 nonzero scale로 정규화한다. 하나의 arbitrary output corruption은 최대 하나의 normalized output만 바꾼다. 기존 exact SEC 후 S_i를 다시 적용하면 원래 data가 복구된다. **Quotient가 그대로이고 remainder만 바뀐 오류도 제거해야 하므로 zero syndrome만 보고 raw word를 반환하면 안 된다.** Checksum fault는 data를 그대로 보존한다. S_i=0 row는 checksum 전처리에서도 기여를 0으로 만들고 최종 0을 반환한다. Checksum scales는 알려진 nonzero 값이어야 한다.

필수 가정은 lossless integer scaling, rounding/saturation/unaccounted overflow 없음, 신뢰할 수 있는 metadata/decoder, 최대 하나의 physical output fault다. Scale 경계에 맞춰 검사해야 한다. Signed W8A8와 raw S<=255에서 zero-initialized L<=512는 보수적으로 ACC32 overflow가 없다. Fractional/rounded scale에는 별도 증명이 필요하다.

### Divider-free 후보

S=2^v u, u odd로 분해하여 inverse를 ROM에 두고

\[
\hat t=\operatorname{signed}_w[((\hat y\mathbin{\mathrm{ashr}}v)u^{-1})\bmod2^w]
\]

를 사용한다. w=32-v이면 정상값을 정확히 복원하고 quotient-preserving fault는 low v bits에만 남는다. 이 bits를 지우고 정정된 row만 scale로 복원할 수 있다. 정상값 범위가 증명되면 w=19..25(L=8..512)로 좁힐 수 있지만, high-bit 오류도 사라지므로 모든 row의 복원/비교가 필요하다. 일반 divider는 피하지만 inverse multiply·ROM·shift·복원 연산을 추가한다. PPA 우위는 미검증이다. 이 modulo는 작은 소수 checksum의 오류량 절삭과 다르다.

### 긴 L을 위한 factor/GCD 확장

S_i,b=g_i H_b v_i,b로 정확히 분해한다. Data를 row factor g_i로 정규화하고, R=C(vW)를 encode하며, checksum native block scale로 H_b를 적용한다. H_b가 변하면 aggregate checksum을 하나의 H로 나누면 안 된다. 모든 R 원소가 **[-32896,32639]**에 들어가는지 offline 인증한다. Separable S_i,b=g_i H_b이면 v=1이다. 검증된 18-row residual-growth 예와 계수 배치는 `exact/gcd_normalization_proof.md`에 있다. Row-first GCD는 전역 최적이 아니므로 H 후보·row factors·계수 배치를 함께 탐색한다.

## 완료된 검증과 한계

- Main validation: 49 fixtures, L=8..512, **2,078,758 physical-output fault cases**, 세 decoder로 **6,236,274 evaluations**, PASS.
- 독립 normalization **47,360 cases**, GCD/계수 배치 **21,221 cases**, PASS.
- Full-width inverse: 정상 역변환 **34,935**, arbitrary-word identity **1,045,755**, quotient-preserving repair **140,288**, PASS.

이는 유한 arithmetic validation이며 모든 INT32 word 전수검사나 실제 모델 Monte Carlo가 아니다. 일반 정리는 normalization과 exact SEC의 합성 증명에서 나온다. 재현 코드는 `scale/`, `pruning/`, `exact/`, `modular/`, 결과는 `scale/scale_normalized_validation.json`에 있다. RTL/PPA·command timing·실제 scale traces는 미완료다.

## 시간별 연구 우선순위와 GitHub 기록

1. **No-extra-compute 경로:** 4-lane modulo/L/계수와 sound candidate pruning을 개선하고 실제 fault 모델의 미해결 오류를 정량화한다. 정정 불가능한 반례를 보존한다.
2. **실제 LP semantics:** 최신 허가된 자료에서 UINT8/UINT16의 수치 의미, scale block 경계, scaling 위치, rounding/saturation, checksum scale 설정, capture/reset을 확인한다. 옛 PROPOSED/TBD 초안을 확정 스펙으로 쓰지 않는다.
3. **Scheduling/PPA:** L별 transfer/reset/check/외부 누산 비용과 overlap을 평가한다. Normalization 후보는 divider/full-width inverse/narrow inverse를 같은 조건으로 측정하고 추가 계산 제약과 비교한다.
4. **실제 W/X/S:** block-scale traces로 range, scale=239 사례, 인증 가능한 L, factorization/packing 성공률을 측정한다. 기존 OPT W/X만으로 S 분포를 추정하지 않는다.

매 실행 원격 최신 상태를 읽고 한 가지 미해결 문제를 진전시킨다. 가정·수행 내용·재현 명령·결과/반례·다음 과제를 간결하게 기록하고, 검증한 연구 코드와 문서를 commit/push한다. 진행 업로드 승인은 반복 요청하지 않는다. 원본 비공개 spec/PDF는 재배포하지 않는다. 실제 수행하지 않은 실험, 모델 실행, 성능 또는 전역 최적성을 주장하지 않는다.

## 파일 안내

이 문서가 후속 연구의 제약과 우선순위를 정한다. `README_KO.md`와 개별 증명 문서는 앞선 탐색 결과이며, normalization을 우선하는 표현은 추가 decoder 계산을 허용하는 조건에서만 유효하다.

- `README_KO.md`: 앞선 exact-normalization 연구 상세.
- `scale/`, `exact/`, `modular/`, `pruning/`: 증명, 대안 분석, 재현 검증.
- `frontier/`: L별 range/pruning 수치.
- `PROGRESS.md`: 후속 연구 진행 기록. 매 실행 최신 상태를 읽고 이어서 작성한다.

