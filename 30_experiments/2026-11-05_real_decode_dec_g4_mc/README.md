# 실제 decode W/X로 DEC g4, L4·8·12 Monte Carlo 재평가

**DONE — 2026-11-05 14:06 KST,60,000/60,000회,7,500/7,500 jobs,qualification/benchmark/최종 보고서 검증 PASS.** 사용자 후속 push 요청으로 [완료 보고서·평균 L2·NMSE·난수 비교·검증](../publication/2026-11-05_execution_update/README.md)을 게시했다. 원본 full vectors는 `runs/campaign_20261105T010748_942171+0900/`에 보존한다. 실행에 사용한 source/config/seed는 변경하지 않았다.

사용자 2026-11-05 요청: 실제 모델에서 추출한 W/X **전체에서 10쌍**을 고르고, **각 쌍·각 L마다 독립 오류 반복 2,000회**를 실행한다. 총 30조건·60,000회이며 각 시행에서 M0/M1/P0를 함께 계산한다.

현재 상태는 `latest.json`이 가리키는 run의 `manifest.json`과 `completion.json`이 기준이다. 전체가 종료되기 전에 완료로 해석하지 않는다.

## 입력과 고정 조건

- 공개 SmoothQuant W8A8 OPT-6.7B의 실제 batch1 decode capture `capture_decode_full_20261104T105323_489142Z`를 사용한다. W는4096×4096, x는4096이며 모두 signed INT8이다. 원래 추출의 prefill/warmup은 이 입력에 포함되지 않는다.
- 블록0/15/31 q_proj/out_proj 여섯 W를 모두 포함한다. 네 모듈은 서로 다른 X 두 개, 두 모듈은 X 한 개를 사용한다. 10쌍은 서로 다른10prompt의 실제 생성 단계에서 사전 고정했다. 선택 seed는20261105이며 fault 결과로 입력을 선택하지 않는다.
- 선택한 실제 module/sample/prompt/token 위치는 [planning/selected_pairs.csv](planning/selected_pairs.csv),30조건은 [planning/conditions.csv](planning/conditions.csv)에 있다.
- 고정 W/x마다 DATA/CHECK fault seed만 반복한다. 기존 fresh-random W/x 실험과 입력 모집단을 구분한다. 세 L에는 같은 fixture/반복 번호의 DATA/CHECK seeds를 적용한다.
- p=1.7e-6, DEC t2/r4/g4, 정확 정수 T=0, 별도 정상 정정기, no retry, DUE 또는 표현 불가 후보는 전체 원래 raw DATA+CHECK tuple을 반환한다.
- p는 CS-1 그래프에서 참고한 homogeneous IID **논리 MAJ3 출력 오류** 확률이다. MIMDRAM/AP·AAP native 측정 BER, bitline fault correlation, gem5 timing 또는 모델 정확도/PPL 평가가 아니다.

기준 출력은 bias/scaling/rounding/출력 재양자화 이전 `W_int64 @ x_int64`이다. 기존 실제 capture의 Y_ref와 모든4096좌표에서 일치해야 한다. W row-major NPY를 이전 MC의 column-major `W[k*M+out]`로 변환하고, healthy host `R=K W`는 넓은 정수로 유지한다. 관측한 작은 weight 범위에 맞춰 물리 word 폭을 축소하거나 R을 INT8로 clipping하지 않는다.

## L12와 오류 상태의 산술

기존 canonical MC는 power-of-two L만 허용했다. 이 실험은 별도 graph `native_mat16_checkpoint_tree_v1`을 선언한다.

- L4/8:128항/MAT·256항 타일, 기존 canonical과 모든 산술/checkpoint node 및 DATA fault 흐름이 일치한다.
- L12:120항/MAT·240항 타일,12항은 adjacent pairwise12→8+4,마지막4항도 검사한다. 타일은 online temporal frontier로 병합하고 최종 root도 검사한다. 4096항 root 분할은3840+256이다.
- 첫 L항 검사 이후 모든 상위 merge/root를 검사한다. L4/8/12의 group당 checkpoint 수는2047/1023/683이다.
- 새 C++ DAG를 최근 gem5의 **논리 reference DAG**와48개 N/L 조합에서 전체 node·children·check flag까지 비교했다. 이 일치는 MAJ primitive와 AP/AAP microprogram의 fault model/timing이 같다는 뜻은 아니다.
- L12에는 arbitrary faulted child 상태가 부모의 nominal word 범위를 벗어날 수 있는 merge가 있다. 각 ADD는 지정된 two's-complement word에서 wrap하며, inherited DATA/CHECK wrap을 별도로 계측한다. 이를 무제한 정수 closure라고 부르지 않는다.

M0는 CHECK/정정이 없는 DATA baseline, M1은 CHECK 계산·검사를 유지하되 정정을 하지 않는 진단 baseline, P0는 실제 DEC/feedback을 적용하는 경로다. 같은 시행의 M0/M1 DATA 결과는 같다. L4와L8의 M0는 같은 source/seeds에서 동등하지만 **L12 M0는 해당 L12 DAG의 baseline**이다. 다른 L 또는 반복 재현의 중복 M0를 독립 표본으로 합치지 않는다.

## 검증과 admission

기존 source와 완료된 run은 수정하지 않는다. 새 adapter는 검증된 Nov1 MAJ/full-adder, code matrix와 exact decoder를 읽기 전용으로 재사용한다.

