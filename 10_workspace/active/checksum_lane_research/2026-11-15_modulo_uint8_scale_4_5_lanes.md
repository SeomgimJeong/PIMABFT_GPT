# Modulo 체크섬과 UINT8 scale을 반영한 4~5 CHECK lane 연구

기록일은 2026-11-15 Asia/Seoul이다.
이 문서는 「Modulo 체크섬과 MAC lane 설명」 대화에서 설명·연구한 내용과, 그 과정에서 읽은 「체크섬 분할 가능성」의 관련 논의를 정리한다.
사용자는 scale에 대해 “현재는 UINT8 정수 곱 모델로 연구”라고 확인했다.
계수 최적화, 정정 로직, 독립 부분합 checkpoint 길이 L을 사용하여 물리 CHECK lane을 4~5개로 제한하는 것이 연구 목표다.

정수 산술 증명과 아래 Python 참조 검증을 완료했다.
구성들은 PROPOSED이며 실제 하드웨어 채택은 OPEN이다.
새 RTL·PPA·실제 모델 fault campaign의 상태는 NOT_STARTED이다.
본문의 참조 코드 검증은 정상 인코딩·검사·scale 정보 아래 단일 DATA 출력 또는 단일 CHECK 출력 손상을 대상으로 한다.
여러 DATA 출력 손상, 공유 activation 손상, 정정기 손상, decoder가 참조하는 scale 정보 손상은 별도 fault model이다.

**논의의 진행과 전제**

| 논의 | 확인한 내용 |
|---|---|
| R, 오류량, 정정 범위의 혼동 | 입력 CHECK 가중치 R, MAC 출력, 오류량 e, 신드롬, 위치 판별을 각각 정의했다 |
| 좁은 MAC으로 CHECK를 계산하는 방법 | signed INT8 분할과 modulo 대표값을 설명했다 |
| 기존 60+4 | scale을 접어 넣기 전 max-8 R은 두 signed INT8 조각에 정확히 표현된다 |
| UINT8 scale 반영 | U=SW로 두 CHECK에 scale을 모두 접으면 기존 max-8에서 3+3 CHECK lane이 필요하다 |
| 4~5-lane 대안 | exact3+mod1, exact3+mod2, 두 modulus 2+2를 비교했다 |
| L과 관측값 사용 | 정상 범위·scale 배수 관계를 사용한 후보 제거를 검토했다 |
| Scale 분리 | 일정한 scale 구간에서 관측 출력의 몫·나머지에 기존 exact SEC를 적용하는 4-lane 구성을 증명했다 |
| 계수 최적화 | 절댓값 합 208/206인 쌍 구성 및 206/206인 일반 구성을 확인했다 |

**R의 폭과 오류량의 크기**

| 기호 | 의미 |
|---|---|
| W_ij | DATA lane i, 내적 항 j의 signed INT8 weight |
| x_j | signed INT8 activation |
| S_ij | 0~255의 정수 scale |
| U_ij=S_ij W_ij | scale을 포함한 유효 정수 weight |
| R_kj | CHECK k의 MAC에 넣기 전 생성하는 가중치 |
| y_i, yhat_i | 정상 출력, 관측한 signed ACC32 출력 |
| e=yhat_i-y_i | signed 정수 오류량 |
| L | 독립적으로 계산·검증하는 부분합의 항 수 |

원래 정수 checksum weight는 R_kj=Σ_i c_ki W_ij이고, scale을 접어 넣으면 R_kj=Σ_i c_ki U_ij이다.
R의 각 원소를 물리 MAC에 넣을 때 입력 폭을 만족해야 한다.
각 MAC의 ACC32 출력과 재구성된 논리 CHECK 출력에는 별도의 폭이 필요하다.

Signed INT8 두 조각의 radix-256 표현은

$$
R=R_{\rm lo}+256R_{\rm hi},\qquad R_{\rm lo},R_{\rm hi}\in[-128,127]
$$

