# 실제 MAJ 오류 및 T=0 decoder 검증

이 디렉터리는 **signed INT8, 입력 비트별 기여 분리, L=1, 외부 정확 정정·누산, no retry** 설계의 기능 시뮬레이션이다. native DRAM이나 학습된 모델의 정확도 실험이 아니다. 모든 숫자는 이 디렉터리의 실행 결과이며 이론적인 전체 반경 확률은 상위 `sweep/` 결과와 별도다.

## 회로와 실행 의미

각 입력 비트 `h`와 항 `j`에서 data 값 `W[i,j] * bit(x[j],h)`를 만든다. 각 signed coefficient 비트는 독립적인 `MAJ(source_bit, input_bit, 0)` 한 개로 계산한다. 체크 계수는 기존 positive moment 코드 `C[a,i]=(i+1)^a`, `R=CW`이다. 체크도 똑같이 faultable MAJ를 사용한다.

`QEC_UNIFORM`은 모든 data/check 역할을 해당 그룹의 최대 signed source 폭으로 sign-extend하고 **패딩된 sign 비트까지** MAJ 오류에 노출한다. g2는16bit, g4는23bit. `QEC`는 역할별 독립 폭이며 g8의 data8bit, checks11/14/16/19/22/24/27/30bit를 그대로 계산한다. 역할별 실행 폭은 별도 물리 스케줄을 요구하며 uniform layout으로 해석하면 안 된다.

MAJ fault는 한 active bitline sense 결과를 뒤집고 scratch 세 행을 모두 동일하게 덮어쓴다. 원본 W/x/R, 복사·상수·제어·capture, 외부 decoder/누산은 정상이라는 명시적 경계다. scratch를 다음 bit 계산 전에 새로 로드하므로 각 cone은 분리된다. XOR로 임의의 최종 출력 오류를 대신 주입하지 않는다.

큰 trace는 정확한 event-driven 실행이다. 고정된 전체 MAJ site 집합에서 geometric skipping으로 IID Bernoulli fault 위치를 뽑는다. 아무 fault가 없는 tuple은 소스로부터 정수 분배법칙을 적용해 빠르게 누산한다. **fault가 닿은 모든 tuple은 received 값만 받는 실제 정수 decoder를 실행한다.** 오류가 없는 것으로 알려진 tuple의 대수적 생략은 oracle 정정이 아니다. 정답은 별도 평가 루프에서만 사용한다. faulted tuple에 대해 Q나 정답을 보고 자동 복원하는 코드가 없다.

정정된 기여는 외부에서 `1,2,4,8,16,32,64,-128`의 signed 비트 가중치로 더한다. 외부 누산은 `__int128`을 사용해 반경 밖 miscorrection의 큰 값까지 overflow 없이 평가한다. 최악의 임의 반환 tuple에 대한 solver/누산 상한도 독립적으로 계산했다. syndrome 최대52 signedbits, solver 분자 최대63 signedbits, N<=16384 외부 누산 최대85 signedbits다. 이 폭은 하드웨어 구현 비용으로 별도 산정해야 한다.

DUE가 한 번이라도 생기면 전체 GEMV 출력은 반환하지 않는다. 고정 schedule은 끝까지 실행하므로 전체 attempt 노출 수를 보존한다. 재시도는 없다. `E2`는 반환된 결과에서만 계산하고 DUE는 `nan`으로 기록한다.

## 검증

- 기존 `exact.py`의 정수 support solver를 그대로 export했다. vendored 파일은 원본 GitHub blob `30_experiments/2026-10-27_pum_throughput_ber_request/src/codes/exact.py`의 코드와 같으며, 로컬 snapshot 생성 시 추가된 마지막 newline 1개만 다르다. 이1byte를제거한GitblobSHA는 `6f6afcfd4928e0e589e3c967247d86c815f0b1a7`로원본과일치한다. 로컬 SHA256과변환기록은 `proof_receipt.json`에 있다.
- g2/4/8, t3/4의 H 최대 minor **16,651개**를 정확 정수로 확인했다.
- support<=t의 모든 위치 조합과 세 가지 오류 크기 패턴: **13,308개** 정정 성공.
- scalar destructive-MAJ와 가속 mask 실행: **7,024개** primitive 사례 일치.
- 18개 layout/strength 조합에서 gate-scalar/event 경로 일치 및 p=0 결과 정확.
- 기존 Python decoder와 C++ decoder의 **576개** received tuple에서 status와 전체 복원 값 일치. 반경 밖 사례도 포함한다.
- UBSan 실행 통과. `independent_validation.json`은 반환폭 전체를 사용한 정수 중간값 상한을 보존한다.
- **반경 밖 잘못정정도 6개 확인했다.** 참 bit 기여가0일 때 t+1개 checksum의 MAJ bit0를 뒤집으면, 잘못된 data0=1을 포함하는 다른 코드워드로 정정될 수 있다. T=0와 healthy decoder가 무조건적 보장을 주지 않는 실제 반례다.

