PIM H0/H1 p_eff g/L 실험 구현 인계
2026-11-05 KST | EXP-20261105-02 | USER_REQUESTED_VSC_HANDOFF / NOT_STARTED

0. 요청과 승인 경계

사용자는 고정 MAC lane 고장이 있을 때와 없을 때 동일한 통합 p_eff를 sweep하고 여러 g/L을 비교하는 실험을 조직하도록 요청했다. 오류 원인을 cell/곱셈/adder/ACC로 따로 나누는 대신, 각 활성 MAC 갱신 결과에 가해지는 하나의 유효 bit 오류 모델을 사용한다. PuD는 이번 실험에서 제외한다.

사용자는 이번 수정된 실험 요청의 GitHub 게시를 명시적으로 승인했다. 현재 ChatGPT에서는 게시·정적 검증만 수행하며 새 서버/native/GPU campaign을 시작하지 않는다. VSC가 이 요청의 구현·실행을 사용자에게 지시받으면 아래 gate부터 순서대로 수행한다. 이후 GitHub 기록에는 사전 승인을 받는다. 과거 큰 논의 자동 게시 지시는 철회되었다. 저장/실행/스케줄의 권한을 구분한다.

1. 먼저 읽고 재사용할 자료

활성 저장소는 SeomgimJeong/PIMABFT_GPT다. 현재 RESEARCH_CONTEXT/AGENT_WORKFLOW/CURRENT와 사용자의 최신 지시를 읽는다. 새 지시가 과거 저장소의 게시 정책보다 우선한다.

기존 검증: 30_experiments/2026-11-04_pim_secded_study/study/
  coefficients/candidates.json 및 exact validator
  mapping/full_functional/run.py,README.md,manifest.json,envelope.json
  mapping/validate_mapping.py,validation.json
  hardware/RTL_SYNTHESIS_KO.md,rtl_trial/SYNTHESIS_SUMMARY.json

확률 단위: 30_experiments/2026-11-05_pim_error_probability_sweep/
  README.md,PROPOSED_SWEEP.json,probability_design.py/json

실제 데이터: 30_experiments/real_int8_wx_capture/
  DECODE_README.md,RESULTS_DECODE_20261104.md,evidence/README.md

새 구현은 독립 namespace/run ID에서 만들고, 원래 검증·배열·코드·진행 중인 PuD gem5 실행을 수정하거나 중단하지 않는다. 기존1920조건은 해당 source/input/K/owner/폭/상태 계약이 같은 범위에서만 재사용한다. 새 p_eff·g/L·실모델 통합까지 이미 검증됐다고 설명하지 않는다.

2. 데이터와 기준 연산

기준은 y=Wx, M=N4096, signed INT8 W/x, bias·scale·requantization 이전의 raw 정수 accumulator다. 곱셈 전에 INT64로 확장한 독립 기준을 쓴다. 적어도 일부 scalar dot은 Python integer로 교차 확인한다.

주 데이터는 수집 완료된 SmoothQuant OPT-6.7B decode다. layer0/15/31의 q_proj/out_proj 여섯 모듈에 각각 W[4096,4096], X[1000,4096], Y_ref[1000,4096]가 있다. 여섯 모듈은 같은1000개 생성 단계와32개 prompt를 공유한다. 이것을6000개의 독립 prompt라고 쓰지 않는다.

기존 run은 capture_decode_full_20261104T105323_489142Z이고 producer manifest SHA는 config.json에 있다. 현재 서버 경로와 mount를 기존 DECODE_README에서 확인하고 PIM_ABFT_DECODE_DATA로 연결한다. 파일별 hash/dtype/shape/layout/정수gold 검증을 먼저 수행한다. 데이터가 없으면 BLOCKED_DATA_UNAVAILABLE로 기록하고 난수로 몰래 대체하지 않는다. 모델/GPU를 다시 로드하거나 activation을 재수집할 필요는 없다.