이며 정확히 표현하는 연속 정수 범위는 [-32896,32639]다.
세 조각의 범위는 [-8421504,8355711]이다.
두 signed INT8 조각의 범위는 일반적인 signed INT16 범위와 양 끝이 다르므로 실제 대표값을 검사해야 한다.
예를 들어 28050=-110+256·110이며, 두 MAC 출력도 같은 shift/add로 합쳐 원래 CHECK를 정확히 얻는다.
폭을 먼저 확장한 뒤 shift/add한다.

기존 max-8의 CHECK weight 범위는

$$
R_0\in[-27392,27178],\qquad R_1\in[-28050,28050].
$$

UINT8 scale 전체 범위를 접으면

$$
R_0\in[-6984960,6930390],\qquad R_1\in[-7152750,7152750]
$$

로 커지며 각각 세 조각에 들어간다.
각 R_kj는 DATA 방향 i로 합친다.
L은 내적 방향 j의 길이이므로, 같은 원소의 R_kj 폭을 직접 줄이는 효과는 없다.

**Modulo가 MAC을 통과하는 이유**

R_j=r_j+p t_j인 작은 대표값 r_j를 저장하면

$$
\sum_j R_jx_j-\sum_j r_jx_j=p\sum_j t_jx_j.
$$

따라서 정상 DATA의 가중합과 작은 weight를 사용한 CHECK MAC 출력은 modulo p에서 같다.
DATA MAC은 원래 DATA 출력을 계산하고, decoder가 DATA 가중합과 CHECK의 차이를 modulo p로 비교한다.
이 논의는 정확한 정수 곱셈·덧셈과 충분한 누산 폭을 가정한다.

예를 들어 W=(80,90), x=3, CHECK 계수=(1,2)이면 DATA 출력은 (240,270), R=260이다.
p=11일 때 r=-4를 저장하면 CHECK 출력은 -12이고 240+2·270-(-12)=792=72·11이다.
둘째 DATA 출력에 e가 발생하면 신드롬은 2e mod11이다.
계수 (1,1)인 CHECK를 추가하면 신드롬 쌍은 (e mod11,2e mod11)이 된다.
같은 위치의 e=3,14,-8은 모두 (3,6)을 내며, e=11은 (0,0)을 낸다.
가능한 오류량이 [-5,5]임을 알고 위치가 구분되면 e=3을 유일하게 선택한다.

같은 p를 쓰는 단순 복원에서 [-B,B]의 모든 정수 오류량을 나머지로 구분하려면 2B<p가 필요하다.
계수 구성이 오류 위치도 구분해야 한다.
출력 한 비트의 반전도 e=±2^b를 만들 수 있으므로 비트 개수 제한과 정수 오류량 범위는 서로 다른 fault model이다.

**이전 두-modulus 2+2 후보**

관련 대화에서 검토한 후보는 p0=65449, p1=65479, c_i=(1,7^i mod p1), i=0,...,59이다.
단일 DATA 오류의 신드롬은

$$
(s_0,s_1)=(e\bmod p_0,\;7^i e\bmod p_1).
$$

같은 위치에서 오류량이 충돌하는 주기는 p0·p1=4285535071이다.
서로 다른 위치의 충돌도 포함하면 신드롬 기준으로 모든 정수 |e|≤32897을 구분한다.
경계 반례는 위치 0의 e=32898과 위치 15의 e=-32551이며 둘 다 (32898,32898)을 낸다.
앞선 설명 작업에서는 이 범위의 무오류 상태 포함 3947641개 신드롬을 직접 생성하여 중복이 없음을 확인했다.
이 기록의 세 Python 파일은 아래 scale·exact/modulo 후보를 재현하며, 두-modulus 열거는 앞선 대화의 별도 계산 기록이다.

