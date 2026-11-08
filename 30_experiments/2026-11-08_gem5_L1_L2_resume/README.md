# L1/2 미완료 CHECK_ONLY·P0 네 구성 병렬 재실행

2026-11-08 사용자 요청에 따라 디스크 guard로 중단된 **L1 CHECK_ONLY/P0, L2 CHECK_ONLY/P0**만 새 출력 폴더에서 재실행한다. 구성마다 서로 다른 physical core의 logical CPU 하나를 배정해 **4 process / 4 core**로 동시에 실행한다. CPU 하나는 예약하고 기존 L12 P0의 affinity·프로세스를 변경하지 않는다. gem5 주 simulation은 단일 thread이므로 한 구성에 CPU를 여러 개 배정해 내부 연산을 분할하지 않는다.

기존 [L1/2 실행](../2026-11-07_gem5_mat16_L1_L2_parallel/README.md)의 완료된 M0/M1 네 구성은 receipt·exit0·출력/gold·stdout/ROI SHA를 확인해 그대로 재사용한다. 이전 실패·부분 결과와 source inventory를 덮어쓰지 않는다. 재시작은 중단 시점의 내부 state checkpoint에서 이어가는 방식이 아니라 **중단된 구성 하나를 처음부터 다시 실행**하는 방식이다. 성공한 구성을 다시 계산하거나 중복 완료로 집계하지 않는다.

## 조건과 검증

- 같은4096²synthetic signedINT8 W/x·seed20261103·R/gold 파일을 읽기 전용 재사용한다. 실제 OPT 입력 실험이 아니다. 파일 전체 SHA를 대조하고4096개 INT64 W@x를 독립 재계산한다.
- 기존 g4/r4 DEC·MAT16·128항/MAT·256항/내적 타일·동일 growing width·L1/2 검사 DAG·Q16/controller/transport MODEL을 유지한다. 본 실험은 오류 삽입 없는 정상 경로다.
- 이전 guest/native ELF를 **동일 SHA 그대로 재사용**하며 simulator·guest를 다시 빌드하지 않는다. source와 배열을 run별로 복제하지 않는다.
- 기존 host12/native14 및 L4 matched regression의 성공·source/guest binding을 확인해 재사용한다. 별도로 직전 [로그 정책 수정의 unit9/native5 재검증](../2026-11-08_gem5_log_cleanup/README.md) qualification이 현재 caller/ELF와 일치해야 한다. 이번 continuation에서 기존 검증14개를 다시 실행했다고 주장하지 않는다.
- 과거 source56개는 그대로이거나 SHA로 한정된 검증 완료 logging-only 전환이어야 한다. 새 source·재사용 검증·ELF·입력의 결합은 `source_hashes.json`, `resume_validation.json`에 저장한다.
- HugePage/RowOp 상세 로그는 OFF다. 작은 stdout·command/config·geometry·ROI·stats·lifecycle·최종 result는 저장한다. 전체/stage 시간과 고정 RAM/AS 상한은 없고20GiB free-disk guard는 유지한다. OMP/BLAS1이며 자동 retry/resume은 없다.

## 실행

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-08_gem5_L1_L2_resume

# 읽기 전용: 완료 재사용4개·중단 재실행4개 확인
./run.sh plan

# 백그라운드 시작; 기존 run을 덮어쓰지 않음
./run.sh launch

# 상태 및 완료분 집계
./run.sh status
./run.sh report
```

`./run.sh` 또는 `./run.sh full`은 전경 실행이다. `--from-run /absolute/prior/run`과 `--output /absolute/new/run`을 지정할 수 있다. 성공 receipt가 있는 구성·아직 live인 이전 worker는 중복 실행하지 않는다. 기본 이전 run은 `2026-11-07_gem5_mat16_L1_L2_parallel/runs/run_20261107T182534_844537+0900`이다. 그 run의 disk-guard 중단과 예상된 네 구성인지 확인하고 source/행렬/상태가 다르면 fail-closed한다.

run마다 `manifest.json`, `resume_binding.json`, `resume_validation.json`, `full_plan.json`, job별 `full/<case>/`가 생긴다. 같은 worker·controller의 process ownership, source 검증과 명령/ROI/DRAIN 감사 코드를 재사용한다. 완료는 blocking wait/as_completed event로 받아 저장하며 빈번한 live polling은 하지 않는다.

완료 후 `report/RESULTS.md`, `report/completed_and_reused.csv`, `report/summary.json`에 **이전 M0/M1 네 구성 + 새 CHECK/P0 네 구성**을 함께 정리한다. 이전 결과와 새 결과의 origin 및 receipt SHA를 구분한다. 전체4개가 끝나기 전 중간 시간을 최종 ROI로 쓰지 않는다. 최종 `completion.json`/`DONE` 또는 `FAILED`를 확인한다. 새 Monte Carlo 표본은0이며 기존4개의 성능 구성을 추가 표본처럼 재집계하지 않는다.

```bash
python3 -m unittest test_resume.py
```

네 선택 검증은 완료 재사용, live worker 중복 차단, PASS/exit 불일치 차단, 누락·중복 configuration 차단을 확인한다.
