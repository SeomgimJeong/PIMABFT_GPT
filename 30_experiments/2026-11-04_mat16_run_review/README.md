# MAT16 실행 사후 검증

11월3일 native 실행의 로그·receipt·source/binary SHA를 검증하고 MAT 이동의8-bit pending-event overflow를 정적으로 재현한다. simulator 빌드·native 실행·MC·원래 source/result 수정은 수행하지 않는다.

```bash
./run.sh
# 또는 다른 저장 결과 경로와 새 출력 지정
./run.sh --run /absolute/original/run --output /absolute/new/review
```

기본 대상은 `EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900`이다. 분석은 Python3와 g++17을 사용한다. 같은 출력은 덮어쓰지 않는다. 전체 native debug trace와 simulator ELF는 로컬에 보존하며 Git에는 작은 결과·원본 inventory/SHA·trace tail을 게시한다. 로컬 전용 파일까지 재검증하려면 원래 서버 출력과 외부 simulator cache가 필요하다.

프로브는 실제 이동 helper에서 burst plan을 만들고 `uint8_t` 카운터 산술을 재현한다. 실제 gem5를 다시 실행하거나 수정안이 runtime 오류를 해결했음을 입증하는 테스트는 아니다. 실패 지점의 카운터 실제값은 원래 로그에 없다. 정적 overflow와558-burst 마지막 native trace의 일치를 근거로 원인을 판정한다.
