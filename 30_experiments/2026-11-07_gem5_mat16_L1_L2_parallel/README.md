# MAT16 gem5 L=1·2 — 8개 구성, 코어별 병렬 실행

**2026-11-08 상태 갱신:** M0/M1은 L1/2 모두 완료했으나 CHECK_ONLY/P0 네 구성은08:20KST 디스크 여유20GiB guard로 중단됐다. 완료4개 결과·원래 receipt를 보존한다. [사용자 승인 로그 정리·조용한 기본 출력·qualification 재검증](../2026-11-08_gem5_log_cleanup/README.md)을 적용했으며 자동 재실행은 하지 않는다. 이후 새 실행은 상세 HugePage/RowOp 로그를 기본 생성하지 않는다. 원래 source SHA는 변경 전 사본과 logging-only 전환 receipt로 추적하며 과거 inventory는 수정하지 않는다.

2026-11-07 사용자 요청: 기존에 실행 중인 L4/8과 같은 설정으로 L1/2도 실행하고, 구성마다 코어 하나를 배정한다. 본 실험은 **L1/L2 × M0/M1/CHECK_ONLY/P0 = 8개**다. 프로세스마다 서로 다른 physical core의 logical CPU 하나에 affinity를 고정하며, 논리 CPU 하나는 배정하지 않는다. 기존 gem5 프로세스의 affinity·source·binary·cache qualification·입력·output은 변경하지 않는다.

## 기존 실험에서 유지하는 조건

- 기반: [기존 MAT16 실행기](../2026-11-03_gem5_cimd_mat16_gemv/README.md), `gem5-CIMD@f430790813eaefdd092335f1a03c632cb6c53a85`의 event/lifecycle 수정 확장 ELF. simulator를 새로 빌드하거나 공유 metadata를 다시 검증·갱신하지 않는다.
- 4096×4096 signed INT8 W와 x, seed20261103의 **동일한 synthetic fullrange 입력 파일**. 실제 OPT 입력 실험이 아니다. 기존 `run_20261104T145712_042855+0900/fixtures/fullrange/`를 읽기 전용으로 사용하고, 배열을 복제하지 않는다. bytes/SHA와 독립 INT64 W@x를 다시 확인한다.
- DEC g4/r4, 동일 K와 checksum R=KW, 정확 정수 T0. DATA8비트, CHECK10/11/11/11비트, 완성곱과 증가하는 부분합 폭을 유지한다.
- active chip0·한 subarray·16MAT, 각1024행×512열. M0는32DATA 출력/배치, 보호 모드는 DATA8MAT+CHECK8MAT으로16DATA+16CHECK/배치다.128항/MAT·256항/내적 타일·16타일이다.
- 동일8/10/11비트별 순차 명령 발행,4열 단위 reduction/LC/GB,500MHz controller·capture1/normal1/shared alarm1/Q16,40비트 transport, whole-wave ACK 후 부모 진행을 유지한다.
- 본 실험8개는 전부 **오류 삽입 없는 정상 실행**이다. M0는 DATA only, M1은 동일 보호 연산·검사 우회, CHECK_ONLY/P0는 정상 검사 경로를 실행한다. BER/정정 성공확률·모델 PPL 실험과 구분한다.
- ROI는 staging/bit packing·PuD 연산·이동·검사/대기·최종 읽기/drain을 포함한다. R=KW의 사전 생성은 ROI 밖이다. MAT selection/직렬 DDR 이동/capture-feedback controller의 기존 MODEL 범위를 유지하며 전체 RTL·silicon timing 보장은 하지 않는다.

## L1/2 지원을 위한 제한된 변경

원래 실행기의 C++와 DAG는 L4/8/12만 허용한다. 그 파일을 수정하면 실행 중인 원래 campaign의 source hash가 달라지므로 별도 확장본을 둔다.

- [workloads/piec_gemv.cpp](workloads/piec_gemv.cpp): L1/2 허용, 큰 offer wave를 최대256개짜리 descriptor batch로 나누는 wrapper만 추가했다. 원래 산술·배치·폭·checker·이동 코드는 그대로 사용한다.
- [piec_dag.py](piec_dag.py): 독립 DAG의 L1/2 허용만 추가했다.
- [extension_provenance.json](extension_provenance.json): 원본/확장본 SHA와 변경 범위다. simulator·기존 guest는 변경하지 않았다.

L1은128곱×2 MAT half×4 DATA group으로 첫 wave에 **1,024개** descriptor가 생긴다. L2는512개다. 각각4개/2개 batch로 나눠 처리한다. 상위 reduction에서도256개를 넘으면 같은 방식으로 나눈다. **원시 tuple은 계속 MAT에 고정하고, 그 wave의 모든 batch가 ACK된 뒤 부모를 진행**한다. descriptor를 기다리게 하는 것이며 Q16 capture buffer를 늘리는 변경은 아니다. L4/8의256개 이하 wave는 원래와 같은 한 batch다.

보호 모드의 전체 논리 검사 수는 다음과 같다. M1에서는 실제 capture를 우회하므로 논리 위치 수와 실제 capture를 구분한다.