## 최종 기준 p=9.2e-5 실험

`trials.csv`의 총 **1,136회**는 각기 W/x와 fault stream을 새 seed로 생성했다. 여러 크기·설계를 합쳐 하나의 성공률을 주장하지 않는다. 다음은 각 조건별 결과다.

| 설계 | 행렬 | 횟수 | 정확 반환 | DUE |
|---|---:|---:|---:|---:|
| g4 QEC uniform23 |256×256|300|300|0|
| g4 QEC uniform23 |1024×1024|100|100|0|
| g4 QEC uniform23 |4096×4096|32|32|0|
| g4 QEC uniform23 |16384×4096|16|16|0|
| g4 QEC uniform23 |4096×16384|16|16|0|
| g2 QEC uniform16 |256×256|300|300|0|
| g2 QEC uniform16 |1024×1024|16|16|0|
| g2 QEC uniform16 |4096×4096|4|4|0|
| g2 QEC uniform16 |16384×4096|2|2|0|
| g2 QEC uniform16 |4096×16384|6|6|0|
| g8 QEC 역할별 폭 |256×256|300|300|0|
| g8 QEC 역할별 폭 |1024×1024|16|16|0|
| g8 QEC 역할별 폭 |4096×4096|8|8|0|
| g8 QEC 역할별 폭 |16384×4096|4|4|0|
| g8 QEC 역할별 폭 |4096×16384|4|4|0|
| g8 하위3bit TEC/상위5bit QEC, 역할별 폭 |4096×4096|4|3|**1**|
| g2 전bit TEC, 역할별 폭 |4096×4096|4|4|0|
| g2 하위4bit TEC/상위4bit QEC, 역할별 폭 |4096×16384|4|4|0|

기준 전체 실행에서 gate 오류208,418,021개(data61,614,276/check146,803,745개)를 주입했다. 실제 decoder에 들어간 touched tuple206,135,297개 중206,135,296개를 정확 정정했고1개는DUE였다. 기준실험에서 잘못 accept한 tuple은0개였다. 이것은 작업량 및 관측 결과이며, 이질적인 조건을 합친 신뢰도 증거가 아니다.

g8 mixed의 실패를 삭제하거나 다른 설정과 합치지 않았다. 해당DUE의 완전 재현 seed는 `fixture_seed=35261075`, `fault_seed=1381191632`이며 `trials.csv`에 있다. 남은3회는정확 반환했다. 표본4개로 실패 확률25%를 모집단 사실처럼 단정할 수도 없고, 모두 안정적이라고 판단할 수도 없다.

각 조건의 `P(DUE or returned E2>1%)` 단측95% Clopper–Pearson 상한은 `summary.json`에 있다. 300회에서0회이면0.993608%이지만, 32회에서0회는8.93682%,16회에서0회는17.07497%다. **큰 행렬의 이 MC 횟수만으로99%를 입증하지 않았다.** 모델 전체 확률 보장은 독립 오류·정상 외부 경계와 별도 수학적 계산에 의존한다.

높은 오류율 부정대조군 `p=1e-3`, g4uniform23,256²,32회는12회DUE/13개DUE tuple을 보였다. `stress_p1e-3.csv`에 보존했고 기준p 결과와 합치지 않는다.

## 재현

필요 도구: Python3, SciPy(신뢰구간), C++20 g++. NumPy는 이 회로 실험에서 필요하지 않다.

