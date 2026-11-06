# EXP-20261103-02 — gem5-CIMD MAT16 GEMV

**2026-11-06 관측 — RUNNING, 전체미완료.** [최신 source/config·결과·live PID 검증 snapshot](../publication/2026-11-06_local_L1_L2_and_gem5/README.md). native smoke15case와full-size L4 M0/M1/CHECK_ONLY_HEALTHY3case가완료했고L4 P0_FULL은실제gem5프로세스가계속실행중이다. PID/start tick으로controller identity를확인했다. 원본·실행을변경하지않았고stage/runtime시간상한을추가하지않았다. 아래이전인계/미실행/실행중설명은각당시기록이며최신상태는원본run manifest와live process를확인한다. 부분case결과를전체완료/완전native corrector구현으로해석하지않는다.

**11월4일 수정 재실행: 실제 native 이동·정정 gate PASS, 작은 GEMV 진행 중.** [수정 및 재검증](../2026-11-04_mat16_event_repair/VALIDATION_20261104.md),[실행 wrapper](../2026-11-04_mat16_event_repair/README.md). 새 run은 `run_20261104T145712_042855+0900`이며 작은15case가 통과하면4096² 본 실험으로 진행한다. 아래 실패 상태는 보존한11월3일 run의 기록이다.

**최신 상태: PARTIAL_OR_FAILED.** 11월3일23:48KST에 native 이동 검증의 event-counter assertion으로 종료했다. 빌드·allocator·signed 산술control은 통과했고4096² GEMV는 아직 실행되지 않았다. [11월4일 사후 분석](../runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900/postrun_review_20261104/RESULT_ANALYSIS_KO.md)과 [재현 가능한 저장결과 검증](../2026-11-04_mat16_run_review/README.md)을 확인한다. 아래 실행 방법은 원래 gate를 재현하며 결함 수정·재검증은 후속 작업이다.

