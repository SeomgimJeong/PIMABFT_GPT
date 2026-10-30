# EXP-20261030-01 — 기존 TEC trial의 잔여 오차·반환·외부 보정 비용 계측

2026-10-30 사용자의 `응 수행해` 승인으로 최우선 EXP30-01을 실행했다.
**1,001개 기존 trial 재실행 및 4,004개 체크포인트 독립 검증 완료**이며,
실제 callback/ACK/queue/PuD writeback/native timing은 기존 백엔드에 없어 OPEN이다.
EXP29-01이나 다른 실험의 승인·범위를 확장하지 않는다.

## 결과

- 기존 signed INT8 `M4,N16,g4,t3,r6,L4`, source19/product27/ACC29 설정이다.
- `F=0` 1개와 `F=1..10` 각각 100개를 원래 job ID/trial ID 순서로 선택했다.
  새로운 난수 표본을 만들지 않고 원래 seed·오류 위치를 그대로 재현했다.
- `F=1/2/3`은 각 100/100 정확 반환. `F=4..10`의 정확 반환은
  98/97/89/82/76/64/55개이고 나머지는 DUE였다. 관측된 잘못된 반환은 0개다.
- 반환된 결과의 잔여 오차는 전부 0이다. 따라서 모든 후보 품질 한계에서
  `P(quality|return)=1`이지만 `P(return AND quality)`는 실제 반환율과 함께 감소한다.
  반환되지 않은 DUE를 수치적으로 작은 오차로 간주하지 않는다.
- 보정 전 오차에는 큰 꼬리가 있다. 기존 원본을 복구하는 기능은 확인했지만,
  보정 반경 밖 오류가 작거나 항상 안전하게 거부된다는 주장은 하지 않는다.
- 독립 Fraction/RREF decoder 4,004건, 지원 패턴 525건, 기존 trial의 literal row-state
  재실행 3건을 검증했다. 별도 checksum-only 과부하 음성 대조군에서는 실제 miscorrection을 확인했다.

완료 결과: [분석 및 그래프](../runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/RESULT_ANALYSIS.md),
[독립 검증](../runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/independent_validation.json).

## 재현

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-30_residual_callback_accounting
./run.sh
./run.sh validate ../runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900
```

`./run.sh`는 매번 새 output 폴더를 만들고 같은 1,001개 기존 trial을 재현한 뒤
독립 검증·CSV·분석·그래프를 자동 저장한다. 소스나 실행파일을 run마다 복제하지 않는다.
`./run.sh validate`는 최신 run을, 경로를 붙이면 해당 run을 검증한다.
검증 후 manifest 등이 바뀌었으면 다음 명령으로 보고서와 checksum index를 갱신한다.

```bash
python3 report.py --output ../runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900
```

실행에는 원본 EXP27-03 raw job tree와 기존 빌드 캐시의 hash가 일치하는 바이너리·입력이 필요하다.
원본 raw tree는 게시된 `job_records.tar.gz`와 `JOB_RECORDS.md`로 복원할 수 있다.
검증된 바이너리가 없거나 소스/hash가 달라졌으면 중단하며 자동 재빌드하지 않는다.
빌드 명령·컴파일러·바이너리/input/source/job hash는 각 run의 provenance와 environment 기록에 있다.
Python 3 및 그래프용 Matplotlib을 사용한다. 검증은 새 gem5 빌드나 GPU가 필요하지 않다.

## 범위·자원

이 모델은 네 개의 독립적인 fresh-reset 구간을 계산하고 호스트에서 합친다.
DUE 이후에도 모든 구간을 실행하며 DUE가 하나라도 있으면 결과 전체를 반환하지 않는다.
누적 live-prefix 복구, UINT8 큰 행렬, 새로운 g/L, native callback 인터페이스를 검증한 결과로 바꾸어 해석하지 않는다.

한 worker와 한 CPU만 사용한다. 사전 확인 300초, 재실행·분석·독립 검증 600초,
저장된 결과의 그래프·보고서 생성 60초로 제한한다. 각 프로세스 주소 공간 768MiB,
동시에 계산하는 worker 1개와 최대 부모/자식 2개로 총 2GiB RAM 이내를 유지한다.
출력 한계 100MiB이며 실제 사용량·시간은 run에 기록한다.
후보 E2 한계 0.1/0.5/1/2/5%는 모델 정확도를 검증한 안전선이 아니다.

`trial_records.jsonl.gz`는 모든 checkpoint의 raw/published/syndrome/오차 벡터를
손실 없이 저장한다. `selected_trial_ids.csv`와 `fault_sites.txt`는 전체 원래 오류 위치를 보존한다.
원래 소스·raw 결과는 수정하지 않는다. `checksums.json`은 게시된 결과 파일별 SHA256이다.
