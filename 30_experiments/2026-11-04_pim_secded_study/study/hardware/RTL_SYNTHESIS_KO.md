# 실제 generic RTL 합성 추가 결과

2026-11-04. 초기 분석 후 PyPI에서 YoWASP-Yosys를 `hardware/tool_deps`에 격리 설치하여 RTL 생성·고정 입력 SAT 검증·generic 합성을 실제 수행했다. system-wide package나 사용자의 서버 실행은 변경하지 않았다. 초기 `decoder_cost.json`의 `synthesis_run=false`는 분석 모델 자체의 provenance로 유지하고, 실제 실행 근거는 `rtl_trial/SYNTHESIS_SUMMARY.json`, 각 구성의 `receipt.json`, source와 log로 분리한다.

## 실제 합성한 블록

입력 DATA/CHECK tuple에서3개 syndrome을 생성하고, SECDED PASS/CORRECTED/DUE를 분류하며, correction patch의 `location`과 `error_value`를 출력하는 core다. 정상 syndrome도 포함했다. 두 스타일 모두 같은 K와 raw 입력 폭을 사용한다.

- `secded_parallel`: DATA 후보의 두 상수 곱·비교를 병렬 실행한다. H 열의 projective uniqueness 때문에 최대 한 후보만 일치하며, onehot match와 OR로 위치를 만든다. elastic output register가 포함된다.
- `secded_serial`: 정상 syndrome을 저장하고 axis classifier 후 계수 ROM에서 한 후보씩 읽어 두 공유 multiply·비교 경로로 탐색한다. 단일 outstanding FSM이며 정상 검사와 alarm을 동시에 받는 별도 Q16 구조는 아니다.

**제외된 비용:** 전체 tuple 보관, capture, queue, 실제 patch subtraction, materialization-fit guard, 원자적 feedback/writeback, bank route와 CDC. 따라서 이 표를 전체 correction subsystem 면적으로 쓰지 않는다. caller가 patch를 올바르게 적용·범위 검사·commit해야 한다.

## 실제 수치

Flow는 `read_verilog; synth -noabc -flatten -top <top>; opt; stat -json`이다. library mapping과 clock constraint는 없다. primitive 수는 Yosys `$_AND_`, `$_OR_`, `$_XOR_`, `$_NOT_`, `$_MUX_`, FF 계열의 합계이며 비기능 `$scopeinfo`는 제외했다. NAND2 등가 면적, PDK cell 면적 또는 achieved clock이 아니다.

| g | CHECK raw 포트 bits | 내부 word bits | 병렬 primitive | 병렬 FF | 직렬 primitive | 직렬 FF |
|---:|---|---:|---:|---:|---:|---:|
| 4 | 40/40/40 | 42 | **4,655** | 48 | **5,766** | 179 |
| 13 | 40/40/40 | 44 | **17,950** | 51 | **16,247** | 198 |
| 29 | 40/41/41 | 45 | **45,206** | 53 | **38,693** | 206 |
| 61 | 40/47/47 | 48 | **110,558** | 57 | **89,059** | 222 |

g4/g13/g61은 안전한 base128 CHECK lowering의 full raw limb 보존이다. g29는 첫 CHECK에 base128, 두 가중 CHECK에는 source actual range에서 검증한 balanced base256을 사용한 mixed 계약이다. g29의 scalar CHECK MAC 수는2/2/2이며 raw 포트는40/41/41bit다. 다른 representation의 면적을 같은 계약이라고 섞지 않는다.

g4 직렬 core는 작은 상수 곱들이 원래 매우 싼 반면, 직렬용 syndrome/state register와 공유 가변 계수 곱 경로가 추가되어 이 prototype에서는 병렬보다 컸다. 이는 직렬이 항상 작다는 가정의 반례이며 모든 직렬 구현이 열등하다는 뜻이 아니다. moment recurrence·digit-serial shift/add·더 나은 register sharing은 이번 실제 합성 범위 밖이다.

큰 g에서 직렬화가 줄인 면적도 정상 syndrome 경로를 제거한 결과가 아니다. 모든 DATA를 받아3개 가중합을 만드는 비용과 넓은 comparator가 남는다. compact 계수의 소스 폭 최적성과 이 prototype의 gate-level 최적성을 동일시하지 않는다.

