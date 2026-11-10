# PuM DEC g8 실제 OPT 실험 실행·재현

실험 ID는 **EXP-20261109-03**이다. [원래 요청](README.md)과 [고정 조건](config.json)을 유지하며, 별도 g8 실행기와 독립 검증기를 구현했다. 기존 g4·난수 g8·gem5 소스와 완료 결과를 수정하지 않는다. 이 실험은 **논리 MAJ3 오류 Monte Carlo**이고 gem5 성능 측정이나 새 모델 추론이 아니다.

실행 상태와 정확한 PID/run 경로는 `latest.json` 및 해당 run의 `manifest.json`을 따른다. 시작 전 actual 대조군과 본 실험을 구분하며, 본 배정은 `main_started.json`, 전체 완료는 `completion.json`과 `DONE`으로 확인한다. detached 실행이므로 대화를 닫아도 계속된다.

**현재 RUNNING — 2026-11-09 22:46:12 KST 본 배정 시작.** Controller3680776/start1998633716, run=`campaign_20261109T224455_496090+0900`. 22:47:28 KST에 실제 spawn worker61개가 서로 다른 CPU2…62에 고정됐고 기존 gem5 두 PID/affinity와 CPU63 예약이 유지됨을 확인했다. 전체 완료/최종 감사는 아직 미확인이다. [시작·검증 receipt](execution_artifacts/)에 bound source27개, build/input/source SHA와 실제60개 대조군 결과를 보존했다.

## 고정한 과학적 조건

|항목|설정|
|---|---|
|W/x|기존 OPT-6.7B SmoothQuant W8A8 decode에서 고정한 실제 10쌍. W 4096², x 4096, signed INT8. 새 난수 W/x 없음|
|코드|DEC g8/t2/r4, `dec_compact_prefix4_v1`, 요청서의 K 그대로|
|L|1,2,4. 완성곱 L항 뒤 첫 검사, 이후 모든 부모/root도 검사|
|그래프|128항/MAT,256항 타일, 완성곱과 균형 트리 reduction, 단계별 유한 signed word|
|오류|DATA/CHECK 논리 MAJ3 결과 비트당 IID p=1.7e-6. 입력 저장·MOV·호스트 R 생성·외부 정정/feedback은 정상 가정|
|복구|T=0, 별도 정정기, 재시도 없음. DUE/수정 후보 범위 초과 시 원래 전체 DATA+CHECK tuple 유지. 가능한 수정은 전체 tuple에 원자적으로 반영한 후 부모가 소비|
|시행|10쌍×3L×2,000회=**60,000회**, M0/M1/P0 출력 **180,000개**|

고정 W/x는 이전 g4와 같은 fixture ID·sample index·byte hash다. 원래 입력 manifest의 Git blob `f40d49e632859e915030615d86203b42093b316b`와 identity SHA256 `f699623443720d289db463e5bcaeb5ce3fa27fcd9a3175a2630b51edeb48f907`를 확인한다. R=KW는 정상 W에서 g8 계수로 다시 계산한다. R의 네 source는 모두 signed13비트이며 clipping하지 않는다. source 폭과 곱/누산/신드롬 폭은 서로 다르다. DATA root는28비트, CHECK root는33비트이고 decoder의 signed128 중간값과 물리 feedback fit guard를 별도로 검증한다.

그룹은512개다. 정상 논리 검사 총수는 L1 **4,193,792**, L2 **2,096,640**, L4 **1,048,064**회이며 실제 각 시행의 카운터를 대조한다. 이 검사 횟수는 독립 오류 표본 수가 아니다.

## 오류 난수와 g4 비교

DATA는 `real_decode_dec_g4_main_20261105_v1`, CHECK는 `real_decode_dec_g8_main_20261109_v1` namespace를 사용한다. seed는 기존 recipe인 `SHA256(namespace|fixture_key|rep|role)`의 앞8바이트를 little-endian uint64로 해석한다. W/x seed 필드는0이고 실제 입력은 바뀌지 않는다. 세 L은 같은 fixture/rep의 DATA와 CHECK seed를 공유한다.