앞선 작업에서 32비트 안의 최대 3개 signed powers로 만드는 서로 다른 오류량 34524개와 60개 위치, 총 2071440개 조합에도 충돌이 없음을 확인했다.
임의 작은 정수 오류도 같은 decoder 후보 집합에 넣으면 다른 한계가 생긴다.
예를 들어 위치 50의 e=-1761과 위치 0의 e=-2096129가 같은 신드롬을 만든다.
후자는 -2^21+2^10-1인 3비트 형태다.
동일한 decoder에서 이 3비트 오류 집합과 연속 정수 오류를 함께 허용하는 대화상 검증 범위는 |e|≤1760이었다.

관측한 DATA word, 정상 출력 범위, 허용한 비트 반전 수로 후보를 추가 제거할 수 있다.
그 추가 제약으로도 둘 이상의 정상 출력 후보가 남으면 DUE로 처리한다.
오류량 전체를 알고 있는 아래 exact 합 구성은 크기 후보의 modulo 충돌을 제거한다.

**4-lane scale 분리 구성**

한 checkpoint에서 S_i가 lane별 상수이고 S_i>0이면

$$
y_i=S_i u_i,\qquad u_i=\sum_j W_{ij}x_j.
$$

CHECK에는 unscaled W로 생성한 기존 max-8 R_0,R_1을 각각 두 signed INT8 조각으로 넣는다.
CHECK scale을 1로 적용하면

$$
z_0=\sum_i a_i u_i,\qquad z_1=\sum_i b_i u_i
$$

를 얻는다.
DATA는 scaled 결과 y_i를 출력한다.
Decoder는 정확한 정수 나눗셈으로

$$
q_i=\lfloor\hat y_i/S_i\rfloor,\qquad r_i=\hat y_i-S_iq_i,\quad 0\le r_i<S_i
$$

를 계산한다.
음수에 대해서도 floor quotient와 비음수 remainder를 일관되게 사용한다.

단일 DATA 오류 위치 i에서 d=q_i-u_i라 두면

$$
e=S_id+r_i,\qquad
s_0=\sum_j a_jq_j-z_0=a_id,\qquad
s_1=\sum_j b_jq_j-z_1=b_id.
$$

기존 max-8 DATA 열은 서로 다른 기울기를 가지며 두 계수가 모두 0이 아니다.
d≠0이면 기존 exact SEC로 i,d를 찾아 y_i=S_i(q_i-d)로 복원한다.
d=0이고 r_i≠0이면 나머지가 발생한 위치에서 y_i=S_iq_i로 복원한다.
d=r_i=0이면 e=0이다.
이 증명은 모든 signed INT32 정상값·손상값의 차이 |e|≤2^32-1에 적용된다.

S_i=0인 lane은 정상 출력 0으로 직접 검사한다.
이 lane의 W 기여를 CHECK 생성에서 제외하고 정규화 DATA를 0으로 둔다.
단일 physical CHECK limb가 손상되면 DATA의 quotient와 remainder는 정상이며 신드롬은 한 축에만 나타난다.
DATA 오류와 구별하여 DATA를 보존할 수 있다.
CHECK limb 자체의 원래 bit pattern 복원과 DATA 보존은 별개의 출력 요구다.

구현 시 DATA 60개의 quotient/remainder 계산과 복원 위치의 scale 곱 비용이 추가된다.
공유 divider 또는 미리 계산한 정수 reciprocal과 정확한 보정을 검토할 수 있다.
추가 checksum MAC pass나 activation replay가 없더라도 decoder의 산술·처리 시간은 증가한다.
“추가 계산 제외”가 decoder 나눗셈까지 제한하는 조건이라면 아래 exact3+mod1을 해당 조건의 비교 대상으로 사용한다.

**L의 정확한 조건과 공통 인수 일반화**

정상 scaled 항의 최대 양수는 255·128·128=4177920이다.
따라서 독립 ACC32 부분합에서 L≤514이면 모든 signed INT8 W,x와 UINT8 S에 대해 정상 overflow를 피한다.
정렬된 실용 선택은 L≤512이며, 동시에 모든 DATA lane의 scale 변경 경계에서 구간을 나눈다.
Scale block 경계가 다르면 경계들의 합집합을 사용한다.

