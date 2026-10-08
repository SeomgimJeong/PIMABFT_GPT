# 2026-10-08 실험 분석 — MAC lane 전파와 ABFT 정정 안전성

이 문서는 최초 full/pilot 분석 시점의 기록이다. 최신 million-per-class
결과는 [FULL_RESULTS_2026-10-08.md](FULL_RESULTS_2026-10-08.md)를 따른다.
사용자 요청으로 중복 run을 정리했으며, 원래 MAC 직렬 full과 결과가 같은
parallel full을 보존했다. 삭제한 run의 설정·검증·파일 hash는
[CLEANUP_2026-10-08.json](CLEANUP_2026-10-08.json)에 기록했다.

**현재 근거는 보호 그룹을 lane의 오류 전파 범위에 맞추고, 제한된 오류만
정정하며 나머지를 retry로 보내는 방향을 지지한다.** Checksum 2개는 여러
출력 오류나 checksum 오류에서 잘못된 결과를 승인할 수 있다. Checksum
3개는 검증한 산술·codeword 조건에서 단일 symbol을 정정하고 이중 symbol을
검출하지만, lane 전체 고장을 언제나 처리하는 구성으로 확정할 수 없다.

이는 실험과 수학적 반례에 대한 분석이다. 최종 설계 선택이나 실제 PIM의
오류율·성능·저장 비용을 확정한 것은 아니다.

## 1. 분석에 사용한 실행과 분모

- **01:** 최초 `full_2026-10-08`과 데이터가 동일한 [보존한 MAC full](runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md).
  INT8 GEMV 64×128, INT32 누산, 5 seed × 3 입력 family × 100 tile = 1,500 tile.
  270,000 lane/operation 오류 주입 case를 G=4/8/16/32, r=2/3에서 검사했다.
- **02:** [pilot_v2_2026-10-08](runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/README.md).
  720,000 sampled event, 136 구성된 반례, 별도의 GF257/G4 전수 검사
  2,362,624 pattern. 클래스별 백만 회 campaign은 실행하지 않았다.
- MAC의 아래 비율은 **최초 출력이 실제로 틀린 보호 그룹(q>0)**을 분모로 한다.
  정상·미영향 그룹은 별도 보존한다. Decoder 비율은 각 오류 클래스의 event 수를 분모로 한다.
- 같은 tile과 fault를 G/r별로 재사용한 결과를 독립 시행 수로 합산하지 않는다.
  추가 smoke 실행과 완료 기록이 없는 run은 주요 결과에 합산하지 않는다.
- CE는 정정 후 원래 출력과 일치, SDC는 틀린 출력을 승인, DUE는 **retry 요청**이다.
  실제 retry 성공이나 지연을 측정한 결과는 없다.

전체 재현 표는 [analysis/TABLES.md](analysis/TABLES.md), 원시 결과 경로·SHA256과
분모는 [analysis/findings.json](analysis/findings.json)에 있다.

## 2. MAC 전파: lane 하나가 출력 하나라는 가정은 그룹에 달려 있다

S4는 출력 row를 4개 lane에 순환 배정한다. G=4에서는 lane당 한 출력,
G=8에서는 두 출력, G=16에서는 네 출력, G=32에서는 여덟 출력까지 같은
lane을 재사용한다. S16은 16개 lane을 가정한 비교 매핑이며, 실제 LPDDR6-PIM에서
그 배치·데이터 이동이 가능하다고 검증한 구성은 아니다.

다음은 실제 데이터 오류가 난 그룹만의 결과다. SDC는 여기서 모두 잘못된
정정 후 승인된 사례였다. Checksum은 독립적인 exact-wide oracle이다.

| 매핑 | G | r | 오류 그룹 수 | q>1 비율 | 정상 정정 | Retry 요청 | 잘못 승인 |
|---|---:|---:|---:|---:|---:|---:|---:|
| S4 | 4 | 2 또는 3 | 729,030 | 0% | 100% | 0% | 0% |
| S4 | 8 | 2 | 381,891 | 90.90% | 9.10% | 70.25% | **20.65%** |
| S4 | 8 | 3 | 381,891 | 90.90% | 9.10% | **90.90%** | 0% |
| S4 | 16 | 2 | 200,504 | 91.94% | 8.06% | 73.11% | **18.83%** |
| S4 | 16 | 3 | 200,504 | 91.94% | 8.06% | **91.94%** | 0% |
| S4 | 32 | 2 | 105,967 | 90.17% | 9.83% | 74.09% | **16.08%** |
| S4 | 32 | 3 | 105,967 | 90.17% | 9.83% | **90.17%** | 0% |
| S16 | 16 | 2 또는 3 | 729,017 | 0% | 100% | 0% | 0% |
| S16 | 32 | 2 | 381,907 | 90.89% | 9.11% | 69.51% | **21.38%** |
| S16 | 32 | 3 | 381,907 | 90.89% | 9.11% | **90.89%** | 0% |

![S4 G8 정정과 retry 요청](analysis/figures/mac_s4_g8_outcomes.png)

