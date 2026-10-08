# Experiment Runs

사용자 요청으로 반복 테스트 19개 중 다음 5개를 보존했다.

| 실험 | 보존 실행 | 용도 |
|---|---|---|
| MAC | [full_20261008T143722_462288+0900](EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md) | 주요 full 결과: 1,500 tiles / 270,000 고장 사례 |
| MAC | [validate_20261008T142920_710360+0900](EXP-20261008-01_mac_lane_propagation/validate_20261008T142920_710360+0900/README.md) | UBSAN, 독립 fixture 검증, 병렬 재현 |
| Decoder | [full_20261008T143736_977555+0900](EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/README.md) | 주요 full 결과: 720,000,000 sampled events |
| Decoder | [pilot_v2_2026-10-08](EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/README.md) | 기존 분석 및 pilot/full 비교 baseline |
| Decoder | [validate_20261008T143308_586419+0900](EXP-20261008-02_decoder_safety/validate_20261008T143308_586419+0900/README.md) | 최신 UBSAN, 명시적 4-worker 실행, 병렬 재현 |

중복 smoke/validation, 구버전 decoder pilot/validation, 데이터가 동일한
이전 MAC 직렬 full과 실제 process가 없는 미완료 smoke 등 14개를 삭제했다.
삭제 전 설정·검증·파일별 SHA256과 보존 기준은
[CLEANUP_2026-10-08.json](../CLEANUP_2026-10-08.json)에 기록했다.
약 130.3 MiB의 run 데이터가 제거됐다. 보존한 run의 모든 파일과 결과 hash를 확인했다.

새로운 실행은 timestamp별 새 폴더에 저장한다. 필요한 증거를 선별하는
정리는 사용자의 요청에 따라 수행한다.
