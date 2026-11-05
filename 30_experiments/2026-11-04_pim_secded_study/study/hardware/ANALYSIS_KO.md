# PIM SECDED 정정 회로·폭·서비스 모델 검토

검토일: 2026-11-04. 이 파일은 정확 정수 소프트웨어 검증과 회로 구조의 분석 비용이다. 초기 환경에는 system yosys/iverilog/verilator가 없어 아래 결과는 분석 모델로 작성했다. 이후 격리 설치한 YoWASP-Yosys로 실제 generic RTL 합성·고정 입력 SAT 검증을 추가했으며, 그 결과는 [RTL_SYNTHESIS_KO.md](RTL_SYNTHESIS_KO.md)와 별도 receipt를 따른다. 달성 MHz·PDK 면적은 측정하지 않았다.

재현: `python3 hardware/decoder_cost.py --candidates coefficients/candidates.json --out hardware` (작업 디렉터리는 `pim_abft_study`). `decoder_cost.json`/`.csv`에 전 후보와 L별 폭을 기록한다.

## 1. 주 정정 회로는 general divider가 필요하지 않다

SECDED는 정수 출력 심볼 단위다. DATA g개와 CHECK3개에 대해 `H=[K|-I3]`, K의 첫 행을 모두1로 선택한다. 나머지 두 행을 a_i,b_i라고 하면 syndrome은

`s0=Σd_i-c0`, `s1=Σa_i d_i-c1`, `s2=Σb_i d_i-c2`다.

정상 tuple은 syndrome0이다. DATA i에 단일 오류 e가 있으면 `(s0,s1,s2)=(e,a_i e,b_i e)`다. 따라서 회로는 다음만 수행하면 된다.

1. syndrome0이면 PASS.
2. syndrome의 성분 하나만 nonzero이면 해당 CHECK 심볼 오류로 분류한다. CHECKa에 sa를 더하면 복원된다.
3. 나머지에서 s0=0이면 DUE.
4. s0≠0이면 i를 탐색하며 `a_i*s0==s1 && b_i*s0==s2`를 검사한다.
5. 유일하게 일치하는 DATA i에서 s0를 빼고, 모든 식·표현 범위를 확인한 뒤 원자적으로 commit한다. 일치하지 않거나 표현 불가이면 전체 raw tuple을 유지하고 DUE를 낸다.

`s1/s0` 나눗셈, 가변 정수 나눗셈 또는 general two-error solver는 필요하지 않다. DATA 후보는 g개이며 CHECK3개는 axis classifier로 분리할 수 있다. 단, const multiply 또는 선택 계수 multiply, sign extension, 비교 폭과 범위 검사는 실제 비용이다.

## 2. SECDED의 정확한 보장 조건

H의 임의3열이 유리수 위에서 독립이면 모든 미지 단일 DATA/CHECK 심볼 오류를 유일하게 정정하고, 모든 두 심볼 오류를 검출·거부한다. 두 오류 syndrome이0이면 두 열이 종속이고, 단일 오류 syndrome처럼 보이면 최대3열이 종속이므로 모순이다. 이 증명에는 CHECK 오류도 포함된다.

세 개 이상 오류는 오정정할 수 있다. 임의의 큰 오류 개수에 대한 안전 거부를 SECDED라고 주장하지 않는다. syndrome/비교 계산을 고정 폭으로 wrap하면 위 정확 정수 증명을 적용할 수 없다. correction candidate fit 실패에서 DATA 일부만 바꾸거나 CHECK를 정답으로 다시 생성하지 않는다.

한 영구 물리 lane이 그룹 안의 두 출력 역할을 시간 분할해 맡았다면 단일 lane 오류도 두 심볼 오류가 된다. 이 경우 SECDED는 검출·거부만 보장한다. 따라서 회로의 심볼 SECDED 보장과 mapping의 lane당 그룹 내 역할 하나 보장은 별도 gate다.

## 3. g가 바꾸는 실제 회로 비용

| 구현 | 정상 syndrome 경로 | alarm 위치 탐색 | 핵심 tradeoff |
|---|---|---|---|
| 전체 병렬 | 3개 가중합 트리, CHECK 차감, zero 검사 | g개 후보의 두 상수 곱/비교 병렬 | 높은 처리율, 가중합·비교·mux·배선 비용이 g에 따라 증가 |
| 후보 직렬 | 정상 경로는 별도 선택 | 계수 ROM+공유 multiply2개+비교2개로 한 후보씩 | 회로 공유 가능, 최악 g후보 및 DUE fullscan 점유 |
| 극소 add/shift core | 정상 경로/후보 곱을 microcode로 분해 | signed-digit shift/add 재사용 | 작은 데이터패스, 후보별 digit 수와 폭에 따른 가변 서비스 시간 |

