# 2026-10-08 full 실행 결과

**두 full 실험 모두 정상 완료됐다.** Decoder는 오류 종류/field/G/r/seed
조합마다 1,000,000회, 총 720,000,000회 sampling을 수행했다. 이번 결과는
r=3의 조건부 1-symbol correction/2-symbol detection을 뒷받침하지만,
작은 modulus의 원래 정수 복원과 correlated data/checksum 오류는 해결하지
못한다. GF257의 3-data 오류에서는 pilot에 없던 실제 field miscorrection도
252건 관측됐다.

이 문서는 이번 full 결과를 다룬다. 기존 [ANALYSIS.md](ANALYSIS.md)는
앞서 실행한 MAC full/decoder pilot과 당시 연구 판단을 보존한다.

## 실행과 검증

| 항목 | MAC lane propagation | Decoder safety |
|---|---|---|
| 완료 run | [full_20261008T143722_462288+0900](runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md) | [full_20261008T143736_977555+0900](runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/README.md) |
| 시작 → 종료, KST | 14:37:22 → 14:37:36 | 14:37:36 → 14:39:23 |
| 계산·병합 command wall time | 2.696초 | 99.974초 |
| 빌드·독립 검증·분석 포함 | 14.454초 | 106.898초 |
| 작업/pool/관측 최대 작업 수 | 15 / 15 / 15 | 97 / 63 / 63 |
| 표본 | 1,500 tiles, 270,000 physical fault cases | 720,000,000 sampled events |
| 별도 control/전수 검사 | oracle invariant 및 synthetic controls | constructed 136개, exhaustive 2,362,624개 |
| 독립 decoder 검증 | 18,195개 PASS | 18,195개 PASS |
| 추가 검증 | MAC fixture 60개 replay PASS | 720개 class/config/seed 조합 각각 정확히 백만 회 |

전체 flow는 약 121.4초였다. 모든 command와 개별 작업의 return code가
0이며 manifest/parallel status는 DONE이다. 두 run의 immutable source
hash audit와 결과 partition/denominator 검증도 PASS다.
[verification.json](analysis/full_20261008T143736_977555+0900/verification.json)에
검증 기록을 보관했다. 이번 정리는 full sampling을 다시 실행하지 않았다.

MAC의 results/fault_cases/fixtures/injection_trace 네 파일은 앞선 직렬
full과 SHA256까지 같다. 같은 seed와 tile의 재실행이므로 새로운 독립
표본으로 합산하지 않는다. Decoder는 pilot과 같은 seed를 쓰고 시행 수를
늘린 실행으로, full 결과를 현재 주요 결과로 사용한다.

## 1. MAC lane 오류: group 정렬이 scalar correction 가능성을 결정한다

아래 비율의 분모는 **data-affected group**, 즉 실제 데이터 오류가 있는
group이다. 이상적인 독립 exact-wide checksum oracle을 사용한 물리 lane
모델의 지정된 fault modes만 포함한다.

| Mapping / G / r | Affected groups | 올바른 correction | DUE/retry 요청 | 잘못된 데이터 수락 |
|---|---:|---:|---:|---:|
| S4 / 4 / 2 | 729,030 | 100% | 0% | 0% |
| S4 / 4 / 3 | 729,030 | 100% | 0% | 0% |
| S4 / 8 / 2 | 381,891 | 9.10% | 70.25% | 20.65% |
| S4 / 8 / 3 | 381,891 | 9.10% | 90.90% | 0% |
| S4 / 16 / 2 | 200,504 | 8.06% | 73.11% | 18.83% |
| S4 / 16 / 3 | 200,504 | 8.06% | 91.94% | 0% |
| S4 / 32 / 2 | 105,967 | 9.83% | 74.09% | 16.08% |
| S4 / 32 / 3 | 105,967 | 9.83% | 90.17% | 0% |

S4/G8에서는 affected group의 90.90%에 두 개 이상의 데이터 오류가
있었다. r=2는 그 일부를 잘못 교정했으며 SDC는 78,862건이었다. r=3는
이번 지정된 physical fault modes의 multi-data 결과를 모두 retry로
보냈다. **r=3를 추가한다고 lane 오류를 대부분 correction할 수 있는
것은 아니다.** 이 설정에서는 실제로 correction보다 retry가 대부분이다.

S16/G<=16은 한 lane의 오류가 group 내 최대 한 output으로 제한되어
affected group을 전부 correction했다. S4와 S16은 모두 가상의 scheduling
mapping이며 실제 PU 배치, checksum execution 및 traffic 비용은 검증하지
않았다. r/G는 checksum 행 수의 비율일 뿐 area/latency/energy 측정이 아니다.

