# EXP-20261030-02 — 큰 signed INT8 GEMV의 부분 비트·비트별 보호 검증

2026-10-30 (Asia/Seoul). 사용자 요청에 따른 새 bounded software/model 실험이다. 기존 EXP-20261030-01의 retained-trial 재분석과 별개이며, 그 승인/진행 상태를 바꾸지 않는다. GitHub publication은 AGENT_WORKFLOW의 2026-10-28 standing experiment-publication 지시에 따른다.

## 판정

**일반 signed INT8 W/x에 대해 입력 LSB를 고정 개수 생략하는 방식은 1% 상대 L2 오차 보장을 하지 못한다.** 반례와 큰 행렬 수치 실험으로 확인했다. 최종 상위 출력 비트만 정확하다는 가정도 그것을 구현하는 carry 보호를 대신하지 못한다.

실제로 구현·오류 주입 검증한 보수적 설정은 **입력 bitplane 기여 분리, 한 입력 항·한 입력 비트마다 검사, exact QEC, 정상 외부 정정기에서 shift/누산**이다. 기존 PuD 누산을 유지한 채 checkpoint 숫자만 바꾼 설계가 아니라, 누산 위치까지 바꾼 architecture candidate이다.

- 안전 여유를 우선한 기준: **g=2, r=8, t=4, 모든 역할 16bit, 8개 입력 비트 모두 보호**.
- 동일 폭 실행에서 전송 절감 비교군: **g=4, r=8, t=4, 모든 역할 23bit**.
- 폭별 독립 실행이 실제 가능한 경우의 조건부 비교군: **g=8, r=8, t=4, data8bit / check11,14,16,19,22,24,27,30bit**.
- T=0, no retry, checksum 연산도 faultable. 외부 정상 정정기·누산기, source/control/copy/capture 정상은 명시적인 모델 가정이다.

이 보고서의 1%는 `||returned-Wx||₂ / ||Wx||₂ <= 0.01`이다. 0 기준 출력은 절대오차가 0이어야 한다. 확률 표는 한 번의 GEMV에 대해 **정확한 결과를 반환할 확률의 하한**이다. 항상 0회 실패라는 주장, LLM accuracy 감소 1% 주장, 전체 inference의 성공확률 주장이 아니다.

## 구현 가능한 회로와 상태

입력은 signed INT8이며 `x_j = x_j0 + 2*x_j1 + ... +64*x_j6 -128*x_j7`로 해석한다. 그룹의 공개 계수는 기존 positive moments `C[a,i]=(i+1)^a`, 체크섬 source는 사전 계산한 `R=CW`이다.

각 `(input j, bit h, output group)`에 대해:

1. 정상 source W/R와 입력 비트, 상수 0을 각각 scratch로 복사한다.
2. source의 각 실행 비트에 `MAJ(source_bit,input_bit,0)`를 한 번 수행한다. 이것이 AND이다. 오류는 하나의 sense-result를 뒤집고 활성 scratch 세 셀에 같은 결과를 복원한다.
3. 완성된 signed data/check tuple을 정상 외부 정정기로 전송한다. 연산 폭은 체크섬까지 포함한다.
4. 실제 T=0 syndrome decoder가 received tuple만 사용하여 최대 t=4개의 잘못된 symbol을 정정한다. Gold, 주입 위치, 실제 오류 수는 decoder의 입력이 아니다.
5. 정정한 data 값을 외부 정상 누산기에 `1,2,4,8,16,32,64,-128`의 가중치로 더한다. 아직 정정하지 않은 값은 다음 상태에 사용하지 않는다.
6. DUE가 하나라도 나오면 해당 전체 GEMV의 결과를 반환하지 않는다. 재실행은 하지 않는다. 동일 syndrome의 재검사는 반경 밖 오정정을 없애지 못한다.

여기서 **L=1은 한 입력 항**, 추가로 **한 입력 비트마다 검사**한다. 기존 '완전한 INT8 곱셈 한 항마다 검사'와는 다르다. PuD에 장기 누산 상태와 carry가 없어서 low-bit 오류가 이후 상위 bit로 전파되는 경로를 제거한다. 각 source와 scratch를 보호하고 외부 누산하는 비용이 필요하다.