candidate 직렬화만으로 모든 상수 곱 회로가 사라지는 것은 아니다. Verilog case마다 상수 곱을 쓴 코드는 여러 constant network와 mux로 합성될 수 있다. 실제 공유 multiplier/shift-add datapath를 명시하고 합성 결과에서 재사용을 확인한다.

moment K=(1,i,i²)도 divider 없이 탐색할 수 있다. `u_i=i*s0`, `v_i=i²*s0`, `Δ_i=(2i+1)*s0`를 두면 `u+=s0`, `v+=Δ`, `Δ+=2s0`의 세 가산기로 후보를 순차 생성한다. 따라서 계수 높이를 줄였다는 사실만으로 직렬 정정기 면적까지 항상 최소라고 결론 내릴 수 없다. compact K는 source·정상 syndrome 폭을 크게 줄이지만 irregular coefficient ROM과 scheduling의 비용도 비교해야 한다.

## 4. 검증한 compact K의 폭과 분석 operator 수

다음 표는 coefficient search의 후보를 독립 H3 minor 검사와 decoder로 검증한 값이다. `operator`는 독립 CSD/NAF 상수 곱을 add/shift로 구현한 뒤 `3(g−1)` 가중합 가산과 CHECK 차감3개를 더한 **단순 병렬 add/sub 연산자 개수**다. 공통 부분식 최적화, bit-level cell 수, mux, register, 배선·제어는 포함하지 않는다.

| g | compact CHECK source bits | moment CHECK source bits | compact 병렬 operator | moment 병렬 operator |
|---:|---|---|---:|---:|
| 4 | 10/11/11 | 10/12/13 | 12 | 14 |
| 5 | 11/12/12 | 11/12/14 | 17 | 20 |
| 8 | 11/13/13 | 11/14/16 | 28 | 34 |
| 13 | 12/14/14 | 12/15/18 | 53 | 66 |
| 16 | 12/15/15 | 12/16/19 | 64 | 81 |
| 29 | 13/16/16 | 13/17/22 | 137 | 175 |
| 32 | 13/17/17 | 13/18/22 | 148 | 190 |
| 61 | 14/18/18 | 14/19/25 | 325 | 426 |

첫 행이 모두1인 compact g4는 `a=(-2,-1,1,2)`, `b=(1,-2,-1,2)`다. 모든 가중 항이 부호 변경·shift로 구현되어 별도의 CSD 내부 가산은0이다. 가중합과 CHECK 차감의12개 연산자는 여전히 필요하다.

병렬 alarm 비교기는 DATA 후보당 두 개여서 g4는8개, g13은26개, g61은122개다. 직렬 alarm은 비교기2개를 공유하지만 계수 및 폭·worstcase scan 시간이 달라진다. 정상 checker를 포함한 전체 면적을 alarm 단독 면적과 혼동하지 않는다.

## 5. INT8 MAC에서 넓은 CHECK를 계산하는 비용

W/x가 INT8이어도 R=KW는 더 넓다. primitive MAC 입력이 signed8×signed8이라면 CHECK source를 한 번의 MAC으로 처리했다고 계산하지 않는다.

안전한 첫 lowering은 base128이다. 낮은 limb는0..127, 가장 높은 limb는−128..127로 표현한다. 둘 다 signedINT8 입력으로 처리 가능하다. n-limb 표현 범위는 signed `8+7(n−1)` bits이므로 source b bits에는 `max(1,ceil((b−1)/7))`개의 limb가 충분하다. 각 limb 결과는 같은 CHECK 역할에 속하고 같은 물리 lane owner를 유지한다. reconstruct/scale/hold 및 carry 비용은 별도다.

