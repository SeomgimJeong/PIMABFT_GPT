# PIM SECDED DUE 재시도 최대 2회

**2026-11-09 실제 OPT 확장 측정 완료:** [최대1회·2회 재시도와 연속 L2 결과](../2026-11-09_pim_retry_l2_mc/RESULTS_KO.md). 이 요청의 정책·seed를 별도 측정 캠페인에서 실행하고, 아래 실행기와의 parity 및 전체 수치 결과 검증을 통과했다. 기존 무재시도·1회 결과와 총1,512행,평균L2/NMSE 및 DUE·비용을 저장했다. 아래 READY_FOR_SERVER는 원래 인계 시점 기록이다.

**상태 · READY_FOR_SERVER.** 기존 [무재시도·1회 재시도 완료 결과](../publication/2026-11-09_completed_results/README.md)에 `SECDED_RETRY_TWICE`를 추가한다. 아래 명령으로 새 실제 OPT 캠페인을 실행할 수 있다.

| 항목 | 비교 조건 |
|---|---|
| 입력 | 기존 실제 OPT-6.7B INT8 W/x, 4096×4096 GEMV, 동결된 최초 draw 48,000개 |
| 설정 | g=13/29/61, L=64/128/256/512/1024/2048/4096, H0 및 H1 5종, p_eff=10⁻¹²/10⁻¹¹/10⁻¹⁰/10⁻⁹ |
| 재시도 | 최초 DUE 구간을 1차 재시도한다. 그 뒤에도 DUE인 그룹·구간만 같은 lane에서 2차 재시도한다. 최초 실행을 포함하면 해당 구간은 최대 3번 실행한다. |
| 결과 | 마지막 재검사에서 DUE가 남으면 GEMV를 최종 DUE로 집계한다. 통과한 GEMV는 이미 확정된 구간과 복구한 구간의 합으로 최종 상대 L2 및 정확 여부를 판정한다. |
| 비용 | 두 차례의 추가 그룹·구간, wave, ACC reset, 재검사, 회수 비트와 B8 MAC update를 합산한다. 같은 wave·구간의 중복 발행은 각 라운드 안에서 한 번만 센다. |

## 표본과 집계

기존 완료 캠페인의 chunk SHA 및 최초 draw SHA를 검증한다. 최초 DUE가 있던 draw에서 기존 커널과 seed로 첫 재시도를 재현하고, 저장된 각 오류 수 stratum의 DUE·정정·정확도 집계와 일치하는지 확인한다. 두 번째 재시도는 해당 시점에 남은 DUE 구간의 bit-site를 합친 공간에서 새 transient 오류를 표본화한다. H1의 물리 lane과 영구 고장은 두 재시도에서 동일하다.

각 단계에서 새 오류가 0개인 조건은 한 번, 양수인 오류 수 조건은 각각 4회 평가한다. 최초 시도, 1차, 2차 순서로 조건부 이항 가중치를 적용한다. 두 재시도의 생략 tail은 `tail₁ + E[tail₂ · 1{2차 실행}]`로 합산하고, 최초 시도 tail은 따로 더한다. Tail-only 상한은 생략 질량을 더한 값이며 표본오차를 포함하는 신뢰구간과 구분한다. 두 정책의 내부 재시도 표본은 독립 GEMV 수에 더하지 않는다.

`summary.csv`의 1,512행은 기존 1,008행과 새 정책 504행이다. `retry2_triggered`는 전체 GEMV 중 2차 재시도까지 진입하는 확률이며, 같은 셀의 1회 재시도 후 DUE와 대조한다. `retry2_group_segments`, `retry2_waves`, 두 `retry2_*_mac_updates`, `final_due_group_segments`는 GEMV당 기대값이다. 기존 `mean_retry_*` 열은 두 재시도의 합계다. 특히 `mean_retry_due_group_segments`는 두 라운드에서 관측된 DUE 구간 수의 합이며 최종 DUE 구간 수는 별도 열에 있다. `accepted_l2_le_{1,2,3}pct`는 최종 통과 및 해당 L2 기준을 동시에 만족할 확률이다. 기존 행의 새 열은 비워 둔다. MAC 작업량의 분모는 padding DATA와 CHECK limb를 포함한 원래 protected GEMV이며, 이 실행은 native latency를 측정하지 않는다.

## 검증과 실행

Linux, 기존 캠페인과 같은 Python/NumPy 환경 및 C++17 컴파일러를 사용한다. 로컬 synthetic 검증은 모의 커널로 두 차례 실패 및 복구, 부분 결과 보존, 최종 L2, 누적 비용, 기존 seed·결과 일치, 새 CSV의 행 수를 확인한다.

```bash
cd 30_experiments/2026-11-09_pim_secded_retry_twice
python3 -B smoke.py
python3 -B retry_twice.py \
  --one-retry-run "$ONE_RETRY_RUN" \
  --draws "$DRAWS" \
  --data "$DATA" \
  --output "$NEW_RUN" \
  --workers 39
```

- `ONE_RETRY_RUN`은 [완료 증거](../publication/2026-11-09_completed_results/PIM_RETRY_DONE/EXPORT_MANIFEST.json)의 `source_root`에 해당하는 원격 실행 디렉터리다. 원본 `chunks/`가 필요하다.
- `DRAWS` 및 `DATA`의 경로는 [기존 실행 안내](../2026-11-08_pim_secded_retry/EXECUTION.md)를 따른다. 새 `NEW_RUN`에 집계 CSV, chunk별 결과 및 SHA, 실행 영수증을 저장한다.
- 최대 63 worker 및 CPU 1개 예약, 디스크 여유 20 GiB, wall-time 제한 없음이라는 기존 조건을 적용한다. 39 worker는 40 logical CPU를 사용할 수 있는 서버 기준이다.
