# Current Working Handoff

## 2026-12-11 — PuM ABFT 코드 강도·체크섬 계수·$g\times L$ sweep 요청

**USER_REQUESTED_VSC_HANDOFF / NOT_STARTED.** 사용자 지시는 세 가지다.

- MABM 32비트 원소 크기는 당분간 고려하지 않는다.
- 판정 기준은 PuDGhost 범위 $p_{\mathrm{MAJ}}=10^{-6}\text{–}10^{-4}$에서 MC로 구한 출력 오류 확률 $P_{\mathrm{out}}$이다.
- $g$와 $L$을 sweep한다.

[구성 연구 노트](active/2026-12-11_pum_checksum_config_int8_4k.md)의 내용은 다음과 같다.

- DEC=CHECK 4개, TEC=6개, QEC=8개다($r\ge2t$, superregular $K$).
- 계수 폭 탐색 결과는 DEC g8 12비트, TEC g12 14비트, QEC g8 14비트다.
- 해석 모델상 이 범위에서 $L=4096$은 모두 실패한다. $L$과 $t$가 $P_{\mathrm{out}}$을 정한다.

실험 요청은 [EXP-20261211-01](active/2026-12-11_pum_abft_gL_sweep_mc_request.md)이다. 14개 행렬 × $L$ 16개(1/8–4096) × $p$ 7개를 직접 MC와 조건부 MC로 측정하고, CHECK 곱셈 방식과 계수 폭 ablation을 포함한다. 행렬과 예측 CSV는 [폴더](active/2026-12-11_pum_checksum_config/)에 있다. 2026-12-11 서버에서 실행을 마쳤다(DONE). 결과 요약은 요청 문서 [§12](active/2026-12-11_pum_abft_gL_sweep_mc_request.md#12-실행-결과-2026-12-11)에, 코드와 전체 결과는 [실험 폴더](../30_experiments/2026-12-11_pum_abft_gL_sweep/README.md)에 있다. MC는 count model 예측의 0.7–0.9배이고, $L$을 줄이는 효과가 가장 크다.

## 2026-12-06 — PuM ABFT 연구 기점

2026-12-06부터 PIMtegrity와 병행해 PuM ABFT를 새 연구로 진행한다. [연구 방향과 평가 절차](active/2026-12-06_pum_abft_research_kickoff.md)를 먼저 읽는다. $g$는 그룹당 DATA 출력 수, $L$은 검사 구간의 내적 항 수다. MAT16, DEC 및 짧은 $L$의 이전 구성과 결과는 참고 자료다.

첫 비교점은 4K INT8 GEMV, $L=4096$, 그룹별 최종 검사·정정 1회, 재시도 0회다. PIMtegrity의 Fig. 6 저장×연산 오류 sweep과 Table 3 S/C/SS/SC/CC를 PuM 저장·MAJ 오류 모델에 맞춰 적용한다. 전체 GEMV의 CE/DUE/SDC와 수락 DATA BER을 집계한다. 최종 $g$·$L$과 CHECK 설계는 열려 있고 새 비교점은 측정 전이다.

## 2026-11-15 후속 — p281581 공동 표현을 설계 후보로 보존

**USER-APPROVED CANDIDATE / ARITHMETIC PASS / RTL-PPA OPEN.**
사용자는 wrap을 제외하고 정상 DATA INT32 누산에 overflow가 없다는 분석 가정으로 p를 최대화하도록 했고, 이번 결과를 좋은 방안 하나로 GitHub에 보존하도록 요청했다.
[59+5 p281581 소스·증명·재현](../source_code/PIM/pim_sec60_scale_research/joint_exact_mod_p281581/README.md), [분리형 대비 디코딩 비용](../source_code/PIM/pim_sec60_scale_research/joint_exact_mod_p281581/DECODER_COMPARISON.md).
모든 INT8 W/x·UINT8 scale의 CHECK packing을 지원하고, 한 DATA 출력의 p 비배수 오류를 정정하며 비영 배수는 DUE로 표시한다. CHECK 단일 손상에서 DATA 오정정 방지; CHECK limb 자체의 완전 복구는 별도다.
L4096, 추가 PIM MAC pass·retry 없음. 60+4 p1069 / 59+4 p1097 비교 포함, 총134464개 출력 치환 검증에서 오정정0.
전체 설계 공간의 최대 p, 실제 오류 분포, RTL/PPA는 미확정이다. 최종 채택으로 승격하지 않는다.
아래 native 정상 overflow 해결 과제는 장치 적용 시 별도 OPEN으로 남으며, 이 후보의 산술 검토에 wrap이나 입력 선별을 다시 요구하지 않는다.

## 2026-11-15 최신 사용자 요구 — 59+5 전체 입력·scale 지원

**CONFIRMED:** 모든 signed INT8 입력과 UINT8 scale 값/허용된 block 조합에서 동작해야 한다.
한 INT32의 임의 손상 정정이 목표다. 불가피한 modulo 배수 예외는 명시적으로 남길 수 있으나 N-bit 보장으로 목표를 대체하지 않는다.
입력 크기·특정 scale·공약수/분리 구조·trace별 packing 성공에 의존하는 연구를 삭제하고 재도입하지 않는다.
L을 잘게 나누는 것을 주해법으로 삼지 않는다. 긴 L의 정상 산술도 모든 입력에서 처리해야 하며 아직 OPEN이다.

[확정 요구사항](../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md) · [현재 연구](active/checksum_lane_research/README.md) · [소스 인계](../source_code/PIM/pim_sec60_scale_research/README.md).
기존 조건부 입력 인증 코드·결과·권고는 사용자 요청으로 제거했다. 아래의 다른 주제와 완료 실험은 해당 범위에서 유지한다.

## 2026-11-12 — Roth §V와 PIMtegrity SEC60 비교

Roth §II–V의 오류 단위와 보장, 같은 ACC32 심벌 SEC에서의 계수·CHECK 레인·디코더 차이를 정리했다. 같은 max-8 계수와 제로 코드워드의 두 출력 비트 반전 전수 검사에서 DATA + DATA 오정정은 정수 80,948건, 모듈러 81,624건이었다. 실제 OPT 오류율과 동등 조건의 모듈러 RTL 합성값은 별도 검증이 필요하다. [논문 비교·전수 검사 조건](active/2026-11-12_roth_pimtegrity_comparison.md)

## 2026-11-11 — SEC60 MC 1GHz RTL 완료

사용자 요청으로 새1GHz RTL과 날짜·시간 STEP2 독립 사본을 만들고 게시했다.
최종 native-flat은 정상1cycle/1ns·DATA 정정5cycle/5ns·정상 II2cycle/2ns다.
UMC28 SSGWC0.9V125C,0.9ns 최적화→실제1ns STA에서66.688kGE·WNS+0.100ns·TNS0.
최종12개 구성 전체 회귀·선택 Icarus/VCS·실제 vendor mapped 검증과 STEP2 사본
재검증·재합성·mapped 검증 PASS. 기존 RTL의1GHz 재합성 대조군도 통과했음을
공개하고, 초기 비교 소스는 c7f30fd에 고정했다. 추가 파이프라인은 선택안에 불필요했다.

[소스/실행](../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) ·
[전체 결과](../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md) ·
[작업 기록](active/2026-11-11_mc_sec60_1ghz_rtl.md).


## 2026-11-11 — SEC60 MC 500MHz 저지연 RTL 완료

사용자 요청으로 새 `short38` RTL과 날짜·시간 STEP2 독립 사본을 구성하고 게시했다.
max-8 계수 고정, MC DATA 버퍼 재사용, 정상1cycle/2ns·단일 DATA 정정5cycle/10ns·
정상 II2cycle/4ns다. 1.8ns 최적화→실제2ns STA는45.210kGE, WNS+0.200006ns이며
기존41.623kGE 대비 면적8.617% 증가다. 11개 RTL 비교·독립 모델·실제 UMC mapped
graph·stall/reset 검증과 STEP2 사본 재합성 PASS. 배치배선/DRAM 주파수 보장이나
기존 max-7 실제 W/X 신뢰성 결과의 재평가는 아니다.

[소스/재현](../source_code/PIM/pim_sec60_mc_fast_rtl/README.md) ·
[전체 결과](../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md) ·
[작업 기록](active/2026-11-11_mc_sec60_fast_rtl.md).


## 2026-11-11 — MC read-buffer SEC60 RTL 완료

**EXP-20261111-02 DONE_FUNCTIONAL_AND_REFERENCE_PPA.** 사용자 요청으로 MC의 기존
완성 그룹 버퍼를 참조하는 별도 단순 RTL과 UMC 수동 flow를 만들었다.
[구조/계약/재현](../source_code/PIM/pim_sec60_mc_buffer_rtl/README.md),
[결과](../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md),
[작업 기록](active/2026-11-11_mc_buffer_sec60_rtl.md).

MC-core 단일 outstanding, full2048bit 입력, 공유 정정기와 외부 후보 read,
status/patch 반환만 포함한다. 최종 UMC28 SSGWC/5ns 결과41.2887kGE,
setup slack+1.985234ns, 정상 판정3cycle/15ns·II4/20ns·빠른 후보 응답 모델의
단일 DATA 정정9..17cycle/45..85ns다. 독립 RTL과 실제 최종 mapped graph 각4890건,
정상 turnover128그룹/reset12상황, 전체 cycle CSV parity·구간 증명·DDC 재로딩 PASS다.
새 폴더는 `Decoder_design/STEP2/SEC60_MC_BUFFER`, 원본 SEC60과 기존 실험은 보존했다.
MC buffer/포트/gather/patch/출력 비용과 이후 이동 보호 및 물리 signoff는 별도다.
이번 새 설계와 compact 결과에 한해 사용자가 GitHub 게시를 명시 승인했다.

## 2026-11-10 사용자 후속 — max-8 SEC RTL v2 추가 면적 최적화

**DONE_FUNCTIONAL_AND_REFERENCE_PPA / 2 ns TIMING_OPEN.** 이전작업완료후[새v2소스](../source_code/PIM/pim_sec60_max8_rtl_v2/README.md)에서34구성합성,612회/50524그룹RTL,두실제매핑회로각611그룹검증을완료했다. [실행·재현·범위](../30_experiments/2026-11-10_pim_sec60_max8_rtl_v2/EXECUTION.md). LOCAL4대비제안3개3.40%·추가bankrowfold+후보pipe19.81%감소(정상판정+1,II8). 전체cycle최소는POOL16+shift84954.016이지만동일POOL16기준대비추가절감은0.3463%다. 34개모두2ns미충족/최종timingwinner없음. 이전소스27파일SHA유지·현재동결유지·Git게시없음·PuM중단유지.

## 2026-11-10 사용자 요청 — PIM 60+4 max-8 on-die SEC RTL과 fetch sweep

**DONE_FUNCTIONAL_AND_REFERENCE_PPA / 2 ns TIMING_OPEN.** [실행·재현·범위](../30_experiments/2026-11-10_pim_sec60_max8_rtl/EXECUTION.md) · [최종 비교표](../30_experiments/runs/EXP-20261110-03_pim_sec60_max8_rtl/optimized_20261110T130741_369954Z/RESULTS.md). 201,300 뱅크 결과·11,454 정정기 입력·전체 RTL 280회/20,920그룹·참조 매핑 회로 495그룹 기능 검증 PASS. 전체 top 18개를 같은 Nangate45/2 ns에서 비교했으며 모두 타이밍 미충족이다. 사이클·면적 조건에서는 순차 POOL16/2 slots가 LOCAL4보다 면적 약 26.96% 감소, 정상 판정 +2사이클, 지속 II=8이다. 실제 DRAM PDK/포트·배치배선과 최종 clock closure는 OPEN이며 git 게시는 수행하지 않았다. [원래 구현 지시](../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md). max-8 권장형 K를 기본으로 고정한다. LOCAL4 기준과 뱅크마다 2워드씩 두 beat에서 읽는 LOCAL2를 우선 비교하고, 공유 경로 16/8/4워드 per beat를 추가 비교한다. DUE는 정정 전 DATA와 상태를 반환하는 잠정 정책을 구현한다. 기존 혼합 오류 실험 결과는 당시 설정을 따른다.

## 2026-11-10 논의 — PIM 60+4 소형 정수계수 exact SEC (모듈러 없음)

[전체 설계·계수·검증 범위](../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md) · **PROPOSED / 정수 rank·폭 정적 검토 완료 / 실제 RTL·성능 미실행; 기능 MC 완료는 아래 실행 기록 참조**. 16 bank × 4 lanes = 64 물리 MAC에서 **60 DATA + 논리 CHECK 2개×기존 INT8 MAC 2개 = 4 CHECK lane**을 쓰는 설계다. gcd=1인 작은 정수계수 K(2×60), H의 62개 논리 열에 대한 1,891개 모든 쌍 독립, 정상 W로 만든 두 CHECK R의 signed radix-256 2+2 limb 표현, L≤4096 ACC32 및 신뢰된 INT64 재구성을 정리했다. 모듈러 alias는 피하지만 62+2 시간분할이나 모듈러 후보 대비 PPA 우위는 미확정이다. 최신 [EXP-20261110-02](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md)의 계수를 문서화한 것이며 **기존 설정·시행 상태를 변경하지 않았다**.

## 2026-11-10 사용자 push 승인 — PIM 완료·PuM 완료/중단 기록

사용자 명시적 push 지시에 따라 PIM60+2 코드·검증·3024행 완료 결과, PuM g8 코드·60000회 완료 요약/paired 비교, PuM g4 mixed 재현 코드·4512회 보존/사용자 중단 기록을 게시한다. 원격 최신 main을 먼저 확인하고 관련 파일만 반영한다. 대형 raw·입력·cache와 별도 gem5 작업 파일은 서버에 보존한다. 아래 “git 게시 없음”은 실행 당시의 자동 게시 금지이며 이번 승인은 이 게시 작업에 한정된다.


## 2026-11-10 사용자 요청 — PIM 60+2 SEC 네 오류원 동시 sweep

**DONE / 독립 감사 PASS — 2026-11-10 16:22KST.** 사용자 “GitHub에 올라온 실험 수행, 돌아가는 PuM 모두 종료”에 따라 최신 main a83158d를 반영했다. 실제 OPT/24-prompt held-out split, H0, 60 DATA+논리 CHECK2/전용 limb lane4에서 W 저장·signed16 곱·B8 ACC32·32bit readout 오류를 독립 교차했다. 144확률조합×L7=1008조건, M0/RAW/SEC3024행이다. **2000독립 root cluster/160000조건부 node/3360000수치 leaf**이며 leaf를 독립 표본 수로 세지 않는다. [완료 결과](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md) · [재현·추정량·출력 포맷](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md).

1891minor·107612limb정수·기존SEC62 H0회귀32·Cpp/literal/NumPy/Fraction78셀·실제gold42조건/전체update6·독립count법칙과pipeline gate가 PASS다. 첫 run은 원격 SSHFS activation read EPERM으로 중단돼 완료940root/94chunk와 실패 증거를 보존했다. 원본 SHA와 같은47파일/340156087byte 공용 로컬 캐시를 한 번 만들고63동시읽기·기존root1680leaf동일 재현을 확인한 뒤 새 run에서 전체2000root를 완료했다. 실패 run은 새 통계에 합치지 않는다.

Run=`campaign_20261110T162126_577856+0900`; controller PID65958/start2004972834, 63개 실제 worker/CPU0…62·예약63, elapsed33.76초다. 모든 saved leaf의 W 전파·정확 수치/BER·가중치·root moment·반환/DUE 분모와 source/input/report SHA 감사 PASS다. 시간/RAM 상한 없음·디스크 guard 유지·자동 재시도/재개·scheduler·git 게시는 없다. [완료·실행 증거](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/execution_artifacts/COMPLETION_VERIFICATION.json).

**PuM 종료 지시 이행:** g8는12:37:36에60000회 DONE/최종감사를 이미 완료했으므로 보존했다. 진행 중이던 g4 mixed와 후속 관리 PID3790325/controller4099938의 PID/start tick·고유 group을 확인해 종료했다. 완료4512회/564chunk와 미완료63chunk 증거는 CANCELLED_BY_USER로 보존한다. 살아 있는 PuM0개를 확인했다. 아래 PuM QUEUED/RUNNING은 이전 시점 기록이며 자동 후속 실행은 종료됐다. 기존 gem5 완료 source59개와 결과도 유지한다.

## 2026-11-10 사용자 요청 — PuM DEC g4 L1·L2 혼합 오류

**현재 CANCELLED_BY_USER — 2026-11-10 15:39KST.** 진행 중인 g4와 후속 관리 프로세스는 사용자 지시로 모두 종료했고 완료4512회/부분 증거를 보존했다. 아래01:02KST QUEUED 설명은 당시 기록이며 재개하지 않는다.

[EXP-20261110-01 실험 인계](../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) · [고정 설정](../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) · **USER_APPROVED / QUEUED_AFTER_G8 — 2026-11-10 01:02KST**. 사용자 “그 실험이 끝나면 … PuM 실험을 이어서 수행” 요청으로 main 5d058a8을 반영했다. 기존 실제 OPT 10쌍과 DEC g4, L=1·2, 최초 W 저장 1e−9, AAP·LC/GB-MOV 각 1e−10, MAJ3 1.7e−6의 혼합 오류 40,000개 조건을 구성했다. [실행·재현·기능 모델 범위](../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md).

작은 addressed-row 독립 재생·개별 AAP/carry/MOV·W 지속성·정정 순서·큰 geometric gap·기존 canonical MAJ parity/DAG/decoder·보고서 known-answer 및 one-shot 큐 제어가 PASS다. **대기 PID3790325/start1999460451, 상태 WAITING_G8**을 확인했다. 기존 g8 controller3680776/start1998633716의 pidfd 종료 알림과 60000회 DONE/최종 보고/독립 parity/source SHA를 모두 확인한 뒤 후속 캠페인을 딱 한 번 실행한다. 실제 입력 10쌍의 capture/gold/R 재검증과 healthy/MAJ-only/mixed 대조60개는 g8 종료 후 수행하고 통과해야 본 표본을 배정한다. 현재 본 표본은 아직 시작하지 않았다.

g8는 확인 시9568/60000회·실패0이며 기존 source27개, gem5 source59개와 CPU0/1 두 프로세스를 보존했다. 후속은 최대63 단일스레드 worker/논리 CPU1개 예약이며 기존 gem5가 유지되면 CPU2…62의61개를 사용한다. 시간/RAM 상한은 없고 디스크 guard는 유지한다. 실패 시 사유를 보존하고 자동 재시도/재개·추가 정기 작업·git 게시를 하지 않는다. 새 source30개를 고정했으며 대화 종료와 독립적으로 대기/실행/완료 보고를 수행한다. `./run.sh queue-status`로 상태를 확인한다.

## 2026-11-09 완료 PIM 두 실험 결과 게시

사용자 “결과 push” 요청으로 [전체 CSV·Korean 요약·검증·재현](../30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/README.md)을 게시한다. **g61/L4096 high-p 재시도는17:26:40 KST DONE,31분24초,294000 최초 draw/9261 chunk/54행**, **62+2 SEC 저장·연산은22:27:31 DONE,4분56초,8000 독립 root/500 chunk/전체1008행·범주 포함5040행**이다. 둘 다 원래 전체 raw 수치 감사 PASS와 completion/report SHA를 확인했고, 게시 시 전체 coverage·L2 분모·저장 범주 가중 집계를 재검증했다. 큰 raw/W/x는 원격에 보존한다. H0/H1 조건부 결과, 정정 OFF DUE N/A, 전체 DUE 진단 mean과 반환조건부 mean, cluster SE/tail과 CI의 차이를 명시한다. 높은 p에서 재시도 후에도 높은 DUE와 SDC가 남으므로 정상 신뢰성이나 최적 g/L로 단정하지 않는다.

진행 중인 **로컬 PuM g8 및 gem5 두 프로세스는 보존**했으며, 관련 동결 source27/59개가 일치했다. 이번 게시 범위는 완료된 PIM 두 실험의 코드·결과·검증 자료다. PuM/gem5 실행 source·중간 출력은 포함하지 않고 새 simulation·자동 재시작·scheduler 변경도 없다. 아래 PIM RUNNING/NOT_STARTED는 당시 기록이다.

## 2026-11-09 22:46KST — PuM DEC g8 실제 OPT 본 실험 실행

**EXP-20261109-03 RUNNING.** 사용자 “이 서버에서 수행” 요청에 따라 main b95735b의 [요청·실행·재현·지표](../30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/EXECUTION.md)를 구성했다. 실제 OPT의 기존10쌍, g8 DEC/check4, L1/2/4, p=1.7e-6, 쌍·L당2000회로 총60000회/180000출력이다. 난수 W/x 캠페인·gem5/RTL 실행은 추가하지 않는다. DATA는 기존 g4 namespace, CHECK는 새 g8 namespace를 사용한다. 기존 g4 완료 raw를 참조해 같은 ID의 M0 전체 벡터·DATA stream을 매번 확인하며 paired 품질 차이를 기록한다.

독립 Fraction/literal/DAG·signed128/fit proof·495 minor·actual40960 gold 좌표/전체 R 계수·report 제어 PASS, DATA seed40000행/고유20000쌍 확인, 실제 p0·오류 대조60개 PASS 후 본 배정을 시작했다. 최초 list/tuple 비교 오류의 사전 중단은 본0회이며 실패 증거를 보존했다. Controller3680776/start1998633716, run=`campaign_20261109T224455_496090+0900`; **22:47:28KST 실제61 workers/CPU2…62 고정**과 기존 gem5 CPU0/1·예약63을 확인했다. source27개와 기존 gem559개 SHA를 보존한다. 실행 중 source/config를 수정하거나 rebuild하지 않는다. 전체 완료와 최종 감사는 아직 미확인이다.

시간·고정 RAM/AS 상한 없음, free20GiB/output64GiB guard와 worker당1thread를 유지한다. 완료 chunk는 독립 최종 벡터/지표/카운터/에너지 감사를 통과해야 DONE이다. 이후 L2/NMSE·cuts/CI·DUE/root flag·오정정 관측·feedback 비용과 g4 paired 표를 자동 생성한다. PuM DUE는 raw DATA를 반환하므로 PIM의 전체 거부와 구분한다. source/모델의 run별 복제·자동 resume·scheduler 변경·GitHub 게시는 없다. 아래 같은 요청의 NOT_STARTED는 원래 인계 시점이다.

## 2026-11-09 22:22KST — 새 PIM 62+2 SEC 저장·연산 실험 실행

**EXP-20261109-02_pim_sec_62plus2_storage_compute_sweep RUNNING.** 기존 변경을 보존하며 최신 main d44becd를 반영하고, 사용자의 새 PIM 실험 실행 요청을 수행했다. [계약·표본·지표·재현·검증](../30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/EXECUTION.md). DATA 62개와 전용 CHECK owner 2개, CHECK limb 2/3개를 사용한다. L=64…4096의 7점, p_storage=1e-9의 지속 W/x bit flip, p_op=1e-12…1e-6과 저장 오류 전용 p_op=0, H0/H1 다섯 고장 함수에서 M0/RAW/SEC를 무재시도로 비교한다. 실제 OPT 확인 입력, clean R, 공유 손상 x, 실제 DATA 4개의 tail과 활성 padding 58개를 고정한다. 저장 오류 네 범주에 각 2,000개, 총 8,000개 독립 root를 사용한다. root마다 F0/F1/F≥2의 조건부 compute node 9개를 이항 확률로 가중해 전체 1,008행과 범주별 4,032행을 기록한다.

로컬·원격의 rank 2,016쌍, 독립 decoder 258개, literal/NumPy 1,104셀과 재검증 actual 16,128개 복구 조건, 독립 36셀, 전체 pipeline 9,072 leaf 감사가 PASS다. 초기 분산 감사의 반올림 차이와 수정 증거도 보존했다. tera:8002의 별도 루트 `/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_sec62_tera8002`에서 controller 16462/start4624781381로 시작했다. **22:24:32 KST에 실제 worker 39개, CPU39 제외, 234/500 chunk와 오류 없음**을 확인했다. 시간·고정 RAM·AS 상한은 없고 여유 디스크 20 GiB를 지킨다. 기존 gem5와 완료 run을 보존하며, source/모델의 run별 복제, 자동 resume, scheduler 변경, GitHub 게시는 하지 않는다. 전체 완료와 postrun 감사는 아직 미확인이다.

직전 별도 high-p SECDED run은 11월9일 17:26:40 KST에 **DONE/독립 감사 PASS**(9,261 chunk, 294,000개 최초 draw, 54행)임을 원격 completion/audit에서 확인했다. 아래 그 run의 RUNNING과 새 SEC 요청의 NOT_STARTED는 당시 기록이다. 두 실험의 짧은 ID가 같으므로 전체 slug로 구분한다.

## 2026-11-09 16:55KST — LP6 g61/L4096 높은 p_eff 실험 실행

**EXP-20261109-02 RUNNING.** [설정·표본·지표·재현·검증](../30_experiments/2026-11-09_pim_lp6_g61_highp/README.md). 사용자 확인에 따라 **정정 OFF / SECDED 최대1회 / 최대2회 재시도만** 비교한다. p_eff=1e-8/1e-7/1e-6, g61/L4096, 기존 actual OPT decode 확인 split과 H0/H1 6모드를 유지한다. OFF는 정정 전 DATA이며 DUE는 N/A다. F별2000회, 최대F146/총294000최초draw/54최종행이며 높은p에 맞춘 zero/positive 조건부 binomial 재시도 estimator를 사용한다. 이전F0..7의16000최초draw 재현·로컬/원격 synthetic·actual24셀/840수치·source/input preflight PASS다.

tera:8002의 별도루트 `/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_lp6_highp_tera8002`에서 controller12657/start4622817481,39실제workers/CPU39예약을 확인했다. 16:56:01KST에151/9261chunk 관측, 전체완료/최종독립감사는아직미완료다. 시간/고정RAM/AS상한없음·free20GiBguard·단회status·실패증거보존이다. source/모델은run마다복제하지않고shared RAM fixture cache는성공후제거한다. 실제LPDDR6 native timing이아닌B8/ACC32기능모델이다. 기존완료run과로컬gem5는보존하며이번GitHub게시는승인범위에포함하지않는다.

## 2026-11-09 사용자 요청 — PuM DEC g8 실제 OPT 비교

[EXP-20261109-03 실험 인계](../30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/README.md) · **NOT_STARTED**. 기존 실제 OPT 10쌍으로 DEC g8/L1·2·4를 쌍·L당 2,000회씩 조직했다. p=1.7e−6, 기존 PuM 트리·검사·정정 정책을 유지한다. 실제 입력·g8 decoder 통합과 독립 gate 후 기존 g4의 같은 L과 비교한다.

## 2026-11-09 사용자 요청 — PIM 62+2 SEC와 저장·연산 혼합 오류

[EXP-20261109-02 상세 설정](../30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/README.md) · **NOT_STARTED**. 64 physical lane에서 DATA 62 + CHECK 전용 2로 SEC를 검증한다. 같은 CHECK의 limb는 동일 owner lane에서 시간 분할한다. 기존 L=64…4096, 실제 OPT INT8 W/x 및 H0/H1로 비교하고, W/x 저장 bit p=1e−9와 ACC32 비트/update p=1e−12…1e−6을 독립적으로 주입한다. SEC 다중 심볼 오정정, x 공통 오류, L2·DUE·SDC와 CHECK 비용을 보고한다.

## 2026-11-09 사용자 요청 — PIEC 대화 논의 정리 게시

[PIEC 연구 논의 및 실험 인계](active/2026-11-09_piec_discussion_recap.md)에 확인 가능한 프로젝트 논의와 기존 증거를 연결했다. PIM의 DATA-only 기준, H0/H1, ACC32 비트당 일시 오류, 그룹·구간별 재시도, g61/L4096/p_eff=1e−9의 L2와 최종 DUE를 기록한다. PuM MAT16과 실제·난수 입력 비교, LPDDR6-PIM 서버 성능 측정의 미확인 항목도 정리했다.

## 2026-11-09 사용자 승인 — PIM 재시도 최종 분석·코드·결과 게시

[최신 PIM 결과와 전체표·Excel·그림](../30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md). 사용자“PIM실험정리하고push”요청으로최신main을먼저확인하고동결실행source/완료receipt/보고서SHA·1512셀coverage·분모별moment를검증해게시한다. p_eff1e-9,g61/L4096의최악DUE는1회0.00839238%→2회0.00000932636%,최악재시도waveMAC추가분은원래보호연산대비0.110873%→0.110996%다. 전체L2에는DUE진단raw가포함되고반환조건부L2와별도다. 2차재시도에서SDC가추가될수있으며극소pointestimate를CI/확률보증으로해석하지않는다. 기존미기록평균은과거분석으로표시하고새연속L2측정자료를우선한다. 대형원격raw·캐시·입력·기존gem5를보존하고새simulation0회다.

## 2026-11-09 14:57:52KST — PIM 1회·2회 재시도 연속 L2 완료

**EXP-20261109-01 DONE / 결과검증PASS**,39분52초,6000chunk/1512행. [최종결과·CSV·검증·재현](../30_experiments/2026-11-09_pim_retry_l2_mc/README.md). 정확SSE/Q/sparse delta와absolute/relativeL2·NMSE의전체/반환/거부분모별평균을저장했다. 전체raw수치·독립Decimal가중재구성과기존1008셀parityPASS다. 최종보고서SHA를검증해소형결과를로컬보존하고대형raw는원격유지한다. 아래RUNNING은당시기록이다. gem5 L2의CHECK/P0는모두PASS,L1의두process는14:58관측시계속실행중이다. 이번GitHub신규게시는없다.

## 2026-11-09 사용자 승인 — PIM 1회·2회 재시도와 연속 L2 전체 측정 실행

[실행·수치 정의·검증·재현](../30_experiments/2026-11-09_pim_retry_l2_mc/README.md). **RUNNING / 14:18:00KST tera:8002에서39workers 시작**, controller3324/start4621873902,CPU0..38/39예약(20physical cores/40logicalCPU),시간·고정RAM/AS상한없음이다. 기존48000actualOPT draw와1차seed를동결해최대1회·2회정책을paired비교하고추가난수없는무재시도기준도기록한다. 3g×7L×6mode×3policy×4p=1512행이다. raw마다exact SSE/Q/sparse delta와absolute/relativeL2·NMSE·Linf를저장하고전체DUE진단벡터포함평균/반환조건부평균/거부조건부평균을구분한다.

로컬·원격synthetic104164개leaf/1512행,actual27셀/1232leaf의기존1회·upstream2회binary parity와독립Decimal/numeric재구성PASS후시작했다. 새별도루트`/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_retry_l2_tera8002`의`server/`SSHFS와`status.sh`로단회상태를읽는다. **39개실제worker/예약CPU제외·1073/6000chunk관측**,완료/전체사후감사는아직미완료다. 전체후자동독립audit와RESULTS/지표별CSV를생성하며실패는FAILED로보존한다. source/모델을run마다복제하지않고기존데이터/ELF를재사용한다. 기존run·로컬gem5동결59SHA변경0이다. samplingCI·native성능은주장하지않고이번GitHub게시는별도승인정책을유지한다.

## 2026-11-09 사용자 요청 — PIM SECDED DUE 최대 2회 재시도

[실행기·검증·재현](../30_experiments/2026-11-09_pim_secded_retry_twice/README.md). **READY_FOR_SERVER / SYNTHETIC_PASS.** 기존 완료 캠페인과 동일한 실제 OPT 최초 draw·1차 재시도를 바탕으로, 여전히 DUE인 그룹·구간에 한해 2차 재시도를 추가한다. 최종 DUE·통과 출력의 L2와 두 라운드의 재발행 횟수·MAC 작업량을 집계한다. 모의 커널에서 최종 판정·누적 비용·기존 행 보존 및 총 1,512행을 검증했다. 실제 OPT 2회 재시도 본 실행은 대기 중이다.

## 2026-11-09 완료 확인·게시 — PIM retry DONE, gem5 L4/8/12 완료

[최신 완료 결과·CSV·검증·재현](../30_experiments/publication/2026-11-09_completed_results/README.md). 사용자 승인된 완료분 게시의 후속으로 main bf35c1d까지 먼저 pull했다. **EXP-20261108-02_pim_secded_retry DONE:** 11월8일18:32:55KST 독립 감사까지 PASS, 6,000chunk/48,000동결 first draw/2,016,000paired outcome/1,008집계행, 기존72셀 parity PASS다. 각 정책/p/내부retry는 독립 최초 GEMV 수에 더하지 않는다. covered estimate와 tail-only upper는 통계 신뢰구간이 아니며 native timing/물리 BER/모델 품질 주장은 없다.

**기존 gem5 L4/8/12 본 구성12개+대조6개 전부 PASS.** 새 완료는 L12P0(ROI644.9991493625s)와 cancellation/tail 각3개다. 이전15개를 재검증하고 신규7개를 보존해 본 구성16개+대조6개=22개를 구분했다. 원래 외부 manifest의RUNNING은 stale이며 실제 native stage receipt는PASS다. full A-to-F 연구 계약은OPEN이다. **L1/2 CHECK_ONLY/P0 네 process는11:49KST 실행 중**, CPU0..3에서 기존 continuation을 유지한다. 완료된L1/2 M0/M1은 재사용한다. 동결 실행source SHA·정답·ROI·native counter·DRAIN·게시bytes 검증PASS, 대형원본은서버보존이며새 simulation/MC0이다. 아래11월8일의RUNNING은당시snapshot이다.

## 2026-11-08 사용자 승인 — GitHub 새 두 요청 수행·완료 결과 게시

[전체 인덱스·상태·재현](../30_experiments/publication/2026-11-08_execution_update/README.md). main4147453의새요청을먼저pull했고localhandoff/로그정책source변경을보존했다. **EXP-20261108-01 L4비용/주소/의존성감사완료(PASS_SCOPED_PROJECTION)**: 최종audit_20261108T085456_717951Z,787명령/14literaltemplate/508checkpoint/5760정확control·독립검증·20outputSHA PASS. actual stage timing/physical mapping·실측speedup/구현가격은PARTIAL·UNIDENTIFIABLE이며새native/MC/producer0이다. [결과](../30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md).

**EXP-20261108-02_pim_secded_retry RUNNING**: tera8002별도루트`2026-11-08_pim_secded_retry_tera8002`,controller11304/start4614487570,main11307/start4614487586,39worker/CPU0..38고정·39예약이다. 기존48000actualOPT draw를고정해2,016,000paired replay/1008집계row를계획했다. firstdraw/legacy378셀·기존raw54셀·literal432checkpoint와full46파일SHA/24,576,000gold gate PASS,초기702/6000chunk·후속4253chunk관측. 전체완료/독립postrun감사는아직미완료이며자동추가sampling·retry/resume/scheduler변경은없다. 이실험의정책상한번재시도와실행기자동재시작을구분한다. [계약·실행·표본/비용분모·한계](../30_experiments/2026-11-08_pim_secded_retry/EXECUTION.md).

**완료gem515구성검증·게시자료정리:** 원래L4/8네모드+L12 M0/M1/CHECK와L1/2M0/M1네구성,207파일/7.15MiB의무손실bytes·정답·source/ELF·첫ROI·nativecount·DRAIN검증과독립review PASS다. [결과·CSV·원본](../30_experiments/publication/2026-11-08_gem5_completed_update/README.md). 원래L12P0와quietL1/2네process는계속실행중이며미완료값을채우지않았다. 로그정리64개/214.45GiB와quietdefault·검증·역사source사본,local재실행코드/시작증거도게시대상이다. 원래데이터·실패·baseline·livegem55개를보존하며PIMretry의같은번호와localgem5continuation의기존내부ID는fullslug/runnamespace로구분한다. 다른PROPOSEDaudit는실행하지않았다.

## 2026-11-08 사용자 승인 — L1/2 미완료 CHECK_ONLY/P0 네 구성 재실행

[선택 재실행·재현·상태](../30_experiments/2026-11-08_gem5_L1_L2_resume/README.md), [실제 시작 검증](../30_experiments/2026-11-08_gem5_L1_L2_resume/runs/run_20261108T172957_215935+0900/LAUNCH_VERIFICATION.json). **17:31KST RUNNING_FULL / L1 CHECK_ONLY·P0, L2 CHECK_ONLY·P0 실제4process 확인**, CPU0/1/2/3의서로다른physical core에각1개고정,CPU63예약이다. Controller2946316/start1988103898. 이전M0/M1완료네구성은그대로재사용하고source·실패·부분결과를덮어쓰지않는다. 디스크중단네구성은각각처음부터수동재실행하며자동retry/resume은없다.

동일guest/native ELF SHA·4096²synthetic W/x/R/gold·seed20261103·g4/DEC/MAT16/Q16을유지한다. 이전host12/native14의source/guest binding,직전quiet nativequalification,전체inputSHA·독립4096dot·기존완료result/ROI SHA를재검증했다. 새선택검증4개PASS,원래source포함59SHA동결,본실행의HugePage/RowOp로그옵션0·대형debug파일0을확인했다. 전체/stage시간·RAM/AS상한없음/BLAS1/free20GiB guard유지다. 기존L12P0 PID2912054/start1986416255도실행중이며변경없다.

새폴더`runs/run_20261108T172957_215935+0900/`에output만생성하며source/배열/ELF복제·rebuild0이다. 완료시이전baseline4+새CHECK/P0 4구성의CSV/요약을자동저장하고origin/receipt SHA를구분한다. 새MC0·오류삽입0·GitHub게시0·scheduler변경0이다. 아래08:20중단상태는원래run의기록이며이네구성은이번명시적승인으로재실행됐다.

## 2026-11-08 사용자 승인 — gem5 대형 디버그 로그 삭제·기본 출력 축소 완료

[정리·설정·검증·보존 source](../30_experiments/2026-11-08_gem5_log_cleanup/README.md), [최종 검증](../30_experiments/2026-11-08_gem5_log_cleanup/verification.json). **닫힌 미추적 native_debug.log64개/약214.45GiB 삭제**, 결과·ROI·lifecycle·command·stats264파일 SHA 일치, 배열·수치표본·source/config/실행파일/build cache보존. 여유공간약13→227GiB. 재생성가능bytecode166KB도정리했다. 현재L12 P0가쓰는열린로그와Git보존작은upstream로그는제외했다.

새실행은HugePage/RowOp상세로그가default OFF다. geometry control만actual mapping문장을1705bytes로남기고임시주소변환trace를삭제한다. unit9/native5 controls와physical bases16개검증PASS, simulator ELF·산술/데이터/오류모델변경0이다. native qualification을현재caller로재검증했고새L1/2 launcher는기록된logging-only source전환만허용한다. 과거source inventory는수정하지않고변경전driver/runner SHA사본을보존했다. 기존live L12P0(PID2912054)는중단/재시작/ptrace하지않아launch당시로그옵션을유지한다.

**실제본실험상태:** 기존L4/8/12는11/12완료/L12 P0실행중이며outercontroller2636389는종료·native child만남은상태다. L1/2는M0/M1네구성완료,CHECK_ONLY/P0네구성은11월8일08:20disk guard로중단/PARTIAL이다. 이번작업은로그정리와검증이며중단본실험재시작0·새MC0·GitHub게시0·scheduler변경0이다. 아래11월7일RUNNING8개및옛미완료snapshot은당시기록이다.

## 2026-11-07 사용자 요청 — gem5 L1/2 네 모드, 8코어 병렬 본 실험 시작

[실행·재현·변경 범위](../30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md), [시작 검증](../30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/runs/run_20261107T182534_844537+0900/LAUNCH_VERIFICATION.json). **18:33KST live 확인 RUNNING_FULL: L1/L2×M0/M1/CHECK_ONLY/P0 총8개 실제 gem5 프로세스**, CPU0/1/2/3/5/6/7/8에 하나씩 고정했다. 서로 다른physical core, logicalCPU63예약, BLAS1, 전체/stage시간·고정RAM/AS상한없음. 기존L4/8/12 controller2636389/start1952627375와 frozen50source·ELF·입력·출력·자원은보존했다.

새실험은기존4096²synthetic signedINT8 seed20261103 W/x/R/gold와동일한MAT16/g4/DEC·native ELF/config/Q16·controller MODEL을재사용한다. 실제OPT MC·BER실험이아니며본8구성오류삽입0/MC표본0이다. 기존source를수정하지않고 L1/2허용과1024/512개의pending descriptor를256개이하batch로분할하는wrapper만별도guest에추가했다. 각wave의모든MAT payload·ACK를유지한뒤부모를진행한다. capture buffer를늘리지않았다.

host12/native14 control과기존L4 native네모드의값·DAG·명령/이동/검사batch회귀검증PASS, 원래source포함56개SHA변경0/전체inputSHA·독립W@x확인이다. 첫준비run182332는status CLI가log파일을선택하는문제를발견해검증중수동중단했고본실험0개상태로보존했다. 수정후현재run182534에서검증부터통과했다. Controller2875304/start1979797661, 8nativePID/affinity/실행인자는시작receipt에저장했다. 완료시report/RESULTS.md·CSV·summary와DONE/FAILED를자동저장한다. 실행결과확률/지연완료를아직주장하지않으며GitHub신규게시·자동retry/resume·scheduler변경은없다.

## 2026-11-08 사용자 요청 — PIM SECDED DUE 1회 재시도 및 비용 평가

[EXP-20261108-02 실행기·설정·검증](../30_experiments/2026-11-08_pim_secded_retry/README.md). **READY_FOR_SERVER / SYNTHETIC_PASS / ACTUAL_OPT_NOT_STARTED.** 기존 SECDED 최초 시도를 재현하고 실패한 (출력 그룹, L항 구간)만 같은 물리 lane에서 한 번 다시 계산한다. H1 영구 고장은 유지하고 일시 오류는 독립적으로 다시 표본화한다. g13/29/61 각각 L64…4096의 7설정에서 무재시도와 1회 재시도를 비교한다.

GEMV당 최초·최종 DUE, SDC·통과 품질, 실패 구간·재발행 wave·재검사 횟수, 추가 B8 MAC update를 기록한다. 기존 확인 draw 48,000개를 동결 재사용하며, 과거 세 설정의 무재시도 결과는 기존 보고서와 대조한다. Synthetic 126개 최초 시도 비교와 1,008행 보고서 검증 PASS. native 명령 타이밍·재발행 단위는 OPEN이다.

## 2026-11-07 사용자 요청 — gem5 완료7구성 검증·분석·게시

[최신 완료분·비교 CSV·원본 증거·검증·재현](../30_experiments/publication/2026-11-07_gem5_completed_cases/README.md). **17:58KST 관측: gem54096²12구성 중7개 PASS**, L4 M0/M1/CHECK_ONLY/P0와 L8 M0/M1/CHECK_ONLY 완료. 이전 게시 이후4개가 추가됐다. L8 P0는 matching PID/start tick으로 **실행 중**이며 L12·추가 cancellation/tail은 미완료다. 원래 run/proc/source/config/표본/자원/scheduler는 변경하지 않았다.

정상 synthetic INT8 seed20261103 입력에서 CHECK_ONLY/M0는 L4 **2.667051배**, L8 **2.539813배**다. L4→L8 검사2,096,128→1,047,552회, matched M1 대비 정상 경로 증분66.478525→34.013322초다. 실제 OPT MC·오류 시 정정률과 분리하며 MAT선택·직렬DDR이동·capture/corrector MODEL 경계는 유지한다.7본+15smoke 출력·ROI·native카운터·최종DRAIN,동결source50개/ELF/입력SHA 및 독립 W@x/K@W와 게시298파일 검증PASS다. 전체완료가 아니며 새 simulation0, 야간PROPOSED감사 미실행이다. 아래11월6일 gem53구성/P0 L4 진행 기록은 당시 snapshot이다.

## 2026-11-06 사용자 “다 push” — 로컬 L1/2 최종 완료와 gem5 최신 기록 게시

[로컬 전체 게시 인덱스·최종 결과·검증](../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md). **로컬 DEC g4 L1/2 실제·난수44,000/44,000회·5,500/5,500job DONE**,11월6일08:16:17KST 종료. 실제10pair각L2,000회40,000+fresh난수각L2,000회4,000이며모집단분리·policy/L pairing을유지한다. 최종 vector132,000개를감사했고 게시시모든5,500job의audit/execution/config SHA·raw fingerprint가최종보고서와일치했다. report13outputSHA·source26개·게시386파일 검증PASS. 옛11월5일11,312회snapshot은역사기록이며이최종결과가우선한다.

gem5는PID/start tick live 확인상**실행중**이다. native smoke15case와full-size L4 M0/M1/CHECK_ONLY_HEALTHY3case는exit0/golden PASS이며L4 P0_FULL 진행중이다. command/config·result/ROI/lifecycle/stats·관측시점JSON을게시하고원본실행은보존했다. 전체완료가아니다. 기존timing MODEL I/O호환수정에서Git누락source5개도원래before/after receiptSHA와일치하는bytes로보완했다. 모두저장증거의게시이며새MC/build/재실행/scheduler변경0회다. 새야간요청은PROPOSED로유지한다.

## 2026-11-06 사용자 요청 — PIM H0/H1 완료 결과 게시

사용자의 “결과 push” 요청으로 원격4커밋을 먼저 pull하고 로컬 결과 인계를 보존·병합했다. [게시 결과·CSV·그림·검증·재현 자료](../30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE/README.md), [실행 코드](../30_experiments/2026-11-05_pim_h0_h1_peff_mc/README.md). DONE 384+6,000job의 보고서와 seed/job 계획, p0 controls, 원시 결과 SHA inventory를 약61MiB로 정리했다. 게시177개파일의 bytes/원본SHA·동결source15개·보고서SHA·완료분모·coverage·전체6,384job inventory를 검증해PASS다. 원시 MC/WXY/cache/build는tera:8002에 보존한다. 새MC·재시도·scheduler변경0회이며, 새11월6일 요청은PROPOSED로 그대로 유지한다. 이번 명시적 게시 승인만 적용하며 D35를 변경하지 않는다.

## 2026-11-05 21:02 사후 검증 완료 — PIM H0/H1 실제 W/X Monte Carlo DONE

**EXP-20261105-02 DONE_FUNCTIONAL_MC.** [완료 분석·정확한 분모](../30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md). tera:8002에서20:58:15KST에 종료했고21:02 사후 검증 PASS다. Discovery384/384job·129,024설정 outcome, g61/L4096·g13/L512·g29/L512 heldout 확인6,000/6,000job·288,000설정 outcome 완료. 각 nonzeroF/family128/2,000회이며 F0control과H/L/p pairing을 구분한다. 실제 paired base draw는3,072+48,000개다. 최종 M0/M1/M2 vector1,251,072개 독립 감사와 모든6,384job chunk/binding 및 phase별11개 report SHA 검증을 통과했다. source15개와 binary는 동결 hash와 일치하며 입력 원본 hash도 최종 확인했다.

연결 폴더 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/`, `latest_run/`과 `./status.sh`로 확인한다. 결과·그림·CI/tail·module/role/F·normal work는 phase/report에 저장했다.39worker/논리CPU1개예약/시간·고정RAM상한없이 수행했고 native latency·PDKarea·모델PPL은 OPEN이다. 원본·기존PuD·scheduler 보존, 새GitHub게시는 미수행이다. 아래20:50 RUNNING은 당시 기록이며 이 완료 상태가 우선한다.

## 2026-11-05 20:50 KST — PIM H0/H1 실제 W/X Monte Carlo를 tera:8002에서 실행

사용자가 EXP-20261105-02의 구현·실행을 명시적으로 요청했다. [실제 실행기·재현·표본화·검증](../30_experiments/2026-11-05_pim_h0_h1_peff_mc/README.md)을 구성하고 독립 원격 작업 폴더를 만들었다. 컨트롤 서버의 연결 폴더는 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/`이며 `server/`가 동일 이름의 tera8002 폴더를 SSHFS로 연결한다. `./status.sh`로 상태를 읽는다. 기존 PuD 실행·원본·야간 focus와 scheduler는 변경하지 않았다.

**RUNNING_FUNCTIONAL_MC.** run=`campaign_20261105T204411_259231+0900`, 원격 `checkout/30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/` 아래. 실제 W/X6모듈×1000decode/32prompt를8 discovery·24 confirmation prompt로 고정하고 원본 SHA와24,576,000개 INT64 gold를 재검증했다. 독립 decoder3,201건/상태28,992단계/H3 minors47,184개, 새 full-g tail p0 H1 40,320건+H0 126건, literal/sparse144case의74,173 raw·committed tuple, synthetic12구성/144outcome 및 reporter controls 모두 PASS다.

39one-thread worker/논리CPU39예약/BLAS1, 전체·stage 시간 및 고정 RAM·AS 상한없음이다. source/config/binary/input/split을 동결했다. Discovery **129,024/129,024설정 outcome DONE**(nonzeroF112,896+별도F0control16,128; H0/H/L/p의 중복을 독립 표본으로 합치지 않음). 사전 규칙으로 `(g,L)=(61,4096),(13,512),(29,512)`를 동결한 뒤 confirmation을 시작했다. 확인은 pair·nonzeroF·H family당 fresh2000회이며 최대288,000설정 outcome에F0control36,000이 포함된다. 전체 완료는 원격 manifest/completion이 기준이다. 결과 CSV·그림·CI/tail·모듈/역할/F·coverage는 phase/report에 자동 저장된다. native LP6/HBM latency·PDKarea·모델PPL은 OPEN이다.

아래19:24 게시 snapshot과 원래 PIM 요청의 NOT_STARTED는 당시 기록이다. 원래 요청/config/K는 보존하고 이번 실행 승인은 별도 run config에 기록했다. 이번 사용자는 실행을 요청했으며 GitHub 게시 사전 승인 정책 D35는 유지한다.

## 2026-11-05 19:24 KST — 완료 MC 게시와 진행 중 실험 보존

사용자가 현재까지의 코드·결과 push를 명시적으로 요청했다. 원격 main 7개 커밋을 먼저 반영하고 [게시 자료·상태·재현·검증](../30_experiments/publication/2026-11-05_execution_update/README.md)을 정리했다. **실제 OPT decode DEC g4 L4/8/12는60,000/60,000 DONE**, 난수 DEC g2/4/8×L1/2/4/8는24,000 DONE, 난수 SEC g2/4×L1/2는8,000 DONE이며 각 최종 검증 receipt를 보존했다. 실제/난수 비교·평균 L2·NMSE와 per-trial metrics를 함께 게시한다. 이 완료 상태가 아래 과거의 미시작/실행 중 설명을 대체한다.

후속 [DEC g4 L1/2 실제·난수](../30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md)는 **RUNNING**, 게시 snapshot은11,312/44,000회다(실제 동일10쌍40,000+새 난수4,000 예정).63 one-thread worker/CPU1개예약/시간·RAM 상한없음이며 source/config/seed를 동결했다. gem5-CIMD 재실행은 native controls·15-case smoke DONE, **native_full RUNNING**으로 전체 완료가 아니다. 현재 상태는 서버 원본 manifest를 확인한다.

이번 게시에서 새 실험·재시도·프로세스 재시작·스케줄 변경·raw 삭제는0이다. 수십 GB 원시 벡터/debug/ELF는 서버에 보존하고, 약74MiB의 요약·검증 자료와 원본 경로/SHA 및 실행 코드를 정리했다. 아래 PIM H0/H1 등 새 요청은 NOT_STARTED/PROPOSED 상태를 유지하며 이번 push 요청이 새 실행 승인을 뜻하지 않는다. D35 사전 게시 승인 정책은 유지되며 이번 게시만 현재 명시적 요청으로 승인됐다.

## 2026-11-05 최신 — PIM H0/H1 낮은 p_eff와 실제 W/X 실험 요청

**EXP-20261105-02 / USER_REQUESTED_VSC_HANDOFF / NOT_STARTED.** [요청](../30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md) · [VSC 지시](../30_experiments/2026-11-05_pim_h0_h1_peff_request/VSC_TASK.md) · [설정](../30_experiments/2026-11-05_pim_h0_h1_peff_request/config.json).

사용자 수정: p_eff=1e-12/1e-11/1e-10/1e-9(원문10^12는10^-12로해석), L≤32 제외, 작은 부적격g 제외, 기존 실제 W/X 사용. 구체 실행안은 g13/29/61 × L64/128/256/512/1024/2048/4096 × H0/H1이며168nominal/504고장mode family다. p0는별도gate다. 작은g자체가hard정정불가인것은아니며 실제gate는q≤1/H3/폭/소유권·상태다.

기존 실제OPT decode6projection/각1000input을재사용하고 새실제input gate→conditional-F discovery→후보동결→heldout확인으로진행한다. soft 원인분해·PuD·g29mixed·고p stress를추가하지않는다. 정적계획검증만수행했고 새faultMC/GPU/native/server는0회다.

**최신 게시 정책 D35:** 앞으로 GitHub 기록은 먼저 사용자 승인을 받는다. D33의 큰 논의 자동 게시 권한은 철회됐다. 이번 요청은 사용자가 명시적으로 업로드를 지시한 범위에 한정하며 자동 게시 권한을 복원하지 않는다. 기존 PuD 실행·스케줄·과거 결과는 보존한다.

## 2026-11-05 후속 검토 PIM MAC와 cell 및 PuD 오류 확률

[문헌과 제안 sweep](../30_experiments/2026-11-05_pim_error_probability_sweep/README.md), [명시적 단위·설정](../30_experiments/2026-11-05_pim_error_probability_sweep/PROPOSED_SWEEP.json). 사용자는 향후 작은 cell/PuD soft 오류를 포함할 의도를 밝혔다(D34). 영구 lane 조건부 평가와 ACC32 각 bit의 active update당 b, W/R snapshot rho, MAJ3 결과당 p를 분리한다. 문헌의 숫자는 해당 단위의 sensitivity prior이며 실제 LP6/HBM rate 확정값이 아니다.

제안 ACC grid는0,1e-12…1e-6(핵심0/1e-9/1e-8/1e-7),cell0,1e-12…1e-8과reference1.4e-8,낮은PuD0,1e-10…1e-6이다. 기존1.7e-6/2.6e-6와Base9.2e-5의출처·proxy표기를유지한다. hard1+다른soft1은SECDED DUE이며짧은L이전체충돌을항상줄이지않는다. 정확성·품질·yield와정상검사/finitequeue비용을함께본다.

결정적노출계산과기존case재집계는완료했지만새faultMC/native/GPU실행은0회다. grid는PROPOSED이며사용자최종수치선택·새실행승인·scheduler변경이아니다. 기존PuD작업·승인·야간focus는보존한다.

## 2026-11-05 이전 PIM SECDED 게시 기록 — 지속 자동 게시 부분은 D35로 철회

[현재 논의](active/2026-11-05_pim_secded_study_and_publication.md) · [설계](../20_design/PIM_SECDED.md) · [보고서·코드·검증](../30_experiments/2026-11-04_pim_secded_study/README.md) · [VSC 상세 인계](../30_experiments/2026-11-04_pim_secded_study/VSC_TASK.md).

사용자는 bank당 MAC1개·4output lane 가정에서 최소 한 영구 lane을 그룹 SECDED로 정정할 g/L/계수·회로를 검토하도록 요청했다. LP6/HBM은미정이다. 분석의 g13/g29 primary·wideL4096·segment정책은PROPOSED이며 최종채택이아니다. q≤1과exactinteger조건에서 synthetic4K²의1920고유조건(1880오염+40padding)전부복원, H3/폭/분해/정적매핑 및genericRTL4구성/88fixture를완료했다. base128기능MODEL과balanced256scalar검증을구분하며 native/실모델PIMfault/PDK성능은미실행이다. 원본보고서·ZIP·전체source/log/receipt/SHA를보존했다.

다음은g29 balanced/mixed전체4K gate, 이미수집한실제OPT decode operand재사용, platformISA/동시성확인과finitequeue·corrector/full-drain비용비교다. 상세지시는실행인계이며이번저장으로새run/QUEUE승인/scheduler변경을시작하지않는다. 아래진행중PuD gem5·기존실험상태와야간focus는보존한다.

**역사적 D33은 최신 D35로 철회됨:** 앞으로 기록 전에 사용자 승인을 받는다. 당시 PIM 자료의 실제 게시/검증 기록은 보존하며 새 요청은 위 EXP-20261105-02를 따른다.

## 2026-11-04 사용자 확정 — PuD ABFT GEMV 기준 구조

사용자가 현재 구조를 재확인하고 GitHub 저장을 요청했다. **4096² signed INT8 GEMV, DEC g=4와 L=4·8·12, MIMDRAM 기반 완성곱·전체 트리 reduction, DATA/CHECK의 MAT 분할 병렬 연산, 출력 묶음별 순차 처리**를 기본 연구·평가 기준으로 기록한다. [전체 확정 기록](active/2026-11-04_pud_gemv_baseline_confirmed.md).

L은 첫 검사까지 합치는 완성곱 항 수이며 이후 모든 상위 병합/root도 검사한다. R=KW는 정상 호스트 전처리, 검사·정정은 별도 공유 회로에서 수행하고 MAT feedback commit 뒤 부모가 진행한다. T=0/no retry/전체 raw DUE 정책을 유지한다. MAT16·출력16·256항 타일과 L12의120/240 매핑, 자원 개수·검사기 위치는 구체적인 구현안 또는 후속 검증 파라미터다. 병렬 배치를 단일 명령·동일 cycle 완료나 무경합으로 해석하지 않는다.

이는 설계·평가 기준의 저장이며 새 실행·설정 변경을 시작하지 않는다. **아래 진행 중인 gem5 재검증·full 실행의 상태와 source/config/표본은 그대로 보존**하며 실제 완료 여부는 해당 manifest/receipt를 따른다.

## 2026-11-04 실제 모델 W/X 수집 완료 — decode 단일 토큰 GEMV

사용자 요청으로 전용 GPU 컨테이너에서 공개 SmoothQuant W8A8 OPT-6.7B의 실제 decode operand를 확보했다. **COMPLETE_REAL_W8A8_DECODE / full INT64 검증 두 차례 PASS.** 블록0/15/31의 q_proj/out_proj 여섯 W[4096,4096]에 각각 X[1000,4096] INT8, Y_ref INT64를 저장했다. WikiText-2 raw test의32개 prompt로 prefill cache를 만들고, 실제 greedy 생성 token을 한 개씩 입력한1000decode step이다. 실제 projection hook은[1,1,4096], canonical32-layer KV는 매번+1이며 prefill/warmup은 제외했다.

[실행·재현 방법](../30_experiments/real_int8_wx_capture/DECODE_README.md) · [분석](../30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md) · [검증 메타데이터·NPY 복원](../30_experiments/real_int8_wx_capture/evidence/README.md). 완료 run은 `capture_decode_full_20261104T105323_489142Z`이며, 원본은 GPU 서버 `tera.skku.edu:1394`의 `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/data/`에 있다. 로컬 관리 폴더의 `server/`로 연결한다. 모델 cache·원본 배열은 서버에 보존하고 코드·설정·검증 기록·분석은 사용자 게시 요청에 따라 저장한다.

모든24,576,000 raw integer outputs를 검증했고, 별도 audit에서45file records/18arrays/6000hook rows와48fresh scalar dots를 확인했다. 선택한4decode 단계×6모듈의98,304INT8값은 full-prefix reference와 일치했다. 구형 decoder의 pad16 wrapper는 runtime adapter로 우회하고, attention 임시 alignment만0으로 확장했다. 공식 source/Linear/weight는 변경하지 않았다. 실제 decode 수집이며 기존 prefill 결과도 보존한다. 이 데이터로 새 ABFT/MC/gem5 실험이나 정확도/성능 평가는 아직 수행하지 않았다. 기존 진행 중 gem5 실행은 변경하지 않는다.

## 2026-11-04 이벤트 관리 수정 및 승인된 재실행

사용자가카운터/lifecycle전체수정·실제재검증·본실험재실행을승인했다. 수정commit0123611,patch ae11577aa1e59d63c1c812a63a78485f14544313d9b90c140b51a8d965cb2e81. [재검증](../30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md),[시작receipt](../30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json).

새run `run_20261104T145712_042855+0900`,PID2636389는14:57KST시작해nativevalidate를15:02:58에PASS했다. 실제이동8case/peak1986,checkpoint512offers/peak87268·4outcomes각128,Q16 peak3<=16,ACKsnapshot5개항목전부0을확인했다. Source compile/hostledger74501events+7negative/driver5/launcher4 controls도PASS. 현재small15case검증후full4096²12case+대조6case를자동진행하는중이다. 현재상태는각runmanifest/receipt가권위다. 완료후사용자가수동호출한다.

기존실패결과/824MB ELF는SHA별외부cache에보존했다. source/build는공유하고고유output만생성한다. 기본gem51/build2/CPU1개예약,시간·고정RAM/AS상한없음. EXP-20261104-01은별도PROPOSED이며L12/arithmetic/data/codegraph조건을변경하지않았다. 아래원래실패분석은역사적결과다.

## 2026-11-04 사후 확인 — native 본 실험 미실행, 실패 원인 분석 게시

**Nov3 batch 종료, EXP-20261103-02 PARTIAL_OR_FAILED.** 종료2026-11-03 23:48:43KST,21분7.94초. 원래controller 종료와47source drift0·stage로그·두ELF SHA를 확인했다. [분석](../30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900/postrun_review_20261104/RESULT_ANALYSIS_KO.md), [재현 도구](../30_experiments/2026-11-04_mat16_run_review/README.md).

실제 gem5 빌드·upstream control·1024행 allocator16매핑·signed 연산372검사는PASS. LC31bit의read완료372개를bulk 예약하는동안8bit outstandingEvents가 overflow하는 결함을 정적으로 재현했으며 마지막558-burst native trace와 assertion이 일치한다. 정정 native control·smoke15·full/대조18case는 NOT_STARTED이며 throughput/latency 비교값이 없다. 원래run은 보존했고 이번 확인은분석·게시이며새native실험/MC/variant수정은 없다.

EXP-20261103-01 저장trace 감사는완료됐으나물리payload/destination·handshake 증거가부족해PARTIAL_RECONSTRUCTABILITY_GATE를유지한다. 새로pull한11b97a8의EXP-20261104-01 L12계약감사는PROPOSED이며자동수행하지않았다. 아래 RUNNING 및시작당시서술은역사적상태다.

## 2026-11-03 사용자 승인 실행 — trace audit 및 MAT16 native gem5

새 GitHub 지시를 pull한 뒤 [재현 가능한 batch](../30_experiments/2026-11-03_research_batch/README.md)를23:27KST에 시작했다. [시작 receipt](../30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json), batch PID2555210/native controller2555215. 초기 gem5 pristine 빌드는 외부cache에서2threads로 진행 중이며 native pipeline은 같은 build lock에서 기다린다. 완료를 기다리지 않고 사용자의 수동 후속 호출을 받는다.

- EXP-20261103-01: 저장 trace 감사 완료, PARTIAL_RECONSTRUCTABILITY_GATE. 실제 세 정책 timing에 필요한 물리 저장/handshake 기록이 없어 UNIDENTIFIABLE이며 새 producer/MC는0이다.
- EXP-20261103-02: RUNNING_NATIVE_BUILD. AP/AAP signed8×8 전수65536쌍, guest schedule96, DEC148+protocol11, movement37+negative5, source compile 및 독립 reference를 검증했다. 이는 실제 gem5 실행 완료 증거와 다르다. 빌드 뒤 실제 controls·smoke를 통과해야4096² L4/8/12 네 모드를 실행한다. MAT mask/직렬 DDR 이동/500MHz 정정 barrier MODEL과 미해결 saved-fault graph 호환성은 별도 표시한다.

CPU63예약/gem51/build2, 전체·단계시간 및 고정RAM/AS 상한없음. 기존 DEC/SEC source·완료결과를 변경하지 않는다. run마다 source/build 복제 없이 고유 output·config·명령·SHA·receipt를 저장한다. 구체 상태는 각 run manifest가 기준이다. 아래 이전 실행 상태는 역사적 기록이다.


## 2026-11-03 최신 인계 — MAT16 GEMV를 gem5-CIMD에서 실행하고 correction overhead 연결

사용자가 지금까지의 MAT16·4K² GEMV 논의 및 VSC용 상세 구현·실행 지시를 main에 저장하도록 요청했다. [실험 안내](../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) · **[VSC 전체 지시](../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md)** · [논의 기록](active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md). **EXP-20261103-02: HANDOFF_READY / GEM5_NOT_STARTED.** 이번에는 공개 소스 감사와 정적 매핑/폭/DAG/검사 수 검증을 수행했으며 gem5 빌드·native GEMV·새 MC·새 합성·서버 실행은 시작하지 않았다.

기억하던 새 시뮬레이터는 `tud-ccc/gem5-CIMD`, stable pin `f430790813eaefdd092335f1a03c632cb6c53a85`다. allocator256/controller1024행 불일치, rowmult8의8비트 결과 truncation, CHECK10/11 및 부분합 폭, MAT/LC·GB 이동·행 생존·capture/feedback 확장이 필요하다. 이미 지원되는 기능으로 가정하지 않는다. 목표1024행 geometry는 allocator/hugepage/controller를 함께 검증하는 명시적 연구 변형이다.

평가군 g4/L4·L8·L12는 아래 사용자 결정을 유지한다. 잠정16MAT 배치는 출력16개씩/128항·MAT/256항타일16회이며 L12는120항·MAT/240항타일18회의 별도 DAG 제안이다. 첫 구현은 normal1/II1·alarm1·Q16 ordered ring과16MAT barrier. 실제 finite capture/feedback/backpressure를 이후 연동하고 원인별 MAT stall을 측정한다. 기존 DEC/SEC의 실행·표본·소스·자원 변경 기록과 scheduler는 보존한다. 현행 시간상한 없음 정책을 유지하며 무단 대규모 MC나128MAT 확장을 추가하지 않는다.

## 2026-11-03 사용자 확정 — DEC 기본 평가군 g4/L4·L8·L12

앞으로 DEC의 기본 평가군은 **g=4, L∈{4,8,12}**다. 사용자 요청으로 [기타 공간의 결정 기록](../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md)에 저장했다. 세 설정을 품질 확률·추가 GEMV 지연·검사/정정 동작 수·회로 비용으로 비교한다. 이는 평가군 확정이며 99% 품질 입증이나 유일한 최종 config 선택이 아니다.

기존 pilot의 g4/L4는 세 기준16/16, g4/L8은1%15/16·2/3%16/16이다. **L12 구현·검증·측정 결과는 OPEN**이며, 12항 내부 DAG·상위 병합·마지막 짧은 구간을 실행 전에 명시한다. 비중첩12항 구간이면4096=341×12+4다. L12를8/16으로 대체하거나 기존 결과를 전이하지 않는다.

이 기록은 새 실험 실행을 시작하지 않고, 아래 이미 실행/동결된 DEC·SEC campaign과 scheduler를 변경하지 않는다. 기존 DEC fixed2000의 L1/2/4/8 범위와 L12 신규 설정을 구분한다.

## 2026-11-02 최신 사용자 지시 — DEC 다음에 작은 SEC fixed2000 실행

사용자가 SEC도 더 낮은 g/L에서 구성하고 현재 DEC 다음에 연결해 실행하도록 명시적으로 승인했다. **EXP-20261102-03: g2/4 × L1/2,4셀 각 fresh fixed2000,총8000 확인 표본**을 사전고정한다. 현재 qualified 엔진은 g1을 지원하지 않으며 g2/L1이 최소다. 과거 SECg4/L1은1% cut1939/2000,g4/L2는ref123/128이어서 작은 범위와 reference를 함께 고정했으며 단조 개선을 가정하지 않는다.

[실행/재현 안내](../30_experiments/2026-11-02_sec_small_group_confirmation/README.md). 현재 DEC 전체12셀의 품질·독립감사·MODEL·RTL·요약 및 controller 종료를 확인한 뒤 SEC를 시작한다. 공유 lock으로 DEC/SEC full-run 중복을 막는다. 최대63worker/CPU1개예약/RAM·AS·시간상한없음,기존T0/p1.7e-6/full-PuM/raw whole-tuple/no retry/M0·M1·P0 유지. 새로운 SEC namespace이며 DEC나 이전SEC 표본과 합치지 않는다. 소스와 native/table은 기존검증본을 재사용하고 진행 중인DEC 파일은 수정하지 않았다.

후속 대기 기록은 `30_experiments/runs/EXP-20261102-03_sec_small_group_confirmation/queue_20261102T220029_407651+0900/`의 frozen_request/queue_state이며,예정 출력은 같은 상위폴더의 `campaign_after_dec_20261102T220029_407651+0900/`다. 대기 프로세스는 nohup+Linux pidfd 종료 알림을 사용해 대화를 열어둘 필요가 없고 반복 연구 scheduler는 만들지 않는다. DEC가 정상 완료되면 SEC가 시작되며 실패/무결성 불일치는 queue 상태에 남긴다.

준비 검증은 SEC 기능/표본/CI/trace/MODEL/RTL/queue gate7개+종료알림/취소정리2개 PASS,실제 공유lock 차단 확인 PASS,드라이버독립18230 decoder controls/18 event-on-off/45 M0 panels PASS다. **SEC 본 MC는 아직0회**이며 DEC 이후에 시작한다. 준비 검증은 별도 validation-only run으로 보존한다. 실제 전체 결과는 completion receipt 확인 후 정리/게시한다.

## 2026-11-02 기술문서 개정과 여러 그룹 병렬 검사 정정 분석

사용자 요청으로 [Word 기술문서](../기타/PIEC_Design_Verification_20261102.docx)와 [읽기용 Markdown](../기타/PIEC_Design_Verification_20261102.md)을 `기타/`에 게시했다. 정상 검사와 alarm 수요, 현재 II1/공유 core1/Q16 ordered ring, 다중 그룹 동시 처리·HOL·노드별 ready·원자적 feedback 및 처리율 조건을 구분했다. 기존 DEC g4/g8 benchmark 각1회의 카운터에서 작은 g의 검사 수 증가가 정정 core 합산 점유 증가와 같지 않음을 확인했다. 세부 증거 범위는 [문서 안내](../기타/README.md)를 따른다.

다중 검사 lane과 alarm engine 1/2/4개는 후속 trace 비교 제안이며 새 복제 RTL 합성·MC·성능 재생을 실행한 결과가 아니다. 이 문서 게시는 아래 실행 중인 별도 실험의 설정·프로세스·결과와 scheduler를 변경하지 않는다. 특정 병렬도나 config를 최종 결정으로 승격하지 않았다.

## 2026-11-02 최신 자원 변경 — 63 workers / RAM 상한 해제 / 완료 표본 유지

사용자가 실행 중인 EXP-20261102-02를63 workers로 늘리고 RAM 제한을 해제하며 완료분을 제외하고 이어가도록 요청했다. 기존 controller PID2318637/start_tick1936053149는 새 배정만 멈추도록 SIGSTOP했고,그 시점 confirmation1152개와 benchmark1개가 완료됐다. 이미 진행 중인16chunk는 끝까지 계산하게 두며 원본·namespace·seed·고정n2000을 보존한다.

[자원 변경 런처](../30_experiments/2026-11-02_dec_resource_resume/README.md)의 nohup transition manager PID2331568/start_tick은 현재 run의 `resource_changes/20261102_63_workers_unlimited_RAM/transition_manager.json`에 기록됐다. 기존16chunk 종료 후 기존 controller를 정상 정리하고 같은 run에서 미완료 ID만 최대63개 one-thread worker/CPU1개예약으로 이어간다. aggregate RAM/개별 AS/audit·RTL phase RAM 상한 및 시간 상한을 두지 않는다. MODEL 재생은 고정16GiB 예산을 제거하고 가용 물리 메모리로 병렬 수를 정하며 감사 프로세스4개는 유지한다. 디스크 보호도 유지한다.

107개 기존 source 해시 불변,재개 경로 검증5개 PASS. 새 adapter 소스와 자원 변경 이력은 같은 run의 resource_changes에 별도 해시로 남긴다. `drained.json`은 기존 작업 마무리,`continuation.json`은63-worker 시작 증거이며 `transition_failure.json`이 있으면 실패를 확인한다. 이전 전체 수동 실행 대기·16worker/RAM16GiB 문구는 역사적 상태다. 사용자 요청대로 대화가 끝나도 background 전환/실험은 계속하며,후속 수동 요청 때 실제 completion과 결과를 확인·정리·push한다.

## 2026-11-02 최신 실행 지시 — 작은 DEC 전체 실행 및 완료 후 게시

**사용자 후속 지시: 실행을 유지하고 대화/상시 대기는 종료한다.** 마지막 확인에서 PID2318637/start_tick1936053149가 살아 있고 DEC_g2_L1 confirmation이 실행 중이다. 사용자가 나중에 수동으로 요청하면 completion/manifest와 결과를 확인하고 검증·분석·commit/push를 이어간다. 에이전트의 자동 후속 호출이나 스케줄은 만들지 않는다. source 기록용 로컬commit569a4c2는 아직push하지 않았으며,현재 CURRENT/QUEUE의 진행 기록 변경도 결과 게시 때 함께 정리한다.

**RUNNING, 2026-11-02 16:54:49 KST 시작.** [현재 run](../30_experiments/runs/EXP-20261102-02_dec_small_group_confirmation/campaign_20261102T165449_993381+0900/manifest.json), controller PID2318637/start_tick1936053149,16workers/CPU0–15/RAM16GiB/시간상한없음. 독립 기능·4K healthy gate 후 고정12셀×2000,각셀 감사·MODEL,공유RTL 및 최종 요약을 수행한다. 종료 상태 확인·분석·게시까지 에이전트가 계속 수행한다.

사용자가 에이전트의 직접 실행·완료 후 정리/push를 명시적으로 승인했다. EXP-20261102-02 g2/4/8 × L1/2/4/8 각 fresh2000의 기존 고정 계획을 그대로 실행한다. 전체/stage 시간 상한 없음, 기존 CPU/RAM/디스크 보호 유지. 이 지시는 아래 수동 실행 대기 상태를 대체한다. 실제 run 경로와 완료/부분/실패 상태는 실행 후 이 절에 기록한다. 새 연구 범위나 다른 제안은 포함하지 않는다.

## 2026-11-02 사용자 지시 — 실행 시간 상한 폐지, 작은 DEC fixed2000 수동 실행 준비

**앞으로 1회 최대 실행 시간 및 stage 시간 상한 없음.** 기존6h는 GPT 고유 제한이 아니라 이전 제안/config/runner 정책이었다. 시간 예상으로 승인된 구성을 제외하거나 sampling/audit/replay/synthesis를 중단하지 않는다. CPU/RAM/디스크 보호는 유지한다. 이 사용자 지시가 아래 역사적6h/admission 문구보다 우선한다. 완료된 원래 소스/config/raw와 bounded 결과는 수정하지 않는다.

**EXP-20261102-02: IMPLEMENTED_FOR_MANUAL_LAUNCH, 본 실험 미실행.** [실행 안내](../30_experiments/2026-11-02_dec_small_group_confirmation/README.md). DEC g2/4/8 × L1/2/4/8,12셀 각 fresh fixed2000,4K² INT8/p1.7e-6/T0/no retry/raw whole-tuple fallback, M0/M1/P0. 이전 검증된 native 소스/행렬을 재사용하고 각 셀의 vectors/CI/event envelope 및 사전고정 benchmark0 full-state 감사,2000-ID MODEL replay를 수행한다. g2/4/8 shared/pipeline generic RTL은 정확 호환성 검증 재사용 또는 신규 합성하며 물리/native 측정과 구분한다. 최대16개 single-thread worker/논리CPU2개예약/aggregate RAM16GiB,셀별출력20GiB/전체240GiB/free20GiB유지. 예상출력은 historical n1 기준 약40–60GiB로 확정치가 아니다. 소스 복제 없이 output만 저장한다.

사용자는 준비 후 직접 `./run`을 시작하고 완료 후 정리/push를 요청하는 흐름을 제시했다. 이번 변경은 코드·실행 준비·경량 검증만 수행하며24,000회 본 MC는 시작하지 않는다. 자동 재개/스케줄 변경 없음. EXP-20261102-01 g8 기존증거 read-only ledger 제안은 별개이며 승인/수행으로 간주하지 않는다.

## 2026-11-01 최신 사용자 지시 — CS-1 단일 p, DEC 및 g/L 확장

**최신 실행 상태: PARTIAL_WITH_PRESERVED_RESULTS, 독립 감사 PASS.** EXP-20261101-01 단일batch의5869회/17607출력과fresh2000×2(SECg4/L1,DECg64/L1)가완료됐다. SEC의99%목표는1/2%배제·3%미해결,DEC는1/2/3%모두배제다. TECg8/L8은ref128/128allcuts지만heldout미배정이며99%인증이아니다. DEC64MODEL8000records,새DEC g4/g8회로4종실합성+기존SEC/TEC6종해시검증재사용. DEC64root51bit에맞는RTL/area는없고generic40bit면적을전이하지않았다. 원래TIME_CAP을보존한동일frozen검증/같은3deep표본사후감사PASS(05:17KST/1014.78s),8150입력/95source불변. 원래6hdeadline이내,newMC/restart/extension0. [분석](../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) · [요약](../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) · [TEC8/L8 fixed2000·작은DEC128 후속제안, 미실행](../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md). 아래기존인계는역사적등록이다.

**신규 주 실험은 p=1.7e-6만 사용한다.** PuDGhost Fig21 CS-1 graph-IID proxy이며 물리 MIMDRAM p가 아니다. 기존 두-p 실험 결과는 역사적 증거로 유지한다. 이 절이 아래의 이전 두-p 신규 배정 요청보다 우선한다.

[EXP-20261101-01 README](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md) · [VSC 인계](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md) · [config](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) · [전체234셀](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/search_catalogue.csv).

SEC/DEC/TEC 비교, g2/4/8/16/32/64와 L1..4096의2의 거듭제곱 후보. g4/L2와 g8/L1,L2를 각 code의 우선 비교로 유지한다. 기존 supported SEC/작은TEC117셀은 재검증, DEC78셀은 통합 검증 필요, 큰TEC39셀은 UNAVAILABLE_DECODER다.93개 coarse 요청을 세 강도 순환 순서로 작성했다. **계획/정확 행렬 구조 검증만 완료, 새 MC0회, DEC producer/RTL 통합 및 서버 실행 전.** VSC 시작 시 사용자가 추가한 DEC commit을 pull/reconcile하고 matrix hash별 variant를 보존한다.

완성곱·전체 reduction은 PUM 내부, 첫 L항 이후 upper merge/root도 검사, 비트별 검증 없음, T0/no retry/raw whole-tuple DUE 유지. 비용은 추가 latency/correction count/circuit size 우선. 탐색n16→새n128→독립fixedn2000; per-cell/epsilon95% 하한≥99%로 판정. 시간/메모리 admission 및 bounded streaming으로 이전 event MemoryError 재발을 막고 품질 결과를 먼저 원자적으로 보존한다. 단일 수동 실행6h/worker16/RAM16GiB/출력20GiB, 자동 실행·재개·scheduler 변경 없음.

## 2026-11-01 — fully-PUM quality/MODEL latency/generic RTL results

**2026-11-01 final execution status:** EXP31-03 is PARTIAL_WITH_PRESERVED_RESULTS with independent saved-evidence audit PASS. Completed1,325 discovery attempts/3,975 outputs; timing-screen MemoryError stopped the original controller before fresh n2000 admission. Stage0 is3/16. Raw-only deterministic postprocessing within the original6h deadline completed5,300 MODEL timing records and6/6 generic RTL variants; no restart/new MC/budget extension. [Research analysis](../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md), [machine summary](../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json), [proposed continuation, not launched](../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md). No99% quality, native MIMDRAM timing, achieved MHz or PDK-area claim. Code/config/raw provenance and source44-file EOF proof are preserved; later bounded-memory/metadata repairs are separately hashed.

**Latest user priority:** judge cost primarily by added GEMV latency, actual correction invocations and correction circuit size, rather than capture bytes. Complete products and reduction in PUM are the primary proposed vehicle; verification/correction stays in separate trusted logic. No final architecture/configuration is promoted to a confirmed user decision.

**2026-11-01 user-requested search expansion:** retain g4/L2 as a reference, and compare other g,L independently. SEC candidates g2/4/8/16/32/64; supported compact TEC g2/4/8; L1/2/4/8/16/32/64/128/256/512 for both. Larger-gTEC16/32/64 is conditional UNAVAILABLE_DECODER pending exact implementation gates. The new machine-readable search catalogue contains180 supported p-specific candidates and60 unavailable conditional cells;60 coarse pilot requests are selected. Producer caps are now64 pilot/12 refinement/8 heldout, while per-cell n16/64/2000 and the6h/16-worker/20GiB maximum remain unchanged. Actual allocation depends on runtime admission; report unrun cells rather than treating them as failures. This updates the proposed EXP31-03 plan only, not any result or completed EXP31-02 run.

[EXP-20261031-03 README](../30_experiments/2026-10-31_pum_tree_latency_area/README.md), [VSC implementation/execution handoff](../30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md), and [configuration](../30_experiments/2026-10-31_pum_tree_latency_area/config.json) specify one dedicated hierarchy quality campaign, finite-service latency replay and common-constraint RTL synthesis. **Historical registration: PROPOSED / HANDOFF_READY; superseded by the completed partial results above.** Analytical code-minor/count/width/bound preflight passed; this is not new MC, timing or synthesized area.

At inspected source snapshot029daa6c, EXP31-02 had completed pilot59x32 and refinement12x128 and entered five-SEC fixed2000 confirmation. Its hierarchy nominee and both TEC nominees were NOT_ADMITTED_BUDGET. Fully-PUM hierarchy SECg8/L4 at p2.6e-6 is recorded48/128 at the1% cut in refinement, distinct from the earlier external-final-merge4/4 discovery. No claim about all SEC points or its2/3% cuts follows from that one rate. Existing execution/frozen plans/budgets remain unchanged.

The new task reserves hierarchy SEC/TEC nomination capacity, preserves a canonical matched full-PUM no-check baseline, logs sparse actual alarm/repair events, models finite normal/alarm/feedback service, and includes queue/readiness/control area. It distinguishes verification calls, decoder actions, correct repairs and miscorrections. Native timing/physical CS calibration/real-model accuracy remain OPEN. No heavy run or scheduler is started by this publication.

## 2026-10-31 — 4K² SEC-first architecture frontier; external aggregation reopened

**Latest explicit user instruction:** examine MVDRAM and other prior approaches, temporarily relax the earlier requirement that every Wx reduction stay in PuD, and find low-cost SEC/TEC configurations at large g,L with at least99% probability of final relative L2 (root energy-NMSE) <=1/2/3%. Compare true M0; do not assume that CS-1/CS-2 must fail without ECC. The user explicitly requests GitHub publication of necessary long experiments.

Read [EXP-20261031-02 research/results](../30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md), [VSC task](../30_experiments/2026-10-31_architecture_sec_tec_frontier/VSC_TASK.md), and [config](../30_experiments/2026-10-31_architecture_sec_tec_frontier/config.json) first. This notice supersedes conflicting architecture/search preferences below; earlier completed evidence and unrelated approvals remain preserved.

**Historical discovery:** bounded4K² SEC discovery DONE:32 noisy attempts across8 cells,4 per cell, plus3p0; saved-vector, code/primitive and independent NumPy-gold audits PASS. At complete-Wx tree blocks plus healthy external block merge, SEC g8/L4 has4/4 at each1/2/3% cut for graph-IID p1.7e-6 and2.6e-6; M0 has0/4 at every cut. These are four paired fixtures, NOT99% certification. At9.2e-5 the three tested SEC cells all fail the numerical cuts. Keep negative outcomes.

**Screening correction:**9.2e-5 is Base random-MAJ post-screen, not CS-1. Fig20 MAJ circles approximate CS-1-01 1.1e-6 /CS-2-1 1.0e-6; Fig21 GEMV circles approximate CS-1 1.7e-6 /CS-2 2.6e-6. These are graph-derived geometric means and transferred IID proxies, not calibrated physical MIMDRAM error channels.

**Long execution DONE_BOUNDED at2026-11-01 01:18:01 KST.** [Korean analysis](../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md) · [audit PASS](../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json). Executed13,503 joint attempts /40,509 outputs:72+7 benchmarks,59x32 pilot,12SECx128 refinement and5SECx2000 heldout. All918 chunks completed; no infrastructure failures/partials/replays;42 frozen source hashes unchanged. Actual4h40m26s,16workers, within original6h/20GiB caps.

**Current measured conclusion:** low-p1.7e-6 WxSECg8/L2 supports99% final1/2/3%-quality pointwise (1994/1998/2000 successes of2000;1%95% lower99.4087%). High-p2.6e-6 WxSECg16/L4 supports3%;2%1983/2000 remains unresolved and1% is excluded. Both integer-MVSECg32/B128/L512 profiles and high-p prefixSECg16/L16 are0/2000 atall cuts. Every heldout P0 exact count is0: this is numerical-quality evidence. M0/M1 low-p Wx pass3%1592/2000, so baseline failure is epsilon-specific.

**Still OPEN:** the high-p SECg8/L2 1% candidate has128-trial exploration only, not heldout; TEC has32-trial pilot only, no128/2000; hierarchy lacks heldout; plane/population/secondary-p controls are n1. Both TEC nominees and hierarchy failed runtime admission under the unchanged budget. Large-gTEC16/32/64 is UNAVAILABLE. All five engines passed functional controls, but the32-trial noisy pilot covers four families. Preserve B versus L, R=KW versus R_h=Kbit_h(W), complete state feedback, full raw DUE fallback and the separate physical/native/model claims.

SEC is preferred; g/L maxima alone are not cost optima. Return per-epsilon confidence and nondominated compute/storage/capture/normal+alarm-service candidates. Physical calibration/native timing/RTL area/model accuracy remain OPEN. No scheduler is changed.

## 2026-10-30 — user-approved small-g / large-L DEC–TEC 1% quality frontier

**Latest user direction supersedes conflicting exact-only priorities below.** The user prefers smaller data groups g and longer checkpoints L, asks for DEC/TEC final-output error<=1% success boundaries (99%, with95%/90% useful), and explicitly requests a VSC execution handoff on GitHub. The follow-up requires no-correction results alongside corrected results. INT/T0, separate healthy corrector and no retry remain. Detected uncorrectable partials are now **returned raw** for this new campaign. Sum signed residuals within each final output before evaluating relative L2; do not cancel across outputs/runs.

**EXP-20261030-03: DONE_BOUNDED; full independent postrun audit PASS at2026-10-30 22:17:46 KST.** [Results/reproduction](../30_experiments/2026-10-30_dec_tec_quality_frontier/README.md) · [original VSC task](../30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md) · [saved analysis](../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md) · [audit receipt](../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json). Completed51,788 unique physical attempts and114,668 policy outputs: safety1,404, pilot3,584, reconciled48-profile refinement4,800 and fixed heldout42,000. The heldout set has12 protected producers plus9 deduplicated M0 companions,2,000 each. Four completed duplicate fragment replays add no new statistical samples. Frozen primary plans/cap failures are preserved; independent64-ID reconciliation completed all75 refinement jobs within the original budget.

The measured arms remain distinct: A executes complete signed WX products/fresh segments; B assembles products from captured bit contributions in healthy external arithmetic; C checks same-bitplane integer segments. M0 is genuinely unprotected/natural-width, M1 preserves each protected trace with correction disabled, P0 uses raw DUE fallback and P1 is a separately measured candidate guard. Named uniform/fullrange/g1/p9.2e-5 points C/256² DEC L2, C/256² TEC L1, B/256² TEC L4 and C/1024² TEC L4 confirm99% final relative-L2<=1% pointwise. C/256² TEC L8 confirms95/90%; A/256² DEC/TEC L1 does not meet the requested targets. M0/M1 heldout configurations each have0/2,000 numerical successes. This is not a universal L limit or intrinsic code ranking; TEC L2/L3 did not enter heldout allocation. Larger4096²/16384x4096/4096x16384 results are64-attempt exploration, not2,000-attempt confirmation. Native timing/area, physical IID calibration and real-model accuracy/PPL remain OPEN.

Only an exact postrun reporter duplicate-cost-key guard/pop was repaired after original sampling ended. Original source/end hashes,817793d blob, failure history and strict repair receipt remain intact; sampling core, decoder, seeds, final-output and CI arithmetic are unchanged. Combined-report/heatmap/archive entry points are documented in the campaign README. Preserve EXP30-01/02 and other approvals; no new experiment or scheduler decision follows from publication.

## 2026-10-30 — EXP30-01 retained TEC residual/return accounting completed

The user approved the next task with `응 수행해`. [Code and scope](../30_experiments/2026-10-30_residual_callback_accounting/README.md) and [saved analysis](../30_experiments/runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/RESULT_ANALYSIS.md):1,001 original fixed-F attempts were replayed with unchanged binary/source/input/seeds/sites, and all4,004 checkpoints matched an independent Fraction/RREF decoder. Existing signed M4/N16/g4/t3/r6/L4 fresh-reset segments were preserved; this is not the UINT8 cumulative live-prefix selection-table model.

Returned results were all exact in this subset. At f1..3 each100/100 returned; f4..10 returned98/97/89/82/76/64/55, with all remaining attempts DUE. Thus every proposed numeric budget gives conditional quality1 among returns, but return-and-quality falls with yield. Raw predecode errors can be large, and an explicit checker-only overload control still miscorrects; zero observed wrong acceptance is not a zero-SDC guarantee. The scoped reference service is4 calls/96 normal Cy terms/160 capture bytes per attempt, with measured alarm/repair counts. Actual native callbacks/ACK/queues/committed writeback/c0/c1 remain OPEN; no native build or new BER sampling occurred. Preserve the large-matrix EXP30-02 evidence below separately.

## 2026-10-30 — user-requested large-matrix bitwise reliability validation completed

[EXP-20261030-02 report and reproducible code](../30_experiments/2026-10-30_bitwise_reliability_validation/README.md) records the user's direct request to design and test partial-bit/per-bit protection above N64. Scoped software/model validation is DONE: 10,912 analytical settings; 280 synthetic numerical inputs; 1,136 actual MAJ-fault/decoder GEMVs; and 24 integrated adaptive-certificate attempts. Native hardware and model accuracy are OPEN. EXP-20261030-01 was subsequently approved and completed within its retained-case scope; see the current execution notice above.

The tested architecture isolates each input-bit contribution (L1 plus one-bit checkpoints), uses existing T0 moment QEC, and moves accumulation into the healthy external corrector. This is a material architecture candidate, not a validation of the older live PuD accumulator. Under IID MAJ p9.2e-5 and the explicit healthy-source/MOV/capture/external boundary, g2 uniform16 QEC gives P(return AND exact)>=99.953696% for both 16384x4096 and4096x16384; g4 uniform23 gives99.556844%. g8 gives99.909440% only with actual role-specific widths; uniform30 g8 does not certify the same99% target. Capture and external work are large; no native efficiency claim is made.

Fixed input LSB omission is rejected as a universal1% guarantee. Adaptive omission uses an observed protected prefix plus an exact residual bound and continues uncomputed planes if certification fails; general signed cases required all8bits. Positive/even controls safely skipped1bit, including fault-injected4096x16384. Mixed g8 low3TEC/high5QEC had1 DUE in4 trials and is not the default recommendation. All negative outcomes, confidence limits, seeds and code are preserved. This experiment does not change a scheduler or adopt an unreviewed final hardware design.

**Last checked:** 2026-10-29, Asia/Seoul. D27 baseline remains exact T=0 PuD with a **separate corrector**, selecting grouping/checkpoints for W[M,N]. D28 authorizes recording the latest output-quality/model-tolerance discussion and proposed implementation path.

## Latest discussion and proposed implementation path

Read [the quality-aware experiment/implementation plan](active/2026-10-29_pud_quality_aware_experiment_plan.md) together with the focused handoff. Keep exact success/DUE/wrong acceptance, and add final numeric-error distributions, model accuracy/PPL and yield. Cancellation inside an output is valid; signed averaging across outputs/runs is not the quality metric. T=0 stays fixed; output ε is separate.

**Staged sequence:** the first retained-case decoder residual/return slice (§8-A / EXP30-01) is now completed as recorded above; characterize per-operation model tolerance next only within separately authorized scope, then use the evidence to select g,L and, where justified, bit-checkpoint h or protected precision with full cost. Do not wait for all later GPU/native/RTL work before producing the existing parametric selection table.

GEMV E2=1%, accuracy drop 0.5%p and the wider sweep are candidate targets, not established safe values. Prior analytical tables are archived as discussion values pending original width/trace reproduction. Input truncation/MSB protection/split or skipped contributions remain proposals. Existing experiment statuses and approvals are unchanged; no new campaign was launched by this saving request.

## Read first: one primary question

**How should g and L depend on M,N, correction strength and separate-corrector cost at T=0?**

Read [the user-authorized focused handoff](active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md). M=data outputs, N=inner-product length, g=data outputs/group, L=completed terms/checkpoint. Preserve exact INT, no PIEC retry, faultable data/checks, and SEC/DEC/TEC/QEC t1..4 with the qualified r=2t baseline.

PuD performs GEMV/checksum accumulation. Separate logic checks and corrects the collected numeric partials. Healthy verifier/decoder is an explicit baseline assumption; capture, arithmetic, transfer, writeback, finite ports/buffers and service/queue delay are charged or parameterized. Existing OD-ECC is not assumed to supply this ABFT function.

**PuD-executed syndrome/decoder/correction is a later or occasional fallback idea. T>0 is deferred.** Internal-corrector optimization is not a required baseline axis. Bit checkpoints, Pascal/new codes, CRT and replicated cones do not replace the g,L question or become universal prerequisites. PIM61+3 and prior C2M comparisons remain separate existing work; this priority neither cancels their approvals nor makes them prerequisites.

## Next output and bounded workflow

Return a **M,N,t,g,L selection table** with checksum/accumulator widths, storage and MAJ/movement/check counts, declared whole-GEMV reliability metric, external-corrector cost and recommendation/rejection reasons. Add actual E2 tails, yield and model-quality columns when measured, otherwise OPEN; show conditional h/b candidates separately. Keep both exact and quality objectives visible. Explain sensitivity to matrix dimensions and corrector throughput/bandwidth. Use completed-term checkpoints first; distinguish storage tile size. Include last partial groups/windows.

Keep ideal probability of remaining within correction radius separate from actual exact accepted / DUE / wrong accepted results. Use 9.2e-5 only as the previously sourced, transferred MAJ reference with explicit assumptions and p sensitivity; no automatic MOV BER transfer. If no configuration reaches the target in the declared model, report that boundary instead of silently changing the code or inventing a hardware impossibility.

Reuse existing code/counts/receipts. Produce the computable analytical/parametric table with MODEL/OPEN labels where needed; do not require every new state-proof, native fault simulator or RTL project before giving a scoped comparison. Check normal arithmetic, valid numeric prefix and restoration enough for the claim made. End with at most one smallest next task that can change the selection.

Explore calculates the table; Stress tests decisive assumptions; Alternatives first varies g,L/placement/external resource sharing; Synthesis completes the selection rule. Broader ideas may be a short secondary note and must not displace the main deliverable.

## Current evidence and selected reads

- [RESEARCH_CONTEXT v0.17](../RESEARCH_CONTEXT.md), especially §0/D27, and the three files in [00_core](../00_core/).
- [Focused handoff](active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md).
- [October28 BER/source analysis](active/2026-10-28_pudghost_mimdram_c2m_ber.md) and [reproduction](../30_experiments/2026-10-28_pudghost_ber_analysis/README.md): analytical DONE, physical/native continuation not established.
- [October27 pilot execution](../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md): 17,234 jobs / 763,932 heterogeneous trial records published. PuM456,000; PIM307,460; throughput472. Job completion is not zero DUE/SDC or hardware validation.
- [October29 synthesis](nightly/2026-10-29_04_summary_wide_checks_bit_frontier_gate.md): reuse wide-check cost, completed-term and restoration findings as needed. Its BIT/CRT priorities are subordinate to D27, not adopted.
- [Queue](../30_experiments/QUEUE.md): read the new focus notice and relevant existing entries. EXP27-02 BLOCKED with completed proxy/functional subgates; native build capped and 4.473% cost disagreement unresolved. EXP27-03/04 PARTIAL completed, remaining approved work preserved. EXP28-02 analytical DONE; EXP28-01/29-01 remain PROPOSED and their full packages are not automatic dependencies.

Do not rescan unrelated archives or old proposal chains. Consult older completed evidence only for a named reusable result. Earlier detailed handoff and workflow history remain available in [the pre-focus CURRENT snapshot](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/8aa71ad86fb40fcf667ee291069956f682db95d9/10_workspace/CURRENT.md), original active notes, reports and git history.

## Authorization and scheduler boundary

The user explicitly asked to redirect the existing nightly research; this repository handoff records that direction. Existing scoped writing/publication rules in AGENT_WORKFLOW apply. No new heavy/native/GPU campaign is authorized by this note; no completed result or existing execution approval is reset. Historical FP, erasure, PuD retry, arbitrary selector/control-fault work stays out of this primary task.

The existing nightly workflow reads this file and AGENT_WORKFLOW. Saving these instructions does not prove that a future run has consumed them. No scheduler time, activation or replacement automation is changed by this handoff.