```sh
python prepare_solvers.py
g++ -std=c++20 -O3 -Wall -Wextra -Werror simulator.cpp -o simulator
g++ -std=c++20 -O1 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all simulator.cpp -o simulator_ubsan
./simulator_ubsan solvers.txt selftest > selftest.json
python validate_and_run.py
./simulator solvers.txt run 256 256 4 QEC_UNIFORM 32 99812026 0.001 > stress_p1e-3.csv
```

seed, fixture생성법, 정확한 커맨드와컴파일러/파일hash는 `summary.json`에 있다. `vendor/exact.py` import경로만 독립 배포용으로 바꾼 이력은 `portability_edits`에 명시했다. 같은 파일 bytes를 import하고 독립 검증을 재실행했다. `int64_pilot_*`는최종128bit누산검증이전의중간실험으로최종통계에포함하지않았다.

**미검증:** 실제 DRAM의상관오류·MOV오류·외부logic오류·물리배치·성능/에너지/면적, 학습모델의실제weight/activation과accuracy/PPL. 이 결과는해당조건을검증했다는주장이아니다.

## 일부 비트만 계산하는 설계의 통합 검증

`adaptive_simulator.cpp`는 위의 고정된 `simulator.cpp`를 include하여 동일한 실제 MAJ·decoder를 사용한다. g4/QEC/uniform23/L1을 유지하고 입력 비트를 sign bit부터 하위 비트로 진행한다. 매 plane을 실제 정정·외부 누산한 뒤, 관측된 prefix로만 다음 인증을 판정한다.

`S_i = sum_j |W_ij|`, `d = max_j(x_j mod 2^h)`라고 하면 남은 기여의 L2 크기는 `B = d sqrt(sum_i S_i^2)` 이하이다. 따라서 **`101^2 d^2 sum_i S_i^2 <= sum_i observed_prefix_i^2`이면 남은 h개 입력 LSB를 계산하지 않고 반환**한다. 통과하지 못하면 아직 계산하지 않은 다음 plane으로 진행한다. 이미 한 계산을 재시도하지 않는다. source W/x와 관측 prefix만 정책에 사용하고 gold는 평가기에만 존재한다.

비교는 정확 정수이며, 잘못정정된 큰 prefix까지 처리하도록 제곱을 threshold에 포화시키는 정확 비교를 쓴다. 각 plane은 미리 정해진 독립 seed를 사용하므로 조기 종료가 다음 plane의 fault 집합을 바꾸지 않는다. 실행하지 않은 plane의 비용·오류는 계산하지 않는다. 참 prefix가 정확한 반경 내 사건에서 인증은 상대L2<=1%를 결정론적으로 보장한다. 이 prefix 정확성의 확률에는 기존 전체8plane 반경 상한을 그대로 적용해도 보수적이다.

총24회(무오류9회+기준p fault15회)를 실행했다. fault가 있는 실행에서 총11,741,132개 MAJ 오류를 주입했으며 DUE/wrong acceptance는0개였다. 같은 입력으로 수행한 무오류/faulted9쌍에서 선택한 정밀도와 결과가 일치했다.

| 입력/가중치 가족 | 4096×4096: 생략 비트 / 상대L2 | 4096×16384: 생략 비트 / 상대L2 |
|---|---:|---:|
| signed INT8 fullrange |0 / 0%|0 / 0%|
| W=0..127, x=100..127 |1 / 0.443841%|1 / 0.445354%|
| signed fullrange W, 짝수 x |1 / 0%|1 / 0%|

256²에서는 각 가족별 fault3회씩 실행했으며 positive 가족의 최대 상대L2는0.476451%였다. fullrange는항상8bit전체가필요했다. 특정한positive/even입력에서1개plane을생략한사실을일반LLM에서12.5%성능절약이라고확대하지않는다. `S_i` 사전계산·저장, 잔여입력범위와 관측norm 계산 비용도 실제구현에서추가해야한다.

아래 명령으로 통합 실험을 재현한다. 상세 seed/명령/sourcehash는 `adaptive_summary.json`, 개별 결과는 `adaptive_trials.csv`다.

```sh
g++ -std=c++20 -O3 -Wall -Wextra -Werror adaptive_simulator.cpp -o adaptive_simulator
g++ -std=c++20 -O1 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all adaptive_simulator.cpp -o adaptive_simulator_ubsan
./adaptive_simulator_ubsan selftest > adaptive_selftest.json
python run_adaptive.py
```