실제 native 실행을 위한 코드와 단계별 gate를 구현했다. **실행 상태는 run의 manifest/receipt로 확인한다.** 아래 원래 인계 문서의 NOT_STARTED·미구현 상태는 구현 전 snapshot이며, 기능 reference 통과만으로 native 성공을 선언하지 않는다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-03_gem5_cimd_mat16_gemv
./run.sh doctor     # 환경/자원 읽기 전용 점검
./run.sh full       # 전체 한 번; 기본 명령도 full
```

두 새 요청을 순서대로 실행하려면 [batch run.sh](../2026-11-03_research_batch/README.md)를 사용한다. 위 개별 full과 batch를 동시에 시작하지 않는다. 같은 campaign의 중복 실행은 lock으로 거부한다.

| 파일·폴더 | 역할 |
|---|---|
| `run.sh`, `runner.py` | 공개 실행 인터페이스, 단계 gate, 고유 출력, PID·source SHA·자원 기록 |
| `gem5/native_driver.py` | upstream pin·patch 검증, pristine/확장 빌드, 실제 gem5 및 guest 실행 |
| `gem5/patches/` | upstream에 적용하는 연구 확장 diff와 파일별 SHA256 |
| `gem5/configs/piec_gemv.py` | TimingSimpleCPU, cacheless DDR4, MAT16/1024-row 구성 |
| `workloads/piec_gemv.cpp` | signed 완성곱·모든 reduction·LC/GB 이동·checkpoint를 발행하는 guest |
| `src/` | portable W/x/R/gold fixture, AP/AAP 기능 reference, DAG·layout·protocol 검증 |
| `validation/` | 독립 비교·negative controls·host command-sequence gate. native 결과와 구별 |
| `report.py` | 저장 receipt만 읽어 CSV·JSON·한국어 실행 요약 생성 |
| [VSC_TASK.md](VSC_TASK.md) | 원래 요청과 A–F 검증·게시 계약 |
| [SOURCE_AUDIT.md](SOURCE_AUDIT.md), [CORRECTION_CONTRACT.md](CORRECTION_CONTRACT.md) | upstream 한계 및 정정 서비스 계약 |
| [논의 기록](../../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md) | 물리 배치와 설계 선택의 배경 |

## 실행 순서와 판정

1. 정적 mapping/DAG/폭 검증과 allocator256 거부 control.
2. signed 8×8 전수65,536쌍 및 CHECK10/11, wide ADD의 AP/AAP 기능 reference, fixture/DAG/layout/protocol, 기존 RTL의 독립 cycle reference.
3. `tud-ccc/gem5-CIMD` **f430790813eaefdd092335f1a03c632cb6c53a85** pristine build 보존 → 연구 patch 적용 → 증분 빌드·guest 컴파일.
4. 같은 guest 명령 순서의 독립 HOST functional control, 실제 native allocator·산술·MAT 이동·checkpoint controls. HOST control은 timing 결과가 아니다.
5. 16×256 작은 native GEMV의 L4/8/12·네 모드와 별도 오류 주입 control.
6. 독립 fullrange4096² fixture와 cancellation/negative·4095-tail controls로 실제 native full run. 실행 receipt가 실제4096² 완료를 증명해야 완료 필드를 세운다.

어느 단계든 실패하면 이후 dependent 단계는 실행하지 않고 원인·완료부분을 보존한다. host GEMV 또는 고정 지연 replay를 native GEMV로 대체하지 않는다. 과거 graph-IID Monte Carlo의 RNG·AP graph가 이번 microprogram과 다르므로 과거 품질 확률/알람 trace를 이번 실제 native 오류 결과로 전이하지 않는다. 해당 호환성·trace timing 연구가 미완료이면 명시적으로 OPEN/PROXY로 남긴다. 전체 계약 완료와 native p=0 GEMV 완료는 구별한다.

## 구성과 MODEL 경계

signed INT8 W/x, DEC g4 compact K,16MAT×512열×1024행, chip0 compute, L4/8/12의 서로 다른 checkpoint DAG다. M0는16MAT DATA, M1은 matched DATA/CHECK compute·correction bypass, CHECK_ONLY_HEALTHY는 실제 정상 capture, P0는 검증·정정·feedback 경로다. 별도 단일 오류 control은 protocol 검증용이며 새 MC 표본이나 품질 확률이 아니다.

AP/AAP 및 선택된 MAT의 bitplane 변경은 실제 확장 gem5에서 수행한다. 다음은 명시적 MODEL이다.

- MAT/chip 선택의 추가 제어 지연을0으로 놓는 기능 mask 모델.
- LC/GB의 실제 DDR read/RMW/write 직렬 전송 모델. 보정된 HFF 회로 지연이 아니다.
- 500MHz 가정 정정 서비스, finite Q16, cohort barrier·full-tuple feedback. 실제 PDK clock/전체 RTL transport 동치 검증이 아니다.

## 출력·재현

기본 출력은 `30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_<시각>/`다. `--output /absolute/new/path`로 바꿀 수 있으며 기존 폴더는 덮어쓰지 않는다.

- `manifest.json`: 단계/완료/부분/실패와 실제 자원.
- `source_hashes.json`, `experiment_spec_snapshot.json`, `environment.json`, `reproduction.sh`: 재현 근거.
- 각 단계의 `command.json`, `execution.json`, stdout/stderr: 정확한 실행 명령·exit·로그 SHA.
- `native_*/artifacts/`: upstream/patch/binary SHA, 실제 simulator config/stats/readback/ROI/case receipt.
- `fixtures/`: row-major W.i8, x.i8, R.i16le, golden.i64le, shape/endian/RNG/SHA manifest. 모든 모드가 같은 fixture를 사용한다.
- 종료 후 `completion.json`, `EXPERIMENT_SUMMARY.json`, `native_cases.csv`, `RUN_ANALYSIS_KO.md` 자동 생성. 실패도 보존한다.

기존 출력을 재분석만 하려면 `./run.sh report --output /absolute/existing/run`을 사용한다. run마다 소스나 simulator 빌드 트리를 복제하지 않는다. 기본 외부 cache는 저장소 옆 `../.cache/gem5-CIMD-mat16-f430`, 변경은 `--cache` 또는 `PIMABFT_GEM5_CACHE`다.

gem5는1프로세스, 빌드는2threads부터 시작하고 CPU affinity 중1개를 예약한다. `../core_config.txt`를 존중한다. 전체/stage/tool 시간·고정 RAM/AS 상한은 없다. 디스크 잔여20GiB 보호는 유지한다. 새 scheduler나 암묵적 자동 재시작은 없다.

의존성은 Python3, C++20 지원 g++, git, gem5 빌드의 SCons 및 개발 library, 기존 RTL reference용 `iverilog`/`vvp`다. 이번 서버는 Ubuntu22.04, Python3.10.12, g++12.3.0이다. native driver의 dependency/doctor receipt와 실제 build 로그를 함께 보존한다. cache를 새로 만들 때도 같은 upstream pin과 추적된 patch에서 빌드하며, 전역 system package를 임의 교체하지 않는다.
