# VS Code GPT: implement and run this request

요청 범위는 이 폴더 README, PUM_THROUGHPUT, BER_PROTOCOL이다. **APPROVED, NOT RUN** 상태로 시작한다. 기존 실험의 완료 상태를 변경하지 않는다. 새 scheduler·GitHub Actions 야간 실행은 만들지 않는다.

## 1. 실행 계약

VSC에서 최신 main을 가져오고 새 변경/충돌이 있으면 보존·조정한다. repo의 AGENT_WORKFLOW를 따른다. clean third_party checkout에 exact SHA를 pin하고 기존 사용자 checkout에 reset --hard를 하지 않는다. 결과 run root는 `30_experiments/runs/EXP-20261027-02_pum_throughput/`, `.../EXP-20261027-03_pum_sec_to_qec_ber/`, `.../EXP-20261027-04_pim_binomial_ber/`이다. 각 실행은 timestamp 하위 경로로 분리한다.

### Stage A: source/기존 reference 재현

- gem5-CIMD stable SHA `754789f1062b4d1c4d7c51da14a06c8f6175cb0a`. README 기준 작은 timing CPU 예제와 verify.py interpreter 재현. `src/mem/dram_interface.cc`, `abstract_mem.cc`, `ambit_microprograms/`, `configs/cim/cim.py`, `tests/test-progs/cim/src/cim_core.*`를 audit.
- 기존 MIMDRAM source를 MAT-MIMD/LC/GB-MOV 참조로 삼는다. backend가 제공하지 않는 기능을 '지원'이라고 선언하지 않는다.
- C2M §VII/§VIII-C RCA+ECC를 읽고 연산을 같게 유지하는 보호 이식을 구현한다. C2M native simulator를 새로 구축하는 작업으로 전환하지 않는다.
- PIM simulator를 찾거나 설치하지 않는다. 공통 정수 기능 모델은 이 단계부터 독립 개발 가능하다.

### Stage B: exact integer/code/adapter correctness

- Python arbitrary-int golden과 실행 finite-width kernel을 분리하고 product/data/check/syndrome 폭을 계산한다. source multiply n/2n 차이 수정·검증, signed extreme/carry/overflow invariants.
- 작은G4/8에서 t1..4와 r2/4/6/8를 모두 구현·검사한다. data/check single 오류, support≤t, t+1 이상, cancellation/alias negative controls를 포함한다. float rank·checksum-only oracle 금지.
- 큰G QEC에 조합 전수 runtime decoder를 강제하지 않는다. 구조적 scalable decoder 또는 bounded small-G 결과를 명확히 분리한다. 모든 t의 최소 probability 실행은 필수다.
- C2M isomorphic FR codeword, nonlinear parity lifecycle, NOT parity, destructive scratch와 replay exactly-once를 검증한다. 필요한 conservative re-encode adapter를 실제 구현하고 원문 최적 RCA+ECC 이식 여부와 차이를 기록한다.
- 파괴적 primitive interpreter에서 faults를 실제 상태에 반영하고 F→Q를 추적한다. final output flip만으로 대체하지 않는다.

### Stage C: PuM p0 throughput

- tiny GEMV→timing pilot, M0/MP_t/MC_h. 모든 protection work의 op/bytes를 출력하고 functional trace와 timing counts를 맞춘다.
- finite verifier/ECC port, scratch/capacity, gather/writeback, checkpoint/reset/replay와 clock units를 명시한다. overlapping과 warm-up/drain을 검증한다.
- native backend 미완성 시 proxy timing과 native subgate를 분리해 PARTIAL로 둔다. proxy에서 산출한 수치를 hardware/native measured라고 하지 않는다.

### Stage D: PuM SEC/DEC/TEC/QEC 및 PIM BER

- N_ref를 측정해 공통 p grid를 만든다. fixed-F f0..10으로 시작하고 tail≤1e-4까지 확대 또는 directMC 전환.
- actual decoder outcomes를 재가중하고 f≤t 분석식을 measured coverage로 오인하지 않도록 output label을 구분한다.
- full C2M replay/fault-dependent path는 p별 MC. PIEC no retry. first-attempt fixed trace와 adaptive outcome을 같은 N으로 섞지 않는다.
- PIM G61r3 hard-lane support와 accumulator BER, storage BER를 별도 패널로 실행한다. 물리 mapping 미검증이면 MODEL label 유지. PIM timing·native simulator 도입은 이번 범위 밖.
- conditional correction numerator/denominator, tail, MC CI와 SDC upper bound를 구현한다.

### Stage E: selective scaling/분석

