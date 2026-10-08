# 2026-10-08 — MAC lane propagation and ABFT decoder safety

이번 campaign은 EXP-20261008-01과 EXP-20261008-02를 함께 보관한다.
**분석 결론과 다음 실험 제안은 [ANALYSIS.md](ANALYSIS.md)**에 있다.

```text
2026-10-08_mac_lane_abft_safety/
  README.md
  ANALYSIS.md
  VALIDATION_REPORT.md
  ORGANIZATION.json
  run.sh
  src/                 C++ 모델, Python 검증기, 공통 코드
  runs/                모든 실행 결과·로그·소스 사본·binary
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

저장된 주요 결과에서 분석만 다시 생성하려면:

```bash
python3 analysis/analyze.py
```

## 우선 읽을 결과

- [01 full 결과](runs/EXP-20261008-01_mac_lane_propagation/full_2026-10-08/analysis.md)
- [02 v2 pilot 결과](runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/analysis.md)
- [소프트웨어 검증 보고서](VALIDATION_REPORT.md)

01은 지정된 operation-level 전체 범위를 실행했다. 02는 작은 유한체의
전수 검사와 3-seed pilot을 실행했고, 클래스별 백만 회 sampling은 미실행이다.
모델은 정수·유한체이며 FP8, 실제 retry 및 hardware 비용 모델은 아직 없다.

## 이동과 원본 보존

기존 `30_experiments/src/`, `runs/`, `VALIDATION_REPORT.md`를 이 폴더로
옮겼다. 기존 파일 287개는 이동 직후 SHA256으로 동일함을 확인했다.
`ORGANIZATION.json`은 이동 목록·hash·run 위치를 기록한다.

기존 run의 `manifest.json`, log, `source_snapshot/`는 실행 당시 원본이다.
그 안의 절대 경로가 이전 위치를 가리키더라도 기록을 임의로 다시 쓰지 않는다.
각 run의 `relocation.json`이 현재 위치를 알려 주며, 현재
`src/common/audit_run.py`는 이동된 binary 위치를 해석해 재현할 수 있다.

`smoke_20261008T135813_132240+0900`은 manifest에 RUNNING이 남았지만 이동 시점에
관련 process가 없었고 완료 결과가 없다. 원본을 보존하고 연구 분석에서 제외한다.
다른 완료된 smoke 재실행은 동일 실험의 재현 기록으로 보관하며,
주요 full/pilot에 합산하여 독립 시행 수를 부풀리지 않는다.

이동 후 campaign의 `./run.sh validate`로 두 실험의 UBSAN·독립 검증·소규모
실행을 다시 통과했다. 기존 decoder pilot을 현재 위치에서 재실행한 CSV/JSONL도
원본과 byte 단위로 같았다. 결과는 [REORGANIZATION_CHECKS.json](REORGANIZATION_CHECKS.json)과
해당 run의 `relocation_audit.json`에 기록했다.
