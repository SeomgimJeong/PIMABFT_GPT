# 2026-11-05 실험 코드·결과 게시

사용자의 “지금까지 가능한건 git push” 요청에 따라 원격 main의 7개 변경을 먼저 반영하고, 서버에 보존된 완료 결과와 실행 중인 실험의 중간 기록을 정리했다. 기록 시점은 **2026-11-05 19:24 KST**이며, 이후 진행 상황은 서버의 원래 run에서 확인한다. 이번 게시 작업에서는 새 시뮬레이션·재시도·스케줄 변경을 하지 않았다.

| 실험 | 게시 시점 상태 | 본 통계 범위 | 자료 |
|---|---|---|---|
| 실제 OPT decode W/x, DEC g4 L4/8/12 | DONE, 60,000/60,000 | 고정 10쌍 × 3L × 쌍당 2,000회 | [자동 보고서](real_decode_L4_L8_L12_DONE/report/report.md), [난수 비교](real_decode_L4_L8_L12_DONE/final_review_20261105T141135+0900/COMPARISON_KO.md), [L2 평균](real_decode_L4_L8_L12_DONE/final_review_20261105T141135+0900/L2_MEANS_KO.md), [NMSE](real_decode_L4_L8_L12_DONE/final_review_20261105T141135+0900/NMSE_KO.md) |
| 난수 DEC g2/4/8 × L1/2/4/8 | DONE, 24,000/24,000 | 12구성 × fresh 2,000회, 별도 benchmark 12회 제외 | [분석](DEC_RANDOM_DONE/RESULT_ANALYSIS.md), [품질표](DEC_RANDOM_DONE/grid_quality.csv), [검증](DEC_RANDOM_DONE/summary_receipt.json) |
| 난수 SEC g2/4 × L1/2 | DONE, 8,000/8,000 | 4구성 × fresh 2,000회, 별도 benchmark 4회 제외 | [분석](SEC_RANDOM_DONE/RESULT_ANALYSIS.md), [품질표](SEC_RANDOM_DONE/grid_quality.csv), [검증](SEC_RANDOM_DONE/summary_receipt.json) |
| DEC g4 L1/2, 실제·난수 | RUNNING, 11,312/44,000 | 실제 동일 10쌍으로40,000회 + fresh 난수4,000회 예정 | [시점별 manifest](L1_L2_RUNNING_SNAPSHOT/manifest.json), [중간 보고서](L1_L2_RUNNING_SNAPSHOT/report/report.md) |
| gem5-CIMD MAT16 GEMV | RUNNING | native gate/smoke 완료 기록과 full 단계 중간 자료; 전체 완료 주장은 하지 않음 | [manifest](GEM5_RUNNING_SNAPSHOT/manifest.json), [내보낸 파일 목록](GEM5_RUNNING_SNAPSHOT/EXPORT_MANIFEST.json) |

위 MC는 4096² signed INT8, 논리 MAJ3 출력당 IID p=1.7e-6, 정확 정수 T=0, 정상 외부 정정기, no retry, 전체 raw DATA/CHECK DUE 유지 조건이다. M0/M1/P0는 같은 시행의 paired 출력이다. 실제 입력은 SmoothQuant W8A8 OPT-6.7B의 layer0/15/31 q_proj/out_proj 여섯 W와 WikiText-2 test의 실제 single-token decode x에서 사전 선택한 10쌍이다. 실제/난수, 새/과거 캠페인의 표본을 합치지 않는다. 평균 상대 L2와 평균 NMSE는 서로 다른 통계다. MC 결과는 native timing·물리 BER·모델 PPL 결과를 뜻하지 않는다. DEC/SEC의 MODEL·generic RTL 비용도 native timing·PDK 면적과 구분한다.

