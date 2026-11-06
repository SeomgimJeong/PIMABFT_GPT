# 실제 OPT decode PIM SECDED H0/H1 Monte Carlo — EXP-20261105-02

**2026-11-06 사용자 요청 게시:** [Git에 저장한 완료 보고서·CSV·그림·검증·seed/job 계획·원시 SHA inventory](../publication/2026-11-06_pim_h0_h1_peff_DONE/README.md). 아래 원격 원본과 함께 재현할 수 있다.

**DONE — 2026-11-05 20:58:15 KST, 사후 검증 PASS.** Discovery384/384job와confirmation6,000/6,000job를 완료했다. 모든 저장 최종 vector의 독립 감사와 chunk/binding/report SHA 검증을 통과했다. [완료 결과·분모·검증](RESULTS_KO.md)을 확인한다. 실행 source15개와 binary는 동결 hash와 일치한다.

사용자의 2026-11-05 명시적 구현·실행 요청으로 **tera.skku.edu:8002**에 독립 환경을 구성했다. [원래 요청](../2026-11-05_pim_h0_h1_peff_request/README.md)과 설정·K는 보존하며, 이 폴더가 실제 실행기다. **실제 상태는 run의 manifest/completion을 확인한다.** 이 구현은 B8/ACC32 기능 MODEL이며 native LP6/HBM 성능·물리 BER·모델 PPL을 측정하지 않는다.

## 위치와 환경

컨트롤 서버의 연결 폴더:

```text
/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/
  server/          # SSHFS: 아래 원격 작업 폴더
  source/          # 원격 실제 실행기 링크
  source_local/    # 이 저장소의 같은 코드 링크
  results/         # 원격 EXP의 모든 runs와 launch receipt 링크
  latest_run/      # 이번 run 링크
  run.sh           # 인자 없으면 status; full은 명시적 새 실행
  status.sh
  mount.sh
```