32개 prompt 중8개를 탐색,24개를 확인용으로 해시/고정 seed에 따라 나눈다. 같은 prompt의 인접 decode token과 여섯 모듈은 반드시 같은 split에 둔다. 실제 prompt ID 목록·split hash를 보존한다. 확인용 cohort는 후보 g/L과 확인 계획을 동결하기 전에는 결과 탐색에 쓰지 않는다. 1차 synthetic fullrange/zero/sparse/교대부호 입력은 별도 correctness control이다.

3. 코드와 물리 소유권

DATA g개+CHECK3개, t1/D2의 exact integer SECDED를 사용한다. H=[K|-I3], T0이다. frozen_codes.json에 남긴 g13/29/61의 K를 그대로 사용하고 기존 source와 matrix SHA를 대조한다. 계수를 다시 검색하거나 실험 도중 더 좋은 K로 교체하지 않는다.

R=KW는 정상 호스트에서 생성하고 CHECK는 독립 MAC 역할에서 계산한다. 오류 난 DATA의 사후 합으로 CHECK를 만들지 않는다. primary는 signed8-safe base128 lowering이다. 각 CHECK의 모든 limb를 같은 물리 lane이 소유하고 signed32 raw limb를 넓게 재구성한다. clean source 폭으로 faulty raw를 자르지 않는다. 정상 overflow는 금지하고 faulty32 word의 wrap과 sign extension은 명시한다. syndrome·후보 비교·patch fit 검사에는 정확한 충분한 폭을 사용한다. patch 후 DATA는 signed32, CHECK는 raw assembly와 같은 signed40/47 transport에 맞아야 하며 residual=0과 field-fit을 확인해 atomic commit한다. 정상 source 폭을 사용해 faulty raw를 미리 자르지 않는다. 그보다 강한 clean-range guard는 별도 variant다.

참조 자원은16bank×bank당MAC1×독립 output lane4=64lane다. 현재 B8 기능 모델은 한 갱신에서8개의 완성 곱을 누산한다. 이는 최종 LP6/HBM native ISA 확정값이 아니다.

primary mapping은 bank 정렬 group cohort다.
  S=4*ceil((g+3)/4), P=floor(64/S)
  한 wave에 P개 독립 그룹을 배치하고 다음 출력 묶음을 순차 처리한다.
  한 physical lane은 같은 group에서 term/window/limb 전체에 걸쳐 한 역할만 맡는다.
  다른 독립 그룹으로의 lane 재사용은 허용한다.
  tail은 full g로 zero-pad하고 해당 역할의 MAC을 실제 issue하는 계약이다.
  bank-round padding과 미할당 lane은 hold/idle이며 p_eff 기회로 세지 않는다.

최종 native 구현에서 tail/mask 정책이 달라지면 노출·비용·fault trace를 다시 계산하고 별도 config hash를 부여한다. 64개의 물리 lane이 독립 native 명령을 동시에 수행한다고 가정하지 않는다.

4. p_eff와 H0/H1 정의

p_eff는 각 활성 ACC32 update 직후 각 bit의 독립적인 후보 flip 확률이다. cell~output 영향의 통합 모델이며 실제 cell BER 또는 모든 물리 고장의 측정된 확률이 아니다. W/x/product/ACC에 같은 p를 중복 적용하지 않는다.

한 segment 내에서 다음을 반복한다.
  현재 오염 ACC 상태와 이번8항을 사용해 MAC을 수행한다.
  H1 arithmetic fault를 해당 site/function에 적용한다.
  signed32 word에 후보 soft mask를 XOR한다.
  영구 ACC stuck 조건은 같은 bit에서 계속 지배하도록 적용한다.
  오염된 ACC를 다음 update에 전달한다.

ACC stuck은 reset 시점과 모든 update에 유지한다. soft 후보가 stuck bit를 일시적으로 해제하는 구현을 만들지 않는다. candidate event 수, 실제 bit 변화, checkpoint 수치 오염을 별도 기록한다. product fault와 ACC fault의 순서는 단위 control로 고정한다.