| L | 첫 wave pending descriptor | 전 GEMV 검사 위치 | 정상 CHECK/P0 예상 descriptor batch |
|---|---:|---:|---:|
| 1 | 1,024 | 8,387,584 | 57,088 |
| 2 | 512 | 4,193,280 | 40,704 |

## 실행과 확인

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel

# 백그라운드 실행: 아래 검증을 통과하면 본 실험8개 동시 시작
./run.sh launch

# 현재 최신 run 확인
./run.sh status

# 전경 실행 또는 nohup 방식도 가능
./run.sh full
# nohup ./run.sh full > launch.log 2>&1 &
```

`launch`와 `full`은 각각 새로운 campaign을 만든다. 이미 시작한 run을 확인하려면 `status`를 쓰며 중복으로 실행하지 않는다. `--output /absolute/new/run_directory`로 고유 경로를 지정할 수 있다.

전체/stage 시간 상한과 고정 RAM/AS 상한은 없다. BLAS/OMP는1 thread, 본 실험8개는8개의 서로 다른 physical core에 각각 한 process다. 이는 시뮬레이터의 호스트 병렬 실행이며, 각 시뮬레이션 안의 MAT/검사 엔진 수를 늘리지 않는다. 기존 OS 작업에 대한 exclusive CPU 예약은 하지 않으며 기존 프로세스의 허용 CPU 집합도 바꾸지 않는다. 남은 디스크20GiB guard와 사용자 신호를 처리하고, 실패 결과를 보존한다. 자동 retry/resume은 하지 않는다.

## 실행 전 gate와 결과

1. 원래 동결 source50개와 native build/control 자격·ELF SHA를 대조한다. 같은 source inventory와 allocator/compiler identity로 새 guest/host control ELF를 외부 content-addressed cache에 한 번만 만든다. run마다 source/build를 복제하지 않는다.
2. 독립 DAG로 L1/2의 작은/비정렬/tile 경계와4096항을 검사하고, 원래 L4/8/12 DAG/정수 산술 검증도 통과시킨다.
3. **Host AP/AAP 기능 control12개:** L1/2×4건전 모드+각 single-symbol feedback control, 그리고 N4095 tail의 L1/2 feedback control. 호스트 시간은 native 성능으로 쓰지 않는다.
4. **실제 gem5 control14개:** L1/2 작은16×256 각5개와 원래 L4 네 모드 회귀 검증. L4 결과·checkpoint graph·제품/명령/이동/검사batch 수가 이전 native 결과와 일치해야 한다. L1/2에서는256개 batch 분할·큰 첫 wave·정정 feedback도 실행한다.
5. 모두 PASS하면4096² 본 실험8개를 한 wave에 동시에 실행한다. 각각 exit0/gold·DAG/capture/명령 수·최종 DRAIN을 확인하고, 완료 event마다 manifest를 저장한다. 실행 중 gem5를 잦게 조회하지 않고 blocking wait/as_completed로 완료를 받는다.

run별 폴더는 `runs/run_<KST>/`다. 주요 파일:

- `manifest.json`, `source_hashes.json`, `guest_build.json`, `input_audit.json`, `dag_validation.json`
- `host_controls_receipt.json`, `native_controls_receipt.json`, `validation_receipt.json`
- `full_plan.json`: 여덟 구성과각 CPU의 명시적 대응
- `full/<case>/spec.json`, `execution.json`, `worker_receipt.json`와 `artifacts/gemv_*/`의 실제 command/config/geometry/stdout/result/ROI/lifecycle
- 완료 후 `completion.json`, `DONE` 또는 `FAILED`, `report/RESULTS.md`, `report/completed_cases.csv`, `report/summary.json`

원시 stdout/result는 각 job 완료 시 생성된다. 전체 결과 요약은 마지막 job 종료 시 자동 생성되며, 중간 완료분을 읽기 전용으로 집계하려면 다음을 쓴다.

```bash
./run.sh report
```

실행만 검증하려면 `./run.sh validate`로 새 validation-only run을 만든다. 완료·시작 receipt의 고유 run 경로와 PID/start tick을 확인하고, 전체 campaign이 끝나기 전에는8건 완료로 표시하지 않는다. 기존 L4/8/12 실행 결과·이전 실패 기록·야간 PROPOSED 감사는 그대로 보존한다.

## 최초 준비 기록

최초 `run_20261107T182332_611656+0900`은 host12건 통과 후 상태 조회 CLI가 sibling `.log` 파일을 run 폴더로 선택하는 문제를 발견해 수동 중단했다. 해당 controller의 PID/start tick을 확인하고 그 전용 process group들만 종료했다. 본4096²8구성은 아직 시작하지 않았고 MC 표본은0이다. 원래L4/8 실행·완료결과는 건드리지 않았다. 중단된 native8건은 완료/실패 성능 표본으로 사용하지 않으며 로그와 PARTIAL_OR_FAILED 상태를 보존한다.

`status/report`가 디렉터리와 manifest를 함께 확인하도록 수정하고 새 `run_20261107T182534_844537+0900`에서 검증부터 다시 실행했다. 이는 준비 중 발견한 CLI 수정 후의 명시적 재실행이며 runtime의 자동 retry/resume 기능이 아니다. 유효한 현재상태는 이 run의 manifest/검증 receipt와 job execution이다.