## 검증 범위

각4개 구성에 대해:

- 조합 core12개 고정 입력: 정상, CHECK3종, DATA 첫/중간/마지막, 두 DATA, DATA+CHECK, 두 CHECK, raw 포트 최대값. 독립 Python exact decoder의 status/location/error magnitude와 SAT assertions를 대조했다.
- 직렬 FSM6개 고정 입력: 정상, CHECK, DATA 첫/마지막, 두 DATA와 DATA+CHECK. synchronous reset부터 실제 가변 길이 scan을 거쳐 output-stalled 응답을 bounded SAT로 확인했다. g61의61후보 scan도 포함한다.
- 병렬 output protocol4개: 정상·CHECK·DATA의 output-ready 정지 중 응답 유지와, ready 상태의 연속 정상 입력을 확인했다.

총48개 조합 fixture,24개 직렬 fixture,16개 병렬 protocol fixture, **88개 고정 입력 검증**이 통과했다. 이는 모든 입력·모든 handshake 패턴에 대한 universal formal verification이 아니다. arbitrary singleton/two-symbol 전체 보장은 별도의 H3 수학 검증과 exact decoder tests에 근거한다.

직렬 deep SAT는 wide normal logic까지 모든 timestep에 중복해 넣을 때 WASM 예외가 발생했다. 각 fixture의 raw 입력을 묶고 constant-fold한 뒤 같은 FSM을 bounded SAT하여 해결했다. 원래 실패 log를 보존한다. parallel61 priority-mux 초기 생성에서도 WASM stack exhaustion이 발생하여 algebraically unique onehot network로 바꾸고 다시 검증·합성했다. 해당 실패를 설계의 물리 성능이나 실패율로 해석하지 않는다.

## cycle 해석

병렬은 output register1단이며 out_ready가 계속1이면 매 cycle 한 tuple을 받을 수 있다. 이 구조의 긴 combinational 정상 가중합·후보 경로가 목표 MHz를 달성했는지는 측정하지 않았다.

직렬은 raw 수락→syndrome register→CLASSIFY→SCAN(j개)→OUT→ACK→IDLE 구조다. 이번 SAT의 timestep 정의에서는 수락 input을 step2에 주고, 정상/CHECK 응답을 step4, j번째 DATA 응답을 step(j+4)에서 확인했다. 따라서 input-step 기준 응답은 정상/CHECK2cycle, DATA j+2cycle이다. out_ready가 계속1일 때 새 요청 수락 간격은 정상/CHECK3cycle, DATA j+3cycle이다. ACK가 정지하면 그만큼 더 기다린다. 이는 앞서 단순 모델로 선언한 m+3/m+4 또는 기존 PuD calibration을 PIM RTL에 전이한 값이 아니라 이 prototype의 실제 FSM이다.

이 core는 corrected tuple의 syndrome 재검사와 materialization/feedback을 별도 caller 경계에 두므로, 실제 full correction service는 그 비용을 더해야 한다. normal/alarms 분리 파이프라인·공유 정정기·유한 queue를 포함하는 다음 top에서 다시 cycle·처리율·면적을 검증한다.

## 재현

`rtl_toolchain_requirements.txt`는 실제 격리 설치 버전을 고정한다. `rtl_trial/TOOLCHAIN.json`은 Yosys creator와 WASM SHA256를 기록한다. 각 폴더의 `core.v`, normalized `.ys`, log, stat JSON, receipt를 유지한다.

```bash
python3 -m pip install --target hardware/tool_deps -r hardware/rtl_toolchain_requirements.txt
python3 hardware/rtl_synthesis_trial.py --g 4 --family compact --serial-sat --synth
python3 hardware/rtl_synthesis_trial.py --g 13 --family compact --serial-sat --synth
python3 hardware/rtl_synthesis_trial.py --g 29 --family compact --raw-mode mixed --serial-sat --synth
python3 hardware/rtl_synthesis_trial.py --g 61 --family compact --serial-sat --synth
```

실행 cwd는 `pim_abft_study`다. tool_deps와 WASM cache는 다운로드하여 재구성할 수 있어 전달 ZIP에서 제외한다. source/config/log/compact stat/receipt를 보존한다.
