# gem5 디버그 로그 정리와 기본 출력 축소 — 2026-11-08

사용자가 완료 로그와 불필요한 파일 삭제, 과도한 상세 로그 비활성화를 명시적으로 승인했다. 수치 결과·설정·입력·seed·검증·실패 기록과 현재 실행 중인 gem5는 보존한다. 중단된 본 실험 재시작이나 GitHub 게시 요청은 이번 작업에 포함되지 않는다.

## 삭제한 것과 보존한 것

`runs/cleanup_20261108T171524_572564+0900/receipt.json`: 닫힌, Git 미추적 `native_debug.log` **64개 / 230,264,578,048bytes(약214.45GiB)**를 삭제했다. 완료된 실행뿐 아니라 끝난 검증·수동 중단된 준비 실행·디스크 가드로 중단된 L1/2의 상세 로그도 정리했다. 삭제 전 inode/bytes/mtime와 head/tail sample SHA를 계획에 기록하고 열린 descriptor를 재확인했다. 대형 로그 전체 SHA를 새로 계산했다고 주장하지 않는다.

보존한 result/ROI/lifecycle/command/stats **264개 파일의 SHA가 삭제 전후 일치**했다. 배열·원시 수치 vector·집계·source/config·실행파일·재사용 build cache는 삭제하지 않았다. allocator geometry 로그는 실제 mapping 문장을 따로 추출하고 원래 raw SHA를 남겼다. Git에 이미 보존된 작은 upstream-control 로그와 **L12 P0가 쓰는 열린 로그**는 제외했다. 실행 중 파일을 unlink하거나 truncate하지 않았고 프로세스도 종료하지 않았다.

로그 정리 직후 여유 공간은13,807,853,568→244,067,606,528bytes로 증가했다. 이후 실행 중인 L12 P0와 검증 출력에 따라 달라질 수 있다. 전체 경로·제외 사유·검증은 위 run의 `plan.json`, `receipt.json`에 있다.

다시 정리할 때는 기본 dry-run으로 확인하고 명시적으로 실행한다.

```bash
python3 30_experiments/2026-11-08_gem5_log_cleanup/cleanup.py
python3 30_experiments/2026-11-08_gem5_log_cleanup/cleanup.py --execute
```

## 새 로그 정책

[기존 native driver](../2026-11-03_gem5_cimd_mat16_gemv/gem5/native_driver.py)의 정상 GEMV·upstream·산술·이동·checkpoint 제어 명령에서 `--debug-flags`/`--debug-file`을 기본으로 제거했다. HugePage의 per-address lookup/translation 로그와 RowOp 로그가 모두 기본 OFF다. stdout·stats·ROI·결과·lifecycle 기록은 계속 남는다.

물리 메모리 배치를 검증하는 전용 `geometry_control`만 HugePage를 일시적으로 사용한다. 종료 직후 실제 pool/mapping 문장만 `allocator_mapping.log`로 추출하고 대형 raw trace를 삭제한다. geometry validator는 이 compact 실제 mapping을 계속 검사하므로 가상 주소 인접성으로 물리 배치를 대체하지 않는다. 실제 재검증에서는 mapping 기록이 **1,705bytes**였다. 상세 진단이 꼭 필요하면 `--debug-hugepage` 또는 `--debug-rowop`을 명시적으로 지정할 수 있다.

이미 시작한 L12 P0 프로세스는 시작 당시 옵션을 사용한다. 해당 프로세스를 중단하거나 ptrace로 변경하지 않았으므로 그 열린 로그는 계속 남는다. 이 변경은 **새로 시작하는 실행**에 적용된다. 기존 프로세스 내부의 MAT/산술/모델 시간이나 샘플을 변경하지 않는다.

## 재현과 검증

변경 전 native driver와 L1/2 runner를 `source_before/`에 보존했고 원래 SHA를 `source_before/index.json`에 기록했다. 과거 run의 source inventory를 덮어쓰지 않는다. 새 L1/2 launcher는 정확히 검증된 logging-only source 전환만 허용하며 임의의 source 변경은 계속 거절한다. [logging_policy_transition.json](logging_policy_transition.json)에 before/after SHA·보존 source·native 재검증 기록을 연결한다.

Driver의 산술/ROI/명령 카운터/검사·정정 검증 등21개 기존 method AST는 원본과 일치한다. 변경된 method는 출력 옵션을 만드는 `native`와 compact mapping 경로를 넘기는 `validate`뿐이다. 실제 simulator ELF·AP/AAP 구현·guest 산술·g/L·decoder·Q16·transport·controller 수는 바꾸지 않았다.

검증:

```bash
python3 -m unittest discover -s 30_experiments/2026-11-08_gem5_log_cleanup -p 'test_*.py'
python3 -m unittest discover -s 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/validation -p test_native_driver.py
```

새 로그 정책4개와 기존 fail-closed/native artifact gate5개가 PASS다. 이어 기존 native driver의 `validate`를 한 CPU에서 다시 실행해 upstream·geometry·산술·이동·checkpoint의 실제 native5control도 전부 PASS했다. 출력은 `runs/native_validation_quiet_20261108/`이며 실제 command/config/geometry/산술·이동·capture/feedback 결과로 현재 qualification을 갱신했다. simulator ELF SHA는 그대로이고 L1/2 launcher의 exact source 전환도 통과했다. 임의의 산술 source 변경은 계속 거절하는 negative check도 확인했다.

`verification.json`의 최종 PASS는 삭제된64로그·보존264파일, unit9/native5, compact mapping1705bytes/물리base16개, 동일 simulator ELF, L1/2 source binding, 실행 중 L12 P0의 PID/start tick 생존을 확인한다. 추가로 재생성 가능한 Python bytecode cache166,300bytes를 정리했다. 이 검증은 새4096² 본 실험이나 Monte Carlo 표본을 만들지 않았다. 중단4구성은 재시작하지 않았다.