**해석:** r=3을 추가하면 관측한 오류를 retry로 보낼 수 있지만, 큰 그룹에서
lane 고장을 직접 복구하는 비율이 높아진 것은 아니다. S4/G8에서는 추가
checksum이 r=2의 잘못된 승인 78,862건을 retry 요청으로 바꿨고, CE는 두 코드
모두 34,752건이다. 따라서 다음 비용 평가는 retry 빈도와 복원/remap 비용을
포함해야 한다.

작은 그룹의 r/G는 크다. r=3에서 G4는 75%, G16은 18.75%, G32는 9.375%다.
**이 값은 추가 checksum row 수의 비율**이며 면적·전력·latency·저장 bit 비율이
아니다. S16/G16의 좋은 논리적 footprint만으로 비용이 낮다고 결론 내릴 수 없다.

## 3. 오정정은 fault 종류와 입력에 크게 의존한다

S4/G8/r2에서 stuck bit 16은 특히 문제가 컸다.

| 오류 mode | 오류 그룹 수 | 잘못 승인 건수 | 오류 그룹 중 잘못 승인 |
|---|---:|---:|---:|
| accumulator bit16 stuck-at-1 | 47,980 | 25,372 | **52.88%** |
| accumulator bit16 stuck-at-0 | 43,955 | 21,406 | **48.70%** |
| multiplier sign inversion | 47,999 | 217 | 0.45% |
| multiplier zero | 47,999 | 217 | 0.45% |
| single-operation transient sign | 10,014 | 0 | 0% |

이것은 물리 fault의 발생 확률을 넣은 평균이 아니라 지정한 sweep의 조건부
결과다. 입력별 S4/G8/r2의 잘못 승인 비율도 uniform signed 5.07%, one-hot
31.33%, high same-sign 26.92%로 달랐다. 자세한 수치는
[mac_by_mode.csv](analysis/mac_by_mode.csv), [mac_by_family.csv](analysis/mac_by_family.csv)에 있다.

단일 transient는 한 출력만 바꾸므로 이 oracle 모델에서 안전하게 정정됐다.
one-hot 입력에서 영향이 없는 transient는 전체 case 분모에 보존되어 있다.
낮은 한 mode의 SDC만으로 lane 전체 fault 대응을 주장해서는 안 된다.

## 4. 코드 수준의 보장과 lane 수준의 보장은 다르다

### 4.1 단일·이중 full-codeword 오류의 전수 검사

데이터뿐 아니라 checksum 결과도 오류 symbol로 두는 H=[C|-I] 검사다.

| GF257/G4 | 단일 symbol | 이중 symbol | 이중 오류에서 잘못 승인 |
|---|---:|---:|---:|
| r=2 | 1,536개 모두 정정 | 983,040개 | **15,360개 (1.5625%)** |
| r=3 | 1,792개 모두 정정 | 1,376,256개 모두 retry | **0개** |

전수 검사는 이 작은 field의 해당 pattern 집합을 완전히 확인한 결과다.
추가 column 독립성 검사는 지정한 32개 G/r/산술 조합의 거리 조건을 확인했다.
이를 FP8 또는 물리 lane fault 한 개의 무조건적인 보장으로 바꾸지 않는다.

### 4.2 같은 S4 lane의 오류로 구성한 반례

다음은 **수학적으로 구성한 오류 벡터**이며 실제 hardware fault 관측이 아니다.
분석 script가 기존 C++ probe로 decoder 판단도 확인한다.

- **S4/G8/r2:** 같은 lane의 local 위치 1,5에서 오류가 +1,+1이면 syndrome은
  (2,6)이다. Decoder는 위치 3의 단일 +2 오류로 해석해 정상인 출력 3을
  바꾸고, 틀린 결과를 승인한다. r=3의 세 번째 검사는 이 경우 retry를 요청한다.
- **S4/G16/r3:** 같은 lane의 local 위치 1,5,9,13에 오류
  **(+1,-3,+3,-1)**를 두면 합·위치·위치제곱 checksum이 **모두 0**이다.
  독립적인 checksum도 이 벡터를 검출하지 못한다. 이번 stuck-bit/multiplier
  sweep에서 r=3 SDC가 0이었다는 결과는 이 더 넓은 lane 오류 집합을 보장하지 않는다.
- 별도의 저장된 3-data 오류 (1,-2,1)는 r=3에서 checksum 자체의 단일 오류로
  잘못 해석되어 틀린 데이터를 승인한다. 같은 checksum 재검사만으로 오정정을
  방지할 수 없다는 점을 다시 확인한다.

원문 벡터·syndrome·decoder 출력은
[lane_aligned_counterexamples.json](analysis/lane_aligned_counterexamples.json)에 있다.

**설계상 의미:** r=3을 사용할 때 안전한 정정 승인에는 실제 허용 fault가 만드는
full-codeword 오류 수의 상한이 필요하다. 후보가 유일하다는 decoder 조건만으로
범위를 넘은 오류의 오정정을 막을 수는 없다.

