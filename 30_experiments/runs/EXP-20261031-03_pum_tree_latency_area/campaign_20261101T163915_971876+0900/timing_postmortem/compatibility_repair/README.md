# 저장된 timing MODEL의 I/O 호환 수정 source 보존

2026-11-06 전체 결과 게시 요청에 따라 기존 receipt가 참조하지만 Git에서 누락됐던 `source/`의5개 작은 원본 파일을 보완했다. 다섯 파일의 SHA는 기존 [receipt.json](receipt.json)의 before/after SHA와 모두 일치한다. 원본 bytes를 유지하며 새 실험·테스트·재생을 실행하지 않았다.

| 파일 | 원래 역할 |
|---|---|
| `source/replay.before.py` | 수정 전 replay I/O |
| `source/streaming.executed.py` | 원래 실행 provenance의 streaming source |
| `source/replay.after.py` | 기존 raw postprocess EOF 뒤의 호환 수정 |
| `source/packed.added.py` | packed saved-event input 지원 |
| `source/streaming.future.py` | 수정 후 streaming 버전; 원래 raw 생성에 소급 적용하지 않음 |

수정 범위는 event input 표현/count alias/strict binding/calibration label이다. source physics/scheduler/RTL 변경과 새 MC는 기존 receipt에서 모두0이다. [저장된4K spool 호환 검증](actual_saved_trial_receipt.json)과 기존 테스트·patch를 그대로 보존한다. 이는 원래 완료된 저장결과의 provenance이며 새 timing·native/물리 측정 결과를 뜻하지 않는다.
