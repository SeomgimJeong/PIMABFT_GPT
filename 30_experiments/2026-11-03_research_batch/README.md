# 2026-11-03 승인 실험 실행

**11월4일 종료 확인:** [결과 및 실패 분석](RESULTS_20261104.md). MAT16 native run은 이동검증에서중단되어4096²는미실행이다. 아래명령은원래실행방법이다.

이번 요청은 아래 두 실험을 한 번씩 순서대로 실행한다. 새 scheduler, 자동 재시도, 새 Monte Carlo는 만들지 않는다.

| 순서 | 실험 | 실행 내용 |
|---|---|---|
| 1 | [EXP-20261103-01](../2026-11-03_node_ready_trace_audit/README.md) | 종료된 DEC g4/L1 benchmark0의 저장 trace와 정수·protocol 검증. 원래 producer를 재실행하지 않는다. |
| 2 | [EXP-20261103-02](../2026-11-03_gem5_cimd_mat16_gemv/README.md) | pin된 gem5-CIMD 빌드, 실제 signed PuD 산술·MAT 이동·allocator 검증, 작은 GEMV, 4096² L4/8/12 및 정정 연동. |

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-03_research_batch
./run.sh --plan                      # 명령/출력/자원만 확인, 실행 없음
nohup ./run.sh > launch.log 2>&1 &   # 전체를 한 번 실행
```

`--cache /absolute/path/to/cache --build-jobs 2`를 지정할 수 있다. 기본 simulator cache는 저장소 바깥 `../.cache/gem5-CIMD-mat16-f430`다. 소스·빌드·fixture는 run마다 복사하지 않으며, fixture와 로그만 고유 output에 생성한다. gem5 큰 빌드 트리와 원시 simulator 통계는 Git에 통째로 넣지 않는다.

시작 즉시 `30_experiments/runs/EXP-20261103_research_batch/batch_<시각>/manifest.json`에 두 실제 출력 경로와 PID/start_tick을 저장한다. 각 실험 폴더의 manifest/receipt가 단계·완료·부분·실패를 구별한다. batch의 `FINISHED_REVIEW_REQUIRED`는 모든 연구 질문이 해결됐다는 뜻이 아니다. 원래 trace의 물리 storage/handshake 증거가 부족하면 첫 실험은 `PARTIAL_RECONSTRUCTABILITY_GATE`로 남고, 독립적인 gem5 실험은 계속한다.

CPU affinity에서 논리 CPU 한 개를 예약한다. 기본 gem5는 **1개**, 빌드는 **2 threads**이며 BLAS/OpenMP는1이다. 이 실험을 gem5 63개로 복제하지 않는다. 전체/stage 시간과 고정 RAM/AS 상한은 없다. 디스크 잔여20GiB 보호 및 실험별 출력 보호는 유지한다. 종료된 옛 DEC/SEC 결과와 frozen source는 수정하지 않는다.

로그를 자주 확인할 필요는 없다. 이 실행에는 완료 후 GPT를 자동 호출하는 서비스가 없다. 사용자가 완료 후 수동으로 정리·분석·push를 요청하면 저장된 receipt를 바탕으로 처리한다. 전체 재현은 위 명령, 개별 재현은 각 실험의 `run.sh`와 run에 생성된 `reproduction.sh`를 사용한다. 같은 `--output`을 덮어쓰지 않는다.