## 5. 작은 modulus는 field 복원과 원래 정수 복원을 구분해야 한다

r=3의 `one_data` 클래스는 각 field별 12,000회다. 모두 field 관점에서는
정정 또는 alias pass 후 원래 codeword residue와 일치했지만, 원래 정수 출력은
작은 field에서 자주 복구되지 않았다.

| 산술 | 원래 정수 출력 잘못 승인 | 해당 클래스 비율 | 잘못된 field codeword 승인 |
|---|---:|---:|---:|
| exact integer | 0 / 12,000 | 0% | 0 |
| GF257 | 9,816 / 12,000 | **81.80%** | 0 |
| GF65521 | 7,632 / 12,000 | **63.60%** | 0 |
| GF(2^61-1) | 0 / 12,000 | 0% | 0 |

![정수 출력 복원과 modulus](analysis/figures/decoder_integer_aliasing.png)

비율은 고정 delta ±1/±256/±32768/±65536/±2^31 및 random-valid32 replacement를
섞은 합성 분포에 한정된다. 원래 값도 주로 작은 값이다. 자연 오류 분포의
SDC 비율이나 모든 INT32 입력에 대한 평균으로 해석하지 않는다.

GF65521의 +65521 데이터 오류는 syndrome이 0이라 pass한다. +65536 오류는
field에서 +15로 보이므로 centered lift로 15만 빼면 +65521이 남는다.
`one_checksum` 클래스에서는 같은 문제가 raw checksum 상태에 생길 수 있다.
현재 데이터가 정상이라고 checksum metadata까지 원래 값으로 복구됐다고
기록하지 않아야 한다.

GF257의 일부 두 raw 오류는 하나가 field에서 사라져 단일 field 오류로 정정됐다.
그래서 r=3의 두-symbol field 검출 보장과 raw 정수 SDC가 동시에 관측될 수 있다.
큰 field는 이번 signed32 차이의 복원 기준으로 유용하지만, 실제 checksum
공간·비트폭·산술 비용을 계산하기 전에는 구현 선택으로 확정하지 않는다.

## 6. 공통 경로 오류와 retry는 아직 해결되지 않았다

두 경로가 함께 손상되어 e_z=C e_y이면 syndrome이 0이다. 정확한 정수와
wide-field pilot에서도 r=2/r=3의 `common_mode` 각 12,000회가 잘못된 데이터를
pass했다. 이는 의도적으로 만든 일관된 손상이며 실제 발생률을 뜻하지 않는다.
Checksum 개수 증가만으로 해결되지 않는 실패 경로다.

또한 이번 DUE는 재실행 요청으로 분류한 것뿐이다. 지속적인 lane 고장에서
같은 lane으로 retry해 정상 복구되는지 측정하지 않았다. Checkpoint/accumulator
복원, lane remap, weight reload를 분리해 후속 모델에 넣어야 한다.

## 7. 다음 실험 제안 — 아직 설계 확정이나 실행 지시가 아님

1. **실제 PU 매핑과 checksum 경로부터 정한다.** S4/G4를 작은 correctness
   기준으로 두고, 더 큰 fault-aligned group의 물리적 배치·통신 가능성을
   확인한다. Checksum을 같은 lane pool에서 실행하는 경우와 분리된 경로에서
   실행하는 경우를 비교해 full-codeword 오류 footprint를 측정한다.
2. **상태 복원과 remap을 포함한 retry를 구현한다.** 같은 fault/input으로
   same-lane replay와 다른 lane replay를 비교하고, 검출 후 정상 복구율·재실패율·
   승인된 오류·복원/전송 비용을 기록한다. 현재 큰 그룹의 높은 DUE가 실제
   비용으로 얼마나 이어지는지가 핵심이다.
3. **FP8 경로의 정상 rounding과 오류를 구분한다.** 현재 정수 correctness
   결과를 기준으로 유지하고, 사용자 연구 방향의 FP8·고정밀 checksum·threshold를
   별도 검증한다. 최종 bit-exact 복원 요구도 명시해야 한다.

지금은 더 큰 Monte Carlo를 반복하는 것보다 이 세 가지 가정을 구체화하는
실험이 설계 판단에 유용하다는 분석이다. 이미 확인한 오정정/alias/공통 경로
반례는 시행 수를 늘려도 사라지지 않는다.

## 8. 파일 정리와 재현

이번 코드·모든 이전 run·검증 보고서·분석은
`30_experiments/2026-10-08_mac_lane_abft_safety/`에 모았다. 원본 이동 SHA256,
run의 현재 위치, 원래 절대 경로 보존 정책은 [README.md](README.md)와
[ORGANIZATION.json](ORGANIZATION.json)에 있다. 분석 CSV·PNG/PDF는
`python3 analysis/analyze.py`로 다시 생성한다. 이후 같은 campaign의 반복
실행은 `./run.sh smoke` 또는 개별 script를 사용하며 결과는 이 폴더의 `runs/`에 쌓인다.
