# EXP-20261105-02 PIM H0/H1 — 완료 결과 게시

사용자의2026-11-06 “결과 push” 요청으로 tera:8002의 완료 자료를 게시한다. 원격 main의 새4커밋을 먼저 pull하고 로컬 인계 문서를 보존·병합했다. **실험은2026-11-05 20:58:15KST DONE**, 전체 vector 독립 감사와 사후 검증 PASS다. 이번 게시에서는 새 시뮬레이션·재시도·원본 삭제를 하지 않았다.

[결과 분석](../../2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md) · [실행 코드·run.sh·재현 방법](../../2026-11-05_pim_h0_h1_peff_mc/README.md) · [실제 capture 원본·복원 안내](../../real_int8_wx_capture/DECODE_README.md).

| 단계 | 조건·분모 | 보고서 |
|---|---|---|
| Discovery | g13/29/61 × L64…4096, nonzeroF/family128회.384job/129,024설정 outcome, 이 중F0control16,128 | [보고서](discovery/report/REPORT.md), [모든 p·정책 결과](discovery/report/summary.csv), [Pareto](discovery/report/pareto.csv) |
| Confirmation | 사전동결 g13/L512·g29/L512·g61/L4096, heldout24prompt. nonzeroF/family fresh2,000회.6,000job/288,000설정 outcome, 이 중F0control36,000 | [보고서](confirmation/report/REPORT.md), [모든 p·정책 결과](confirmation/report/summary.csv), [F별 통계](confirmation/report/stratum_stats.csv), [module](confirmation/report/per_module_F.csv), [role](confirmation/report/per_role_F.csv) |

실제 input/event base draw는 각각3,072개/48,000개다. H0/5H1와 같은g의L은 pairing하고 네p는 같은F 결과를 재가중한다. 설정 outcome417,024개를417,024개 독립 draw로 합치지 않는다. M0/M1/M2의 최종 vector1,251,072개를 독립 감사했다. p0 correctness controls는 주 통계와 별도다.

실제 OPT W8A8 decode6projection/각1,000개 input·shared32prompt를8/24prompt로 분리했다. p_eff1e-12/1e-11/1e-10/1e-9는 active B8 ACC32 update당 각 bit의 후보 flip 확률이다. H1은 같은 physical lane/함수를 whole GEMV에 유지한다. exact integer r3 SECDED/T0/정상 외부 정정기/full-g tail issue·decode/raw DUE flag+continue/no retry 조건이다. 네p의 Binomial weight와tail, 각F의 실제 분모를 보존했다. native LP6/HBM latency·물리 BER·모델PPL은 측정하지 않았다.

## 검증과 그림

- [완료 receipt](completion.json), [원래 사후 검증](POSTRUN_VERIFICATION.json), [현재 게시 검증](PUBLICATION_VERIFICATION.json).
- [입력/gold 검증](validation/dataset_gate.json): 파일 hash·dtype/shape 및24,576,000개 INT64 출력을 재계산했다.
- [decoder/state/H3](validation/qualification.json), [p0 H1 40,320건/H0 126건](validation/p0_gate.json). 원본 전체 p0 case도 `validation/p0_cases/*.jsonl.gz`로 포함한다.
- [literal/sparse tuple 일치](validation/sparse/sparse_literal_parity.json), [synthetic controls](validation/synthetic/synthetic_controls.json), [reporter controls](validation/reporting/reporting_controls.json).
- [확인 후보 사전동결](FINALISTS_PREREGISTERED.json), [선택 규칙](SELECTION_RULE.json), [고정 설정](config_snapshot.json), [실행 source SHA](source_hashes.json), [compiler·의존성·binary SHA](build_receipt.json).
- [확인 p곡선](confirmation/report/peff_curves.png), [g/L heatmap](confirmation/report/gL_heatmap.png), [품질·비용](confirmation/report/quality_cost.png). 탐색 그림과 모든 CSV도 `discovery/report/`에 있다.

확률 CI는 cell/metric별95%이며 F strata 동시성과 omitted tail≤1e-12를 포함한다. 전체grid 동시95%가 아니다. 평균 상대L2와 평균NMSE는 per-trial ratio의 산술평균이다. 평균 열의 tail envelope를 평균 sampling CI로 해석하지 않는다. wrong accepted 미관측은 실제 확률0의 증명이 아니다. 양자화 scale/bias 이전 raw-int GEMV 품질이며 모델 accuracy/PPL과 구분한다.

## 원본 위치·압축·재현

원격 원본은 `tera.skku.edu:8002`의 다음 경로에 있다.

```text
/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/
  checkout/30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/
    campaign_20261105T204411_259231+0900/
  data/capture_decode_full_20261104T105323_489142Z/
  control/publication_2026-11-06/
```

컨트롤 서버에서는 같은 이름의 관리 폴더의 `server/` SSHFS와 `latest_run/` 링크로 접근한다. 대형 원시 MC chunks/bindings, W/X/Y, R NPY cache, build는 서버에 그대로 보존했다. [해시 inventory](raw_inventory/job_sha256.jsonl.gz)는 모든6,384job의 원시 결과·binding SHA와크기를 포함하고 [수집 receipt](raw_inventory/INVENTORY_RECEIPT.json)는 그 SHA를 고정한다. 이 목록은 원래 DONE receipt와 이미 전체 raw를 검사한 POSTRUN 감사에서 가져왔으며, 이번 게시에서 생략한 raw payload를 다시 전수 해시하지는 않았다. 원래 receipt의 GitHub 게시 전 상태값은 당시 기록으로 보존한다.

이 snapshot은 약61MiB이며, [EXPORT_MANIFEST.json](EXPORT_MANIFEST.json)에 게시·원본 bytes의 SHA/크기/대응 경로가 있다. 큰 JSON만 `.json.gz`로 lossless 압축했고 CSV는 바로 읽을 수 있게 보존했다. 예를 들어 다음 명령은 별도 파일에 고정 job 정의를 복원한다.

```bash
gzip -dc discovery/jobs.json.gz > /tmp/pim_discovery_jobs.json
```

원래 실행은 baseline `fac598d`와 당시 미커밋이었던 신규 구현을 사용했다. 그 실행 source15개의 hash와 지금 게시하는 파일이 일치함을 검증했다. 이 publication의 base commit은 pull 후의 부모이며 실험 실행 commit과 구분한다. 이후 재현은 이 게시 commit의 code와 원본 input SHA, seed/job plans를 사용한다. 같은 namespace 재실행은 동일 표본 재현이다.

저장소 루트에서 다음 명령은 게시 bytes·lossless 복원·source SHA·원래 report SHA·완료 분모/coverage·seed/job plan·raw inventory를 검증한다. 실험·빌드는 시작하지 않는다.

```bash
python3 30_experiments/publication/pim_h0_h1_evidence.py verify \
  30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE
```