L1/2의 첫 setup 실패도 [원본 검증 기록](L1_L2_SETUP_FAILURE_PRESERVED/EXPORT_MANIFEST.json)으로 보존했다. 기존 비교 wrapper의 L4/8 전용 guard를 새 adapter에서 확장하고 전부 재검증한 뒤 현재 run을 시작했으며, 실패한 setup에서 본 MC는 0회였다. [node-ready setup](control_20261103_setup/EXPORT_MANIFEST.json)·[final controls](control_20261103_final/EXPORT_MANIFEST.json)도 보존하며, 이 controls가 native 재구성·timing gate 전체의 완료를 뜻하지 않는다.

## 실행 코드와 재현

- [실제 L4/8/12 코드·run.sh·입력 선택](../../2026-11-05_real_decode_dec_g4_mc/README.md)
- [실제/난수 L1/2 코드·run.sh·검증](../../2026-11-05_dec_g4_L1_L2_random_real/README.md)
- [이전 난수 DEC launcher](../../2026-11-02_dec_small_group_confirmation/README.md), [SEC launcher](../../2026-11-02_sec_small_group_confirmation/README.md)
- [실제 decode 수집·복원 안내](../../real_int8_wx_capture/DECODE_README.md), [원본 배열 검증 메타데이터](../../real_int8_wx_capture/evidence/README.md)

각 launcher의 validate/full 명령, 고정 config, 소스 SHA, 입력 SHA, fault seed 목록을 함께 저장했다. 같은 namespace로 재실행하면 동일 표본을 재현하며 새 독립 표본으로 추가하지 않는다. 현재 실행 중인 소스는 동결 상태를 유지했다. 실행할 때마다 source/build를 run에 복제하지 않으며, 이 폴더의 결과 내보내기는 이번 Git 게시를 위한 한 번의 별도 정리다. 새로 pull한 PIM H0/H1 요청은 미실행 상태를 유지한다.

## 원본 보존과 압축

[PUBLICATION_INDEX.json](PUBLICATION_INDEX.json)은 모든 원본 서버 경로와 상태를 기록한다. 각 하위 `EXPORT_MANIFEST.json`에는 게시 파일과 원본 파일의 SHA256·크기·대응 경로가 있다. 원시 final vector/event, 대형 debug log, ELF/build, W/x/model cache는 원래 서버 경로에 보존하며 삭제하지 않았다. 이 내보내기는 약74 MiB다. 이전 raw 감사·hash 목록을 보존하지만, 생략한 수십 GB의 raw를 이번 게시에서 다시 전수 해시하지는 않았다.

`encoding=gzip_original_bytes`인 파일은 크기 때문에 확장자에 `.gz`를 붙여 lossless 압축했다. 예를 들어 다음 명령은 별도 경로에 원래 JSON bytes를 복원한다. 기존부터 `.gz`였던 파일은 그대로 보존했다.

원본 CSV의 CRLF와 gem5 생성 config의 공백도 SHA 검증 대상이므로 그대로 보존한다. 이 결과 폴더에는 Git newline 정규화를 끄는 `.gitattributes`를 적용했다.

```bash
gzip -dc real_decode_L4_L8_L12_DONE/report/summary.json.gz > /tmp/pimabft_real_decode_summary.json
```

저장소 루트에서 다음 검증은 Git에 게시한 bytes, 압축 복원 SHA, 완료 표본 수·검증 receipt, 최종 보고서 output SHA, 두 MC의 동결 source SHA를 확인한다. 시뮬레이션이나 빌드를 시작하지 않는다.

```bash
python3 30_experiments/publication/verify_exports.py \
  30_experiments/publication/2026-11-05_execution_update
```

저장된 검증 결과는 [PUBLICATION_VERIFICATION.json](PUBLICATION_VERIFICATION.json)에 있다. 실행 중 snapshot의 manifest와 report는 각각의 관측 시각이 다를 수 있으며, 최종 인증이나 전체 완료 결과로 사용하지 않는다. exporter는 live report lock을 공유 획득해 복사했고, 최종 완료 결과와 중간 기록을 별도 폴더로 표시했다.