C++ 검증기는 독립 AND cone을 event-driven 방식으로 실행한다. 오류가 없는 tuple을 소스의 대수식으로 건너뛰고, 오류가 발생한 tuple은 실제 MAJ 출력과 실제 decoder를 거친다. Scalar gate 실행과 등가성을 검사했다. 이 최적화는 골든 답으로 오류를 고치는 oracle가 아니다. 평가기는 별도의 역순 정수 GEMV이며, DUE 실행의 E2를 성공 통계에 넣지 않는다. 임의 반경 밖 오정정까지 계측할 수 있도록 최종 외부 누산도 signed128을 쓴다.

## 조건부 확률 보장

실행 폭 w인 L=1 symbol은 정확히 w개의 독립 MAJ 출력 비트로 만들어진다. 따라서 `q(w)=1-(1-p)^w`는 symbol에 오류가 생길 확률이다. Uniform 실행에서는 binomial, 서로 다른 실제 실행 폭에서는 Poisson-binomial의 `more than t` tail을 계산한다.

모든 `(j,h,group)`의 반경 초과 확률을 합한 값을 δ라 하면 union bound에 의해:

`P(return AND exact) >= 1-δ`.

반경 안에서는 검증한 code/decoder가 정확히 복원하므로 이 결론은 W/x의 분포와 무관하다. 반경 밖을 DUE 또는 작은 오차라고 가정하지 않는다. 미반환과 모든 오정답 반환을 함께 실패로 잡는 더 강한 상한이며, 1% 초과 수치오류는 그 부분집합이다. `P(return)>=1-δ`이고 `P(exact | return)>=1-δ`도 성립한다. 그룹/검사 사이의 독립성은 union bound에 불필요하지만, tuple 내 MAJ cone의 독립성은 이 tail 계산의 조건이다.

고정값 p=9.2e-5에서 다음은 **계산한 보수적 하한**이며 Monte Carlo의 관측 비율이나 confidence interval이 아니다.

| M×N | g2, uniform16 QEC | g4, uniform23 QEC | g8, 역할별 실제 폭 QEC |
|---|---:|---:|---:|
| 256×256 | 99.99995478% | 99.99956723% | 99.99991156% |
| 1024×1024 | 99.99927650% | 99.99307568% | 99.99858500% |
| 4096×4096 | 99.98842401% | 99.88921090% | 99.97736003% |
| 16384×4096 | 99.95369605% | 99.55684360% | 99.90944013% |
| 4096×16384 | 99.95369605% | 99.55684360% | 99.90944013% |

**물리 폭 조건이 결정적이다.** g8을 모두30bit로 padding해 실행하면 반경 초과 union bound는 4096²에서1.13676251%, 큰 직사각형에서4.54705004%다. 따라서 이 방식은 같은 보수적 99% 전체정답 기준을 인증하지 못한다. 이는 실제 실패율이 반드시 그 상한과 같다는 뜻은 아니다. 역할별 폭의 유리한 표를 그대로 uniform mat에 적용하면 안 된다.

