# 2026-11-09 완료 결과: PIM SECDED 재시도와 gem5 L4/8/12

11월 9일 11:49 KST 확인 기준이다. **PIM 재시도 실험은 전체 실행과 독립 감사까지 완료됐고, 기존 gem5 L4/8/12도 본 구성 12개와 대조 6개가 모두 완료됐다.** gem5 L1/2 CHECK_ONLY/P0 네 구성은 실행 중이다. 이 문서는 11월 8일의 실행 중 snapshot을 대신하는 최신 완료 증거다. 과거 snapshot과 중단 기록은 보존한다.

| 실험 | 확인 상태 | 증거 |
|---|---|---|
| EXP-20261108-02_pim_secded_retry | DONE, 11월 8일 18:32:55 KST 독립 감사 완료 | [최종 감사](PIM_RETRY_DONE/independent_audit.json), [집계 CSV](PIM_RETRY_DONE/summary.csv), [컨트롤러 완료](PIM_CONTROLLER_DONE.json) |
| gem5 L4/8/12, 4096×4096, 네 모드 | 12/12 PASS | [완료 구성 CSV](completed_gem5_cases.csv), [신규 7개 목록](new_case_catalog.json) |
| gem5 cancellation·tail, L4/8/12, P0 | 6/6 PASS | 위 CSV의 별도 fixture 행 |
| gem5 L1/2 M0/M1 | 기존 완료 4/4 PASS, 재사용 | [11월 8일 완료 자료](../2026-11-08_gem5_completed_update/README.md) |
| gem5 L1/2 CHECK_ONLY/P0 | RUNNING, CPU0/1/2/3에서 네 process | [관측 시점·PID·affinity](LIVE_STATE.json), [재실행·재현 안내](../../2026-11-08_gem5_L1_L2_resume/README.md) |

## PIM: 실패 그룹·구간당 한 번 재시도

실제 OPT decode에서 추출한 INT8 W/x를 사용했다. 6개 projection의 W는 4096×4096이며, 기존 확인 cohort의 24개 prompt에 속하는 **동결 최초 draw 48,000개**를 재사용했다. g13/29/61, L64/128/256/512/1024/2048/4096, H0 및 H1 다섯 종류를 비교했다. 각 최초 시도에 무재시도와 한 번 재시도 정책, p_eff 네 점을 동일하게 적용했다.

전체 6,000개 chunk와 2,016,000개 paired outcome, 1,008개 집계 행을 완료했다. 2,016,000은 48,000×7L×6고장종류다. 정책·p·내부 재시도 표본을 독립 GEMV 표본으로 더하지 않는다. 실패 그룹의 해당 구간을 reset한 뒤, 같은 영구 고장과 lane을 유지하고 transient 오류만 새로 뽑았다.

예를 들어 g61, p_eff=10^-9에서 `product_zero` 영구 고장 조건의 결과는 다음과 같다. 숫자는 전체 GEMV의 DUE 확률에 대한 **covered estimate**다. 비용은 padding DATA와 CHECK limb를 포함한 원래 protected GEMV의 B8 MAC update 수에 대한 추가 작업량이다.

| L | 최초 DUE | 재시도 후 DUE | 추가 group MAC 작업량 |
|---:|---:|---:|---:|
| 64 | 7.13183% | 0.000128514% | 0.00170093% |
| 128 | 7.14606% | 0.000258033% | 0.00340880% |
| 256 | 7.14962% | 0.000515484% | 0.00682123% |
| 512 | 7.14606% | 0.00103187% | 0.0136367% |
| 1024 | 7.16386% | 0.00206527% | 0.0273372% |
| 2048 | 7.17098% | 0.00415138% | 0.0547272% |
| 4096 | 7.17098% | 0.00827410% | 0.109427% |

이 조건에서는 L이 작을수록 재실행할 구간이 짧아져 추가 작업과 재시도 후 DUE가 작아졌다. 짧은 L의 원래 검사 비용은 위의 **재시도 추가분**에 포함되지 않으므로 이 표만으로 최종 L이나 throughput 우열을 정할 수 없다. g61의 해당 행에서는 group/wave 재발행 작업량이 같다. 다른 g에서는 CSV의 두 비용 열을 따로 사용한다.

같은 g61/L4096/p_eff에서 영구 고장이 없는 H0의 DUE 추정치는 3.13839×10^-5에서 1.95865×10^-11로 줄었다. H0와 H1 결과는 각 고장 조건에 대한 조건부 값이며, 영구 고장 발생률을 혼합한 시스템 전체 확률이 아니다.

확률에는 Monte Carlo 표본오차가 남는다. `*_tail_only_upper`는 생략된 이항 tail만 더한 값이며 신뢰구간이 아니다. 극소 확률의 숫자를 그 수준의 실증 보증으로 해석하면 안 된다. SDC도 모든 셀에서 0인 것은 아니다. CSV의 최대 `wrong_accepted` covered estimate는 약1.134×10^-13이었다. 이 실험은 기능 모델과 작업량 비교이며 native latency, 물리 BER, silicon 정확성이나 모델 PPL/accuracy 측정은 아니다.