각 구간을 reset한 ACC에서 독립 계산하거나 이미 검증한 baseline으로 정확히 차분해야 한다.
여러 scale 구간의 누적 출력에 현재 scale 하나를 나누면 y_i=S_i u_i라는 조건이 성립하지 않는다.
정정된 scaled 부분합의 전체 합산에는 전체 출력에 충분한 폭을 사용한다.
4096항의 공통 최악 양수 17112760320은 signed ACC32 범위를 넘는다.
L=32라면 4096항당 128번 검사하므로 checkpoint 반환·검사·외부 합산 비용을 포함한다.

구간 안의 scale이 바뀌어도 모든 U_ij를 나누는 공통 양의 정수 g_i가 있으면

$$
H_{ij}=U_{ij}/g_i,\qquad y_i=g_i\sum_j H_{ij}x_j
$$

로 일반화할 수 있다.
g_i=gcd_j|U_ij| 또는 보수적으로 gcd_j S_ij를 선택하고 R_kj=Σ_i c_ki H_ij의 실제 범위가 [-32896,32639]에 드는지 사전에 인증한다.
그러면 g_i로 quotient/remainder를 계산하여 같은 정정 증명을 적용한다.
모든 U_ij가 0인 row는 정상 출력 0으로 처리한다.
이 일반화의 실제 모델 packing 성공률과 checkpoint 선택은 OPEN이다.

**4-lane exact3 + mod1 구성**

Scale을 U=SW에 접고 첫 CHECK 계수를 모두 1로 두면 60 DATA에서

$$
R_{0,j}=\sum_iU_{ij}\in[-1958400,1943100]
$$

이다.
Signed INT8 세 조각으로 정확하게 계산한다.
둘째 CHECK는 b_i=i+1, i=0,...,59로 두고

$$
R_{1,j}=\operatorname{bal}_{p}\left(\sum_i b_iU_{ij}\right)
$$

를 한 signed INT8에 저장한다.
p=251이면 [-125,125], p=239이면 [-119,119]를 사용한다.
단일 DATA 오류에서는

$$
s_0=e,\qquad s_1=b_i e\bmod p.
$$

p∤e이면 서로 다른 위치가 모두 구분된다.
p|e여도 exact s0로 오류 자체는 검출한다.
이 경우 위치 후보를 정상 범위·배수 관계 등으로 걸러 하나만 남는지 확인한다.

한 INT8 대표값은 최대 256개의 residue를 담는다.
고정 오류 e에서 위치 residue의 가능한 수는 m/gcd(e,m)이다.
DATA 60개와 exact CHECK 오류의 영 위치 신드롬을 구분하려면 최소 61개가 필요하다.
연속 계수 1,...,60은 이 조건을 달성한다.
m=2,...,256의 255개 modulus와 총 32895개 residue를 전수 검사했다.
균등 residue에서 모든 60 위치를 구분하는 비율은 m=251의 250/251이 이 설계군에서 최대다.

Bit-flip 우선 조건에서는 p=239가 유리하다.
p=251에는 2^25+1이 배수인 두 비트 반전이 존재한다.
p=239에서는 d=1,...,31에 대해 2^d≠±1 mod239이므로 한 32비트 word의 임의 두 비트 반전을 구별한다.

정상 부분합의 공통 보수 구간은

$$
I_L=[-4145280L,\;4177920L],\qquad D_L=8323200L
$$