기준 p는 [PuDGhost](https://arxiv.org/pdf/2606.19119) §10.1의 Base screening 이후 평균 MAJ3 BER를 옮겨온 sensitivity 값이다. 논문은 비활성 행·이웃 열 데이터에 의한 간섭을 측정했다. **논문이 MIMDRAM의 IID p 또는 현재 배치의 최악값을 보증하지 않는다.** 이 보고서는 가정한 모델의 신뢰도를 증명·시뮬레이션했으며 실제 DRAM의 상관오류를 교정/검증하지 않았다. [SIMDRAM](https://ghose.cs.illinois.edu/papers/21asplos_simdram.pdf)의 MAJ 기반 AND와 destructive operation을 참고했다.

p 민감도도 계산했다. 큰 직사각형에서 g2 uniform QEC가 δ<=1%를 만족하는 p 한계는 약1.70362e-4, g4 uniform은1.08329e-4, g8 역할별 폭은1.48999e-4다. p가 달라지면 그대로 재사용할 수 없는 설정이다.

## 일부 비트만 보호하거나 비트별 강도를 바꾼 결과

### 고정 입력 LSB 생략: 일반 보장 기각

5개 full matrix shape × 7개 합성 입력군 × 8개 벡터 =280개 입력을 계산했다. W/x 독립 seed 감사 후의 최종 기록만 인용한다. 일반 fullrange signed INT8에서 low1 floor 생략만으로:

| M×N | 1% 초과 /8 | 관측 최대 E2 |
|---|---:|---:|
| 256×256 | 2/8 | 1.027008% |
| 1024×1024 | 1/8 | 1.003246% |
| 4096×4096 | 6/8 | 1.034272% |
| 16384×4096 | 5/8 | 1.024336% |
| 4096×16384 | 8/8 | 1.144556% |

작은 signed 입력[-8,8]은 약14%, one-LSB/상쇄군은100%였다. Nearest rounding은 일부 fullrange 표본을 개선했지만 다른 입력군의 반례를 없애지 못했다. 이 8개씩의 관측을 population 실패율로 일반화하지 않는다. 반례 하나만으로도 모든 입력에 대한 보장이 기각된다.

### 최종 출력 LSB만 허용: 계산 중 LSB 무보호와 다름

최종 상위 비트와 부호가 정말 정확하다면, 최종 low b비트의 오류는 출력 하나당 최대 `2^b-1`이다. 그러나 계산 중 low bit를 보호하지 않으면 carry가 상위로 전파된다. W_j=x_j=1, N4096에서 누산 결과 LSB가 반복해서1이 되는 오류는 최종4096을8191로 바꿀 수 있다. 최종 low-bit bound를 이 누산기에 적용할 수 없다. 출력 upper-bit 가정 비교는 quality 폴더에 diagnostic으로만 기록했다.

### 인증 후 비트 생략: 구현·수치 검증 통과, 일반 signed군 이득 없음

MSB부터 순서대로 정확히 보호해 누산한 값을 a라 한다. 남은 입력 `r_j=x_j mod 2^b`에 대해 사전 계산 `S_i=sum_j |W_ij|`, `d=max_j r_j`를 사용하면 결정론적 남은 기여 상한은 `B=d||S||₂`다. 다음을 만족할 때만 남은 비트를 생략한다:

`101 B <= ||a||₂`.

조건이 안 맞으면 아직 계산하지 않은 다음 bitplane을 계속 수행한다. 이미 수행한 연산을 재시도하지 않는다. 보호 prefix가 정확하다는 사건 위에서 반환 오차<=1%가 증명된다. 정상 외부 bound metadata/산술도 필요하다. 더 촘촘한 `|| |W|r ||₂` bound는 추가 GEMV이므로 공짜로 계산하지 않는다.

- 일반·스트레스200입력은 모두 8bit를 끝까지 계산해야 했다: 안전하지만 생략 이익없음.
- 양수 W, x∈[100,127] positive control40입력은 low1 생략을 인증: 최대0.497614%.
- 짝수 x positive control40입력은 값이0인 low1을 생략: 오차0.
- 인증 위반0건. 이280입력은 수치 검증이며, 아래에서 실제 faulted-prefix와 결합한 별도 통합 검증을 수행했다.

### 실제 오류와 결합한 adaptive 부분비트 보호

별도 `adaptive_simulator.cpp`는 g4 QEC uniform23에서 실제 received→decoder→MSB-first prefix→정수 인증까지 구현한다. Policy에는 gold를 전달하지 않는다. 각 bitplane의 RNG stream을 미리 독립적으로 고정하여 조기 종료가 fault 분포를 바꾸지 않게 했다. 최종 full8-plane 반경 상한은 adaptive 실행의 1% 품질 실패에도 보수적인 상한이다.

256²,4096²,4096×16384와 fullrange/positive/even 세 군에서 총24회(무오류9,실제 오류주입15)를 실행했다. 11,741,132개 MAJ 오류를 주입했고 모든 출력이1% 이내였으며 DUE/오정정0건이었다. 표본이 작으므로 모집단에 대한 통계적 확정은 아니다.

| 사례 | 일반 signed | 양수 W, x100..127 | 짝수 x |
|---|---|---|---|
|4096²|8bit 모두 계산, E2=0|low1생략, E2=0.443841%|low1생략, E2=0|
|4096×16384|8bit 모두 계산, E2=0|low1생략, E2=0.445354%|low1생략, E2=0|

256² 양수군의 실제 오류주입3회 최대는0.476451%였다. 9개의 matched p0/faulted trial에서 생략 결정과 결과가 일치했다. 정수 인증은 square가 커질 때 포화 비교를 사용해 overflow 없이 같은 부등식을 판정하며, UBSan·정확 threshold·0기준출력 검사를 통과했다. 정정 반경 밖 miscorrection까지 인증이 해결한다는 주장은 아니다.

### 비트별 TEC/QEC: 무보호 대신 강도 조절

입력 low bit를 무조건 버리지 않고 low bitplane에도 TEC를 적용하면 모든 비트의 위험을 합산할 수 있다. g8 역할별 폭,4096²에서:

| bit0부터 TEC 적용 개수 | 나머지 비트 | 전체정답 반환 확률 하한 | bit-packed capture |
|---:|---|---:|---:|
| 0 | QEC8개 | 99.977360% |454MiB|
| 1 | QEC7개 |99.686826%|439.75MiB|
| 2 | QEC6개 |99.396292%|425.5MiB|
| 3 | QEC5개 |99.105758%|411.25MiB|
| 4 | QEC4개 |98.815223%|397MiB|

이 위험 기준에서는 bit 위치가 중요하지 않다: 모든 반경 초과를 실패로 처리하므로 '낮은 비트는 오류가 나도 작다'고 가정하지 않았다. 낮은 비트를 약하게 둔 것은 향후 품질 여유 탐색에 자연스러운 배치일 뿐이다. 큰 직사각형에서 g8은 TEC1개만 넣어도 δ>1%라 all-QEC를 유지해야 한다. Mixed의 최대 checksum 저장량은 QEC와 같아서 전송/계산 절감이 storage 절감은 아니다. Uniform mixed는 TEC/QEC phase마다 실제 폭을 줄이는지에 따라 달라지므로 sweep의 layout 조건을 확인한다.

## 실제 오류 주입 결과

최종 signed128 코드로 기준 p=9.2e-5의 전체 GEMV **1,136회**를 실행했고 실제 주입된 MAJ 오류는208,418,021개였다. 서로 다른 shape/setting을 단일 성공확률 추정의 분모로 합치지 않는다.

| M×N | g2 uniform QEC exact/시도 | g4 uniform QEC exact/시도 | g8 역할별 QEC exact/시도 |
|---|---:|---:|---:|
|256×256|300/300|300/300|300/300|
|1024×1024|16/16|100/100|16/16|
|4096×4096|4/4|32/32|8/8|
|16384×4096|2/2|16/16|4/4|
|4096×16384|6/6|16/16|4/4|

세 all-QEC 계열의1,124회 모두 최종 E2=0이고 DUE/오정답 반환0건이었다. 이 계열에195,121,148개의 MAJ 오류를 주입했으며 checksum 오류도 포함했다. 작은 표본으로부터 큰 행렬의99% 또는99.9%를 통계적으로 확정하지 않는다. 예를 들어 실패0/16은95% 단측 Clopper–Pearson 실패상한17.07497%이고,0/300은0.993608%다. 위의 높은 성공확률 수치는 실제 코드의 반경 내 정정 성질과 확률 모델의 보수적 계산에서 나온다. 각 profile의 CI는 circuit/summary.json에 있다.

부정 결과도 보존했다.

- **4096², g8 역할별 폭, low3 TEC/high5 QEC는4회 중1회 DUE**,3회 exact return이었다. 이것을25% population 실패율로 단정하지 않지만, 반환율을 숨기고3/3 성공이라고 쓰지 않는다. 이 mixed 설정을 기본 추천으로 채택하지 않는다. 적은 표본의 DUE는 조건부 수학 상한을 반증하지 않는다.
- g2 역할별 TEC와 g2 역할별 MIX4의 각각4회 pilot은 exact였지만, 규모별 충분한 통계 검증이 아니며 기본 추천과 분리했다.
- 별도 높은 p=1e-3 부정대조32회에서는12회 DUE,13개 반경 초과 tuple이 발생했다. 이 기록을 기준 BER 분모에 섞지 않는다.
- t+1개 checksum의 실제 MAJ LSB 오류로 다른 codeword에 오정정되는6개 alias를 재현했다. T=0만으로 반경 밖 안전을 보장하지 않는다는 증거다.

H 최대 minor16,651개,13,308개의 반경 내 오류 패턴 복원,7,024개의 primitive scalar/fast 비교,18개 profile의 scalar/event·무오류 검사,기존 Python exact decoder와576개의 독립 received 비교를 실행했다. 정확한 primitive 수는 selftest receipt를 우선한다. UBSan을 적용했고 syndrome/solver 분자/외부 누산의 정수 폭 상한을 별도로 검사했다. 초기 int64 pilot은 최종통계에서 제외하고 provenance를 보존했다.

## 비용과 실제 구현 선택

4096²의 모든8bit QEC 기준. 아래 capture는 데이터와 checksum의 logical payload이며 헤더·alignment·추가 source 이동·회복 제어 traffic을 제외한다.

| 설정 | bit-packed capture | symbol별 byte rounding | 그룹 검사 수 | 외부 shifted 누산 수 |
|---|---:|---:|---:|---:|
|g2 uniform16|1280MiB|1280MiB|67,108,864|134,217,728|
|g4 uniform23|1104MiB|1152MiB|33,554,432|134,217,728|
|g8 역할별 폭|454MiB|496MiB|16,777,216|134,217,728|

큰 두 직사각형은 각 비용의4배다. 원래4096² INT8 W는16MiB이므로 매우 큰 overhead다. g2 uniform의 전체 source padded 저장량은 원W의10배, g4는8.625배(bit-packed)다. g8 역할별 compact check만 원W의254.6875% 추가이며 data를 합하면354.6875%다.

정상 외부 검사 `C y-z`도 무료가 아니다. g4 uniform4096²는9,261,023,232 MAJ, 직접3-scratch-copy 구현에서27,783,069,696 COPY, 정상 검증1,073,741,824 coefficient terms다. 실제 배치에 따른 source read/load, capture/commit 및 유한 decoder/링크/버퍼 service는 추가 비용이고 아직 native timing으로 측정하지 않았다. 현재 시뮬레이터는 DUE 후에도 고정 trace를 끝까지 실행하며, host 실행시간을 hardware latency로 해석하지 않는다.

따라서 **신뢰도를 우선해 구현할 기준은 g2 uniform QEC**이고, **g8 역할별 폭은 실제 독립 폭 실행과 외부 서비스 배치를 확인할 때의 개선 후보**다. 이 결과만으로 속도·에너지 이득이나 실용적인 PIM 우위를 주장하지 않는다. 최종적으로 PuD 내부 누산을 반드시 유지해야 한다면 이 새 설정의 결과를 가져다 쓸 수 없고, 기존 completed-product checkpoint의 낮은 신뢰도 결과가 그대로 남는다.

## 재현·증거 범위

- `sweep/`: 2layouts,5shapes,g1/2/4/8,t1..4 및 여러 L의10,912조건 해석, bit별 혼합과 p 민감도, 비용.
- `quality/`: 실제 full matrix 280입력의 4,760 품질 기록,1,960 prefix 기록, 독립 정수 인증검사.
- `circuit/`: signed MAJ primitive, 실제 syndrome/support decoder, scalar/event 등가성, out-of-radius alias, faultable checksum, full-shape IID 주입. 최종 수와 confidence bounds는 해당 summary를 따른다.
- `audit/`: fixed-bit/carry 반례와 인증식 감사. 매우 비싼 primitive voting 반복부호는 존재 증명 비교일 뿐 선택한 구현이 아니다.

Frozen source/provenance와 실행 명령은 `MANIFEST.json`, 각 폴더 README 및 receipt에 보존한다. Raw CSV는 lossless archive에 보존하며 extraction과 checksum 검증 명령을 제공한다. 골든 결과는 평가에만 쓰며, 경계 밖 오류나 미반환은 버리지 않는다. Native DRAM/RTL, 실제 학습모델 weights/activation·accuracy/PPL, correlated faults, finite decoder service/area/energy는 검증하지 않았다.

## 보존된 결과 열기와 새 실행

원본 결과를 먼저 열려면 campaign 디렉터리에서 실행한다.

```sh
python verify_archive.py
tar -xzf raw_records.tar.gz
python verify_campaign.py
```

새 실험은 `bash run.sh full`로 실행한다. timestamp 하위 폴더를 새로 만들므로 현재 frozen 결과를 덮어쓰지 않는다. `bash run.sh validate`는 solver/primitive/정수폭/인증 검증까지만 새 폴더에서 실행한다. Python3.12.14, NumPy2.3.5, SciPy1.17.0, g++13.3.0 환경을 사용했다. 원본 command·seed·환경과 파일 hash는 각 receipt에 있다.