독립 감사는 모든 압축 chunk와 sidecar hash, draw×L×mode의 유일한 전체 coverage, 영구 lane/fixture binding, 실패 좌표·wave 중복 제거·비용, 양 단계 이항 가중, 집계값과 72개 기존 셀 parity를 확인했다. 46개 입력 파일/335,326,900 bytes도 재해시했다. 숫자 비교 최대 차이는 약3.775×10^-15였다. [감사 한계](PIM_RETRY_DONE/independent_audit.json)에는 저장 aggregate로 retry 원시 사이트·전체 출력 벡터를 독립 재실행할 수 없다는 점을 포함한다. 산술과 decoder는 별도의 실제 입력 literal gate로 검증했다.

[실행·재현과 표본/비용 분모](../../2026-11-08_pim_secded_retry/EXECUTION.md), [실행 receipt](PIM_RETRY_DONE/run_receipt.json), [기존 셀 parity](PIM_RETRY_DONE/legacy_parity.json)를 함께 사용한다. 실행은 39 workers/CPU0..38, CPU39 예약으로 수행했다. 전체 실행은 18:03:58에 끝났고 후처리 감사를 포함해 18:32:55에 완료됐다.

## gem5: L12 P0와 여섯 대조까지 완료

동일한 synthetic signed INT8 W/x, seed20261103, DEC g4, MAT16, 4096×4096의 건강한 실행이다. 아래 시간은 첫 명시적 ROI의 `simTicks/10^12`로 산출한 **시뮬레이션 시간**이며 실제 서버 소요 시간이 아니다.

| L | M0 DATA only (s) | M1 DATA+CHECK 연산 (s) | CHECK_ONLY (s) | P0 (s) |
|---:|---:|---:|---:|---:|
| 1 | 263.878192 | 640.615204 | 실행 중 | 실행 중 |
| 2 | 263.144317 | 633.953763 | 실행 중 | 실행 중 |
| 4 | 260.218706 | 627.538152 | 694.016677 | 692.752502 |
| 8 | 258.300043 | 622.020584 | 656.033906 | 654.773226 |
| 12 | 258.605528 | 622.981441 | 646.443980 | 644.999149 |

CHECK_ONLY/M0는 L4 약2.66705배, L8 약2.53981배, L12 약2.49973배다. CHECK_ONLY−M1은 각각66.4785/34.0133/23.4625초다. CHECK 연산의 자원·데이터 이동과 capture/검사 경로의 추가 비용을 분리해 읽어야 한다. 이 차이가 모두 decoder 자체의 비용이라는 뜻은 아니다.

이번에 새로 닫힌 L12 P0의 전체 DATA 값은 독립 gold와 일치했다. cancellation(16×4096)과 tail(5×4095)도 각각 L4/8/12 세 구성에서 PASS했다. 여섯 대조는 4K×4K 성능 결과와 별도 행으로 구분한다. 이전 완료15개를 재검증하고 이번7개를 추가해 **본 구성16개+대조6개=22개**를 검증했다. 모든 완료 구성의 stdout/result/ROI SHA, native·guest counter, Q16 bound와 최종 DRAIN을 확인했다.

원래 run의 최상위 `manifest.json`에는 종료된 외부 컨트롤러의 `RUNNING` 값이 남아 있다. 이를 완료로 덮어쓰지 않았다. 실제 native stage의 `receipt.json`은 PASS이고 `actual_full_GEMV_completed=true`다. `full_A_to_F_contract_completed=false`는 연구 계약의 미해결 gate를 나타낸다. native 실행 완료와 구현·주소 mapping·controller timing 가정의 검증 범위를 구분한다. gem5-CIMD의 명시된 DDR/controller MODEL 경계는 계속 적용되며 오류가 없는 이번 결과에서 물리 오류 신뢰성을 추론하지 않는다.

## 보존·검증·재현

- [게시 검증](PUBLICATION_VERIFICATION.json): PASS. 이전15개와 신규7개, PIM 완료·감사·summary의 hash chain과 전체1,008셀 coverage를 확인했다.
- [게시 인덱스](PUBLICATION_INDEX.json): 수집 코드, 원본·게시 파일 SHA, 기존 게시 자료 참조와 파생 CSV를 고정했다. `EXPORT_MANIFEST.json`은 각 원본 byte 수/SHA와 압축 복원 경로를 기록한다.
- [실행 source 해석](source_resolutions.json): 로그 설정 변경 전의 실행 source는 보존 사본으로 검증했다. 실행 중인 continuation의59개 source도 전부 원래 SHA와 일치했다.
- 원격 raw chunk, W/x, R cache, ELF와 대형 로그는 원래 서버에 남긴다. 이번에는 완료된 소형 출력만 추가하고 이전15개 완료 구성은 기존 게시 자료를 참조한다. 생략한 raw chunk의 bytes를 게시 과정에서 다시 읽지 않았으며, 전체 raw를 감사한 완료 `independent_audit.json`을 hash로 연결했다.

저장된 게시 자료의 검증만 다시 수행하려면 저장소 루트에서 다음을 실행한다. 새 실험·오류 표본·빌드를 생성하지 않는다. 저장소 내 고정 source 파일과 이전11월8일 게시 자료가 필요하며 remote mount는 필요 없다.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 30_experiments/publication/completed_results_nov9.py verify \
  30_experiments/publication/2026-11-09_completed_results
```

실험 자체를 다시 수행할 때는 PIM의 [EXECUTION.md](../../2026-11-08_pim_secded_retry/EXECUTION.md), gem5의 [기존 실험](../../2026-11-03_gem5_cimd_mat16_gemv/README.md)과 [L1/2 continuation](../../2026-11-08_gem5_L1_L2_resume/README.md)을 따른다. 완료 결과를 덮어쓰지 않고 새 output 경로를 사용한다.