이다.
단일 DATA 오류에서 관측값 하나가 인증된 구간을 벗어나면 그 위치를 찾는다.
특히 |e|>D_L이면 원래 값과 손상값이 둘 다 구간 안에 있을 수 없으므로 p|e도 정정한다.
실제 W,S로 계산한 lane별 구간은 공통 최악 범위보다 더 좁을 수 있다.
구간 내 scale이 일정하면 정상 출력은 S_i의 배수이며 후보 검사에 이 조건도 포함할 수 있다.
두 DATA 위치 i,j가 배수 오류 후보로 함께 남으려면 lcm(p,S_i,S_j)|e라는 필요조건을 만족해야 한다.

CHECK 오류도 포함할 때 s0≠0,s1=0이고 DATA가 모두 정상 범위·격자 안에 있으면 exact CHECK 단독 오류 후보가 남는다.
이 후보를 보존하여 DUE로 처리하면 CHECK 오류로 DATA를 오정정하는 일을 피할 수 있다.
아래 코드의 합성 fault 검증에도 이 분기를 포함했다.

손상 출력이 원래 값 이외의 INT32 값 중 균등하게 선택되는 특정 fault model에서 미정정 확률 상한은

$$
P_{\rm unresolved}\le \frac{\lfloor D_L/p\rfloor}{2^{32}-1}
$$

이다.
실제 연산 오류나 bit-flip 분포에 적용할 때는 해당 분포를 따로 평가한다.

| L | mod239 정정률 하한 | mod251 정정률 하한 |
|---:|---:|---:|
| 512 | 99.58485% | 99.60470% |
| 128 | 99.89621% | 99.90118% |
| 64 | 99.94811% | 99.95059% |
| 32 | 99.97405% | 99.97529% |
| 16 | 99.98703% | 99.98765% |

**5-lane exact3 + mod63157 두 조각**

총 64개 lane에서 DATA 59개를 사용한다.
정확한 합 CHECK의 범위는 [-1925760,1910715]이며 세 조각에 들어간다.
Modular CHECK에는 p=63157=137·461과

$$
b_i\in\{+1,-1,\ldots,+29,-29,+30\}
$$

를 사용한다.
CHECK 대표값 [-31578,31578]은 signed INT8 두 조각에 들어간다.
각 b_i와 모든 차이 b_i-b_j가 p와 서로소이므로, p∤e이면 s0=e와 s1=b_i e modp로 위치와 오류량을 유일하게 찾는다.
계수 차이가 unit이므로 e 자체가 p와 서로소일 필요까지 요구하지 않는다.

0<e≤2^32-1인 p의 배수 68004개를 모두 조사했다.
최소 signed-binary weight는 6이며 다음 값이 실제 반례다.

$$
189471=3\cdot63157=2^{18}-2^{16}-2^{13}+2^{10}+2^5-1.
$$

따라서 한 ACC32 word의 임의 5비트 반전은 p의 배수가 될 수 없고 모두 정정된다.
Minimum-weight NAF의 성질을 사용했으며, 발견한 최소 weight witness가 bit 0~31 안에 있는지도 확인했다.
모든 p=2,...,65536에 대해 6개 이하의 signed powers로 표현되는 배수가 존재했다.
그러므로 정상값의 추가 제약이 없는 exact-error CHECK + 한 16-bit modulus 위치 CHECK 설계군에서는 임의 6비트 정정을 보장할 수 없다.
이 상한의 적용 범위는 해당 설계군이며 scale 분리와 추가 정상값 제약에는 별도 분석이 필요하다.

| 위치 modulus | 배수의 최소 signed-binary weight | 한 word의 보장 bit flips |
|---|---:|---:|
| 63157 | 6 | 5 |
| 241·251=60491 | 5 | 4 |
| 239·251=59989 | 5 | 4 |
| 65449 | 5 | 4 |
| 65479 | 4 | 3 |
| 65521 | 3 | 2 |

세 physical ACC32 CHECK limb의 임의 손상값까지 정확히 재구성하는 산술에는 signed49면 충분하다.
CHECK 오류를 포함할 때 s0≠0,s1=0은 exact CHECK 오류와 DATA의 p-배수 오류를 함께 고려한다.
DATA에 대한 보장과 checksum word의 복원 요구는 따로 명시한다.

