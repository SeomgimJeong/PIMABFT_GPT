# 작은 DEC 그룹의 fixed2000 확인 — EXP-20261102-02

**DONE — 2026-11-03 07:50 KST,12셀×2,000=24,000 confirmation.** 독립 감사·입력 pairing·MODEL·generic RTL·최종 요약 PASS. [결과 분석·품질표·검증·원본 경로](../publication/2026-11-05_execution_update/README.md). 사용자 요청으로 실행 도중 최대63worker/CPU1개예약/시간·RAM·AS 상한없음으로 확장한 기록은 게시한 `DEC_RANDOM_DONE/resource_changes/`에 보존했다. 아래 자원 기본값은 최초 launcher 설정의 설명이며 완료 실행의 최종 자원 상태와 구분한다. 본 MC source와 원본 결과는 그대로 보존했다.

**2026-11-02 사용자 직접 실행 승인:** 에이전트가 전체 실험을 실행하고 완료 후 검증·분석·commit/push한다.
실제 진행/완료 상태는 [CURRENT](../../10_workspace/CURRENT.md)와 각 run의 manifest/completion receipt를 따른다.
`./run`은 빌드·독립 검증 후 24,000회 본 Monte Carlo의 모든 셀을 수행하고 결과를 정리한다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-02_dec_small_group_confirmation
./run
```

터미널을 닫고 실행하려면:

```bash
nohup ./run > run.log 2>&1 &
```

`./run.sh`도 같은 명령이다. `./run plan`은 설정/실행 예정만 출력하고 실행하지 않는다.
`./run validate`는 빌드와 작은 deterministic 기능 검증만 수행한다.
`./run selftest`는 실행 정책/작은 native/저장결과/타이밍/RTL 기능 테스트다.
이 두 검증 명령은 본 실험의 통계 표본을 생성하지 않는다.
준비 단계 검증 결과는 [SETUP_VALIDATION.json](validation/SETUP_VALIDATION.json)에 저장한다.

## 시간과 자원

기존6시간은 이전 제안과 runner가 설정한 실험 실행 상한이다. 그 숫자는 GPT 자체의 시간 예산을 뜻하지 않았다.
사용자의2026-11-02 지시에 따라 **앞으로 전체·stage·audit·MODEL·RTL 합성의 host wall time 상한을 두지 않는다.**
이 런처에는 `--wall-seconds` 옵션,출판 시간 예약,시간 예측 admission,시간 초과에 따른 셀 생략이 없다.
기존 immutable predecessor를 가져올 때 해당 프로세스의 subprocess timeout과 native chunk timer만 해제한다.
새 코드의 facade는 Python 전역 subprocess를 수정하지 않는다. 정수 연산·fault stream·행렬·decoder·sample/CI는 기존 검증 경로 그대로다.
무한 루프 등 기능 오류를 검출하는 RTL의 simulation-cycle assertion은 유지한다.

- 최대16개 one-thread native workers,논리CPU2개예약. `../core_config.txt` 숫자가 더 작으면 그 수를 따른다. 비어 있으면 affinity 내 CPU 수에서2개를 예약하고 최대16개를 사용한다. `./run full --workers 8`도 가능하다.
- 전체 프로세스 트리의 RSS16GiB 이하(호스트 여유 메모리의1/4이 더 작으면 그 값). audit4GiB,RTL8GiB의 추가 실제 RSS 보호. 단일 프로세스 AS도 제한한다. CPU affinity로 helper/compiler/synthesis도 같은 CPU 범위에 둔다.
- **셀마다20GiB**,전체240GiB 출력 상한,디스크 여유20GiB 유지. 여러 셀을 합한 출력은20GiB를 넘을 수 있다. 기존 n1 DEC 측정으로는 전체 약40–60GiB 예상이며 확정 용량은 아니다. 12셀을 순차 처리하고 셀 내부의8-ID chunk만 병렬 실행한다.
- 자원 부족/사용자 취소/기능 검증 실패 시 원본·완료 ID·partial receipt·실패 이유를 저장한다. 자동 재시도/재개/작은 n 대체/추가 실험은 없다. 중복 런처는 lock으로 막는다.

시간이 길어도 시간만으로 중단하지 않는다. 모니터링은 런처 내부 자원 감시만 사용하고 대화 에이전트의 반복 확인을 요구하지 않는다.
완료 시 `completion.json` 및 `DONE`,실패/중단 시 `completion.json` 및 `FAILED`를 남기고 로그 마지막에 상태를 출력한다.
가능한 터미널에서는 bell도 출력한다. 별도 이메일·Slack·스케줄은 생성하지 않는다.

## 측정 범위

기본값은 `g=2,4,8 × L=1,2,4,8`,12셀 모두 새 fixed2000이다.
g2는 작은 그룹 reference이며 기존에 없던g2/L1도 사전고정한 셀로 포함한다.
셀당 별도 benchmark1회는 full-state 감사와 비용 참고용이며 confirmation에 합치지 않는다.
총 confirmation24,000 joint attempts /72,000 M0/M1/P0 outputs,benchmark12회는 별도다.

4096×4096 fresh uniform signed INT8 W/x, DATA·CHECK MAJ3 출력 p1.7e-6 IID proxy,
PuM 내 signed 완성곱·모든 balanced reduction,첫 L항 이후 upper merge/root까지 검사한다.
T0/healthy external corrector/no retry/원래 whole raw DUE 반환/원자적 DATA+CHECK feedback은 유지한다.
g2/4/8의 `dec_compact_prefix4_v1`은 이전g64의 `dec_positive_moments4_v1`과 구별한다.
canonical M0는 실제 no-check 경로,M1은 같은 protected producer의 correction-disabled 경로,P0는 실제 DEC 경로다.

모든 셀은 첫 draw 전 고정되며 pilot 결과로 고르거나 중도 표본 종료하지 않는다.
이번 campaign 고유 seed namespace를 쓰고 benchmark/confirmation은 분리한다.
서로 다른 셀에는 같은 fresh W/x namespace를 사용해 비교 가능하게 하며 전체 fixture와 M0 동일성을 사후 확인한다.
기존n16/n128/n2000 결과와 합치거나 셀/정책/epsilon을 독립 추가 표본으로 합치지 않는다.

상대 L2≤1/2/3%를 정확 정수 부등식으로 평가한다.
각 셀/epsilon의 단측95% exact Clopper-Pearson 하한≥.99이면 목표 지원,상한<.99이면 배제,나머지는 미해결이다.
12셀 전체의 동시 보장이나 보편적 최적g/L 결론이 아니다.

각 셀의 모든 root/innovation 벡터·norm·cross term·CI와 typed event envelope/CRC/hash를 독립 감사한다.
full node-state 재구성은 사전고정한 **각 셀 benchmark trial0**이며,24,000회 모든 노드를 독립 재구성했다는 주장은 하지 않는다.
실행 전 기존 code/decoder/primitive/overflow/full-state controls와 세4K healthy controls도 검증한다.

각 confirmation2000개 전부 saved-event MODEL M0/M1/P0group/P0global 재생,셀당8000records를 수행한다.
고정 `rtl_ring_pipelined_v1_q16`이며,추가 scenario를 heldout 결과로 최적화하지 않는다.
마지막에 DEC g2/4/8 × shared/pipeline 6종40bit/queue16 RTL 검증·cycle calibration을 수행한다.
g4/8은 SV/전체spec/행렬/recipe/executable/WASM/version/netlist hash와 primitive recount가 같을 때만 원래 합성을 재사용한다.
g2 또는 불일치한 회로는 시간 제한 없이 실제 새 합성을 수행한다.
L간 area 공유는 같은 행렬/transport/queue/service 회로에 한하며 full profile key로 연결한다.

MODEL500MHz는 실제 달성 주파수가 아니고,generic cell 수는 PDK 면적이 아니다.
native MIMDRAM timing,물리 BER calibration,실제 모델 정확도는 측정하지 않는다.
P0−M1은 겹침을 반영한 critical-path 차이이며 solver service 시간의 합이 아니다.
R=KW setup과 fixed-W amortization은 별도 비용 모델이고 fresh-W 품질을 fixed-W 실험으로 바꾸지 않는다.

## 출력과 재사용

소스와 build는 이 폴더 및 기존 검증된 `2026-11-01_cs1_sec_dec_tec_frontier`를 공유한다.
각 run에 소스를 복제하지 않는다. 기존 소스/config/결과는 수정하지 않는다.
source signature와 matrix table hash를 고정하고 실행 전·후 파일 및 binary hash를 확인한다.

```text
30_experiments/runs/EXP-20261102-02_dec_small_group_confirmation/campaign_<timestamp>/
  manifest.json, config_snapshot.json, frozen_grid.json, source_hashes.json
  validation/, build_receipt.json, independent_validation.json
  cells/DEC_g2_L1/...  # 각 셀 plan/config/native 원본·벡터·event·CI·감사·MODEL
  rtl/                # 공유된 실제/hash 검증 회로, 면적 binding
  grid_quality.csv, grid_cost_quality.csv, grid_coverage.csv
  paired_fixture_audit.json, RESULT_ANALYSIS.md, summary_receipt.json
  completion.json, DONE 또는 FAILED
```

품질 보고서는 셀 종료마다,전체 비교표는 모든 셀과 RTL 종료 후 자동 생성한다.
기존 결과만 다시 전체 요약하려면 `./run report --run /absolute/path/to/campaign`.
이 명령은 sampling/retry/replay/synthesis를 새로 수행하지 않는다.
코드는 준비 시 commit/push했다. 최신 사용자 요청에 따라 에이전트가 본 실행 완료까지 기다리고 실제 결과를 검토해 분석·commit/push한다.
런처 자체가 Git을 변경하거나 push하지 않는다.