H0는 영구 고장이 없다. H1은 한 physical lane의 같은 fault를 whole GEMV 동안 유지한다. 고장을 그룹·구간·CHECK limb마다 새 위치로 뽑지 않는다. 기존5종은 product_zero,product_negate,ACC_bit0_stuck0,ACC_bit0_stuck1,ACC_sign_stuck1이다. 이 함수 family는 결함의 대표 추상화이며 모든 gate fault catalogue를 실측한 것이 아니다.

H1의 주 통계는 그 configuration에서 실제 사용되는 lane을 균일하게 고른 조건부 결과다. DATA/CHECK 역할과 numerical masking을 구분한다. 1차 census는64개 모든 위치를 포함하되 idle/미할당 위치를 active fault 정정 성공률에 섞지 않는다. A개 lane이 실제 사용될 때 uniform64 결과는 A/64*H1_active+(1-A/64)*H0인 모델 혼합으로 따로 보고할 수 있다. 이 혼합을 field defect probability라고 쓰지 않는다.

5. L과 상태 및 DUE의 기본안

이번 기준안은 L항씩 독립 segment를 계산하고 정정한 DATA partial을 trusted 외부 INT64 합에 반영한다. segment 시작 시 ACC를 reset하되 H1 stuck 조건은 남는다. 정상/고장 ACC를 다음 segment에 이어 쓰는 prefix 방식은 이번 기준과 다른 구조다.

L은 논리 내적 항 수이고 B8의 배수여야 한다. 기본 최소L8이다. L1/2/4를 평가하려면 native 또는 별도 B1 모델의 중간 결과 노출을 먼저 정의하고 p_eff의 분모도 분리한다. L마다 한 번만 오류를 뽑지 않는다. L이 달라도 오류 기회는 고정된 MAC update 경계에 있다.

기능 평가용 DUE 기본안: 해당 tuple의 raw DATA를 보존하고 DUE flag를 세운 뒤 계획된 나머지 segment까지 계속 계산한다. retry는 하지 않는다. 전체 root에서 DUE가 한번이라도 있으면 accepted=false다. raw-pass-through completion의 L2 품질은 별도 측정하되 accepted 성공으로 합치지 않는다. 이 정책은 출력 품질 비교를 위한 평가 기준이며 실제 시스템의 downstream fallback 확정이 아니다.

6. 실험군과 그리드

주 비교군 M2는 SECDED on이다. M1은 같은 보호 layout/CHECK 작업/주입 event에서 정정만 끈 수치 대조군이다. M0는 CHECK가 없는 실제 DATA-only baseline이다. M1을 native no-protection latency baseline이라고 쓰지 않는다. 독립 segment 모델에서는 raw와 corrected segment의 외부 합을 함께 기록해 M1 수치를 재사용할 수 있다. feedback 구조가 바뀌면 같은 재사용을 자동 적용하지 않는다.

이번 주 그리드:
  g={13,29,61} DATA +3CHECK
  L={64,128,256,512,1024,2048,4096}
  p_eff={1e-12,1e-11,1e-10,1e-9}
  H={H0,H1}: nominal168조건, H1mode까지504family.
  별도 p0는42nominal/126family이며 soft sweep에 합치지 않는다.
  g1/4/5/8/16/32, L<=32, p>=1e-8의 이전 제안은 이 요청에서 제외한다.

작은g만으로 단일lane 정정불가라고 쓰지 않는다. 이전g4gate도 통과했으며 실제 조건은 한group에q<=1이다. 사용자 작은g제외 지시를 g13/29/61의 축소 집합으로 구현했다. 세후보는16/32/64lane cohort에서 각group의g+3역할을 서로다른lane이 맡는다. 임의3개H열독립·실제폭·reset/limb/owner계약을 통과하지 못한 매핑은 UNQUALIFIED로 차단한다. g를 키우면 자동으로 hard 보장이 생기는 것이 아니다.

이번 representation은 모든g에 safe base128로 고정한다. g29mixed/base256 및 고p stress는 범위 밖이며 자동 추가하지 않는다.