| g | 안전한 CHECK limb 수 | CHECK scalar MAC 수 / DATA scalar MAC 수 | 의미 |
|---:|---|---:|---|
| 1 | 1/1/1 | 3/1 | 4lane 한bank의 작은 reference |
| 4 | 2/2/2 | 6/4 | 논리 CHECK75%가 실제 MAC75%를 뜻하지 않음 |
| 5 | 2/2/2 | 6/5 | 2bank8lane 완전 배치 후보 |
| 8 | 2/2/2 | 6/8 | 공간/스케줄 padding 별도 |
| 13 | 2/2/2 | 6/13 | 4bank16lane 완전 배치 후보 |
| 16 | 2/2/2 | 6/16 | 공간/스케줄 padding 별도 |
| 29 | 2/3/3 | 8/29 | 8bank32lane 완전 배치 후보 |
| 32 | 2/3/3 | 8/32 | 공간/스케줄 padding 별도 |
| 61 | 2/3/3 | 8/61 | 16bank64lane 완전 배치 후보 |

이는 정확한 총 MAC 작업량 비율이며 elapsed time overhead가 아니다. 같은 command를 따르는 lane들이 CHECK의 추가 limb cycle을 기다리면 DATA lane이 idle할 수 있다. 다른 그룹을 그 빈 cycle에 넣으려면 추가 accumulator context·부분합 저장·operand mapping·commit 상태가 실제로 제공되는지 검증한다.

base128 limb 수는 이 안전한 표현의 값이며 모든 가능한 signed8 lowering 중 최소라고 주장하지 않는다. 예를 들어 실제 source 범위가 맞으면 base256의 두 signed8 balanced digits로 일부 g29 CHECK를 처리할 수 있다. 그 범위는−32896..32639이므로 source extrema 검증·carry/재구성 검증을 통과한 별도 최적화로 다룬다.

## 6. clean width와 faulty raw width를 분리한다

32bit MAC에서 정상 값이23bit에 들어간다고 영구 lane 고장 후 받은 값도23bit라고 가정하지 않는다. 사용하지 않는 상위 bit를 잘라 내는 정책은 정상 exact codeword 보존과 한 faulty lane→한 materialized symbol을 별도 검증해야 한다.

### A. MOD32 또는 native direct32 계약

정상 checkpoint CHECK가 모두 signed32 안에 들어오는 L에서, CHECK 재구성 후 명시적으로 signed32 materialize하는 계약은 정상 codeword를 보존할 수 있다. 오류 난 CHECK 역할의 limb들이 임의 값이어도 하나의 임의32bit 심볼로 남는다. syndrome은 여전히 정확 넓은 정수로 계산한다. 함수 내부에서 syndrome을 modulo32로 계산하는 것과 다르다.

compact K의 정상 CHECK가 signed32에 항상 들어오는 최대 L의 정확 bound는 다음과 같다.

| g | 최대 L (정확 clean 범위) | N4096에서 시험할 수 있는 큰 power-of-two L |
|---:|---:|---:|
| 1 | 131071 | 4096 |
| 4 | 21931 | 4096 |
| 5 | 14601 | 4096 |
| 8 | 6579 | 4096 |
| 13 | 2683 | 2048 |
| 16 | 1827 | 1024 |
| 29 | 584 | 512 |
| 32 | 483 | 256 |
| 61 | 136 | 128 |

이 표는 source widening 지원이나 scheduling을 증명하지 않는다. 실제 limb MAC 각각은 INT8×INT8로 수행하고 외부 exact reconstruct를 거친 뒤 MOD32를 적용하는 별도 계약일 수 있다. 정상 값을 넘치게 하는 L에서 MOD32를 적용하면 exact ABFT 관계가 깨지므로 이 설정은 거부한다.

### B. PRESERVE_RAW_LIMBS 계약

모든 signed32 limb MAC 결과를 그대로 넓게 조립하면 two-limb raw CHECK는40bit, three-limb raw CHECK는47bit가 필요하다. source 폭이11bit/18bit라는 사실로 이 포트를11/18bit로 제한하지 않는다. 기본 비교는 이 넓은 raw를 보존하는 계약이며 MOD32는 별도 검증 대상이다.

아래 syndrome·비교 폭은 각 allocated port의 모든 signed word를 커버하는 보수적 bound다. 물리 MAC32에서 실제 도달하는 조립 범위보다 더 넓게 잡았다. 오류 심볼이 최대2개라는 사실을 이용한 더 작은 폭은 별도의 intermediate-sum 증명이 필요하다.