원격 작업 폴더도 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002`다. `checkout/`에 source와 공유 build가 한 벌, `data/`에 기존 capture 원본324MiB 한 벌, `venv/`에 전용 의존성을 둔다. 기존 폴더·실행은 변경하지 않는다. 각 run에는 source/build를 복제하지 않고 output/config/hash/seed/receipt를 저장한다. W/x는 mmap으로 공유하며 trial fixture는 작업 후 지운다. 입력에 독립적인 K@W의 signed8 limb cache는 g/module당 한 번 만든다. 모든 input의 prefix를 동시에 복제하지 않는다.

live 확인: Intel Xeon Silver4210R 2socket, **20 physical cores/40 logical CPUs**, RAM약503GiB, 시작 시 free disk512GiB. CPU39를 예약하고 worker는 최대39개, worker당 native/BLAS1thread다. `core_config.txt`에 숫자를 쓰면 다음 실행부터 그 값을 사용하고, 비어 있으면 affinity 내 논리 CPU 수−1, 최대63을 사용한다. `--workers`가 우선하며 CPU1개 예약은 유지한다. 전체/stage wall-time 및 고정 RAM/AS 상한은 없다. 1worker 실제 profile 뒤 가용 메모리로 concurrency를 확인하고 free disk20GiB를 보호한다. host runtime을 PIM latency로 쓰지 않는다.

서버는 Python3.7.5/G++7.5.0이며 전용 venv의 numpy1.21.6/scipy1.7.3/matplotlib3.5.3을 사용한다. 원래의 오래된 pip는 manylinux wheel을 인식하지 못해 이 **전용 venv만** pip24.0으로 갱신했다. 전체 `pip freeze`와 실제 compiler 명령·binary SHA는 build receipt에 남긴다. SSH 비밀번호는 파일·저장소에 저장하지 않는다.

## 고정한 과학적 계약

- 실제 SmoothQuant W8A8 OPT-6.7B의 layer0/15/31 q_proj/out_proj 여섯 W4096²와 각각 decode X1000개를 사용한다. bias/scale/requantization 이전 signed INT8 정수 GEMV이며 독립 INT64 정답24,576,000개를 재계산한다. 여섯 모듈이 공유하는32prompt를 SHA 규칙으로8 discovery/24 confirmation으로 나누고 같은 prompt의 token과 모든 모듈을 같은 split에 둔다. 6000개의 독립 prompt로 해석하지 않는다.
- r3 exact-integer SECDED, DATA g13/29/61 +CHECK3, T0다. `frozen_codes.json`과 원래 coefficient catalog의 SHA/K를 대조한다. H=[K|-I3]의47,184개 3열 determinant와 모든 group의 단일 역할 소유권을 확인한다.
- L64/128/256/512/1024/2048/4096. 한 update는8항이다. L항별 reset segment를 검사·정정한 뒤 trusted INT64 외부 합으로 합친다. DUE는 raw 전체 tuple 보존·flag·나머지 고정 workload 계속 실행, no retry다. 한 번이라도 DUE면 최종 accepted=false다.
- bank16×독립 output lane4, 총64lane. g+3=16/32/64역할을 bank 정렬 cohort에 배치한다. 같은 physical lane은 group/segment/CHECK limb 전체에서 같은 역할을 유지한다. tail은 full-g zero DATA를 실제 issue/decode하고 idle을 오류 기회에 넣지 않는다.
- R=KW는 정상 호스트에서 계산하고 base128 signed8 limb로 내린다. 모든 raw signed32 limb를 CHECK signed40/47로 정확히 재구성한다. faulted raw를 clean 범위로 clipping하지 않는다. patch는 DATA32/CHECK40·47 fit과 residual0을 확인해 원자적으로 반영한다.
- p_eff=1e-12/1e-11/1e-10/1e-9는 **활성 ACC32 update 후 각 bit의 독립 후보 flip 확률**이다. H1은 whole GEMV의 같은 physical lane에 product_zero/product_negate/ACC_bit0_stuck0/ACC_bit0_stuck1/ACC_sign_stuck1 중 하나를 유지한다. 영구 stuck은 reset·매 update에 적용하고 soft mask보다 우선한다.
- M2는 실제 SECDED/patch, M1은 같은 보호 layout의 raw 수치 대조군, M0는 true DATA-only64lane이다. M0는 실제 row mod64 hard mapping을 사용한다. 보호된 bit 공간에서 CHECK/padded DATA 후보를 버려 실제 DATA field를 공유하는 embedding으로 M0를 함께 평가한다. M0의 실제 노출 E0와 재가중용 보호 공간 E를 별도로 기록한다.

## 희소 표본화·표본 수·선택 규칙

각 g의 issued bit 공간에서 F개 **서로 다른 site**를 균등 표본화하고 실제 오염 누적 상태로 실행한다. 모든 낮은 p에 같은 결과를 Decimal60 Binomial(E,p) weight로 재가중하며 tail≤1e-12가 되는 Fmax까지 수행한다. 현재 grid의 최대 F는7이다. 포함하지 않은 tail을0으로 놓지 않고 확률 구간에 포함한다. per-trial error threshold는 정확한 정수 부등식으로 판정한다.

Discovery는 각 nonzero F/family128회다. 3g×7L×6(H0+5H1)×7F×128 = **112,896개 paired 설정 outcome**이며, H/L을 공유하는 실제 input/event base draw는2,688개다. H0를5번 복제하거나 네 p를 독립 추가 표본으로 세지 않는다. 별도 F0 numerical control은 g당128 base draw로16,128설정 outcome이다. F0는 M0/M1의 hard 오류 수치와 masking을 추정하기 위해 별도 표기하며, M2 정확성은 H3/owner/width/state 정리와 실제 p0 gate로 뒷받침한다.

원래 지정한5개 root seed는 rep%5로 선택하고, namespace/rootseed/phase/g/F/rep/purpose의 SHA256 첫16byte little-endian으로 input/soft/lane seed를 분리한다. 조건부 event와 input/lane은 같은 g에서 H/L 간 pairing하고, g가 달라진 조건부 공간은 서로 같다고 주장하지 않는다. 입력은 module 균일, 해당 module의 split 내 record 균일 복원 추출이다. H1은 active64lane 균일이다. masking 시행을 버리거나 오류가 보일 때까지 다시 뽑지 않는다.

탐색 전 `SELECTION_RULE.json`을 동결한다. p=1e-9에서 각 고장 함수와 H0의 worst-mode 품질·DUE·wrong acceptance, MAC work와 normal check 수의 Pareto 후보 중 낮은 비용/높은 품질/정규화 균형 후보를 deduplicate해 최대3개 g/L을 선택한다. mode prevalence 또는99% 채택 목표를 새로 가정하지 않는다. `FINALISTS_PREREGISTERED.json`을 쓴 **뒤**에 held-out fault outcome을 연다.

Confirmation은 선택 pair별 nonzero F/family에 fresh fixed2000회를 사용한다. 같은 g의 여러 L은 fresh base draw를 공유한다. 최대3pair면 nonzero F252,000설정 outcome +별도 F0 control36,000개다. 실제 최종 후보 수·base draw 수는 phase plan과 completion에 기록한다. 같은 namespace의 재실행은 동일 표본의 재현이다.

## 검증과 결과

1. 원본 manifest/파일 SHA/dtype/shape/row layout·모든 정수 gold 및 Python scalar dot 검증.
2. 독립 Python decoder3,201건, 상태288panel/28,992 update, H3/소유권·폭 검증. 2symbol DUE와3symbol miscorrection, field-fit DUE를 구분한다.
3. 실제 discovery input/module마다 전체 g/L×64lane×5mode: **H1 40,320건과 H0 126건**을 새 injector/full-g tail에서 실행한다.
4. 같은 event trace의 sparse 실행과 literal 매-update 실행을 raw/committed checkpoint tuple·decoder state·최종 vector 전체에서 대조한다. 같은 bit의 반복, 같은 CHECK의 다른 limb, hard clamp bit, 서로 다른 symbol, tail·마지막 update/reset을 포함한다. fullrange/zero/sparse/교대부호 synthetic correctness controls도 별도 수행한다.
5. 모든 저장 MC outcome의 M0/M1/M2 전체 최종 vector를 sparse delta와 gold로 독립 재구성해 SHA/SSE/cut/accepted flag를 감사한 뒤 job을 DONE으로 쓴다. source/config/binary와 split은 phase 사이에도 검증한다. 원본 input SHA를 최종 종료 전에 다시 확인한다.
6. 보고서는 알려진 conditional probability/mean·F0 정리·empty subgroup·hash 손상 거부를 별도 결정적 control로 검증한다.

`discovery/report/`와 `confirmation/report/`에 `summary.csv`, F별 counts, module/role별 표, coverage(DONE/PARTIAL/NOT_RUN), probability weights/tail, Pareto, p곡선·g/L heatmap과 receipt가 생성된다. 실제 unique trial ledger는 `phase/jobs/*/trials.jsonl.gz`다. 골드와 sparse root delta로 모든 최종 vector를 복원할 수 있다. source/config/K/input/split/seed/event·whole-GEMV lane·후보/effective flip·group q·normal/alarm/patch/DUE·root SHA·정확 SSE·품질·acceptance가 기록된다.

확률 CI는 각 cell/metric에 대해 F strata의 동시성을 보정한95% exact Clopper–Pearson과 omitted tail을 사용한다. grid 전체 동시95%가 아니며 새 prompt·모델 정확도의 보장이 아니다. H3/q 경계로 증명되는 H0 F≤1 exact와 H0 F≤2/H1 F≤1 no-wrong-acceptance는 관측값도 검증한다. 평균 상대 L2와 평균 NMSE는 각 trial의 ratio에 대한 산술평균이다. 평균 열에는 tail-only envelope를 표시하지만 평균 자체의 MC sampling CI라고 주장하지 않는다. gold norm0에서 exact면 상대오차0, 아니면 infinity로 계산한다(이번 실제 corpus의 norm은 모두 양수로 검증).

정상 check/MAC/저장/capture/trusted merge work와 alarm/patch/DUE를 비용에 포함한다. native latency와 queue/service/final-drain 비용은 platform·service 계약 미정이므로 **OPEN**이다. 기능 연산 수를 ns나 PDK면적으로 바꾸지 않는다. generic RTL을 새 base128 구성의 실측 면적으로 이식하지 않는다.

## 재현 명령

현재 실행 중이면 source/config를 수정하거나 다시 full을 실행하지 않는다. 컨트롤 서버에서는 연결 폴더의 `./status.sh`로 확인한다. 원격에서 새로운 실행을 만들 때:

```bash
BASE=/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002
export PIM_ABFT_PYTHON="$BASE/venv/bin/python"
export PIM_ABFT_DECODE_DATA="$BASE/data/capture_decode_full_20261104T105323_489142Z"
cd "$BASE/checkout/30_experiments/2026-11-05_pim_h0_h1_peff_mc"
./run.sh plan
./run.sh validate --workers 39      # 새 validation-only run, 본 MC0회
./run.sh full --workers 39          # 새 run에서 gate→discovery→동결→confirmation
"$PIM_ABFT_PYTHON" launch.py --data "$PIM_ABFT_DECODE_DATA" --workers 39
./run.sh status
```

`full`과 `launch.py`는 같은 전체 실행의 두 진입점이며 둘 중 하나만 사용한다. launcher는 SSH/대화를 닫아도 계속되는 새 session을 만들고 scheduler/retry는 등록하지 않는다. 완료 후에만 `./run.sh report --run /absolute/run`으로 보고서를 수동 재생성한다. 명시적 `resume --run /absolute/run --data ...`는 source/config/binary/split/input과 완료 job hash를 확인해 완료분을 건너뛴다. 자동 resume은 하지 않으며 gate 실패 run은 resume 대상이 아니다.

첫 full run은 `campaign_20261105T204411_259231+0900`다. 해당 run의 실제 completion을 확인하기 전에는 전체 DONE이라고 해석하지 않는다. 처음 제공된 ChatGPT 계획의 `execution_authorized=false`는 당시의 게시 전용 상태로 보존하고, 이번 실제 사용자 실행 승인은 각 run의 별도 config snapshot에 남겼다. GitHub 게시 여부는 사용자의 최신 사전 승인 정책을 따른다.
