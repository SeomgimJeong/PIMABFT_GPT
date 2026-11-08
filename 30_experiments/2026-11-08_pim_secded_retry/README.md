# EXP-20261108-02 — PIM SECDED 재시도 비용 평가

**상태 · RUNNING — 2026-11-08 17:46:57 KST.** Synthetic 검증, 실제 OPT 최초 시도378셀·기존 완료 raw54셀 대조, 독립 literal ACC32/decoder432 checkpoint gate가 PASS했다. tera8002의 새 전용 checkout에서39 worker 전체 실행을 시작했고, 완료 후 독립 감사를 수행한다. [실행·재현·한계](EXECUTION.md), [사전 검증](VALIDATION.json), [실행 영수증](execution_artifacts/FULL_LAUNCH.json). 전체 결과 및 감사 완료 전이다. 기존 [EXP-20261105-02 결과](../2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md)는 재시도 이전 기준으로 보존한다.

## 비교 설정

| 항목 | 설정 |
|---|---|
| 입력 | 기존 OPT-6.7B INT8 decode W/x, 4096×4096 GEMV, 확인용 24 prompt의 동결된 최초 시도 draw 48,000개 |
| 보호 | 정수 SECDED, DATA g개 + CHECK 3개, B8 MAC update/ACC32, 기존 계수·CHECK limb·padding·정정기 |
| 그룹·검사 간격 | g=13,29,61 각각에서 L=64,128,256,512,1024,2048,4096 전부 비교 |
| 오류 | H0 및 고정 물리 lane 1개의 H1 5종, 활성 ACC32 비트/update당 p_eff=1e-12,1e-11,1e-10,1e-9 |
| 정책 | SECDED 무재시도와 실패한 그룹·구간당 1회 재시도. 같은 물리 lane의 영구 고장을 유지하고 일시 오류만 새로 주입 |
| 복구 경계 | 실패 구간의 ACC 리셋 → 같은 DATA/CHECK 부분 내적 → 재검사. 재검사 PASS/정정 결과만 한 번 반영. 다시 실패하면 최종 DUE |
| 비용 경계 | 실패한 그룹만 재발행하는 경우와 기존 64-lane 배치에서 같은 wave를 함께 재발행하는 경우의 작업량. 명령 timing·큐·대기·실제 bank mask는 후속 플랫폼 연결 항목 |

시행마다 기존 W,x, lane, 첫 시도의 오류 위치를 그대로 사용한다. 같은 g의 모든 L과 두 정책이 이 첫 시도 draw를 공유한다. 세 g의 첫 draw는 조건부 공간이 다르다. 기존 확인 설정은 g13/L512, g29/L512, g61/L4096이며, 나머지 L은 **동일 입력 집합에서 확장한 비교**다. 새 prompt 집합에 대한 독립 확인이나 최적점 확정은 별도다.

### 재시도 표본화

첫 시도는 g 및 오류 수 F=0,…,7별 2,000개 draw를 사용한다. 재시도는 해당 시행의 실패 그룹·구간을 합친 **서로 겹치지 않는 bit-site 공간**에서 새 F_retry를 뽑는 조건부 실험이다. F_retry=0은 한 번 실제 계산하고, 나머지는 strata마다 네 번 독립 위치를 뽑아 같은 시도 내의 재실행들에 배분한다. 각 p_eff에서 첫 시도와 재시도의 이항 가중치를 차례로 적용한다. 두 단계의 생략 tail은 각각 1e-12 이하이며, 통계 표에는 tail-only 상한과 covered estimate를 분리한다. 추정치에는 표본오차가 있다. 같은 draw를 사용한 정책·L·p 및 내부 재시도 반복은 독립 GEMV 표본으로 합치지 않는다.

### 기록하는 값

- **확률** · 첫 DUE, 재시도 이후 최종 DUE, 통과한 정확 출력, 잘못 통과한 출력(SDC), 통과 및 상대 L2 1/2/3% 이하의 결합 확률.
- **횟수** · 최초 실패 그룹·구간, 재발행 그룹·구간, 중복을 합친 wave·구간 수, 재시도 성공·정정·DUE 구간 수, 재검사 수, 그룹 ACC 리셋 수.
- **작업량** · DATA/padding/CHECK limb에 발행한 추가 B8 MAC update 수, 원래 MAC 대비 비율과 표준편차, 회수 비트 수. 그룹만 재실행하는 비용과 전체 wave 재발행 작업량을 따로 낸다. 같은 wave에 실패 두 건이 있어도 wave 발행은 한 건이다. 정상 결과는 보존하고 재실행 wave의 정상 그룹 결과는 폐기한다.
- **합계 해석** · g=61/L=4096에서는 한 실패 그룹의 4,096항 전체가 재실행 대상이다. 재시도 수는 확률과 별개이며, wave 비용은 명령 재발행 범위에 대한 감도 분석이다.

## 실행

기존 [입력 복원 안내](../real_int8_wx_capture/DECODE_README.md)와 [동결 표본의 출처](../publication/2026-11-06_pim_h0_h1_peff_DONE/README.md)를 따른다. Python 3.7+, NumPy, C++17 컴파일러가 필요하다. 원래 서버의 완료 run에서 `confirmation/frozen_draws.jsonl.gz`를 지정한다. 원본 SHA256과 데이터·골드를 재검증하고 새 출력 경로만 받는다.

```bash
cd 30_experiments/2026-11-08_pim_secded_retry
python3 smoke.py
python3 run.py \
  --draws "$PREVIOUS_PIM_RUN/confirmation/frozen_draws.jsonl.gz" \
  --data "$PIM_ABFT_DECODE_DATA" \
  --output "$PWD/../runs/EXP-20261108-02_pim_secded_retry/run_$(date +%Y%m%dT%H%M%S)" \
  --workers 8
```

완료 시 `summary.csv`에는 1,008개 구성·정책·p 행을, `chunks/`에는 각 draw의 실패 좌표와 비용·재시도 strata를 저장한다. `legacy_parity.json`은 기존 세 확인 설정의 72개 무재시도 셀에서 최초 DUE·통과 정확·SDC를 대조한다. `run_receipt.json`은 입력·코드·바이너리·결과 해시와 상태를 남긴다. 실패 시 완료 chunk와 개별 영수증을 보존한다. CPU 1개 예약, BLAS 1 thread, 디스크 여유 20 GiB 기준, 실행 시간 제한 없음이다.

Synthetic 검증은 4K 입력에서 역사 커널의 최초 DUE 위치·출력 delta·정정 수, 강제 DUE와 깨끗한 재실행, 영구 고장 유지, 두 번째 DUE, sparse/literal 일치, tail 및 wave 중복 제거를 확인한다.