7. 페어링과 희소 오류 표본화

원본 input ID와 trial key를 먼저 결정해 H0/H1, correction on/off, L 비교에 사용한다. DATA event key는 실제 output row/global logical update/bit를 사용하고 L/H를 key에 넣지 않는다. 같은 g의 CHECK key는 K hash/group/CHECK role/limb/global update/bit를 사용한다. H1mode 비교에서 H0를5번 독립 표본으로 재집계하지 않는다.

Direct Bernoulli의 p별 coupling은 max-p field에서 sparse site를 정확히 뽑고 각 선택 site의 uniform mark로 더 낮은 p를 threshold하는 방식 등이 가능하다. event가 생길 때까지 재추출하지 않는다. 큰 배열의 모든 bit를 trial마다 순회하지 않아도 같은 분포를 생성할 수 있다.

p<=1e-9의 희소 영역에서는 고정된 issued-bit 공간에서 F=0,1,2…를 조건으로 균등한 distinct site set을 뽑아 실제 outcome을 평가한다. Binomial(E,p) weight로 재가중하고 F>Fmax tail이1e-12 이하가 되도록 범위를 정한다. F0는 완전히 같은 계약의 검증/증명 결과만 재사용한다. 단순히 F0~2만 보고 tail을 생략하지 않는다.

표본수는 discovery에서 필요한 각 nonzero F/family마다128이다. 최대 F는 네 p의 tail조건을 모두 만족하는 값으로 정하고 같은 g/L/F 표본을 네 p에 재사용한다. p0/F0는 검증·증명과 실제 spot controls를 따로 센다. 이전 screen64/full128 이중그리드는 사용하지 않는다. 기존 초안의 tail1e-6은 H0의 희귀 다중오류 신호보다 클 수 있어 이번 좁은 확률 범위에서1e-12로 강화했다. 미포함tail을 zero로 치환하지 않는다.

조건부 F mask는 같은 g에서 H/L 사이에 정확히 페어링한다. g가 바뀌면 total event 공간도 달라지므로 모든 DATA event가 동일하다고 주장하지 않는다. Direct DATA field의 공통 site 비교와 conditional-F reweighting의 다른 coupling을 기록한다. 오류에 따라 실행 길이가 바뀌는 abort/retry가 추가되면 고정 E binomial을 그대로 사용하지 않는다.

8. 확인 표본과 통계

탐색 결과에서 correctness/quality/yield와 normal work/check/storage 비용의 Pareto 후보를 고른다. 기본 최대3개의 g/L pair를 확인 대상으로 제안한다. 저비용/높은품질/균형 후보를 구분하되 동일 후보가 겹치면 deduplicate한다. 필요하면 사용자 검토로 후보 수를 늘린다. held-out24prompt cohort를 보기 전에 후보와 p·표본 수·선택 규칙을 동결한다.

확인 기본안은 선택 g/L에서 필요한 각 nonzero F/fault family에 fresh fixed2000 conditional trial을 만들고 네 p에 정확한 weight로 재사용한다. 이번 범위에는 p>=1e-8 direct campaign이 없다. F0는 검증된 무오류 gate와 부호/소유권 증명을 사용하며 실제 spot-control 표본은 별도 센다. p0/여러 낮은p에서 같은 표본을 복제해 분모를 부풀리지 않는다. direct로 모두 실행했을 때의 환산 trial 수와 실제 고유 trial 수는 다를 수 있다.

입력은 고정된 empirical cohort에서 module 균일, 그 module의 record 균일로 복원 추출한다. H1은 active lane 균일, mode는 family 내에서 고정한다. H0와5개 H1mode는 같은 input/soft key로 pair한다. H0의각F별2000표본은 한 번만 센다.