- 독립 qualification:48개 DAG, Fraction DEC224건, solver100개 exact inverse 및 arbitrary raw의 signed36bit중간값 bound, endpoint literal MAJ와184개 전체 checkpoint 상태,8개 L4/L8 기존 엔진 parity 및 finite-word wrap witness를 검증한다.
- 실제 fixture gate:45개 원본 파일·layout·모든40,960정답 출력·wide R의 전체 source coefficient·sample identity와 C++zero-MAJ probe를 확인한다.
- 시작 전 actual4K healthy controls3개와 별도 fault namespace의 benchmark3개를 실행한다. 이는 공식60,000회와 별개이며 결과를 본 표본과 합치지 않는다.
- 모든 완료 chunk를 DONE 처리하기 전에 저장된 gold/M0/M1/P0의 전체4096좌표·정수 E/Q·seed·source fingerprint·checkpoint/capture/decoder/feedback/폭/energy summary를 독립 검사한다. 출력 SSE의 양·음 상쇄를 먼저 반영한다.
- 내부 node별 전체 상태/event는 작은 qualification control에서 저장·감사한다. 본60,000회에는 모든 node event를 저장하지 않으므로, 저장하지 않은 모든 내부 상태를 사후 재구성했다고 주장하지 않는다.

## 실행과 자원

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-05_real_decode_dec_g4_mc
./run.sh plan
./run.sh full --workers 63
```

`full`은 새 run을 만들고 검증→4K controls/benchmark→60,000회→최종 보고서를 수행한다. 새로운 원본 W/x를 난수로 만들지 않는다. 동일 config의 재실행은 동일한 fault-seed recipe를 재현하며 **새 독립 표본이 아니다**. 새로운 fault population은 실행 전에 config의 namespace를 새로 정하고 기록해야 한다.

- `../core_config.txt`에 양수가 있으면 그 값을 상한으로 적용한다. 비어 있으면 affinity CPU 수에서1개를 남기고 최대63worker다.
- 이번 host는 기존 gem5가0–62에 접근하므로 새 MC는 CPU62를 예약하고0–61,63을 사용한다. 기존 gem5의 affinity·프로세스·source/config는 변경하지 않는다.
- worker당 native thread1,BLAS thread1이다. 전체·stage·빌드·검증의 host wall-time 상한과 RAM/AS 상한은 없다.
- 최소 free disk20GiB,run output64GiB guard를 유지한다. Resource/source/validation 실패 시 새 배정을 멈추고 이미 실행 중인 chunk를 마친 뒤 원본·부분 결과를 보존한다. 자동 retry/resume나 scheduler 등록은 없다.
- single-campaign lock으로 동일 frozen build에 대한 중복 실행을 막는다. `./run.sh validate`는 admission과 benchmark까지만 수행하고 본60,000회는 시작하지 않는다.

배경 실행은 launcher를 새 session으로 분리한다. 현재 실행 PID/start tick/log와 run은 `launches/`,`latest.json`,run manifest에 남는다. 터미널이나 GPT 대화를 열어둘 필요가 없다.

```bash
./run.sh status
./run.sh report                         # 현재 완료 chunk만 재요약, 추가 MC 없음
./run.sh report --run /absolute/runpath
```

낮은 core 수로 재사용하기 전에는 [동결된 첫 driver의 자원 주의점](RESOURCE_NOTE.md)을 확인한다. 현재 승인된63-worker 실행은 해당 조건 안에서 진행한다.

## 저장과 자동 보고서

```text
runs/campaign_<KST>/
  manifest.json, completion.json, DONE 또는 FAILED
  config_snapshot.json, input_manifest.json, frozen_fault_seeds.jsonl.gz
  build_receipt.json, source_hashes.json, provenance.json, geometry/
  validation/{qualification,inputs}/
  benchmark/{healthy,faulted}_L*/          # 공식 표본과 분리
  jobs/<fixture>_L<4|8|12>_r<start>/
    config.json, kernel_input.txt
    trials.jsonl.gz                      # 전체 gold/M0/M1/P0
    metrics.jsonl.gz, result.json, saved_vector_audit.json, execution.json
  report/
    summary.json, report.md, quality.csv, cuts.csv, counters.csv
    P0_key_counters.csv, policy_costs.csv, paired.csv
    overall_descriptive.csv, coverage.csv, trial_metrics.csv.gz, *.png
```

진행 중 약5분마다 완료 chunk만 요약하고, 마지막에 모든7,500chunk/60,000개 고유 trial의 coverage와 source 무결성을 확인한 뒤 DONE을 쓴다. 각 고정 fixture/L/policy/cut의 pointwise one-sided95% Clopper–Pearson 하한과 상대 L2≤1/2/3% 빈도, exact 및 P90/P95/P99/max, 실제 decoder·feedback·wrap 계수를 함께 낸다. 열 개의 서로 다른 입력쌍 전체 평균은 descriptive mixture이며 단일 binomial 모집단이나 모델 전체에 대한99%인증으로 해석하지 않는다.

시뮬레이터 host 실행 시간과 MAJ/capture/feedback 연산 수는 native MIMDRAM 지연이나 회로 면적이 아니다. 이번 작업은 MC 품질 비교이며 추가 RTL/MODEL/gem5를 실행하지 않는다.

W는 local shared input cache에 여섯 개만 저장하고 반복마다 복제하지 않는다. x/gold는 열 쌍만 저장한다. 소스·build도 공유하며 각 run/chunk에는 출력·설정·seed·해시·감사만 생성한다. 원래 GPU capture와 모델 cache는 그대로 보존한다.

공유 입력 cache:
`/home/wjdtjarla4/PIM_ABFT/2026-11-05_real_decode_dec_g4_mc/inputs/`.
선택 manifest는 `planning/input_manifest.json`에 같은 내용으로 보관한다. 새 controller에서 cache를 재구성할 때는 원본 capture의 SSHFS를 연결한 뒤 `python3 prepare_inputs.py`를 실행한다. 다른 manifest는 `./run.sh full --inputs /absolute/fixtures.json`으로 지정한다.
