# EXP-20261105-02 완료 — 2026-11-05

[2026-11-06 사용자 요청 게시 자료](../publication/2026-11-06_pim_h0_h1_peff_DONE/README.md) · [확인 결과 전체 CSV](../publication/2026-11-06_pim_h0_h1_peff_DONE/confirmation/report/summary.csv) · [탐색 결과 전체 CSV](../publication/2026-11-06_pim_h0_h1_peff_DONE/discovery/report/summary.csv).

**DONE / 사후 검증 PASS.** tera:8002에서20:44:11에 controller를 시작해20:58:15KST에 전체 실행을 마쳤다.39 single-thread worker/논리CPU1개예약/시간·고정RAM·AS 상한없이 수행했다. 기존 source·실험·원본을 보존했다.

연결 폴더는 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/`다. `latest_run/`은 원격 `checkout/30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/campaign_20261105T204411_259231+0900/`를 가리킨다. `./status.sh`로 완료 상태를 읽는다.

실제 OPT W8A8 decode6projection/각1000input·shared32prompt를8 discovery/24 confirmation으로 분리했다. g13/29/61·L64…4096·p_eff1e-12/1e-11/1e-10/1e-9·H0/5H1 함수를 실행했다. native LP6/HBM latency·물리 BER·모델 PPL 결과는 아니다.

| 단계 | paired input/event base draw | g/L/H 설정 outcome | 이 중 별도 F0 control | 완료 job |
|---|---:|---:|---:|---:|
| Discovery | 3,072 | 129,024 | 16,128 | 384/384 |
| Confirmation | 48,000 | 288,000 | 36,000 | 6,000/6,000 |

각 nonzero F/family는 discovery128회와confirmation2,000회다. nonzeroF 설정 outcome은 각각112,896개/252,000개다. H0/5H1와 같은g의L은 input/soft key를 공유하고 네p는 같은F 결과를 재가중한다. 총417,024설정 outcome을417,024개 독립 input/fault draw로 합치지 않는다. M0/M1/M2의 최종 vector 합계1,251,072개를 gold+sparse delta로 독립 재구성해 감사했다. p0 gate는 통계 표본과 별도다.

탐색 전 Pareto 규칙에 따라 g61/L4096(저비용),g13/L512(높은 품질),g29/L512(균형)를 선택하고 `FINALISTS_PREREGISTERED.json`을 동결한 뒤 heldout24prompt의 fresh 확인을 수행했다.

아래는 **p_eff=1e-9, M2의 모드별 covered point estimate 중 최악값**이다. 품질은 DUE raw-pass-through completion까지 포함한 상대L2≤1%이며, accepted/yield와 별도다. 각 모드의 CI·tail·accepted-quality·M0/M1·평균L2/NMSE는 전체 CSV를 따른다.

| g/L | 최소 Pr(relative L2≤1%) | 해당 함수 | 최대 Pr(any DUE) | 해당 함수 |
|---|---:|---|---:|---|
| 13/512 | 98.7675% | product_negate | 2.2664% | ACC_bit0_stuck1 |
| 29/512 | 97.4931% | product_negate | 4.1314% | ACC_bit0_stuck1 |
| 61/4096 | 94.1240% | product_negate | 7.2635% | ACC_bit0_stuck1 |

확률은 conditional-F 결과를 Binomial(E,p)로 재가중한 추정치이며 모드의 실측 발생 비중이 아니다. wrong accepted는 이번 표본에서 미관측이나 실제 확률0을 뜻하지 않는다. F별 동시성 보정과 omitted tail≤1e-12를 포함한 per-cell CI를 함께 사용하며 전체-grid 동시95% 또는 새 prompt의 모델 정확도를 보장하지 않는다. 99% 채택 목표를 새로 가정하지 않았다.

보호된 후보 bit 공간 E는 g13=98,369,536,g29=86,081,536,g61=76,873,728이다. p1e-9의 기대 soft 후보 수는 약0.0984/0.0861/0.0769/GEMV다. H1과 다른 역할의 soft 오류가 같은 tuple에 겹치면 단일 심볼 정정 범위를 넘을 수 있어 DUE가 생긴다. per-bit p와 whole-GEMV 결과를 구분한다.

검증은 모두 PASS다. 원본 SHA/dtype/shape·INT64 gold24,576,000개, H3 minors47,184개·owner526group, 독립 decoder3,201건·상태28,992update, 새 full-g tail p0 H0 126건/H1 40,320건을 확인했다. sparse/literal144case의74,173개 raw/committed tuple, fullrange/zero/sparse/교대부호12구성·144outcome와 reporter controls도 통과했다. `LAUNCH_VERIFICATION.json`에는39개 worker의 single-thread/CPU39 제외와 PID/start tick, 동결 source가 기록돼 있다.

`POSTRUN_VERIFICATION.json`은 source15개·binary, 모든6,384개 job의 chunk/binding SHA, phase별11개 보고서 SHA·완료 coverage·분모를 재검증한 PASS receipt다. 사후 검증에서 새 MC는0회다.

결과는 `latest_run/discovery/report/`와 `latest_run/confirmation/report/`에 있다. `summary.csv`, `stratum_stats.csv`, `per_module_F.csv`, `per_role_F.csv`, `coverage.csv`, `probability_weights.json`, `pareto.csv`, `REPORT.md`, `quality_cost.png`, `peff_curves.png`, `gL_heatmap.png`를 저장했다. 빈 subgroup도0표본/넓은CI로 기록한다. 원본 ledger는 `phase/jobs/*/trials.jsonl.gz`, 고정 input/event는 `phase/frozen_draws.jsonl.gz`다. source/build/W를 run마다 복제하지 않고 임시 trial fixture는 종료 시 지웠다. GitHub 게시 여부는 별도 사전 승인 정책을 따른다.