Direct IID 비율에는 pointwise95% Clopper–Pearson 등 정당한 CI를 낸다. conditional-F weighted estimate에는 각 stratum CI의 동시성, weight와 omitted tail을 포함한다. 전체 grid의 동시95% 보장을 pointwise95%와 혼동하지 않는다. 탐색 winner의 CI를 확인 결과로 재사용하지 않는다. 고정 데이터 corpus에 조건부인 fault-sampling CI이며 새 prompt/전체 LLM 정확도 일반화 보장은 아니다. Module·role·fault별 count와 넓은 CI도 숨기지 않는다.

전체 성공확률99%를 이번 PIM의 필수 채택 기준으로 임의 확정하지 않는다. 우선 성공확률 곡선과CI를 보고하고, 필요하면 사용자 목표를 별도로 정한다. 2000무실패의 단측95% 실패 상한은약0.1497%이지0이나1e-9가 아니다.

9. 성능·회로·정상 비용

1차 필수 출력은 DATA/CHECK update 수,bit 주입 기회,normal check 호출 C*ceil(N/L),alarm/actual patch/DUE 횟수,R native-limb 저장량,capture 폭,trusted merge 작업이다. true M0와 비교하고 p0에서도 normal 비용을 포함한다.

정정기 service replay를 추가하면 capture/gather/normal/alarm/patch/fit guard/atomic commit/finite queue/backpressure/final drain을 포함한다. 기존 generic RTL receipt는 같은 top·포트·처리율 계약에만 재사용한다. g29mixed cell 통계를 primarybase128g29의 실측 area로 쓰지 않는다. operator count와generic primitive,PDK면적을 구분한다.

LP6/HBM native latency는 platform/ISA와bankset/lockstep/MAC B/clock/reset/readout/register/전송을 정한 뒤 평가한다. corrector 위치·정상II·alarm latency·queue depth·bandwidth도 필요하다. 아직 모르는 값은 OPEN 또는MODEL sensitivity로 남기고 임의ns나Python실행시간을 PIM latency로 쓰지 않는다. 기능 sweep은 native 구현 완료를 기다릴 필요가 없다.

10. 구현·검증 단계와 출력

A. source/data/K/owner/width/state 계약을 확인하고 기존자료 재사용 범위를 적는다. 실제 입력 로더와 gold/precompute를 검증한다.
B. 통합 p_eff injector와 H1 lifetime을 새namespace에 구현한다. 이전 mapping/full_functional/run.py는 tail의 actual DATA만 decode하며 padded DATA의 hard 주입을 건너뛰었다. 이번 full-g issue/decode 모델은 이에 대한 새 gate가 필요하다. 한 real discovery input/module 이상에서 모든 g/L×64lane×5mode를 검사한다(H1최소40320case,H0최소126case). 이 finite gate와 all-input 산술/소유권 증명을 구분한다. fixed bit/복수bit/같은role·다른role/마지막tail·마지막segment/reset/stuck clamp/idle lane/DUE raw 보존을 독립reference로 검사한다. 초기p0의새g/L 산술·owner gate를 통과한다. 기존gate를 돌렸다는 이유만으로 새injector가 검증됐다고 하지 않는다.
C. 탐색 cohort와 paired ledger를 동결하고 이번 단일 main grid의 conditional-F discovery를 실행한다. 실패/부분결과도 보존한다.
D. 네 p로 재가중한 확률과 품질·cost frontier를 분석하고 확인 후보를 등록한다.
E. held-out 확인과 필요시 serviceMODEL replay를 수행한다. native는 별도 구현·선택 후다.
F. 결과 그림·표·재현 manifest를 완성하고 사용자 검토를 받는다. GitHub 게시 전에 승인받는다.

각trial ledger에는 source/config/K/input/prompt/split/seed/hash,phase,g,L,H,physical lane/mode/role,후보·실효flip수,F strata/weight,group별q,normal/alarm/patch/DUE,root gold/raw/corrected hash,accepted/exact/wrong flag,E2와최대오차를 남긴다. 수치가 같은 masking trial을 actual numeric corruption으로 세지 않는다. DUE 이후도 고정 경로를 끝까지 처리하는 정책을 지킨다.

