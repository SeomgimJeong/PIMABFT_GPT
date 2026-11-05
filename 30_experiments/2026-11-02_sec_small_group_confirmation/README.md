# SEC 작은 g/L 확인 — EXP-20261102-03

**DONE — 2026-11-03 13:33 KST,4셀×2,000=8,000 confirmation.** DEC 정상 종료·검증 뒤 후속 queue가 실행했고 독립 감사·입력 pairing·MODEL·generic RTL·최종 요약 PASS다. [결과 분석·품질표·검증·원본 경로](../publication/2026-11-05_execution_update/README.md). 원본 `campaign_after_dec_20261102T220029_407651+0900/`를 보존한다. 아래 queue 설명은 실행·재현 방법이며 현재 대기 중이라는 뜻이 아니다.

사용자 승인: 현재 DEC 실험이 끝난 다음 SEC 실험을 이어서 실행한다.
기본 범위는 **g2/4 × L1/2,4개 구성,각 fresh fixed2000**이다.
g2/L1은 검증된 native 엔진의 최소값이며 g1은 지원하지 않는다.
기존 SECg4/L1의1% 성공은1939/2000이었고,g4/L2는refinement123/128이었다.
이를 참고해 작은 범위를 사전고정했으며 작은 값이 항상 좋다고 가정하지 않는다.

## 실행

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-02_sec_small_group_confirmation
./run plan       # 실행 예정만 확인
./run selftest   # 경량 기능/기록/RTL/queue 검증
./run validate  # 독립 기능 검증; 본 MC 아님
./run           # 전체 SEC; DEC와 공유한 lock이 해제될 때까지 대기
```

현재 연결된 후속 실행은 `queue_after_dec.py`가 담당한다. 현재 DEC의
`completion.json`/`DONE`,12셀×2000,독립 감사,MODEL·RTL 및 최종 요약 해시와
controller 종료를 확인한 뒤 SEC를 시작한다. 성공확률 목표를 충족하지 못한
정상 완료 결과도 유효한 predecessor다. 불완전/실패/변경된 증거는 완료로 간주하지 않는다.

대기 중에는 Linux pidfd 종료 알림을 사용하고,대화 에이전트가 반복 확인하지 않는다.
nohup으로 시작해 대화를 닫아도 이어진다. 반복 스케줄이나 추가 연구 실행을 만들지 않는다.
queue 요청마다 선택한4셀,설정,소스 해시,predecessor/run 경로를 고정한다.
중복 queue는 lock으로 차단하며 암묵적 재시도·재개는 하지 않는다.
queue 취소/시작 오류 시 해당 SEC 자식 트리만 PID/start_tick으로 확인해 정리한다.

수동으로 같은 후속 연결을 만들 때는 새 경로를 지정한다:

```bash
python3 queue_after_dec.py \
  --after /absolute/path/to/DEC_campaign \
  --queue-dir /absolute/path/to/new_queue_records \
  --output /absolute/path/to/new_SEC_campaign \
  --workers 63
```

## 실험과 검증

- 4096² fresh uniform signed INT8 W/x,p1.7e-6 graph-IID proxy,PuM 내 완성곱과 전체 balanced reduction,T0,별도 정상 정정기,no retry,whole raw DATA+CHECK DUE 반환/원자적 피드백.
- SEC t1/2checks/`sec_signed_slopes_v1`,행렬 해시는 g별 고정. M0 무보호,M1 보호연산·정정off,P0 실제SEC를 구분한다.
- 각 셀 confirmation2000과 benchmark1을 분리한다. 총8000회 확인/24000개 policy 출력,benchmark4회는 별도다. DEC 및 과거SEC 표본과 합치지 않는다.
- 동일 SEC campaign의 셀은 같은 fresh W/x seed를 공유해 M0/입력 동일성을 검사한다. benchmark/confirmation namespace는 분리하고 이전 campaign의 seed는 재사용하지 않는다.
- 상대 L2≤1/2/3%를 정확 정수로 계산하고,셀·epsilon별 단측95% exact Clopper–Pearson 하한≥.99를 목표 지원으로 판정한다. 미완료 표본은 인증하지 않는다.
- 모든 저장 root/innovation 벡터,CI,event envelope/CRC/hash를 감사한다. 각 셀의 사전고정 benchmark trial0만 독립 full-node 재구성하며 모든 MC 노드를 재구성했다고 주장하지 않는다.
- 확인2000개 전체를 M0/M1/P0group/P0global MODEL로 재생해 셀당8000records를 저장한다. g2/g4 × shared/pipeline40bit·queue16 RTL4종을 검증·cycle calibration·합성한다.
- 기존SEC 합성의 original tool/WASM 이력이 불완전하면 새로 합성한다. 같은 SV/spec/행렬/tool/recipe/netlist 해시를 검증할 수 있을 때만 재사용한다.
- candidate miscorrection/wrong-accepted와 실제 committed/published harm을 구분한다. P0−M1은 overlap을 반영한 critical-path 차이이며 solver service 시간의 합이 아니다.

native C++는 기존 검증된 binary/table/source를 읽기 전용으로 재사용한다.
별도 날짜 폴더의 SEC 실행·감사·분석 adapter만 추가했고 진행 중인 DEC 소스는 바꾸지 않았다.

## 자원과 출력

최대63 one-thread workers,CPU1개예약,`../core_config.txt`가 더 작으면 그 수를 따른다.
전체/stage/도구의 시간 상한과 aggregate RAM/개별 AS 상한은 없다.
MODEL 동시 재생 수는 현재 물리 메모리 가용량으로 산정하며 고정16GiB 예산은 사용하지 않는다.
디스크는 각셀20GiB/전체80GiB/free20GiB 보호를 유지한다.

```text
30_experiments/runs/EXP-20261102-03_sec_small_group_confirmation/
  queue_<timestamp>/
    frozen_request.json       # 고정 요청·소스·4셀·의존 run
    queue_state.json          # 대기/실행/종료/실패 상태
  campaign_after_dec_<timestamp>/
    manifest.json, source_hashes.json, config_snapshot.json, frozen_grid.json
    cells/SEC_g2_L1/...       # 원본·벡터·CI·감사·MODEL, 나머지 셀도 동일
    rtl/, grid_quality.csv, grid_cost_quality.csv, grid_coverage.csv
    paired_fixture_audit.json, RESULT_ANALYSIS.md, summary_receipt.json
    completion.json, DONE 또는 FAILED
```

run마다 소스를 복제하지 않는다. 완료 후 셀별/전체 분석을 자동 생성한다.
MODEL500MHz는 실제 달성 주파수가 아니고 generic cell 수는 PDK 면적이 아니다.
native MIMDRAM timing,물리 BER calibration,실제 모델 accuracy/PPL은 측정하지 않는다.
재요약은 `./run report --run /absolute/path/to/SEC_campaign`이며 새 표본을 생성하지 않는다.
코드/검증은 준비 시 게시하고 실제 결과의 검토·commit/push는 완료 후 수행한다.
