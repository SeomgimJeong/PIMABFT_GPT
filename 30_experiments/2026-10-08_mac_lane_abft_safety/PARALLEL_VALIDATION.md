# 2026-10-08 병렬 실행 검증

동시 실행 수는 [../core_config.txt](../core_config.txt)에 양의 정수 하나로
지정한다. 빈 파일, 주석만 있는 파일, 파일 없음은 CPU affinity로 확인한
논리 CPU 수에서 1을 뺀 값을 사용한다(최소 1). 현재 서버는 64개가 사용
가능하므로 기본값은 63이다. 설정은 각 실험이 시작할 때 읽는다.

독립적인 C++ 프로세스로 작업을 나눈다. MAC은 seed/입력 종류, decoder는
field/G/r/seed를 나누며 각 작업의 RNG stream과 시행 수는 기존과 같다.
constructed 검증은 설정마다 한 번, exhaustive 검증은 전체 실행에서 한 번
수행한다. 빌드, 독립 reference 검증, 분석과 두 실험의 순서는 순차 실행한다.

`full`의 MAC 작업은 15개, decoder 작업은 96개와 exhaustive 1개다.
실제 worker 수는 `min(설정 수, 작업 수)`다. worker는 논리 CPU에 고정하지
않으며 OS가 스케줄링한다. 전체 결과는 실행 폴더에 병합하고, 개별 작업의
명령/config/log/결과는 `shards/`, 동시 실행 정보는 `parallel.json`에 보존한다.

## 검증 결과

- [자동/명시적 설정 및 데이터 재현 test log](tests/validation_2026-10-08.log): 7개 test PASS.
- MAC과 decoder 각각 C++ 직접 직렬 실행 및 1/4-worker 실행의 모든 CSV/JSONL가 SHA256까지 일치했다. 모든 field/G/r, 여러 seed, 순서가 다른 부분 설정, bounded fixture/trace를 검증했다.
- 잘못된 설정값, 단일 CPU 최소값, 작업 실패 시 결과 병합 중단, 종료 신호 수신 시 실행 중 자식 프로세스 종료를 검증했다.
- [실제 campaign `./run.sh validate` log](tests/run_sh_validation_2026-10-08.log): UBSAN, C++ self-test, 독립 Python decoder 비교 18,195개, column-distance 검증, MAC fixture 60개 replay, 결과 partition 검증 모두 PASS.
- [명시적 4-worker 실행 log](tests/configured_validation_2026-10-08.log): 설정 파일의 `4`가 실제 wrapper에 전달됐으며 관측한 최대 실행 작업 수는 4개였다.
- 새 실행 3개의 immutable source hash audit와 병렬 replay 모두 PASS. 병합한 CSV/JSONL는 이전 직렬 validation 결과 7개 파일과 byte 단위로 같았다.

| 실제 실행 | 설정 worker | 작업 수 | 실행 pool 크기 | 관측 최대 실행 작업 |
|---|---:|---:|---:|---:|
| [MAC auto validate](runs/EXP-20261008-01_mac_lane_propagation/validate_20261008T142920_710360+0900/README.md) | 63 | 3 | 3 | 3 |
| [Decoder auto validate 기록](CLEANUP_2026-10-08.json) | 63 | 33 | 33 | 20 |
| [Decoder configured validate](runs/EXP-20261008-02_decoder_safety/validate_20261008T143308_586419+0900/README.md) | 4 | 33 | 4 | 4 |

짧은 validation 작업은 pool을 채우기 전에 끝날 수 있으므로 실제 관측 수는
pool 크기보다 작을 수 있다. Decoder validate의 denominator는 sampled
15,360개, constructed 136개, exhaustive 2,362,624개로 기존과 동일하다.
이 검증은 백만 회 full campaign의 성능 측정이 아니다.

기계 판독용 기록과 최종 test source hash는
[PARALLEL_VALIDATION.json](PARALLEL_VALIDATION.json)에 저장했다.
각 실행의 source snapshot/hash는 실제 실행 버전을 별도로 기록한다.
사용자 요청으로 중복 run을 정리했다. Decoder auto validate는 configured
validate와 결과 CSV/JSONL가 같아 삭제했고, manifest/config/validation/
parallel/replay 기록과 파일 hash를 cleanup JSON에 보존했다.

```bash
python3 tests/test_parallel.py
```
