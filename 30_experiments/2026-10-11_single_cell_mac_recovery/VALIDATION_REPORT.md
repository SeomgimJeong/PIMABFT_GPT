# 실행 환경 검증 — 2026-10-12

최종 소스로 실행한 `./run.sh validate`와 독립 기준 모델 테스트 13개가 모두 통과했습니다.
`./run.sh --build-only`로 일반 실행용 `-O2` 빌드도 준비했습니다.
이 보고서는 셋업 검증 시점의 기록으로, 당시 MAC K32 pilot, 셀 K64 전체 행렬과 K128 후속 행렬은 실행 전이었습니다.
이후 두 본 실험이 같은 날 완료됐습니다. 최신 완료 상태와 결과 링크는 [캠페인 README](README.md)에 있습니다.

| 실험 | gate | smoke | 독립 검증 | 실행·검증 시간 | 저장 결과 |
|---|---|---|---|---:|---:|
| MAC/checksum | 1,699 physical / 3,097 결과 행 | 60 physical / 110 결과 행 | PASS | 3.522초 | 6.11MiB |
| 단일 셀 복구 | 348 primary / 382 전체 행 | 924 primary / 958 전체 행 | PASS | 0.915초 | 3.40MiB |

시간은 빌드를 제외한 engine·독립 검증 시간입니다. 저장 용량은 최종 manifest를 포함한 해당 검증 run 전체입니다.
대조군은 supported 결과와 구분됩니다. 셀 controls는 clean 10개 + MAC-only 24개이며, secondary 두 셀 반례는 primary 보장 밖의 증거입니다.

| 검증 항목 | 확인한 내용 |
|---|---|
| 오류 모델 | raw 비트 방향·부호, 재읽기 지속성, 실제 rewrite 이후 재발, 실제 MAC product/reset/update 주입 |
| MAC 복구 | 전체 H pair/rank 및 unsafe support, D2 소유자 0/1/2 disagreement, checksum 정정·비용·zero write |
| 저장 복구 | 실제 read/write/readback 순서, unaffected bytes, authoritative raw decoder/probe, retry·교통량 |
| 독립성 | Python 임의 정밀도 모델 재계산, 변조된 관측값·출력·비용·write authority 거부 |
| 실행 관리 | fixture PRNG, core config·4 worker 상한, 실패·timeout 프로세스 그룹 종료·기록 |

검증 원본:

- mac: [자동 요약](runs/EXP-20261011-02_spatial_mac_planes/validate_20261012T150558_176971+0900/2026-10-12_native_contract_pilot/analysis.md), [실행·소스 해시](runs/EXP-20261011-02_spatial_mac_planes/validate_20261012T150558_176971+0900/manifest.json)
- cell: [자동 요약](runs/EXP-20261011-01_cell_repair_epochs/validate_20261012T150606_690571+0900/analysis.md), [실행·소스 해시](runs/EXP-20261011-01_cell_repair_epochs/validate_20261012T150606_690571+0900/manifest.json)
- [13개 테스트 로그](tests/validation_2026-10-12.log)
- [검증 집계 JSON](VALIDATION_REPORT.json)

정수 T=0의 소프트웨어 검증입니다. 실제 native PIM 명령·FP8·물리적 fault coverage·성능·면적·에너지는 검증하지 않았습니다.
대표 raw receipt를 독립 replay하고 모든 CSV의 분모·불변식을 확인합니다. 앞으로 실행할 전체 행렬의 모든 연산 trace를 사전 검증한 것은 아닙니다.
각 run의 소스/실행 파일 hash가 실제 검증 소스와 일치하고, 저장 용량 기록도 실제 바이트 합계와 일치함을 확인했습니다.