Root E2는 ||y_return-y_gold||2/||y_gold||2다. gold norm0에서는 exact면0,아니면infinity로 정의하고 absolute error도 보고한다. raw-int와 알려진scale을 쓴 dequantized error는 따로 표시한다. GEMV1/2/3%가 모델accuracy/PPL 보장이라는 표현은 하지 않는다.

필수 산출물은 run manifest,source/config/input/K SHA,별도검증기록,unique trialledger,summary.csv,per-module/mode/role표,peff curves,g/L heatmap,Pareto표,확률 CI/tail,normal/alarm/작업량 비용표다. native가없으면시간열은OPEN또는MODEL로명시한다. 실행통계와모델예측·원문수치를구분한다.

11. 자원과 정확성 보존

raw W는 mmap/공유하고 input 단위 prefix/R 계산을 cache한다. 모든1000입력·모든g의 N/8 prefix를 한꺼번에 복제하지 않는다. sparse event replay로 가속할 때는 오염 ACC가 다음 연산에 전달되는 동작과 H1의 매update clamp를 정확히 보존하고, literal step-by-step reference로 대조한다. 고장 입력과 고장 전 prefix의 bit값이 달라지는 XOR를 final-output delta 하나로 무조건 대체하지 않는다.

새source·고유output·검증 가능한resume을 사용하고 자동retry/자동sampling확대를 만들지 않는다. 원본run·기존CPU/RAM/공유lock·free disk를 확인한다. 기본1worker/BLAS1로 자원 profiling 후 승인 범위에서 조정한다. 전체·단계wall-time 기본상한없음은 기존정책이며 추가실험권한은아니다. 실행중단/실패 시 완료분·정확한분모·미실행셀을 남기고 DONE으로 바꾸지 않는다.

12. 지금 제안으로 둔 결정

기능 sweep은 현재 정보로 조직 가능하다. 다만 사용자는 다음 기본안을 검토할 수 있다.
  - L별독립resetsegment와trusted외부합을 첫 기준으로 사용.
  - DUE는flag+raw로평가끝까지진행,재시도없음.
  - 실데이터6projection을주평가,난수는대조군.
  - p_eff는ACC32의activeB8update당각bit.
  - native플랫폼과실제성능/area결론은다음단계.
  - 성공확률목표는미정,확인2000은제안표본수.

이 문서의 가정이 바뀌면 영향받는grid·노출·상태·통계만수정하고원래계획과결과를보존한다.

13. 구현할 CLI와 재현 파일

이 디렉터리의 generate_plan.py는 stdlib 계획 생성기이며 실제 fault 실행기가 아니다. VSC는 독립 경로에 loader/injector/functional_runner/aggregator와 stage별 CLI를 구현한다. 최소 인터페이스는 --config, --data-root 또는 PIM_ABFT_DECODE_DATA, --stage {gate,discovery,confirm,report}, --run-id, --workers다. 기존 run.py를 in-place 수정하지 않는다. discovery/confirmation seed·split·Fmask namespace는 고정하고 confirmation 후보 파일의 hash를 manifest에 묶는다. 미구현 CLI 명령을 실행 완료로 기록하지 않는다.

결과 위치는 30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/<unique-run>/다. 구현 직후 README에 실제 실행 명령과 의존성을 쓴다. aggregate는 FAIL/PARTIAL/BLOCKED/NOT_RUN 셀을 포함하며 gate 실패를 성공한 파라미터만 골라 숨기지 않는다. corpus/module·각F별 분모와 가중치·tail·CI·M0/M1/M2의 차이를 별도로 저장한다.

모든 bit를 순회하는 literal reference와 sparse replay가 같은 event trace에서 같은 ACC, hard clamp, limb assembly, checkpoint tuple, decoder outcome, final vector를 내는지 확인한다. soft2개가 같은 ACCbit를 서로다른 update에 건드리는 경우, hard clampbit에 생긴 후보, 두 CHECKlimb의 같은symbol수렴, 서로다른symbol의 H1+soft, tailzero 역할을 반드시 포함한다.