실행 전에 완료된 g4 두 run에서 DATA seed 기록 **40,000행/고유 fixture·rep20,000개**를 확인한다. 본 실험의 **매 시행**은 같은 L·fixture·rep의 g4 저장 결과를 읽어 다음을 확인한다.

- M0의 전체4096좌표와 gold가 일치한다.
- DATA seed, DATA 오류 stream hash 및 오류 개수가 일치한다.
- 원본 g4 raw와 완료 receipt의 해시가 유지된다.

따라서 단순 seed 문자열 일치를 넘어서 실제 M0 parity가 통과한 범위에서 paired 차이를 보고한다. CHECK는 그룹/폭/namespace가 다르므로 g4와 같은 오류 site라고 주장하지 않는다. 서로 다른 L이나 정책의 출력을 독립 표본으로 합산하지 않는다. 각 fixture/L의2,000회는 새 오류 난수이며 과거 g4와는 paired 비교다.

`comparison_g4_g8.csv`는 상대 L2·NMSE의 **g8−g4** 평균 차이와 paired SE,1/2/3% 기준의 양방향 discordant 개수를 제공한다. M0의 모든 차이와 discordance는0이어야 한다. g4 전체 출력 파일은 복제하지 않고 원본 경로와 해시로 연결한다.

## 검증 범위

`validate_campaign.py`는 기존 독립 검증기를 g8/모든 tail로 일반화했다. 기존 파일은 그대로 두었다. 주요 검증은 다음과 같다.

1. H=[K|-I4]의4열495개 minor와 모든1·2심볼 지원집합을 검사한다. Fraction/RREF decoder와 실제 decoder를 대조하고 arbitrary received word의 signed128 안전 범위, DUE와 unmaterializable 전체 raw fallback을 검증한다.
2. 독립 재귀 DAG와 producer의 DAG를 비교한다. 작은 deterministic signed 입력에서 literal addressed-cell MAJ 실행, 모든 checkpoint raw/candidate/committed 상태, 전체 feedback 순서와 최종 출력을 비교한다. 이전 canonical g8 엔진과의 회귀도 검사한다. 합성 제어는 새 난수 W/x 캠페인이 아니다.
3. 실제 capture의 provenance/array hash,10쌍 byte/metadata와 **40,960개 gold 좌표**를 확인한다. 모든 실제 R 계수의 폭·값·fingerprint와 R*x=K*(W*x)를 독립 정수 계산으로 대조한다.
4. 별도 actual benchmark60개:10쌍×3L의 p0 대조30개와 p=1.7e-6 대조30개. p0는 M0/M1/P0 모두 gold여야 하고, 오류 대조는 기존 g4 같은 ID의 M0와 일치해야 한다. 이60개는 본60,000회에 추가 합산하지 않는다.
5. 본 chunk8회마다 모든 최종 벡터·E/Q·seed·폭·정상 검사/전송·decoder·feedback·wrap·root 에너지 합산과 M0 parity를 감사한 뒤 DONE 처리한다. 본 실험의 저장하지 않은 전체 내부 node를 다시 실행했다고 주장하지 않는다.
6. 별도 hand-calculated reporting 제어가 상대 L2 산술평균, NMSE, pooled energy의 차이, exact cut·Clopper–Pearson bound, DUE 분모와 paired 차이 부호/SE를 검사한다. 전체 종료 시 원본 입력·source·binary 해시와 최종 coverage/report를 다시 검증한다.

초기 실행기의 list/tuple 형식 비교 오류는 본 표본 배정 전에 중단됐으며 실패 run을 보존했다. 계수 값은 동일했고 비교를 정규화한 뒤 rank·폭·report 제어를 다시 확인했다. 자동 재시작은 없으며 수정 후 사용자가 승인한 작업 범위에서 새 run을 수동 실행했다.

## 지표의 의미

`report/quality.csv`는 평균 상대 L2, 평균 NMSE, 평균 절대 L2, exact와 분위수를 저장한다. NMSE=mean(E/Q), 상대 L2 평균=mean(sqrt(E/Q))이며 sqrt(mean NMSE)와 다르다. `cuts.csv`의1/2/3% 빈도와 단측95% Clopper–Pearson bound는 고정 fixture별 pointwise 결과다.10쌍 혼합치는 기술 통계이고 모든 입력에 대한 동시 보장이 아니다.