지정된 physical modes에서 r=3 SDC가 없더라도 임의의 lane-local error를
보호한다는 결론은 성립하지 않는다. 예를 들어 S4/G16의 같은 lane 위치
1,5,9,13에 `(1,-3,3,-1)`을 주면 r=3 syndrome이 0이다. 이 algebraic
counterexample은 [lane_aligned_counterexamples.json](analysis/full_20261008T143736_977555+0900/lane_aligned_counterexamples.json)에 보존했다.

## 2. 정확한 정수와 큰 field: r=3의 독립 2-symbol detection

다음은 exact integer의 sampled class별 결과다. 각 행의 분모는 G 네 개와
seed 세 개를 합한 **12,000,000 events**, 비율은 wrong accepted raw data다.

| 오류 종류 | r=2 raw-data SDC | r=3 raw-data SDC | r=3의 관측 결과 |
|---|---:|---:|---|
| 데이터 1개 | 0% | 0% | 모두 correction |
| checksum 1개 | 0% | 0% | 모두 correction |
| 데이터 2개 | 38.93% | 0% | 모두 retry |
| 데이터 1개 + checksum 1개 | 90.91% | 0% | 모두 retry |
| checksum 2개 | 90.91% | 0% | 모두 retry |
| 데이터 3개 | 34.78% | 0% | 이번 sampled mixture에서는 모두 retry |
| coherent common-mode | 100% | 100% | 잘못된 결과가 모두 PASS |

GF(2^61-1)의 r=3 결과도 이 표와 같다. 두 종류의 arithmetic 각각에서
독립 2-symbol class 세 개, 36,000,000 events가 모두 retry였다.
같은 checksum을 다시 검증하는 r=2 decoder는 정상 데이터에 잘못된
correction을 적용할 수 있다. 특히 checksum 두 개가 깨지는 경우에도
90.91%의 지정된 mixture에서 데이터 SDC를 만들었다.

GF257/G4 전수 검사에서는 r=2의 983,040개 nonzero 2-symbol 오류 중
15,360개(1.5625%)를 잘못 수락했다. r=3의 1,376,256개 nonzero
2-symbol 오류는 전부 retry였다. 이는 검증한 H=[C|-I] field codeword의
조건부 결과다. 3-symbol detection이나 실제 물리 lane 전체 보호로 확장하면
안 된다. 위 표의 three-data zero SDC도 임의의 3-error 보장은 아니며,
constructed `(1,-2,1)`은 r=3에서도 checksum 오류로 오인될 수 있다.

## 3. 작은 field: field 복구와 원래 정수 복구의 차이

r=3의 one-data class, 각 arithmetic 12,000,000 events:

| Arithmetic | 잘못된 raw data 수락 | 비율 | 잘못된 field codeword 수락 |
|---|---:|---:|---:|
| Exact integer | 0 | 0% | 0 |
| GF257 | 9,818,172 | 81.8181% | 0 |
| GF65521 | 7,636,347 | 63.636225% | 0 |
| GF(2^61-1) | 0 | 0% | 0 |

GF257/GF65521에서는 checksum residue가 같아도 원래 정수의 차이가
modulus 배수만큼 남을 수 있다. 현재 decoder는 centered residue를 빼는
방식으로 복원한다. 따라서 field-space correction 성공이 원래 INT32
데이터 복원 성공을 의미하지 않는다. `delta=p`인 별도 modulus-alias
class는 r=2/r=3 모두 각 12,000,000건이 잘못된 데이터 그대로 PASS했다.

checksum-only one-error class는 데이터 SDC가 0이어도 checksum 상태가
틀릴 수 있다. r=3/GF257은 9,818,172건, r=3/GF65521은 7,636,344건에서
wrong raw checksum을 수락했다. 후속 계산에서 checksum을 재사용한다면
데이터 복구와 checksum 복구를 모두 고려해야 한다.

81.82%/63.64%는 선택한 고정 magnitude와 random-valid32의 합성 mixture
비율이다. 실제 PIM 오류 발생 확률이나 workload failure rate가 아니다.
크기가 더 작은 delta만 가정한다면 다른 결과가 될 수 있으므로 그 조건을
별도의 fault model로 검증해야 한다.

## 4. Full에서 추가 관측된 r=3 miscorrection