관련 대화의 추가 checksum replay 후보는 모호할 때 다른 modulus CHECK를 한 번 더 계산하는 방식이었다.
사용자의 “추가 계산은 빼고”라는 방향에 따라 이 기록의 주 비교에서는 단일 보호 pass와 checkpoint·decoder 계산을 사용한다.
Replay 후보의 조건부 임의 오류 복원은 추가 activation pass와 별도 저장 CHECK를 요구한다.

**계수 최적화와 구현 비용**

| 구성 | Σabs(a_i) | Σabs(b_i) | 최대 계수 | R0 범위 | R1 범위 |
|---|---:|---:|---:|---|---|
| 기존 max-8 | 214 | 220 | 8 | [-27392,27178] | [-28050,28050] |
| 부호 쌍 유지 개선안 | 208 | 206 | 8 | [-26624,26416] | [-26265,26265] |
| 부호 쌍 제약을 푼 개선안 | 206 | 206 | 9 | [-26368,26162] | [-26263,26267] |

서로소인 양의 정수쌍 a+b≤9는 27개이며, 각각 (a,+b),(a,-b)로 확장하면 54개 방향이다.
이 54개 방향의 좌표 절댓값 총합은 352이다.
다음 6개 방향은 각각 최소 비용 10이므로 60개 방향의 총합은 최소 412다.
따라서 max(Σ|a_i|,Σ|b_i|)≥206이다.
a+b=10인 8개 방향에서 (3,7),(7,-3)을 제외한 6개를 추가하면 206/206을 달성한다.
증명의 설계군은 두 성분이 모두 nonzero인 서로 다른 정수 방향의 60 DATA 열이다.

부호 쌍을 유지하려면 위 27개 양의 쌍에 (3,7),(7,3),(6,5)를 추가하여 208/206을 얻는다.
이 쌍 구조에서 양쪽 절댓값 합을 모두 206 이하로 만들려면 anchor 합이 103/103이어야 한다.
최소 총비용의 마지막 세 anchor 첫 좌표를 {1,3,7,9}에서 고르면 필요한 합 15를 만들 수 없으므로 이 쌍 구조의 최소 max는 208이다.

개선안은 CHECK 폭 여유를 늘린다.
기존 shift-only 오류량 복원에는 (3,7)처럼 양쪽이 모두 2의 거듭제곱이 아닌 계수를 처리하는 Bézout shift/add 등의 변경이 필요하다.
기존 max-8 계수로도 scale 분리 4-lane 증명은 이미 성립한다.

**검증 결과와 적용 범위**

게시 준비 과정에서 세 스크립트를 재실행했고 모두 통과했다.
실행 명령·Python 버전·코드 SHA-256은 manifest, 전체 결과는 JSON에 보존한다.

| 검증 | 결과 |
|---|---|
| Scale 분리, 합성 W·x·S 정수 MAC 20개 block | 정상 20개 통과 |
| DATA 대체·bit-flip·경계·scale 나눗셈 사례 | 87093건 통과 |
| 단일 physical CHECK 출력 손상 | 400건에서 DATA 보존 |
| 기존 DATA 60열 + CHECK 2열의 독립성 | 모든 1891쌍 determinant nonzero |
| Scale 분리 signed INT8 두 조각 | 56101개 정수 표현 검사 통과 |
| 1-byte modulus | 255개 modulus, 32895개 residue 확인 |
| exact3+mod1 후보 검사 | DATA 6000, CHECK0 6000, CHECK1 6000건, 오정정 0 |
| 위 합성 사례의 처리 | 안전 반환·정정 8992, DUE 9008 |
| p63157 배수 | 68004개, 최소 signed-binary weight 6 |
| 16-bit 이하 modulus의 6비트 witness | 65535개 modulus 모두 확인 |