**PuM은 DUE 후에도 진단용 raw DATA를 반환한다.** PIM의 전체 GEMV 거부 정책과 혼동하지 않는다. 모든 출력 품질 분모에 이 벡터가 포함된다. `DUE_and_SDC_rates.csv`에서 다음을 구분한다.

- GEMV 중 내부 DUE가 한 번이라도 발생한 비율과 최종 그룹 root에서 DUE가 발생한 비율.
- 수정 후보가 물리 폭에 맞지 않은 비율과 root failure flag 비율.
- root failure flag 없이 잘못된 최종 DATA를 반환한 비율.
- inherited wrong state를 포함하는 잘못된 decoder 후보 관측. 이를 새 오류에 의한 인과적 오정정으로 단정하지 않는다.
- root flag 유무에 따른 별도 상대 L2/NMSE와 분모.

검사·MAJ·실제 정정·feedback·저장/이동 비용은 `policy_costs.csv`와 `counters.csv`에 있다. CORRECTED 결정과 실제 fit 후 commit 개수는 다르다. 비용은 논리 operation count이며 native latency나 물리 BER을 측정한 것이 아니다. 출력은 bias·scale·requantization 전 정수 GEMV이므로 모델 PPL/accuracy 결과가 아니다.

## 실행·재현

이 서버의 경로:

```text
/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/
  config.json              # 원래 고정 요청
  src/                     # g8 producer/adapter
  validate_campaign.py     # 독립 검증
  run.sh / launch.py
  build/                   # source hash로 묶인 공유 build, 매run 복제 안 함
  launches/                # detached PID와 작은 controller log
  latest.json              # 최신run
  runs/campaign_*/          # output만 생성
```

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4
./run.sh validate --workers 61    # 검증·actual 대조군만, 본 표본 없음
./run.sh full --workers 61        # 검증 후 새로운 output run에서 본실험
python3 -B launch.py --workers 61 # 같은 full을 detached 실행; 중복 실행하지 않기
./run.sh status                  # 한 번 상태 읽기
```

`./run.sh`만 실행해도 full이다. 재현은 동일 난수 표본의 재실행이며 독립 표본 추가가 아니다. 같은 build를 사용하는 중복 campaign은 lock으로 차단한다. source/config를 실행 중에 수정하거나 rebuild하지 않는다. 원래 실제 W/x 파일과 입력 manifest를 재사용하고 source/모델은 run마다 복제하지 않는다. `SOURCE_CHANGES.patch`는 g4에서 일반화한 변경을 보여준다.

이 서버는64 logical CPU다. 기존 gem5의 고정 코어0/1을 피하고 CPU63을 예약해 **최대61 workers, CPU2…62**, worker당 한 스레드를 사용한다. `30_experiments/core_config.txt`의 양수는 추가 상한이고 비어 있으면 사용 가능 CPU에서 예약/기존 gem5를 제외한다. 기존 프로세스의 affinity를 바꾸지 않는다. BLAS/OpenMP는1이다.

전체/stage 시간,고정 RAM/AS 상한은 없다. free20GiB와 run output64GiB guard를 유지한다. 실패 시 새 배정을 중단하고 이미 실행 중인 작업과 증거를 보존한다. 자동 retry/resume·scheduler·GitHub 게시는 없다. 본 실행 중 완료 chunk 요약은5분 간격으로 갱신하고, 마지막에 전체 표·그림·paired/DUE 보고서를 자동 생성한다. 상세 MAJ/node 로그는 작은 validation 제어에서만 저장하며 본60,000회에서는 끈다.


2026-11-10 사용자 push 지시에 따라 [완료60,000회 결과](results/campaign_20261109T224455_496090+0900/report.md)와 [paired g4/g8 비교](results/campaign_20261109T224455_496090+0900/comparison_g4_g8.csv), 완료·검증 receipt를 게시한다. 큰 raw 벡터·per-trial/cache는 서버에 보존한다. 아래 RUNNING은 실행 당시 기록이다.
