# MAT16 이벤트 관리 수정 및 재실행

**실제 native 이동·정정 재검증 PASS.** [검증 결과](VALIDATION_20261104.md),[정확한 수치/명령](native_validation_20261104.json),[시작 기록](LAUNCH_20261104.json). 현재 상태는 연결된 run manifest를 확인한다.

사용자가11월4일 승인한 작업이다. 이전 LC31 검증 실패를 보존하고 event counter·예약/완료·refresh lifecycle을 수정한 뒤 같은 GEMV 실험을 새 run으로 실행한다. 구체적인 최종 수정·실행 상태는 이 폴더의 검증/시작 receipt와 연결된 run manifest를 기준으로 한다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-04_mat16_event_repair
./run.sh
# 출력과 simulator cache를 지정할 수 있다.
./run.sh --output /absolute/new/run --cache /absolute/shared/cache --build-jobs 2
```

공유 구현은 [원래 campaign](../2026-11-03_gem5_cimd_mat16_gemv/README.md)에 둔다. 이 wrapper는 동일한 full pipeline을 실행하므로 static/reference→build→실제 native controls→작은 GEMV→4096² 순서를 유지한다. 단계가 실패하면 이후 단계는 시작하지 않는다. 시간·고정RAM/AS 상한은 없으며 CPU1개 예약,gem51개,기본 build2threads다.

기존 실패 ELF는 외부 simulator cache `.piec/binaries/0440a3ad2fa062806925f135a4d105bf97187fbbd38e46687c903e34798e0f52/gem5.opt`에 SHA로 보존한다. 수정 전 결과를 재검토하려면 원래 source commit7233122와 실패 run의 frozen inventory를 사용한다. 새 source/patch를 과거 source와 같다고 판정하지 않는다. 빌드 트리와 source는 run마다 복제하지 않는다.

이번 작업은 기존 실행 결함 수정과 재실행이다. EXP-20261104-01의 별도 L12 faulted-state arithmetic/feedback 연구는 PROPOSED로 유지한다. 기존 MASK·이동·정정 서비스 MODEL의 경계는 실행 receipt에 표시한다.

단계 시작을 기다리는 선택적 도구는 `python3 wait_for_stage.py --run /absolute/run --stage native_full`이다. Linux inotify/pidfd 알림을 사용하고 반복 polling이나 simulator 실행을 추가하지 않는다.