| g | raw32 normal syndrome bits | raw32 후보 비교 폭 | limb raw CHECK port bits | limb normal syndrome bits | limb 후보 비교 폭 |
|---:|---|---|---|---|---|
| 4 | 35/35/35 | 37/37 | 40/40/40 | 41/41/41 | 42/42 |
| 5 | 35/36/36 | 37/37 | 40/40/40 | 41/41/41 | 43/43 |
| 8 | 36/37/37 | 38/38 | 40/40/40 | 41/41/41 | 43/43 |
| 13 | 36/38/38 | 40/40 | 40/40/40 | 41/41/41 | 44/44 |
| 29 | 37/40/40 | 42/42 | 40/47/47 | 41/48/48 | 48/48 |
| 61 | 38/42/42 | 44/44 | 40/47/47 | 41/48/48 | 48/48 |

g61의 raw32 입력을40bit transport에 담는 것은 가능하더라도 internal40bit syndrome 경로는 위 보수적 계약을 커버하지 않는다. full raw-limb 보존에서는 CHECK47bit 자체가40bit 포트에 들어가지 않는다. 기존 PuD의 common40 수치를 그대로 이 PIM 회로에 전이하지 않는다.

## 7. L과 영구 고장 수요

정확히 한 physical lane만 고장이고 매 checkpoint에서 해당 lane이 그룹 안의 하나의 역할만 소유한다면, L을 늘린다고 손상 lane/심볼 수가 늘지는 않는다. 오류 크기가 커지더라도 arbitrary integer single-symbol correction은 그대로다. 따라서 L4/8/12를 PuD에서 그대로 가져오는 것보다, PIM에서는 full-dot L4096도 첫 비교 후보가 될 수 있다.

짧은 L이 필요한 이유는 native accumulator 폭, 중간 상태/서비스/대기, 더 넓은 실제 fault scope 또는 조기 진단의 목적이어야 한다. 작은 L은 같은 영구 오류를 매 window마다 정정하게 만들 수 있다. fault율을 rare transient probability로 희석해 overhead를 계산하지 않는다.

영구 오류 후 correction이 매 window에서 항상 필요한지는 실제 stuck/arithmetic fault와 입력에 달려 있다. 비용은 `faulty lane을 사용한 window 수 × 실제 nonzero error 발생`으로 세고, 외부 normal 검사 호출과 alarm 호출을 분리한다. 최악의 지속 오염 수요와 정상 입력에서 우연히 오류가 가려지는 평균 수요를 모두 보고한다.

corrected 값을 고장 accumulator에 써 넣는 것으로 영구 register fault가 사라지지는 않는다. 첫 windowed 실험은 segment output을 외부 정상 상태에 commit하고, 정상 외부 accumulation으로 이어 가는 편이 fault boundary가 명확하다. prefix feedback 또는 corrected state를 PIM에 되돌려 계속 MAC하려면 실제 faulty write/reset/bypass 경로를 명시한다.

## 8. 우선 필요한 회로·서비스 실험

1. `g={4,5,8,13,16,29,32,61}`, compact/moment 동일 shape에서 full raw limb와 조건부 MOD32를 비교한다. g1 한bank reference도 남긴다.
2. normal fully parallel, normal serial-fold, alarm serial ROM+two-multiply, alarm add/shift microcode를 구분한다. 같은 input contract와 throughput constraint에서 합성한다.
3. 먼저 g4/g5/g13/g61 세부 폭 RTL을 만들고 singleton·double·raw extreme·same-cycle ready/valid·DUE raw 유지·atomic feedback을 독립 Python vector와 검증한다.
4. yosys generic 합성은 operator/cell 특성을 비교하는 중간 자료다. 동일 liberty/clock/constraint 없이 µm² 또는 timing closure를 주장하지 않는다. 합성 환경·tool version·source hash·top/interface 폭을 남긴다.
5. capture/normal/alarm/feedback 각각의 latency와 II, queue capacity, burst·source owner·bank route를 포함한 closed-loop service replay를 구성한다. 지속 permanent fault가 있는 readout을 idle한 평균 alarm 비율로 대체하지 않는다.
6. 정상 운영, 단일 lane 고장 후 최악 continuous alarm, DATA/CHECK 고장 위치, bank/그룹 수·L별 service saturation과 마지막 drain을 비교한다. repair core1개가 충분한지 실제 도착 trace로 판단한다.

이 분석에서 실제로 검증한 것은17개 coefficient/기준 조합의 augmented H minor, 단일 오류3104개, 두 심볼 오류112160개, exact arithmetic·폭 bound controls다. raw 품질/모델 accuracy, lane mapping, native PIM command trace와 RTL gate 수는 별도 증거다.