- pilot 결과에서 decision-relevant config만 main scale로 확장한다. 전체 Cartesian product 실행 금지.
- t4의 >64bit/decoder 비용 때문에 작은 case만 끝나면 이를 partial로 숨기지 않고 tiny success, scalable BLOCKED를 따로 보고한다.
- 결과·실행시간·환경·commit/hash와 남은 구현 작업을 저장하고 해당 EXP 상태를 RUNNING/DONE/PARTIAL/BLOCKED로 정확히 갱신한다. 큐의 기본 상태 vocabulary에 없는 PARTIAL은 `RUNNING/PARTIAL completed` 또는 `BLOCKED with completed subgates`처럼 설명하고 전체 DONE으로 바꾸지 않는다.

## 2. 구현할 CLI와 코드 구조

아래는 **VSC가 구현할 인터페이스 계약**이며, 현재 존재하는 simulator 실행 명령이라고 주장하지 않는다.

```bash
python3 run_experiments.py --experiment EXP-20261027-02 --stage bringup --jobs 4
python3 run_experiments.py --experiment EXP-20261027-02 --stage pilot --config configs/pum_throughput.json
python3 run_experiments.py --experiment EXP-20261027-03 --stage pilot --config configs/pum_ber.json
python3 run_experiments.py --experiment EXP-20261027-04 --stage pilot --config configs/pim_ber.json
python3 run_experiments.py --experiment EXP-20261027-03 --stage main --resume <run-dir>
```

구현 추천 모듈: exact_gemv, code_construction, golden_decoder, scalable_decoder, primitive_rows, c2m_adapter, pim_mac_model, event_trace, timing_adapter, fault_sampler, aggregate_ci, plots. API는 backend의 존재 여부에 의존하지 않게 분리한다. dependency·compiler 요구는 실제 사용한 것으로 기록한다.

현재 바로 실행 가능한 보조 명령:

```bash
python3 tools/selfcheck.py
python3 tools/binomial_sweep.py plan --n 10000 --p 0 1e-6 1e-4 --t 4 --max-f 10
python3 tools/binomial_sweep.py reweight --n 10000 --p 1e-6 1e-4 --input <actual-strata.csv>
```

마지막 명령의 CSV는 실제 기능 실행으로 생성해야 한다. fake sample output을 연구 결과로 올리지 않는다. helper의 completion ranges는 missing strata만 계산한다. 추가 조건부 지표/CI는 aggregate_ci에서 구현한다.

## 3. 기본 resource budget

서버 가용 CPU/RAM을 먼저 확인한다. 기본 jobs=min(8,available cores), startup4, 물리 RAM의 절반 이하에서 peak aggregate usage를 유지한다. 전용 GPU는 필요 없다. 타인 프로세스를 종료하지 않는다.

- source build: 먼저 small -j4, timeout30min; 실제 dependency/환경 문제 기록.
- bringup/proof: EXP당 max30min CPU wall budget, 대형 raw trace 생성 금지.
- pilot: EXP당 wall1h, compact outputs≤500MiB 목표. 모든 t를 작은 case에서 우선 확인한다.
- main: pilot 시간/메모리로 비용을 추정하고 EXP당 기본4h configurable cap. 명세 범위의 main scaling은 새 승인 질문 없이 진행 가능하되 resource cap을 넘길 자동 무제한 증설은 하지 않는다.

이 시간은 소요시간 예측이 아니라 초기 실행 안전장치다. cap에 도달하면 부분 결과·재개점·필요 추가 예산을 남긴다. 구체적 성능/자원 측정 없이 '몇 분 내 완료'라고 보고하지 않는다. 밤에 별도 실행되도록 자동화하지 않는다.

## 4. 완료 기준

- p0 functional result exact; checksum 경로 독립 계산; 유한폭과 golden 계약 일치.
- PuM 모든 t=1..4에서 작은 exact-code proof/decoder/fault propagation 통과. 큰 설정 미검증은 별도 표기.
- C2M RCA-style adaptation의 no-fault FR·parity chain·replay 관문 통과. 원문 방법과 conservative fallback 차이 공개.
- p0 timing overhead+추가 MAJ/AP/AAP/move/ECC/encode breakdown 생성. BER-dependent PuM goodput 제공.
- PuM/PIM binomial analysis·measured F→Q·actual outcome 곡선을 분리 생성. fixed-N reweight/directMC 교차 검증과 tail/CI 포함.
- PIM 61+3에서 checksum errors·persistent lane reuse 포함; simulator-specific throughput 주장은 없음.
- 원래 요청의 3개 EXP마다 RESULT_ANALYSIS/LIMITATIONS, 재현 명령, exact source/config hashes, 요약 CSV와 figure 제공.

미구현 native 경로, decoder 가속 또는 conservative cost 가정이 남으면 성공한 subgate와 한계를 함께 보고한다. helper selfcheck나 과거 MODEL PASS를 새 실험 완료로 바꾸지 않는다.