Modular decoder DATA 사례 절반에 p-배수 오류를 의도적으로 주입했다.
따라서 이 사례의 DUE 비율은 실제 오류율 추정치로 사용하지 않는다.
Single-DATA 임의 정수 오류 전체 보장은 대수 증명으로 확보하고, 유한 Python 사례는 구현 및 경계 처리를 확인한다.

**후속 판단에 필요한 항목**

| 항목 | 상태와 의미 |
|---|---|
| 현재 수학 모델 | 사용자가 UINT8 정확한 정수 곱 모델을 확인 |
| Scale block 길이 및 정렬 | OPEN, scale 분리 checkpoint 비용 결정 |
| CHECK unity scale | OPEN, CHECK 경로의 실제 명령·인터페이스 확인 |
| 중간 부분합 reset·반환·외부 합산 | OPEN, L 축소 비용과 산술 의미 확인 |
| Quotient/remainder 정규화 회로 | PROPOSED, 처리량·면적·지연 평가 필요 |
| 실제 W,S의 공통 인수·CHECK packing | OPEN, 더 긴 L 인증 가능성 평가 |
| 계수 개선안 채택 | OPEN, 기존 shift decoder와 비용 비교 |
| 새 RTL/PPA 및 실제 모델 fault campaign | NOT_STARTED |

현재 논의의 추천 후보는 기존 max-8 계수와 scale 경계 checkpoint, quotient/remainder 정규화를 결합한 4-lane 구성이다.
Decoder 나눗셈이 제한되면 exact3+mod239/251에 인증된 정상 범위를 결합하는 4-lane 구성을 비교한다.
Scale 변화가 잦거나 5-bit 보장을 직접 유지하려면 exact3+mod63157 두 조각 구성을 비교한다.

**근거와 관련 기록**

- 입력 checksum의 residue arithmetic과 선형 연산 보존은 Huang와 Abraham의 ABFT 원문에서 확인했다. [Algorithm-Based Fault Tolerance for Matrix Operations](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2019/algo_hpc/articles-2019/abft.pdf)
- Bounded integer error와 modulus, Hamming-metric 복원의 관계는 Roth의 §V와 연결된다. [Fault-Tolerant Dot-Product Engines](https://ronny.cswp.cs.technion.ac.il/wp-content/uploads/sites/54/2018/11/dpe.pdf)
- Signed INT8 centered residue 및 mod239의 bit-error 검출 분석을 참고했다. 이 문서의 exact-error CHECK를 결합한 위치 정정은 별도의 도출이다. [TR-ABFT](https://www.mdpi.com/2079-9292/15/12/2715)
- AN-code 상수 63157의 문헌상 거리와 구현상 정수 해석 조건을 확인했다. [Hoffmann et al., Experiences with Software-based Soft-Error Mitigation Using AN-Codes](https://sys-sideshow.cs.tu-dortmund.de/publications/hoffmann_16_sqj.pdf)
- Signed binary NAF가 최소 weight 표현이라는 성질을 사용했다. [Grabner and Heuberger, On the Number of Optimal Base 2 Representations of Integers](https://www.math.tugraz.at/~cheub/publications/countminimal.pdf)
- 기존 coefficient·정수 정정기를 기준으로 폭과 방향을 비교했다. [SEC60 계수](../../../source_code/pim_sec60_mc_buffer_rtl/coefficients.json), [정정기](../../../source_code/pim_sec60_mc_buffer_rtl/rtl/sec60_mc_corrector.sv)
- 관련 대화의 두-modulus 및 exact3+mod2 연구 결과를 읽고 재검토했다. [체크섬 분할 가능성](https://chatgpt.com/c/6af86a26-cae4-83ee-8422-fed894b3ff85)

이 기록의 scale 분리 증명, 계수 비용 최적화, 범위 기반 후보 검사는 본 대화에서 도출한 결과다.
문헌의 원래 주장과 본문에서 추가한 가정·구성을 각각의 설명에 명시했다.
