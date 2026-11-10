# 실행과 재현

GitHub 요청은 `config.json`에 원문 설정으로 보존한다. 실제 진행 상태는
`queue_state.json`과 출력 디렉터리의 `manifest.json`/`completion.json`으로 확인한다.
요청의 `NOT_STARTED` 필드는 실행 결과를 대신하지 않는다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults
./run.sh queue-status       # g8 완료를 기다리는 한 번의 후속 실행 상태
./run.sh status             # 후속 실행이 시작된 뒤 현재 진행 상태
./run.sh validate           # 독립 검증 + 실제 입력 60개 제어 조건, 본 표본 제외
./run.sh full               # 검증을 거쳐 새 40,000회 캠페인; 기존 출력 덮어쓰기 없음
./run.sh report             # 저장된 결과만 재분석
```

`./run.sh queue`는 실행 중인 g8의 PID와 시작 tick을 고정하여 한 번의 후속
실행을 예약한다. 이미 예약했다면 중복 예약하지 않는다. Linux pidfd의 종료
알림을 기다리므로 주기적으로 진행률을 조회하지 않는다. g8의 60,000회 완료,
최종 보고서, 독립 parity 검증, DONE 표식 및 고정 소스 해시가 모두 맞아야
다음 캠페인을 시작한다. 다음 소스/빌드의 예약 시 해시도 다시 확인한다.
실패하면 `STOPPED_WITH_REASON`과 사유를 남긴다. 재시도·재개·정기 예약 및
git push는 자동으로 수행하지 않는다. 대화를 닫아도 분리된 프로세스는 유지된다.
서버 재부팅 후의 자동 재개는 구성하지 않는다.

## 자원과 산출물

- 단일 스레드 worker 최대 63개. `30_experiments/core_config.txt`가 있으면
  그 값도 상한으로 적용한다. 논리 CPU 한 개를 남기고, 실행 중인 기존 gem5의
  CPU affinity를 피한다. 현재처럼 gem5가 CPU 0·1을 쓰면 CPU 2~62의 61 worker다.
- 전체/단계 실행 시간, CPU 시간, 주소 공간/RAM의 인위적 제한을 두지 않는다.
  남은 디스크 20 GiB 및 캠페인 출력 64 GiB 보호는 적용한다.
- 출력: `30_experiments/runs/EXP-20261110-01_pum_dec_g4_L1_L2_mixed_faults/campaign_<날짜>/`.
  소스와 입력 배열을 run마다 복제하지 않는다. 해시, 경로, 설정, seed, 결과를 저장한다.
- `validation/`: 독립 행 연산·DAG·정정기·실제 입력·보고서 검증 및 벤치마크.
- `jobs/`: 8회씩 묶은 5,000개 작업. 각 시행의 세 정책 전체 DATA 출력, 정확한
  E/Q, 계층 attribution, 노출/반전 카운터와 seed를 압축 JSONL로 보존한다.
- `report/`: 상대 L2/NMSE·1/2/3% 품질·exact·DUE·정정/검사 비용 CSV.
  추가 CSV는 MAJ-only 대비 차이, L1/L2 paired 차이, 오류원별 노출,
  DUE 포함 전체 평균과 DUE 없는 시행의 조건부 평균을 구분한다.

## 기능 모델의 정확한 범위

MAJ 난수와 기존 기준군을 대응시키기 위해 기존 **3-MAJ full adder**의 논리식을
유지한다. 각 MAJ를 `AAP 입력 scratch 복사 3개 → destructive AP 1개 → 결과
보존 AAP 1개`로 낮춘다. AP의 sense 오류 하나를 세 scratch 행에 동일하게
반영한다. AND는 결과 비트당 AAP 4개, ADD는 결과 비트당 AAP 12개와 최초
carry AAP 1개다. 원본 W/x의 연산용 보존 사본도 실제 복사 비트로 센다.
정수 word의 bit plane별로 scratch를 직렬 재사용하고 carry 보존 슬롯 두 개를
교대로 쓴다. source AAP 목적지는 W 304+, x 320+, 부분곱 336+, accumulator
352+, co/tmp 1004~1006, AP scratch 1016~1018의 논리 행 주소를 사용한다.
이 주소는 이번 compact 프로그램의 배치다.

이는 native gem5 guest의 **7-MAJ full adder 명령열과 다르다**. 이번 결과는
선언한 compact 프로그램의 기능 오류 모델이며 native 명령 수·시간·성능 결과로
해석하지 않는다. `INIT` 등 기존 비용 항목 일부는 이전의 proxy 장부다. 실제
AAP/LC/GB 주입 분모에는 새 `*_exposure_bits`를 사용한다. healthy capture와
atomic feedback는 해당 주입 분모에서 제외한다. 실행하지 않는 padding/열은
분모에 포함하지 않는다.

LC는 오른쪽 부분합을 부모의 임시 word로 옮긴 뒤 ADD에 반영한다. 128+128의
256항 타일 병합은 왼쪽 even MAT word를 odd MAT로 GB 이동한 뒤 ADD한다.
temporal frontier 보존 LC는 해당 노드 검사·정정 뒤 실행한다. 따라서 최종
root 검사 뒤 보존 이동에서 생긴 오류도 출력에 남을 수 있다. 이동은 source
snapshot과 목적지 XOR를 한 번만 적용하며 bus 단계마다 추가 주입하지 않는다.

M0는 M1과 같은 DATA 배치·연산 경로를 사용하며 CHECK 비용을 포함하지 않는다.
최적화된 별도 native M0 배치의 성능과는 구분한다. W 초기 마스크는 열 우선
INT8 저장 비트에서 한 번 선택되어 모든 읽기에 유지된다. x 및 clean W에서
계산한 R의 초기 저장은 정상이며 이후 복사/이동은 해당 오류에 노출된다.

MAJ는 기존 semantic seed/site 함수를 그대로 사용한다. 새 오류원은 각각
독립 namespace의 seed와 operation coordinates로 표본화한다. W는 이항
개수와 균등한 중복 없는 위치로, 복사/이동은 유한 비트열의 geometric gap으로
정확한 Bernoulli 표본을 만든다. 작은 p의 큰 gap은 실수 비교 후 유한 이벤트
범위 밖이면 종료하므로 정수 overflow나 임의 반전 수 상한이 없다.

모든 MAJ site를 본 실험의 로그에 펼치지는 않는다. seed/semantic 함수/stream
hash와 노출·반전 수로 재생성한다. 희소 AAP/LC/GB 반전에는 연산 ID·종류·역할·
node·MAT·행·열·plane을 기록한다. 작은 독립 제어 실험에서는 MAJ 반전까지
전체 기록하여 literal addressed-row 재생과 모든 checkpoint 상태를 비교한다.

MAJ-only 기준군은 완료된 동일 40,000개 조건의 결과를 재사용한다. 재사용 전
새 오류원을 모두 0으로 둔 canonical parity 및 실제 입력 10쌍×두 L의 첫 시행
재생에서 전체 출력·기존 카운터·MAJ site hash를 대조한다. 바뀐 COPY proxy는
비교에서 명시적으로 제외하며 기준군의 옛 COPY 값을 새 AAP 노출로 사용하지
않는다. 실패 시 본 실험을 시작하지 않는다. 기준군과 새 표본을 합쳐 독립
표본 수를 부풀리지 않는다.

## 검증과 해석

`mixed_validation.py`는 C++ 중간 결과를 계산에 사용하지 않는다. 기록한 오류
좌표를 입력으로 별도의 Python cell-level AAP/AP 실행, signed arithmetic,
recursive DAG, Fraction/RREF DEC로 모든 제어 checkpoint를 재계산한다.
개별 AAP 입력/출력/carry 비트 강제 주입, LC/GB 목적지, W 지속성, R/x 초기
정상성, commit된 tuple의 부모 소비, frontier 이동 순서와 이벤트 중복도 확인한다.
큰 실제 입력 gate에서는 gold·R·원본 capture와 모든 저장 입력을 다시 검증한다.

세 정책/L은 같은 fixture·반복 번호의 paired 관측이다. 표본은 고정 입력당
2,000회이며 전체 40,000개 조건은 독립 기본 draw 20,000개를 공유한다.
신뢰구간은 고정 입력별 pointwise 구간이다. 열 입력쌍을 합친 값은 기술통계다.
DUE는 전체 GEMV 출력을 버리는 상태가 아니다. 해당 노드의 원래 raw tuple을
사용하므로 전체 raw 평균과 DUE 없는 시행의 조건부 평균을 함께 본다.
