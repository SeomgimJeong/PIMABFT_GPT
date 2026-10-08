# 2026-10-08 — MAC lane propagation and ABFT decoder safety

이번 campaign은 EXP-20261008-01과 EXP-20261008-02를 함께 보관한다.
**최신 full 결과는 [FULL_RESULTS_2026-10-08.md](FULL_RESULTS_2026-10-08.md)**에 있다.
앞서 작성한 pilot 기반 연구 분석은 [ANALYSIS.md](ANALYSIS.md)에 보존한다.

```text
2026-10-08_mac_lane_abft_safety/
  README.md
  ANALYSIS.md
  VALIDATION_REPORT.md
  ORGANIZATION.json
  run.sh
  src/                 C++ 모델, Python 검증기, 공통 코드
  runs/                보존한 실행 결과·로그·소스 사본·binary
  analysis/            분석 재현 script, 요약 CSV, 그림
```

## 실행

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-08_mac_lane_abft_safety
./run.sh smoke
./run.sh validate
```

각 실행은 이 campaign의 `runs/` 아래 새로운 폴더를 만든다. 기존 결과는
덮어쓰지 않는다. 개별 실험·parameter 변경은 [src/README.md](src/README.md)를 따른다.

동시 실행 수는 [../core_config.txt](../core_config.txt)에 양의 정수 하나로
지정한다. 비어 있거나 파일이 없으면 사용 가능한 논리 CPU 수에서 1을 뺀
값을 쓴다(최소 1). `./run.sh full`도 자동으로 이 설정을 읽는다.
실험 내부의 독립 작업을 병렬로 실행하고, 결과는 한 실행 폴더에 합친다.
작업 수가 설정 수보다 적으면 동시 실행 수는 작업 수로 제한된다.
빌드·독립 검증·결과 분석과 두 실험의 순서는 기존처럼 순차 실행한다.
[병렬 실행 검증 기록](PARALLEL_VALIDATION.md)에 실제 설정과 재현 검증을 보관했다.

최신 완료 full 두 개의 요약 CSV/그림을 다시 생성하려면:

```bash
python3 analysis/analyze.py --latest-full
```

## 우선 읽을 결과

- [최신 종합 full 분석](FULL_RESULTS_2026-10-08.md)
- [01 parallel full 결과](runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md)
- [02 million-per-class full 결과](runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/analysis.md)
- [소프트웨어 검증 보고서](VALIDATION_REPORT.md)

01은 지정된 operation-level 전체 범위를 실행했다. 02는 작은 유한체의
전수 검사와 클래스/config/seed별 백만 회, 총 7억 2천만 회 sampling을 완료했다.
모델은 정수·유한체이며 FP8, 실제 retry 및 hardware 비용 모델은 아직 없다.

사용자 요청으로 반복 테스트를 정리해 run 19개 중 5개를 남겼다.
최신 full 2개, UBSAN validation 2개와 pilot/full 비교용 decoder v2 pilot
1개다. 목록과 삭제 기록은 [runs/README.md](runs/README.md),
[CLEANUP_2026-10-08.json](CLEANUP_2026-10-08.json)에 있다.

실행별 `analysis.md`는 `run.sh`가 자동 생성한다. 두 실험의 종합 연구
해석과 pilot/full 비교는 별도 검토 결과다. 인수 없는 `python3 analysis/analyze.py`는
기존 MAC과 동일한 parallel full/decoder v2 pilot 기반 요약을 재생성한다.

## 이동과 원본 보존

기존 `30_experiments/src/`, `runs/`, `VALIDATION_REPORT.md`를 이 폴더로
옮겼다. 기존 파일 287개는 이동 직후 SHA256으로 동일함을 확인했다.
`ORGANIZATION.json`은 이동 목록·hash·run 위치를 기록한다.

기존 run의 `manifest.json`, log, `source_snapshot/`는 실행 당시 원본이다.
그 안의 절대 경로가 이전 위치를 가리키더라도 기록을 임의로 다시 쓰지 않는다.
각 run의 `relocation.json`이 현재 위치를 알려 주며, 현재
`src/common/audit_run.py`는 이동된 binary 위치를 해석해 재현할 수 있다.

`smoke_20261008T135813_132240+0900`은 manifest에 RUNNING이 남았지만 이동 시점에
관련 process가 없었고 완료 결과도 없었다. 이동 당시 원본을 보존한 뒤,
이번 사용자 요청에 따라 다른 중복/구버전 테스트와 함께 삭제했다.
삭제한 실행의 설정·검증 기록·파일 hash는 cleanup JSON에 남겼다.
기존 이동 검증 기록은 당시 상태를 기록하며 현재 run 목록은 `runs/README.md`를 따른다.

이동 후 campaign의 `./run.sh validate`로 두 실험의 UBSAN·독립 검증·소규모
실행을 다시 통과했다. 기존 decoder pilot을 현재 위치에서 재실행한 CSV/JSONL도
원본과 byte 단위로 같았다. 결과는 [REORGANIZATION_CHECKS.json](REORGANIZATION_CHECKS.json)과
해당 run의 `relocation_audit.json`에 기록했다.
