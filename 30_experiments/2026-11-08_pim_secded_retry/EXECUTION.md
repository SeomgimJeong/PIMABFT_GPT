# PIM SECDED retry 실행·재현

이 문서의 namespace는 **EXP-20261108-02_pim_secded_retry**다. `config.json`의 요청 ID `EXP-20261108-02`는 그대로 보존한다. 같은 번호를 쓰는 local gem5 continuation은 별도 실험이며 여기의 입력·출력·PID와 합치지 않는다.

새 원격 루트는 `/home/wjdtjarla4/PIM_ABFT/2026-11-08_pim_secded_retry_tera8002`다. `checkout/`은 이번 요청의 별도 source snapshot이다. 기존 November5 checkout, actual capture, 완료 run은 읽기 전용으로 재사용한다. 원격 raw chunks·fixture/cache는 Git에 넣지 않는다.

컨트롤 서버 연결 폴더는 `/home/wjdtjarla4/PIM_ABFT/2026-11-08_pim_secded_retry_tera8002`이며 `server/`가 위 원격 루트의 SSHFS mount다. 연결 정보는 해당 폴더의 `connection.json`, 현재 원격 결과는 `server/latest_run`에 둔다. 인증정보는 저장하지 않는다.

## 검증과 실행

```bash
cd 30_experiments/2026-11-08_pim_secded_retry
./run.sh validate
./run.sh actual-gate --draws "$DRAWS" --data "$DATA" --output "$NEW_GATE" --benchmark
python3 controller.py --draws "$DRAWS" --data "$DATA" --output "$NEW_RUN" --workers 39
./run.sh audit --output "$NEW_RUN" --draws "$DRAWS" --data "$DATA"
```

`DRAWS`는 기존 campaign `campaign_20261105T204411_259231+0900/confirmation/frozen_draws.jsonl.gz`다. SHA256 `691b7509ff990cc8720746ca16c67ea6bc9f3536846791cf8371a7edb854c0da`의 48,000개 draw만 허용한다. `DATA`는 기존 `2026-11-05_pim_h0_h1_peff_tera8002/data/capture_decode_full_20261104T105323_489142Z`다. 새 경로만 출력으로 받으며 자동 재개·실험 재실행·scheduler 변경은 없다. `controller.py`는 단 한 번의 full 실행이 성공한 뒤 독립 후처리 감사를 실행한다. detached 실행 시 같은 Python 환경과 `PYTHONDONTWRITEBYTECODE=1`, BLAS/OMP thread 수 1을 전달한다.

40 logical CPU 서버에서 worker39개를 사용한다. 본 실행 affinity는 CPU0..38이고 CPU39를 예약한다. 일반 실행기는 `min(63, available logical CPU-1)`보다 큰 worker 요청을 거부한다. RAM/AS·CPU 시간·wall time 상한은 없고, chunk 시작마다 free disk20GiB 이상을 확인한다. 큰 debug log를 저장하지 않는다.

## 사전 검증 증거

local 단일 CPU smoke는 역사 커널의 최초 시도126셀, synthetic summary1,008행, clean retry·영구고장 유지·두 번째 DUE·sparse/literal·wave 중복 제거에서 PASS했다. 새 63-worker guard의 초과 요청 거부는 `SOURCE_ADJUSTMENT.json`에 기록한다. 이 변경은 산술·정정기·draw·seed·strata·비용 추정기를 바꾸지 않는다.

실제 OPT gate는 frozen draw9개(g별 F0/2/7 각1개)를 사용했다. 역사 커널 재실행378셀과 **기존 완료 raw의 같은 draw54셀**에서 최초 delta·DUE 수·정정 수·fixture hash가 일치했다. 별도의 Python literal ACC32/reset/clamp·정수 SECDED decoder와 C++ sparse/literal432개 checkpoint가 일치했다. 첫/마지막 segment, padded tail, clean/1/2/4-site 패널을 포함한다. gate의 표본을 새 통계 확인 표본으로 세지 않는다.

단일 worker의 g13/F7 8draw(336 outcome) benchmark는2.503초와 gzip38,160B였다. 6,000chunk로 단순 확장하면 compressed raw 약229MB이며, full39workers의 이상적 계산 시간은 약6.4분이다. gold 검증·cache·I/O·수집·독립 감사 시간은 추가된다. 측정 시 free disk 약511GiB, MemAvailable 약485GiB였다. 동시 임시 fixture는 약0.5GiB, 전체 fixture 덮어쓰기는 약0.5TiB 규모로 예상했다. 시간 추정은 구성 제외/중단 기준이 아니다.

## 결과 해석과 감사 범위

전체 분모는 unique first draw48,000개, 각 draw의 7L×6mode를 합친 paired outcome2,016,000개다. 두 정책·네 p 및 내부 retry4회는 독립 GEMV 표본 수에 더하지 않는다. 1,008 summary행은 g3×L7×mode6×policy2×p4다. 기존 확인 설정의 no-retry72셀은 기존 게시 CSV와 다시 비교한다. 나머지 L은 동일 cohort의 paired 확장 비교이며 새 prompt 집합 heldout이 아니다.

`nominal_mac_updates`는 **padding DATA와 CHECK limb를 포함한 원래 protected GEMV**의 B8 update 수다. 재시도 `fraction_of_nominal`은 이 분모를 사용한다. 무보호 실제 DATA-only B8 update 분모가 필요하면 `4096×512=2,097,152`로 별도 계산한다. group 비용은 실패 그룹만, wave 비용은 같은 `(wave,segment)`의 재발행을 한 번만 세고 마지막 부분 wave의 실제 그룹 수를 반영한다. 재발행 wave 내 이미 정상인 결과는 보존하고 재계산 결과를 폐기하는 기능 가정이다. 명령 timing·bank mask·queues·native latency는 OPEN이다.

확률은 첫 F와 retry F의 두 단계 이항 가중 covered estimate다. `*_tail_only_upper`는 생략 tail만 더한 값이며 신뢰구간이 아니다. finite Monte Carlo 표본오차가 남는다. 가중 작업량·2차 moment·표준편차도 covered first-F 공간의 값이다. raw retry 사이트와 전체 최초 root delta를 ledger에 모두 저장하지 않으므로 저장 aggregate만으로 전체 fault arithmetic을 독립 재실행할 수 없다. 별도 actual gate가 산술 검증을, `independent_audit.py`가 모든 chunk의 coverage/유일성·binding·비용·양단 가중·summary·해시 감사를 맡는다. 물리 BER·silicon correctness·모델 PPL/accuracy 결과는 아니다.