GF257/r3의 three-data class에서 pilot의 wrong field codeword 수락은
0/12,000이었다. Full에서는 **252/12,000,000**, 즉 **0.0021% = 21 ppm**이
관측됐다. raw-data SDC는 293건이었다. 모두 random-valid32 delta에서
관측됐으며 이 하위 mixture의 분모는 1,090,908개다.

| G | Three-data 전체 시행 | Wrong field codeword accepted | Raw-data SDC |
|---|---:|---:|---:|
| 4 | 3,000,000 | 15 | 26 |
| 8 | 3,000,000 | 30 | 37 |
| 16 | 3,000,000 | 72 | 79 |
| 32 | 3,000,000 | 135 | 151 |

실제 저장된 사례 하나는 GF257/G4/r3에서 데이터 위치 0,1,2의 field
delta가 `(124,133,127)`이다. Syndrome은 `(127,0,0)`으로 checksum0의
singleton 오류처럼 보인다. Decoder는 checksum0을 correction하고
equations 재검증을 통과하지만 세 데이터는 잘못된 상태다. 이는 r=3의
1-error correction/2-error detection 범위를 넘는 오류다.

원본 raw 값과 decoder decision을
[observed_r3_three_data_miscorrection.json](analysis/full_20261008T143736_977555+0900/observed_r3_three_data_miscorrection.json)에 보관했다.
Pilot과 full 전체 class 비교는
[pilot_to_full.csv](analysis/full_20261008T143736_977555+0900/pilot_to_full.csv)에 있다.
단순히 sampling 수를 늘려 zero SDC를 보장하려는 접근은 성립하지 않는다.

## 5. Data/checksum common-mode는 모든 arithmetic에서 검출 실패

`e_z=C e_y`가 되도록 coherent 오류를 구성하면 syndrome 변화가 0이다.
이번 common-mode class는 field/r 조합마다 12,000,000건 전부 PASS했고
raw 데이터가 전부 틀렸다. 이는 독립 오류를 동시에 무작위로 주입한 실험이
아니라 의도적으로 data/checksum consistency를 보존한 오류 벡터다.

이 실험으로 common-mode가 실제 하드웨어에서 얼마나 발생하는지는 알 수
없다. 다만 발생했을 때 r을 늘리는 것만으로 검출할 수 없다는 반례는
확실하다. checksum 연산과 데이터 연산의 fault domain을 실제 배치 및
실행 흐름에서 어떻게 나눌지 먼저 확인해야 한다.

## 연구에 반영할 판단

1. 실제 MAC lane/PU와 protection group mapping부터 확정한다. 한 fault가 group 안에 몇 개의 data/checksum symbol을 바꾸는지가 code 선택의 전제다.
2. r=3는 1-symbol correction/2-symbol detection 후보로 유지하되, lane 다중 오류와 common-mode에 대한 unconditional 보장을 붙이지 않는다. 실제 DUE 경로의 checkpoint/retry/remap 복구도 별도로 검증해야 한다.
3. GF65521 같은 작은 field를 원래 INT32 값 복원에 쓰려면 error delta bound 또는 lift 정보가 필요하다. 현재 합성 fault model의 결과만으로 범용 correction이 가능하다고 볼 수 없다.
4. 현재 결과는 integer/field model이다. 목표인 FP8의 rounding, tolerance와 실제 checksum datapath/cost는 다음 단계다.

## 자동 정리 범위와 결과 위치

`run.sh`는 완료 시 결과 partition을 확인하고 각 run에 `analysis.md`를
**자동 생성**한다. MAC에서는 Matplotlib이 있으면 기본 그림도 생성한다.
`results.csv`, `config.json`, `manifest.json`, `validation.json`,
`parallel.json`, source snapshot, logs 및 shard별 결과도 자동 저장된다.

두 실험을 연결한 연구 해석, pilot/full 비교 및 queue 상태 변경은 이
기본 per-run 요약과 별개의 검토 작업이다. 기존 종합 보고서를 자동으로
덮어쓰지 않는다. 최신 완료 full 두 개의 요약 CSV/그림은 다음 명령으로
재생성할 수 있다:

```bash
python3 analysis/analyze.py --latest-full
```

이번 출력은 [analysis/full_20261008T143736_977555+0900](analysis/full_20261008T143736_977555+0900/)에
저장했다. 위 명령은 완료된 CSV를 분석하며 새 simulation을 시작하지 않는다.
이 문서와 pilot 비교/추가 관측·검증 JSON은 이번 결과를 검토하며 작성한
기록이다.
