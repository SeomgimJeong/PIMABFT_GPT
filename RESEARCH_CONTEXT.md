# RESEARCH_CONTEXT — PIEC

## 2026-12-06 — PuM ABFT 연구 시작

**사용자 결정.** 2026-12-06 (KST)을 기점으로 PIMtegrity 논문과 병행해 PuM ABFT를 새 연구로 시작한다. 기존 PuM 설계와 결과는 참고 근거로 활용한다. 보호 그룹당 DATA 출력 수 $g$와 검사 구간당 내적 항 수 $L$을 이어받고 PuM의 최종 구성을 새로 설계한다.

**평가 출발점.** [PIMtegrity 실험 저장소](https://github.com/SeomgimJeong/ISCA-27-PIMtegrity)의 Fig. 6 확률 sweep과 Table 3 오류 패턴, 최종 DATA 및 DUE 기반 판정을 활용한다. 첫 비교는 4K INT8 GEMV에서 $L=4096$, 전체 내적 후 그룹마다 검사·정정 1회, 재시도 0회로 잡는다. 최종 $g$·$L$과 PuM 코드·배치는 검증할 항목이다. 새 PuM 결과는 측정 전이다.

- [12월 6일 연구 방향과 평가 절차](10_workspace/active/2026-12-06_pum_abft_research_kickoff.md)
- 현재 LPDDR6-PIM 규격 참고본은 `tg426_9^20261007^1899.99^Advantest^LPDDR6_PIM_Standard_1.1.pdf`다. 아래 3월 초안 인용은 당시 연구 기록에 해당한다.

## 2026-11-15 최신 사용자 요구 — 59+5 전체 입력·scale 지원

**CONFIRMED:** 모든 signed INT8 입력과 UINT8 scale 값/허용된 block 조합에서 동작해야 한다.
한 INT32의 임의 손상 정정이 목표다. 불가피한 modulo 배수 예외는 명시적으로 남길 수 있으나 N-bit 보장으로 목표를 대체하지 않는다.
입력 크기·특정 scale·공약수/분리 구조·trace별 packing 성공에 의존하는 연구를 삭제하고 재도입하지 않는다.
L을 잘게 나누는 것을 주해법으로 삼지 않는다. 긴 L의 정상 산술도 모든 입력에서 처리해야 하며 아직 OPEN이다.

[요구사항](20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)가 이 주제의 과거 권고보다 우선한다. 이는 기존 PuM/다른 완료 실험의 변경이나 scheduler 변경이 아니다.
- **Last updated:** 2026-12-06 (Asia/Seoul; PuM ABFT 연구 시작 및 PIMtegrity 평가 기준 기록)
- **Version:** 0.24
- **Project:** PIEC — 약자의 풀네임은 아직 확인되지 않음
- **Purpose:** 다음 대화가 연구의 현재 상태를 이어받도록 하는 기준 문서
- **Workflow:** GitHub 연구 작업은 `AGENT_WORKFLOW.md`를 따른다. ChatGPT 프로젝트에 업로드한 사본은 사용자가 수동 교체하며, GitHub 갱신과 자동 동기화되는 것으로 간주하지 않는다.
- **Evidence scope:** 현재 대화, 검색으로 확인한 관련 이전 대화, 첨부 PDF, 기존 참고용 시뮬레이터 산출물. 다른 대화 전체의 원문을 모두 열람한 기록은 아님.

## 0. Read First — 2026-11-05 현재 사용자 결정

### 2026-11-05 최신 D35/D36 — 사전 게시 승인과 수정 PIM 실험 요청

**D35 운영 원칙:** 사용자가 “앞으로 github에 기록하는건 나에게 요청하고 나서 해”라고 지시했다. 이전 D33의 큰 논의 자동 게시 권한은 철회됐다. 이후 GitHub 기록은 사전 승인을 받으며, 현재 사용자의 “수정사항을 반영해서 github에 실험 요청을 업로드해”는 이번 요청 및 관련 현재 상태·정책 정리의 명시적 승인이다. 지속 자동 게시나 새 scheduler 승인이 아니다.

**D36 사용자 요청 범위:** PIM에서 고정 hard lane이 없는 H0와 whole-GEMV 고정 lane 하나가 있는 H1을 비교하고, **p_eff=1e-12/1e-11/1e-10/1e-9**, **L>32**, 기존에 추출한 실제 W/X를 사용한다. 원문의10^12는 확률과 문맥상10^-12로 해석한다. 작은 부적격 g는 제외한다.

[EXP-20261105-02 상세 요청](30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md), [VSC 지시](30_experiments/2026-11-05_pim_h0_h1_peff_request/VSC_TASK.md), [설정](30_experiments/2026-11-05_pim_h0_h1_peff_request/config.json). 실행 후보는 **g13/29/61, L64/128/256/512/1024/2048/4096**으로 구체화했다. 정확한 g 집합은 assistant의 구현 선택이며 유일 최적/사용자 개별값 확정이 아니다. 단일 lane 보장은 g 자체의 하한이 아니라 **그룹별 q≤1 소유권 + H3 rank + 실제 폭/상태 계약**에 달려 있다. 작은g도 조건을 만족하면 정정 가능하며 기존g4 gate는 통과했다.

기존 OPT-6.7B decode6projection×각1000입력을 재사용한다. p0는 독립 gate, 네 nonzero p는 conditional-F 재가중으로 비교한다. 독립 reset segment/외부 정확 합산·raw DUE/no retry는 기능 기준안, 표본128/2000은 제안이다. 새 actual-input p0/fault gate와 구현이 필요하며 현재 게시에서 faultMC/GPU/native/server 실행은0회다. LP6/HBM·native latency는OPEN이다. PuD의 기존 실행·승인·야간focus는 보존한다.

### 2026-11-05 후속 D34 작은 cell 및 PuD soft 오류 평가 요구

**사용자 의도:** 한 PIM MAC lane의 연산 오류 확률에 대한 문헌 근거·sweep을 검토하고, 향후 비교적 작은 저장 cell 오류 및 PuD soft 오류도 평가한다. [검토와 제안](30_experiments/2026-11-05_pim_error_probability_sweep/README.md). 정확한 확률·주입 모델의 최종 채택과 새 campaign 실행은 아직 승인하지 않았다.

**분석 완료/제안 분리:** 직접 채택할 LP6/HBM per-lane nominal 실측 p는 확인하지 못했다. 영구 lane 한 개의 조건부 고정 site와 별도 ACC bit/active update 확률, W/R bit snapshot/refresh 확률, MAJ3 결과당 p를 구분한다. 제안 ACC32 grid0,1e-12…1e-6는 문헌 기반 sensitivity이며 cell·PuD와 분모가 다르다. ECC-PIM1.4e-8은 bit/refresh의 역산 lower bound, ReaLM1e-8…1e-2는 완성 GEMM 선택bit30이다. 기존 PuD1.7e-6 graph-IID proxy/2.6e-6 sensitivity/Base9.2e-5는 보존한다. hard1+다른역할soft1이남으면SECDED는DUE이며짧은L이전체충돌을자동으로없애지않는다. 결정적노출계산·기존case재집계만추가했고새MC/native/GPU실행은0회다.


### 2026-11-05 이전 D32/D33 기록 — D33 지속 게시 부분은 D35로 철회

**D32 사용자 요구:** bank당 MAC1개·MAC당 독립 output lane4개인 연구 가정에서 그룹별 SECDED로 최소 한 미지 영구 lane 고장을 정정하도록 g/L/강도·계수·회로 비용·실험을 심층 검토한다. LP6/HBM과 최종 g/L은 미정이다. [논의와 근거](10_workspace/active/2026-11-05_pim_secded_study_and_publication.md), [검증·재현·보고서](30_experiments/2026-11-04_pim_secded_study/README.md), [VSC 지시](30_experiments/2026-11-04_pim_secded_study/VSC_TASK.md).

**검증 결과와 제안의 구분:** exact H3·폭·lane ownership 검증, synthetic 4K² W/x의1920개 결정적영구lane조건(1880오염+40padding)전체복원,4구성genericRTL합성/88fixture는완료했다. q≤1·정확정수·정상input/control/외부재구성·정정·merge의조건부결과이며물리성공확률/실모델/native성능은아니다. g13/g29 primary, g4/g5/g61 reference, wide L4096 및 짧은segment정책은 **PROPOSED**, 최종채택은미정이다. 기존61+3결과는보존한다. balanced256 scalar검증과그전체4K fault gate미실행을구분한다.

**역사적 D33 (지속 자동 게시 부분 SUPERSEDED by D35):** “일단 지금까지 내용 github에 업로드해. 앞으로도 큰 대화 줄기가 있으면 업로드해줘.” 당시 PIEC의 큰 논의를 별도 매회 승인 없이 게시하도록 요청했다. 이후 사용자가 사전 승인 원칙으로 변경했으므로 현재 게시 권한은 위 D35 및 AGENT_WORKFLOW의 최신 규칙을 따른다. 당시 게시 결과와 다른 실험의 승인·실행 상태는 보존한다.

아래 PuD 기준과 이미진행중인실험·기존승인·scheduler는그대로보존한다. 이번PIM자료게시는새서버실행이나야간연구우선순위변경이아니다.

### 2026-11-04 — CONFIRMED D31: PuD ABFT GEMV 기준 구조

사용자 확인 및 저장 요청에 따라 **4K² signed INT8 GEMV, DEC g=4·L∈{4,8,12}, MIMDRAM 기반 완성곱·전체 트리 reduction, DATA/CHECK용 MAT 분할 병렬 연산, 출력 묶음별 순차 처리**를 기본 연구·평가 기준으로 확정한다. [상세 기록](10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).

L은 첫 검사 전 완성곱 항 수이고, 이후 모든 상위 병합/root도 검사한다. 정상 호스트 R=KW 전처리, 별도 공유 검사·정정기, MAT 원자적 feedback 후 부모 진행, T=0/no retry/전체 raw DUE 반환을 유지한다. CHECK는 자체의 넓은 폭으로 PuD에서 곱·누산한다.

MAT16·출력16개씩·128항/MAT·256항 타일 및 L12의120항/MAT·240항 타일은 구체적인 구현·평가안이며 유일한 최종 매핑으로 확정하지 않는다. 실제 병렬 발행 범위·자원 수·큐/feedback·L12 DAG와 산술 폭은 검증 대상이다. 이 결정은 품질99%·native 성능·달성 MHz·물리 면적의 입증이 아니며, 이번 문서 저장은 진행 중 실험의 source/config/표본이나 scheduler를 변경하지 않는다.

**2026-11-02 실행 정책 갱신:** 사용자가 앞으로 **1회 최대 시간 한도를 제거**했다. 새 실행의 전체/stage 시간 상한은 없음(`null`), 시간 예측만으로 승인된 구성 제외 또는 조기 중단 없음. CPU/RAM/디스크 제한은 유지한다. 아래 이전6h/admission 및 완료된 bounded 실행 기록은 역사적 조건이다. [운영 정책](AGENT_WORKFLOW.md)과 [작은 DEC fixed2000 수동 실행기](30_experiments/2026-11-02_dec_small_group_confirmation/README.md)를 적용한다. 본 MC 실행 전 상태이며 연구상의 확률·성능 결론은 추가하지 않는다.

**CONFIRMED — D30:** 앞으로 주 실험의 MAJ3 오류 확률은 **CS-1 GEMV 그래프를 참고한 p=1.7×10^-6**으로 고정한다. 이는 PuDGhost Fig.21의 근사 기하평균 BER을 homogeneous IID bit-output 오류로 옮긴 모델이며 실제 MIMDRAM 측정/보장 p가 아니다. 기존 p2.6e-6/1e-6/9.2e-5 증거는 보존하고 이번 신규 실험에는 다른 p를 추가하지 않는다.

사용자는 VSC의 DEC 작업 및 더 많은 g,L 평가를 GitHub에 반영하도록 요청했다. [EXP-20261101-01 인계](30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md)와 [VSC_TASK](30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md)를 우선 읽는다. SEC/DEC/TEC, g2/4/8/16/32/64, L1/2/4/8/16/32/64/128/256/512/1024/2048/4096 후보를 기록했다. g2는 reference, g≥4가 주 대상이며 g1은 제외한다. 큰-g TEC는 검증 전 UNAVAILABLE, DEC는 exact code 구조와 실제 producer/decoder 통합 검증을 구분한다. 다른 DEC 행렬은 hash별 variant로 보존한다.

완성된 정수 곱과 모든 균형 트리 reduction이 PuD 내부에 있는 경로가 이번 주 실험이다. L항 subtree 검사 후 상위 모든 merge/root도 검사한다. 비트별 검증은 사용하지 않는다. T=0/별도 정상 정정기/no retry/전체 raw DUE 반환을 유지한다. 목표는 최종 상대 L2≤1%/2%/3%의 확률99%이고, 비용 우선순위는 추가 지연·실제 정정 횟수·회로 크기다. g/L가 큰 것 자체를 비용 최적이라고 간주하지 않는다.

이 게시물은 **인계 및 코드 구조 사전검사이며 신규 MC0회, 서버 실행 전**이다. 기존 EXP31-03의 PARTIAL/confirmation0 상태와 그 결과는 보존한다. 후보234개/초기93개 요청은 측정 건수가 아니다. 탐색n16→새 refinement n128→새 fixed confirmation n2000, stage별 독립 표본과 단측95% 하한≥99%를 사용한다. 서버 수동 실행,1회6h/16worker/16GiB RAM/20GiB 출력 상한, 자동 실행·재개·scheduler 변경 없음.

### 2026-10-30 사용자 요청 — 위 최신 결정과 양립하는 범위에서 유지

**CONFIRMED — D29:** 가능한 작은 그룹 g와 긴 검사 간격 L에서 **DEC/TEC로 최종 GEMV 상대 L2 오차<=1%인 실행의 확률/비율** 경계를 찾는다. 성공률99%가 우선이고95%/90%도 유용한 비교다. 정정 불가는 원래 수신값을 그대로 출력하며 재시도하지 않는다. 동일 출력 내부의 양·음 잔차는 최종 합산 후 평가하므로 상쇄를 반영한다. 서로 다른 출력/시행의 signed 평균은 성공 기준이 아니다. 사용자는 이 실험을 VSC GPT가 돌리도록 여러 조건을 GitHub에 올리라고 명시했고, **correction이 없는 수치도 함께 표시**하도록 추가 요청했다.

[EXP-20261030-03 실행 인계](30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md)는 **APPROVED, 서버 실행은 이 인계에서 시작하지 않음**이다. 완성된 WX의 L항 fresh segment가 주경로이고, 입력 비트별 기여 및 외부 WX 합산은 별도 비교다. g1/2/4 우선, g8 비교, DEC r4 / TEC r6, 실제 무체크 M0와 동일 trace 정정-off M1을 모두 둔다. 정정 후보 범위 검사는 assistant 제안의 별도 ablation이며 raw clipping 채택이 아니다. INT/T0/별도 정상 정정기/no-retry는 유지한다. 1%는 이번 수치 실험의 확정 목표이지 모델 accuracy/PPL 보장이 아니다.

기존 실험은 보존한다. 이번 분석적 bitplane 충분조건과 작은 fixed-F 무정정 재분석은 대형 전체-WX의 실측 경계를 대신하지 않는다. scheduler, 다른 PIM/C2M/FP/native/RTL 과제 범위는 변경하지 않는다.

### 2026-10-29 기준 — 위 최신 요청과 양립하는 부분을 유지

**CONFIRMED — D27:** T=0의 PuD에서 **별도 정정기**를 사용하는 기준으로, W∈Z^(M×N)의 M,N에 맞는 그룹 크기 g와 checkpoint 간격 L의 선택 기준을 집중 연구한다. PuD에 정정을 맡기는 방안은 나중 또는 중간의 보조 아이디어이며 우선 구현·필수 비교 대상이 아니다. **T>0는 보류한다.** INT, PuD PIEC no-retry, data/check 오류와 SEC/DEC/TEC/QEC 기존 범위는 유지한다.

[사용자 지시와 다음 보고서 산출물](10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) · [현재 인계](10_workspace/CURRENT.md). M=출력 수, N=내적 길이, g=그룹당 data 출력 수, L=완성된 내적 항 단위 검사 간격으로 통일한다. 별도 정정기의 정상 검사/오류 정정/전송/writeback/유한 자원 대기 비용과 실제 checksum 폭을 포함한 M,N,t,g,L 비교표·선택 이유가 우선 산출물이다. 건강한 외부 정정기는 명시적 분석 가정으로 둘 수 있으나 지연·대역폭·면적을 0으로 두지 않는다.

기존 계수/산술 기준안을 먼저 비교한다. PuD 정정 offload·비트별 checkpoint·다른 부호/CRT/복제 구조는 이 질문을 대체하거나 전체 사전검증 패키지가 되지 않는다. 과거 절의 T>0/FP/retry/r3 공통 기준·다른 최우선 과제 문구와 충돌하면 이 절과 D27이 우선한다. PIM61+3와 기존 C2M 과제 및 완료·승인 상태는 별도로 보존한다. 이번 변경은 연구 인계이며 새 대형 실험 실행이나 scheduler 변경이 아니다.

### 2026-10-29 후속 논의 — 출력 품질·모델 tolerance

**D28은 논의와 실험/구현 방향의 GitHub 기록 요청이다.** [전체 정리·문헌·구현 순서](10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md). D27의 INT/T=0/별도 정정기/no-retry를 유지하면서, 완전 정답률 외에 실제 최종 수치 오차, 모델 accuracy/PPL, 결과 반환율을 함께 평가하는 방향을 기록했다. 한 출력 내부에서 실제 상쇄된 오류는 최종 오차로 평가하고, 서로 다른 출력·실행의 signed 평균으로 큰 오류를 숨기지 않는다.

**PROPOSED:** 실제 decoder 잔류 오류 계측 → 연산별 모델 민감도 → g,L 및 조건부 bit-checkpoint h/보호 비트·비용 선택. GEMV 상대 L2 0.1/0.5/1/2/5%, accuracy 감소 0.5%p 중심은 탐색 제안이며 보장된 안전선이나 최종 채택값이 아니다. 정정 반경 초과 확률은 실제 DUE/SDC가 아니다. 기존 exact outcome을 보존하고 P(return), P(quality|return), P(return∧quality)를 분리한다. 문헌마다 오류 %의 단위·모델·재학습 조건이 다르며 공통 허용치는 확인되지 않았다.

첫 최소 후속은 기존 decoder의 실제 잔류 오류·반환율 계측이다. 입력 LSB 생략/최종 MSB 보호/기여분 분리·생략은 조건부 미채택 후보다. 대화의 예측 수치는 재현 상태를 표시해 보존했고 새 품질/native/GPU 캠페인 완료나 승인으로 표시하지 않는다. D27의 g,L 분석표를 모든 후속 실험이 끝날 때까지 미루지 않는다.

### 2026-10-28 분석 기록 — 위 최신 우선순위와 충돌하지 않는 범위에서 유지

**최신 사용자 분석·저장 요청:** [대화 정리](10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md), [재현 분석](30_experiments/2026-10-28_pudghost_ber_analysis/README.md), [VSC 후속 명세](30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md). PuDGhost Base post-screen MAJ3 BER `9.2e-5`를 기준으로 uniform-all-rowops와 MAJ-only sensitivity를 계산했다. correction 단위는 **부분합 output 값 하나**이고 data/check output 오류를 함께 SEC/DEC/TEC/QEC에 포함한다. **이번 native C2M 분석은 XOR-ECC 없는 counting 자체를 먼저 평가하고, XOR-ECC 적용을 이후 별도 모델로 평가한다.** 아래 October27의 native counting 제외 문구는 그때의 same-MIMDRAM throughput 요청에 관한 역사적 범위이며 이번 분석을 금지하지 않는다. 기존 C2M+PIEC 실행 제외와 no-retry PIEC/INT/PIM simulator 유예는 유지한다.

**근거와 상태:** 663은8bit MUL의 AAP/AP 합계이며 실제 MAJ sensing은232; a-bit ADD는3a MAJ다. C2M J1001은 host virtual IARM에서 재현했지만 physical lowering/flush는 미검증이다. `q=1-(1-p)^U`는 fault 노출 확률이며 output 오류로 쓴 표는 모든 fault가 손상으로 남는 가정이다. uniform MAJ에서 XOR wrapper의 first-order escape를 확인했고, 논문처럼 homogeneous MAJ 오류를 rare로 두는 sensitivity와 분리했다. **분석 코드·산술 검증 완료; native fault propagation/decoder/throughput 결과 아님.** 새 heavy campaign은 자동 실행하지 않았다.

**기존 pilot 상태 정정:** EXP27-02/03/04의 bounded pilot17,234 jobs는 게시 완료이고 전체 native/large/precision 요청은 PARTIAL이다. [EXECUTION](30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md)이 현재 실행 근거다. 아래 초기 등록의 APPROVED/실행 전 문구는 역사적 기록이다.

### 2026-10-27 등록·미팅 snapshot — 위 최신 변경을 우선 적용

**2026-10-27 후속 사용자 지시 — 실험 요청 등록:** [VSC 실행 요청](30_experiments/2026-10-27_pum_throughput_ber_request/README.md), [QUEUE](30_experiments/QUEUE.md). PuM throughput은 **같은 MIMDRAM에서 PIEC 대 C2M의 ECC 보호 이식**을 비교한다. **C2M+PIEC와 native C2M counting-system 비교는 이번 범위에서 제외**한다. PuM 확률 실험은 **SEC/DEC/TEC/QEC(t=1/2/3/4; 최소 r=2/4/6/8 후보)**를 모두 포함한다. PIM simulator 선정·native timing은 보류하고 **PIM61+3 기능 모델의 binomial/BER와 persistent-lane 전파**를 먼저 구현한다. 사용자가 GitHub에 VSC용 상세 실험 요청을 올리라고 명시하여 **EXP-20261027-02/03/04는 APPROVED, 실행 전**이다. 이 등록은 결과나 native feasibility의 검증이 아니며 schedule을 바꾸지 않는다. 아래 10월27일 미팅 기록과 충돌하면 이 후속 지시가 우선한다.

**최신 사용자 전달 미팅 결정:** [미팅 기록](10_workspace/meetings/2026-10-27_pim_pud_decisions.md), [수식·방법 및 후속 계획](10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md). 이 섹션은 이전 날짜의 상충되는 FP, erasure, PuM retry 및 공통 r=3 제안을 대체한다. 아래 오래된 절의 결정/실험은 역사적 분석으로 보존했으며 현행 구현 지시가 아니다.

| 경로 | 최신 결정 | 필요한 검증 |
|---|---|---|
| PIM | 뱅크당 PU/MAC unit 하나 및 **PU당 MAC lane 4개(사용자 확정)**, **61 data + 3 checker** 출력 그룹, 미지 **1심볼 정정·2심볼 탐지/거부** 목표, 추가 checksum 전용 MAC lane 없음. Erasure는 본문 코멘트 수준, 이번 검증에서는 제외. | LP6 Edge에서 4 lane/PU는 사용자 설계 결정이지 초안의 Edge 규정은 아님. 16-bank 동시 명령은 미확정. grouping/전 GEMV lane 재사용/정정 위치 및 throughput 검증. |
| PuD | **No retry, correction only**, checksum을 늘려 SEC/DEC/TEC/QEC를 탐색하고 여러 MAJ 후 중간 검사/복구. 99% 이상 정정 목표, bank-level OD-ECC 근방 correction logic 후보. | MAJ p와 binomial 가정, MAJ fault→오류 심볼 전파, 체크포인트 불변식·state 복원, area 및 성능 추적. 정정 불가 사건은 DUE/실패로 계수. |
| 공통 | **FP 제외, INT만**. T=0 정확 신드롬과 T>0 정수 허용 threshold 모두 탐색. 물리 원인별 셀/MAC/연산 BER을 나누기 전에 단위를 정의한 high-level p sweep. | checksum·accumulator 폭/overflow, threshold 허용으로 사라지는 exact 보장, 확률 분모와 안전성. |

- **LP6 프로파일 경계:** 제공된 LPDDR6-PIM 2026 초안 §4.1은 Mobile 0.5 PU/bank 및 Edge/Server 1 PU/bank를 구분한다. 4 lanes/PU와 even/odd 8-bank set LdMAC 설명은 Mobile 경로이며 Edge 상세가 TBD다. 16 banks/subchannel × 4 lanes=64 **물리** lane은 이번 사용자 확정 연구 구성이고, LP6 Edge 초안의 규정이나 64 동시 실행 증거는 아니다.
- **r=3 PIM 부호의 조건부 보장:** 정확 INT에서 `H=[C|-I_3]`의 임의 3열이 독립일 때 출력 심볼 1개 정정/2개 검출·거부. 하나의 물리 lane 고장이 그룹의 출력값 `q_g>1`개를 손상하면 해당 정정 보장은 성립하지 않는다. `C=(1,i,i²)`, i=1..61, signed INT8에서 정확 R 최소폭은 14/19/25 bits, 실제 packing·K누산 폭 미정.
- **PuD 수학적 하한:** output/check 심볼 수준 미지 오류 SEC/DEC/TEC/QEC는 각각 r≥2/4/6/8. m번 독립 MAJ 중 오류수 F는 가정 아래 `Binomial(m,p)`; F와 오염된 출력 심볼 수는 다르다. 99% 목표의 분모·p·workload 범위는 열려 있다.
- **기존 결과:** [2026-10-26 software MODEL](30_experiments/2026-10-26_backlog_validation/RESULT_ANALYSIS.md)은 이전 r3·erasure 논리 실험 등을 완료했지만 새 61+3 물리 배치, INT threshold, PuD DEC/TEC, native throughput/area의 검증 결과는 없다.
- **범위:** 이전 W/R single-bit·MAC fault 정성 분석과 full-GEMV 한 hard lane 시나리오는 참고 기반이다. 이번 probability sweep은 셀/MAC/MAJ 별 원인 분해를 먼저 요구하지 않는다. 공유 activation/checker fault 및 수치 계산 오류는 명확한 모델 경계가 필요하다.
- **문서/승인:** 앞선 미팅 기록은 계획 등록이었다. 최신 후속 요청은 EXP-20261027-02/03/04의 VSC 구현·단계별 실험 인계를 명시한다. 현재 ChatGPT에서는 실험을 실행하지 않았고 schedule 변경은 승인·실행하지 않았다. 과거 결과는 보존한다.

## 1. 이 문서를 읽고 갱신하는 규칙

| 상태 | 의미 |
|---|---|
| **CONFIRMED** | 사용자가 직접 선택하거나 제한한 방향. 성능·정정 능력의 입증을 뜻하지 않음 |
| **PROPOSED** | assistant가 제안했거나 아직 채택 여부가 확인되지 않은 방안 |
| **OPEN** | 결정 또는 검증이 필요한 항목 |
| **REFERENCE** | 논문·표준 초안·기존 코드의 내용. PIEC의 채택 설계와 구분 |
| **SUPERSEDED** | 이후 사용자 결정으로 바뀐 이전 방향 |

1. 연구 결정은 최신 사용자 지시를 우선한다. 문헌의 사실은 해당 자료의 버전과 원문으로 확인한다.
2. 새 대화에서 사용자의 명시적인 변경은 현재 대화에서 반영하고, 아래 GitHub 저장 승인 원칙에 따른 허가가 있을 때 현재 상태와 결정 표를 함께 갱신한다.
3. assistant의 제안을 사용자 결정으로 승격하지 않는다. “가능하다”와 “검증됐다”를 구분한다.
4. 미확인 값은 **미정**으로 남긴다. 다른 연구의 설정을 빈칸에 넣지 않는다.
5. 위쪽 본문은 최신 상태로 유지하고, 마지막 Change Log에는 중요한 변경만 추가한다.
6. 결과는 configuration, fault model, 산술·decoder 조건, 시행 수, 산출물 이름을 함께 기록한다.
7. 이 파일은 연구 상태의 요약이다. 대화 전체나 논문 전체를 계속 붙이지 않는다.

### GitHub 저장 승인 — 최신 사용자 운영 원칙 2026-11-05

- D35가 이전 D33의 큰 논의 자동 게시 권한을 철회했다. 이후 기록은 먼저 사용자 승인을 받는다.
- 이미 구체적 작업에 업로드까지 명시적으로 지시받았다면 같은 범위에서 재확인하지 않는다. 이번 수정 PIM 실험 요청은 명시적 게시 승인이다.
- 코드·데이터·검증을 검토 가능하게 준비한 뒤 승인받는다. 제안을 사용자 확정이나 검증 결과로 승격하지 않는다.
- GitHub 게시와 새 실험 실행·sampling 확대·예약 변경을 구분한다. main의 최신 head와 concurrent 변경을 보존하고 실제 게시 파일을 확인한다.
- D33과 과거 자동 게시 문구는 역사적 기록이며 현재 운영 권한이 아니다.

## 2. Research Goal — 목표와 검토할 기여

**현재 밤 연구 목표는 §0·D27의 T=0 별도 정정기 기준 M,N,g,L 선택이다. 아래 retry 중심 설명은 초기 연구 배경으로 보존하며 현재 PuD PIEC에 retry를 재도입하지 않는다.**

**CONFIRMED:** PIM reliability 연구에 ABFT를 활용하고, 검출·정정과 retry를 연결한다. [C01–C04]

주요 질문은 다음과 같다.

> 물리적 오류가 최종 출력 몇 개로 전파되는지에 맞춰 ABFT를 구성하면, 저장 데이터와 계산 결과의 오류를 낮은 비용으로 처리하고 필요한 경우에만 재실행할 수 있는가?

**PROPOSED — 기여 후보:**

- 여러 비트가 손상돼도 하나의 출력 symbol에 모이는 매핑을 이용한 출력 단위 정정.
- 단일 오류 정정의 가능성과 다중 오류의 오정정 방지를 함께 고려한 decoder.
- 저장 데이터 복구와 계산 상태 복원을 구분하는 retry.
- 검증 구간 크기에 따른 checksum 비용, 정정 성공률, replay 비용의 균형.

이 기여들의 신규성과 효과는 아직 입증하지 않았다. ABFT 적용 자체 또는 오류 검출 후 retry 자체가 최초라는 주장은 하지 않는다.

## 3. Decisions Made — 사용자 결정

| ID | 날짜 (KST) | 현재 결정·요구 | 근거 |
|---|---|---|---|
| D00 | 2026-09-23 | FP8 GEMV에서 기존 FP8 MAC을 유지하며 고정밀 checksum 두 개와 유일 후보 정정을 쓰는 방안을 선택했다. 구체적인 정밀도나 무조건적인 bit-exact 복구를 확정한 것은 아니다. | C00 |
| D01 | 2026-09-29 | PIM reliability를 연구하고 ABFT로 확장한다. 관련 개념부터 단계적으로 학습한다. | C01 |
| D02 | 2026-10-02 | V-ABFT를 참고하고 FP 대응을 검토한다. LPDDR6-PIM을 적용 배경으로 논의했다. | C02 |
| D03 | 2026-10-06 | OD-ECC를 사용하지 않고 redundancy를 checksum에 동원하는 방향. 앞선 OD-ECC 유지 검토를 대체한다. | C03 |
| D04 | 2026-10-06 | 정정 불가능한 오류에는 retry를 허용한다. | C03 |
| D05 | 2026-10-06 | RowHammer 등 현재 대상 밖 fault는 제외한다. | C03 |
| D06 | 2026-10-06 | MAC lane 하나가 통째로 손상되는 경우의 복구를 목표로 검토한다. retry도 허용한다. | C03 |
| D07 | 2026-10-06 | PinMAT은 참고자료로만 취급한다. | C04 |
| D08 | 2026-10-06 | ABFT 검출·정정과 retry 아이디어의 PUM 적용 가능성을 검토한다. 최종 아키텍처 전환은 미확인이다. | C04 |
| D09 | 2026-10-07 | 이 대화와 다른 관련 대화를 종합한 RESEARCH_CONTEXT.md를 만들고 사용자가 수동 갱신한다. | C05 |
| D10 | 2026-10-08 | RangeGuard의 대표값 대체 없이 기존 checksum 기반 correction을 유지한다. 이번 변경 대상은 threshold 정책이다. | C06 |
| D11 | 2026-10-08 | rounding error보다 충분히 큰 허용 threshold를 tensor·값 범위·dtype·layer 등의 조건에 맞게 사전 선정해 metadata로 저장한다. 실행 중 데이터의 평균/분산 등을 계산해 threshold를 매번 생성하지 않는다. 실제 여유와 조건별 값은 미측정이다. | C06 |
| D12 | 2026-10-08 | 정상 rounding용·모델 tolerance용 두 단계 threshold를 필수로 두지 않는다. 단일 허용 기준으로 복구 여부를 판단한다. 여러 checksum 간 scale 처리와 metadata 형식은 미정이다. | C06 |
| D13 | 2026-10-08 | threshold 수치 선정과 품질·정정 검증은 GPU sim을 포함한 대형 시뮬레이터에서 수행할 후속 과제로 유예한다. 지금 실험을 실행하거나 APPROVED로 표시하지 않는다. | C06 |
| D14 | 2026-10-08 | weight 구성과 입력 조건에 따른 사전 threshold/profile의 차이, host 전달 구성 및 host 생성 V-ABFT를 포함한 비교 조건을 후속 연구로 기록한다. 사용자가 GitHub 갱신을 요청했다. 구체적인 구현·수치·실험 실행은 미확정/유예다. | C07 |
| D15 | 2026-10-10 | RangeGuard/ECC-PIM의 모든 fault를 합집합으로 다루지 않고, 초기 주 대상은 저장된 W/R의 single-cell 오류와 MAC 계산 오류로 제한한다. RowHammer 제외를 유지하고 주소 decoder·열 선택·임의 제어 오류는 초기 주입 대상에 추가하지 않는다. | C08 |
| D16 | 2026-10-10 | OD-ECC 이후 잔류 오류가 아닌 raw single-cell/single-bit 모델을 사용한다. 한 번 발생해 rewrite까지 남는 저장 손상과, 정상 rewrite 후 같은 weak/retention cell에서 재발하는 경우를 구분한다. W와 R을 모두 대상으로 하며 cell 위치·polarity를 단기 재사용/retry 구간에서 유지한다. | C08 |
| D17 | 2026-10-10 | 초기 cell 보호 주장은 W/R에 한정한다. 공통 입력 x 오류는 data/checksum에 일관되게 전파되어 검출되지 않을 수 있으므로 x는 정상 또는 별도 보호 경계로 둔다. 그 보호 구현, 저장 복구 및 구체적 MAC 주입 catalogue는 미정이며 이번 저장은 실험 실행 승인이 아니다. | C08 |
| D18 | 2026-10-13 | 그룹 크기별 checksum 개수·정밀도·물리 배치에 따른 정정/검출 보장과 전체 비용을 비교한다. 추가 예약 대신 GitHub 인계로 기록한다. G4의 100%/200% 저장 비용 구성을 저비용 채택 설계로 설명하지 않는다. | C09 |
| D19 | 2026-10-21 | PuM의 동작별 위험과 오류 전파를 분석하고 각각의 보호 가능성을 검토한다. 사용자가 최근 논의와 밤연구 현황의 GitHub 갱신을 요청했다. 최종 PuM 전환, 모든 fault의 채택, 특정 code/진단 경로나 실행을 승인한 것은 아니다. | C11 |
| D20 | 2026-10-22 | 전체 bank N개·PU N/2개 중 물리 MAC lane 딱 하나의 영구 고장을 우선 분석한다. 큰 W의 전체 GEMV 동안 data/checksum과 내적·출력 재사용을 모두 반영하고 W의 M×K, x 길이 K에 따른 정정/검출·저장·실행 비용을 기록한다. PU 전체 고장은 이번 primary 분석에서 제외한다. GitHub 기록은 명시 승인했으며 최종 code/매핑·수치 보장이나 대형 실행을 채택한 것은 아니다. | C12 |
| D21 | 2026-10-23 | 기존 물리 MAC lane 32개 중 2개를 checksum에 전용하는 30+2뿐 아니라 기존 데이터 lane32개를 유지하면서 물리 checksum MAC lane2개를 더하는 32+2도 허용 후보로 함께 비교하고 GitHub에 반영한다. 최종 설계 선택이나 native/FP·성능·면적 보장은 아니다. | C13 |
| D22 | 2026-10-23 | PU8개 각각에 checker MAC lane1개를 추가하는 물리32 data+8 checksum lane 구성도30+2·32+2와 함께 비교해 GitHub에 기록한다. 여덟 물리 checker가 곧 그룹당 여덟 독립 검사식을 뜻하지 않으며 local/paired/global/pool 매핑·정정 능력과 비용은 검증 전 후보로 둔다. | C14 |
| D23 | 2026-10-23 | 이후 PIM/PuM ABFT 연구 기준을 **보호 그룹당 독립 checksum row 3개(r=3)**로 정한다. 저장 checksum 계수 bit 폭 13·14·15·16·17 및 그 이상을 비교해 적절한 구성을 찾는다. Row별 다른 폭은 검토 후보이고, 이전 r=2 물리 안들은 비교 자료로 남기되 r=3의 물리 배치, 실제 폭/포맷, 계수/rank, FP threshold 검증 및 보장은 미정이다. 이번 요청은 GitHub 기록이며 실험 실행 승인이나 예약 변경이 아니다. | C15 |
| D24 | 2026-10-23 | PIM 목표는 영구 MAC lane hard error의 그룹별 **진단 전 symbol SECDED → 독립 진단 후 erasure 1개 정정 + 추가 2개 미지 symbol 검출·거부(DED)**. PuM 목표는 연산·migration fault의 그룹별 전파를 줄여 **정정 가능한 사건 비율 최대화**. D23의 r=3 기준에 따른 조건부 연구 목표이며 PIM의 e=1/q_g≤1·PuM의 q_g≤1/참조 독립성을 검증한다. 실제 fault catalogue·FP/native 보장·실험 실행은 확정하지 않고 GitHub 기록만 승인했다. | C16 |
| D25 | 2026-10-27 | PuM throughput을 **MIMDRAM+PIEC vs MIMDRAM+C2M(ECC 보호 이식)**으로 비교하고 C2M+PIEC를 제외한다. PuM 확률은 SEC/DEC/TEC/QEC 모두, PIM은 simulator 선정을 보류한 61+3 binomial/BER 기능 실험을 요청한다. VSC GPT가 구현·실험할 수 있도록 상세 요청을 GitHub에 바로 저장하도록 승인. EXP-20261027-02/03/04의 연구 질문·실행 인계이며 최종 코드/수치 결과나 native feasibility 검증을 뜻하지 않는다. | [VSC 요청](30_experiments/2026-10-27_pum_throughput_ber_request/README.md) |
| D26 | 2026-10-28 | PuDGhost post-screen MAJ BER9.2e-5를 기준으로 MIMDRAM과 **XOR-ECC 없는 native C2M counting**의 실패 가능성을 먼저 계산하고 이후 C2M XOR-ECC를 별도 분석한다. 부분합 output 하나가 correction 단위이며 checksum 오류·그룹 크기·checkpoint 간격을 포함해 예상 정정률을 계산하고 대화를 GitHub에 저장한다. scalar 독립 BER·ideal-code 가정은 분석 모델이며 물리/decoder 검증이나 새 heavy 실행 승인으로 승격하지 않는다. | [분석](10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md) |
| D27 | 2026-10-29 | 밤 연구를 **T=0 PuD에서 별도 정정기를 사용할 때 M×N별 그룹 크기 g와 checkpoint 간격 L을 정하는 문제**에 집중하도록 지시. PuD 내부 정정은 나중 또는 간헐적 차선책으로 내리고 T>0는 보류한다. 기존 INT/no-retry·SEC–QEC 범위, 완료 결과와 승인 상태는 유지하며 새 대형 실행/예약 변경은 승인하지 않는다. | [집중 지시](10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) |
| D28 | 2026-10-29 | 출력 오차·상쇄·모델 tolerance까지 최근 논의를 GitHub에 저장하고 실험/구현 방향을 정리하도록 요청. D27 기준을 유지한 잔류 오류/모델 품질/반환율 평가 계획을 기록한다. 1% GEMV 오차, 0.5%p accuracy 감소, bit-checkpoint·근사/MSB 구조는 PROPOSED이며 새 대형 실행을 승인한 것으로 해석하지 않는다. | [품질·구현 계획](10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) |
| D29 | 2026-10-30 | 작은 g·긴 L에서 DEC/TEC의 최종 GEMV 상대 L2<=1% 성공률99/95/90% 경계를 찾도록 요청. DUE는 raw 그대로 출력, 무정정 M0/M1 비교와 연산·데이터·정정기 전체 비용을 필수로 한다. 전체 WX 정정을 우선하고 bitplane 구조를 구분한다. 여러 조건의 VSC 구현·제한된 실행 인계 및 GitHub 게시를 명시적으로 승인. 2%/3%는 같은 잔차의 보조 기준이며 모델 accuracy 보장은 아님. | [EXP-20261030-03](30_experiments/2026-10-30_dec_tec_quality_frontier/README.md) |
| D32 | 2026-11-04 | PIM의 bank당 MAC1개·MAC당4output lane 연구 가정에서 한 영구 lane을 그룹 SECDED로 정정하도록 g/L/강도·계수·회로와 실험을 검토한다. LP6/HBM·최종 g/L은 미정. g13/g29와 wide L4096은 분석 제안이며 사용자 최종 채택은 아니다. | [PIM 검토](10_workspace/active/2026-11-05_pim_secded_study_and_publication.md) |
| D33 | 2026-11-05 | **SUPERSEDED by D35 (지속 자동 게시 부분).** 당시 현재 PIM 검토를 GitHub에 게시하고, 앞으로 PIEC의 큰 대화 줄기가 정리되면 별도 매회 확인 없이 main에 핵심 결론·근거·미확정 사항·다음 단계를 저장하도록 지속 승인한다. 새 실험·예약·범위 확대 승인은 별도다. | 현재 사용자 지시 및 AGENT_WORKFLOW |
| D34 | 2026-11-05 | PIM MAC lane의 오류 확률 선례·sweep을 검토하고 향후 작은 cell 오류와 PuD soft 오류도 포함할 의도를 밝혔다. 영구 존재·활성화·일시적ACC bit·저장bit·MAJ 단위를 분리한다. grid 수치·새 campaign은 미채택/미실행이다. | [검토](30_experiments/2026-11-05_pim_error_probability_sweep/README.md) |
| D35 | 2026-11-05 | 향후 GitHub 기록은 먼저 사용자에게 요청해 승인을 받은 뒤 수행한다. D33의 지속 자동 게시 권한 철회. 명시적 task-scoped 업로드 요청은 그 범위에서 유효하다. | 현재 대화 최신 운영 지시 |
| D36 | 2026-11-05 | PIM H0/H1 실험 요청을 p_eff1e-12…1e-9, L>32, 작은 부적격g 제외, 기존 실제 W/X로 수정해 GitHub에 게시하도록 명시. g13/29/61·L64…4096은 구체화한 실행안이며 최종 최적값은 미정이다. | [EXP-20261105-02](30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md) |


과거 결정의 상충되는 기준은 최신 §0·D29가 우선한다. 이번 캠페인은 DEC/TEC와 무정정 비교에 집중하며 D25/D26의 기존 PIM/C2M/SEC–QEC 비교·실행 승인과 완료 결과는 보존한다. 실제 코드·폭·매핑·보장·성능은 각 실험의 구현/검증 근거로 판단한다. 새 VSC 실행 승인은 EXP-20261030-03의 제한된 범위이며 scheduler 변경은 포함하지 않는다.

## 4. Current Design — 적용 경로와 기준 아키텍처

### 4.1 LPDDR6-PIM 기반 디지털 PU

**REFERENCE:** 첨부 LPDDR6-PIM 초안은 **bank 두 개당 PU 하나**를 정의한다. “bank 두 개당 MAT 하나”로 기록하지 않는다. Mobile profile의 예시는 PU당 MAC lane 4개와 accumulator 4개다. [R02, PDF pp. 13, 18–20]

- Weight는 bank에서, 입력 vector는 input register에서 읽는다. Scale register와 output register도 있다.
- 기본 초안에서는 bank에서 PU·register로 읽는 데이터가 OD-ECC를 거친다.
- MBE와 PU overflow/underflow에 대한 FMR·ALERT·status reporting이 설명돼 있다. register 정의 등에는 TBD가 남아 있다. [R02, PDF pp. 35–36, 54–55]
- 이 경로의 ECC와 오류 보고를 일반적인 MAC 결과의 정확성 보증으로 해석하지 않는다.
- **D03의 연구 방향은 OD-ECC를 대체하는 변경안이다.** 초안의 기본 동작과 동일하다고 설명하지 않는다.

**OPEN:** PU당 출력 수와 checksum 계산을 어떻게 배치·스케줄링할지, 기존 lane을 재사용할지, 다른 PU에 checksum을 둘지, 보호 그룹이 PU·bank 경계를 어떻게 넘을지. D21–D22에 따라 기존32개 중2개를 전용하는30+2, **물리 checker MAC lane2개를 추가하는32+2**, **PU당 checker lane1개씩 총8개를 추가하는32+8**을 모두 비용·보장 비교 대상으로 둔다. [후속 비교](10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md)

**용어·최신 분석:** MAC unit=PU, MAC lane=PU 내부 내적·누산 경로로 구분한다. 초안 §7.4의256/b 입력 lane과 §7.5의4 MAC lane은 단위가 다르다. Table8의4×B 곱셈 항 수를 실제 곱셈기 개수나 cycle 처리량으로 단정하지 않는다. P=N/2, 전체 물리 lane L=4P=2N이다. 전체 GEMV 동안 동일한 물리 결함 위치를 고정한 [차원/재사용 분석](10_workspace/active/2026-10-22_single_lane_gemv_reuse.md)을 먼저 따른다. Native cross-PU 매핑은 여전히 OPEN이다.

### 4.2 PUM 적용

**CONFIRMED — 최신 목표 D24:** 구체적으로 정의할 연산·migration 오류의 전체 전파를 보호 그룹별로 추적하고, r=3에서 그룹당 위치 미상 손상 symbol을 한 개 이하로 만드는 그룹 경계·중간 검사/체크포인트를 탐색해 안전한 **정정 성공 사건 비율을 최대화**한다. 이동된 data와 checksum 기준이 함께 틀려 syndrome이 0이 되는 공통 모드, 정정 전 상태 복원 및 bit-serial·이동·저장 비용을 포함한다. 이것은 기존 W/R raw-cell + MAC 초기 fault injection catalogue를 임의의 주소/제어·모든 PuM fault로 일괄 확장하는 결정이 아니다. [D24, 상세 인계](10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#7-사용자-확정-연구-목표-pim-hard-error와-pum-연산migration-오류의-분리)

**CONFIRMED — 연구 과제:** PUM 적용 가능성과 각 동작별 위험·보호 방법을 분석한다. **PROPOSED:** SIMDRAM형 GEMV tile에서 저장→복사/배치→초기화→MAJ/NOT→carry/산술→partial reduction→저장/반환→검증/복구의 완전한 경로를 먼저 작성한다. 특정 정수 모델이나 SIMDRAM/MIMDRAM 아키텍처를 채택하지 않았다. [C04, C11]

상세 논의와 다음 검토 항목은 [PuM·erasure 인계](10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md)를 따른다. 동작별 위험 분석 요청은 decoder/selector/control·다중 셀·공통 경로 오류를 모두 정정한다고 선언한 것이 아니다.

- 검증 관계가 선형인 GEMV/GEMM은 검토하기 자연스럽다.
- AND/OR/NOT나 임의 LUT 연산에 GEMV용 checksum 관계가 자동으로 성립하지 않는다.
- bitline의 중간 오류가 한 출력에 머무는 매핑을 만들 수 있는지가 핵심이다.
- 논리적인 checksum row가 물리적인 DRAM row 한 개와 같다고 가정하지 않는다. 수직 배치에서는 추가 lane과 여러 bit-plane이 필요할 수 있다.
- PUM의 내부 reduction·데이터 이동·파괴적 연산에 따른 상태 복원 비용을 별도로 모델링해야 한다.

아직 특정 PUM simulator, 명령열, 물리 매핑 또는 실제 primitive 오류 분포를 채택·검증하지 않았다.

### 4.3 Redundancy budget

**OPEN:** checksum에 쓸 내부 저장 공간과 입출력 metadata의 관계를 확정해야 한다.

첨부 LPDDR6 문서의 정상 packet은 12 DQ × 24 beats = 288 bits이며 payload 256 bits와 non-data 32 bits를 구분한다. Link protection과 System-Meta를 함께 켜면 16 bits씩 할당하고, Link ECC/EDC가 payload와 System-Meta의 총 272 bits를 보호한다. OD-ECC는 별도로 array를 보호한다. [R01, PDF pp. 43, 412–413, 419]

따라서 **외부 packet의 32 non-data bits를 모두 OD-ECC 저장 공간이라고 계산하지 않는다.** PinMAT의 redundancy MAT 재사용은 참고 설계이며, 그것만으로 PIEC의 물리적 공간·명령·용량 budget이 확정되는 것은 아니다.

## 5. ABFT Model — 공통 수식과 보장 조건

행렬과 출력은 다음과 같이 정의한다.

\[
W\in\mathcal D^{m\times k},\quad x\in\mathcal D^k,\quad y=Wx,
\quad C\in\mathcal D^{r\times m},\quad R=CW,\quad z=Rx.
\]

정상적인 선형 산술에서는 \(z=Cy\)다. \(\mathcal D\)가 정수, 유한체, FP 중 무엇인지는 미정이며, 이 선택에 따라 보장이 달라진다.

이 문서의 syndrome 부호는 다음으로 통일한다.

\[
s=C\hat y-\hat z=Ce_y-e_z,\qquad
\hat y=y+e_y,\quad\hat z=z+e_z.
\]

다른 자료에서 반대 부호를 쓰면 decoder의 정정 부호도 함께 바꾼다.

### 5.1 이전 두 checksum 모델의 제한적인 정정 (비교 참고)

\(C\)의 두 행을 \(1\)과 위치 \(i\)로 두면, **checksum이 정상이고 오직 출력 \(j\) 하나만 \(\delta\)만큼 틀린 경우**:

\[
s_0=\delta,\quad s_1=j\delta,\quad j=s_1/s_0,
\quad y_j=\hat y_j-\delta.
\]

조건은 정확한 산술·범위, 서로 구분되는 위치 signature, 정상 checksum·검증 경로다. FP에서는 정상 rounding 오차까지 있어 같은 식을 무조건 정확한 위치·크기 복원으로 사용하지 않는다.

**MAC lane 하나의 fault가 하나의 오류 출력이라는 보장은 없다.** lane 재사용, 시간적 누적, 공유 회로에 따라 같은 보호 그룹의 여러 출력이 손상될 수 있다.

### 5.2 오정정 반례 — 삭제하지 말 것

정상 \(y=(10,20,30)\)에서 첫째·셋째 출력이 각각 \(+1\) 틀리면 \(\hat y=(11,20,31)\), \(s_0=2,s_1=4\)다.

단일 오류 decoder가 둘째 출력에서 2를 빼면 \(\tilde y=(11,18,31)\)가 된다. 이 틀린 결과는 합 checksum 60과 위치 가중 checksum 140을 모두 통과한다.

따라서 **정정 후 같은 두 checksum을 재검사하는 것만으로 정정이 안전하다고 판단하지 않는다.**

**CONFIRMED — 연구 기준 D23:** 그룹당 독립 checksum row 3개를 PIM/PuM 분석에 사용한다. 적절한 산술 영역에서 검증된 \(d_{\min}=4\) 코드는 단일 symbol 정정·이중 symbol 검출/거부 또는 최대 3 symbol 검출 전용을 제공할 수 있으나, 1개 정정 decoder의 3개 오류 안전 거부는 보장되지 않는다. 실제 checksum 계수·저장/누산/검증 폭·checksum 자체 오류·decoder·threshold와 물리 lane 재사용을 검증해야 한다. r=4/추가 checker의 실제 채택은 미정이다.

**PIM 운용 목표 D24:** r=3 exact full-spark에서 진단 전 SECDED는 그룹당 unknown 1개 정정·2개 검출/거부를 뜻한다. 진단 후 erasure+DED는 **독립 진단된 한 symbol e=1을 정정하고 추가 미지 symbol 최대2개를 검출·거부**하는 정책(e=1,t=0,u=2)이다. e=1과 추가 unknown 1개를 함께 정정하는 정책(e=1,t=1,u=0)을 동시에 최대화하지 않는다. 정정1개+추가 오류 거부1개까지 함께 요구하면 r≥4. 물리 lane 하나가 그룹당 q_g>1개 data/checksum symbol을 바꾸거나 최초 진단이 불확실하면 목표의 보장을 그대로 주장하지 않는다. [상세 조건](10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#7-사용자-확정-연구-목표-pim-hard-error와-pum-연산migration-오류의-분리)

**새 폭 탐색 D23:** [13~17 bit 및 이상 비교·비용식](10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#6-사용자-결정-그룹당-checksum-row-3개와-bit-폭-탐색)에서 r=3의 R 저장 bit와 별도 accumulator/신드롬 폭을 분리한다. 기존 30+2·32+2·32+8 표의 r=2/물리 checker 수치를 새 r=3 저장·정정 보장으로 재사용하지 않는다.

### 5.3 공통 오류에 대한 한계

입력이 \(\hat x\)로 손상돼 두 경로가 모두 \(W\hat x\), \(CW\hat x\)를 계산하면 syndrome은 0일 수 있다. 공유 제어가 같은 누적 단계를 두 경로에서 함께 생략해도 관계가 유지될 수 있다.

이미 손상된 \(W\)로 checksum \(R\)을 새로 생성하면 원본 행렬의 오류를 숨길 수 있다. \(R\)은 보호하려는 정상 원본 및 버전과 연결해야 한다.

2026-10-10에 확정한 초기 W/R cell 보호 주장은 공통 입력 x가 정상 또는 별도로 보호된다는 경계를 둔다. 그 구현은 미정이다. 주소·열 선택·공유 제어 오류는 초기 주입 대상에 추가하지 않으며 verifier 등 정상 동작 가정은 §6에 명시한다. ABFT가 이 경계를 자동으로 보호한다고 주장하지 않는다.

### 5.4 Distance·계수 설계·erasure — 정확한 모델의 조건부 설명

Hamming distance는 서로 다른 값 좌표의 개수이며 수치 차이의 크기가 아니다. 적절한 exact code가 d_min=r+1을 달성하면 검출 전용은 최대 r개, t개 정정과 s≥t개까지 안전 거부를 함께 요구하면 t+s≤r가 필요하다. r2는 1개 정정하나 2개를 오정정할 수 있고, r3는 1개 정정+2개 거부, r4는 2개 정정 또는 1개 정정+3개 거부다. 검사식 개수만으로 실제 rank·FP 정밀도 보장을 선언하지 않는다.

Prime/분수 계수 선택은 특정 상쇄나 제한된 fault 집합의 구분성을 개선할 수 있으나 일반적인 d_min≤r+1 상한을 높이지 않는다. 검출에서는 정상과의 구분, 정정에서는 다른 오류 설명과의 구분이 필요하다. 큰 syndrome도 단일 오류 syndrome으로 오해될 수 있다.

Erasure는 위치 F가 독립적으로 알려진 손상이다. 같은 H에서 s=H_F e_F를 풀 수 있으므로 code 변경이 필수는 아니다. 위치를 기억해도 복구식·원래 값 정보가 공짜로 생기지는 않는다. 4개 lane에 G개 data 출력이 균등 배치되고 checks는 건강한 별도 경로라면, 임의 within-lane 오류의 checksum-only 최소치는 unknown owner r≥G/2, known owner r≥G/4다. checks도 같은 네 owner에 배치되면 이상적 균등 최소치는 각각 r≥G 및 r≥ceil(G/3)이며 전체 support/rank 조건이 필요하다. 이는 별도 진단·추가 실행 없이 임의 오류값을 허용한 경계이며 제한된 실제 fault mode나 PuM column에 그대로 적용하지 않는다.

낮은 steady-state checksum 수로 최초 진단까지 해결하려면 추가 관측/검사가 필요하다. 고장 물리 lane ID·현재 mapping·진단 유효성과 state 보호·최초 진단 비용은 OPEN이며, unqualified 단일 오류 decoder의 위치 추정을 확정 진단으로 저장하지 않는다. [상세 조건과 표](10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md)

### 5.5 전체 PU의 단일 영구 lane과 전체 GEMV 재사용 — 조건부 분석

**사용자 지정 분석 범위 D20:** \(W\in\mathcal D^{M\times K},x\in\mathcal D^K\)에서 전체 PU 중 lane 하나의 결함을 고정한다. 같은 출력의 K 방향 누산 반복과 서로 다른 M개 출력으로의 재사용을 구분한다. 출력별 고정 owner이면 데이터 최대 영향은 ceil(M/L)이며 K를 최종 오류 좌표 수에 곱하지 않는다. Checksum도 해당 lane을 사용하면 그 좌표를 더한다.

**PROPOSED / exact count reference:** 데이터와 checks를 D개의 disjoint 출력 집합에 균등 배치하고 각 필요한 H 부분행렬의 rank가 충분하면, 임의 within-lane 값 오류 envelope에서 검출 전용/known-erasure 총 check 행은 ceil(M/(D-1)), unknown 정정은 2*ceil(M/(D-2))다(D>=3). 독립 그룹마다 데이터D-2개+check2개를 배치해 동일 lane을 여러 그룹에 재사용하는 방식도 같은 총수를 갖는다. 그룹당2개와 전체 tensor에2개를 혼동하지 않는다.

LP6 N16, 기본 물리 L32, M4096에서 데이터만 lane당128출력이다. 기존 lane을 전용하는30+2는 정정 그룹137개/check274행, 새 물리 lane2개를 추가하는32+2는 그룹128개/check256행인 조건부 count다. 후자와 32+8은 기존 LP6 초안이 제공한4-lane/PU 구조가 아니라 추가 MAC 경로를 설계하는 후보다. 32+8의 여덟 *물리* checker를 여덟 *독립 그룹 checksum*으로 자동 해석하지 않는다. Pair8+2와 local4+1의 group 크기·검사식/보장·R 저장량을 [후속 비교](10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md)에서 구분한다. K만 증가하면 count는 같고 R의 coefficient 개수·work·누산 범위는 증가한다. R 정밀도와 모든 limb/merge ownership·first diagnosis·native 명령/전송 비용은 별도로 검증해야 한다.

HBM은 PU당 SIMD16개 [R17–R19]지만, 한 PU의16 lane이 매 출력의 내적에 함께 참여하면 final-output 영향 집합은 PU별로 겹쳐 D=P가 될 수 있다. 출력별 SIMD lane 분리 후보의D=16P와 구분한다. 이는 PU 전체 고장을 범위에 추가한 것이 아니다. [수식·표·반례·계산기와 한계](10_workspace/active/2026-10-22_single_lane_gemv_reuse.md)를 따른다. 초기 FP8/단일 static T 및 FP/T/품질 후속 검증 유예를 유지한다.

## 6. Fault Model — 확정한 초기 범위와 미확정 구현

**D24의 PuM 연산·migration 오류는 새 연구 목표다.** 실제 주입할 primitive/migration 위치와 persistence를 먼저 선정하고 확인할 때까지, 아래 2026-10-10의 초기 W/R cell + MAC catalogue가 자동으로 모든 PuM 이동/제어 오류로 확대된 것은 아니다.

**CONFIRMED — 2026-10-10:** 초기 주 대상은 **저장된 W/R의 raw single-cell/single-bit 오류 + MAC 계산 오류**다. RangeGuard와 ECC-PIM의 전체 오류 집합을 자동으로 채택하지 않는다. 상세 정의·선행연구 근거·주입 규칙은 [cell fault scope 기록](10_workspace/active/2026-10-10_fault_model_cell_scope.md)을 따른다.

| 항목 | 현재 상태 | 경계·남은 결정 |
|---|---|---|
| Weight W 및 checksum R=CW의 single-cell 오류 | **CONFIRMED: 초기 저장 대상** | 정상 encode 이후 주입; W와 R을 구분해 측정. 출력 정정은 저장 복구와 다름 |
| 한 번 발생하는 저장 bit 손상 | **CONFIRMED: 시간 모델 1** | 올바른 rewrite/repair까지 오류가 남음. read/retry 때 다시 XOR하거나 독립 재추첨하지 않음 |
| 같은 weak/retention cell의 재발 | **CONFIRMED: 시간 모델 2** | cell 위치·polarity를 단기 구간에서 고정. rewrite 이후 retention 노출로 재발; 영구 stuck-at과 구분 |
| MAC/datapath/accumulator 및 full-lane 오류 | **CONFIRMED: 연구·보호 목표; 최신 분석 범위 D20** | 전체 PU 중 물리 lane1개의 영구 결함을 전체 GEMV의 data/checksum 재사용에 고정. PU 전체 고장은 이번 primary 목표에서 제외. 구체적 gate fault catalogue·native footprint와 정정 보장은 OPEN |
| 공유 입력 x의 저장·전달 | **초기 W/R 보호 주장 밖; 정상 또는 별도 보호 경계** | 실제 별도 보호 구현은 OPEN. 오류 시 \(\Delta z=C\Delta y\)로 residual이 0일 수 있음 |
| Scale/config/threshold metadata/verifier | 초기 주입 대상 밖의 정상 동작 가정 | 실제 신뢰·보호 경계 구현은 OPEN; 이미 보호된 것으로 단정하지 않음 |
| 주소 decoder·열 선택·공유 제어 오류 | **초기 주 대상 제외** | 기존 selector 반례는 추상적 경계 분석이며 LPDDR6 물리 fault 경로·채택 대상의 증거가 아님 |
| Adjacent/region/row/column/pin/chip, 영구 stuck cell, cell+MAC 중첩 | 초기 필수 대상 아님 | 확대는 별도 결정. 독립 두 cell은 후속 decoder 오정정 stress 후보 |
| PUM sensing·carry·임시 row·bitline 및 연산 이동 | **동작별 위험 분석은 사용자 요청; 보호 catalogue/보장은 OPEN** | 각 site의 최종 data/checksum footprint와 보호 방법을 분석한 뒤 범위를 구체화. 모든 PuM fault를 기존 정정 보장에 자동 추가하지 않음 |
| RowHammer | **CONFIRMED: 제외** | 기존 결정 유지 |

초기 cell 위치는 지정한 W/R 저장 bit 중 균일 선택하고 모든 bit 위치를 포함해 층화 보고한다. Retention은 charged→discharged이며 논리 방향은 true/anti-cell에 따라 1→0 또는 0→1이다. 대상 layout을 모르면 방향별 사례를 분리하며 실제 50:50 분포를 가정하지 않는다. 노출 cell과 실제 bit 손상 조건부 표본의 분모도 구분한다.

단일 W bit 오류는 이상적인 GEMV에서 \(\Delta y_i=x_j\Delta w_{ij}\)로 전파된다. 이는 단일 출력 오류의 출발점이며 FP threshold·정정 안전성 보장이 아니다. R bit 오류도 실제 checksum 계산에 전파시킨다. 손상된 W로 R을 재생성해 정상 reference로 삼지 않는다.

핵심 측정 단위는 다음이다.

\[
\text{fault 위치·종류·지속성}
\longrightarrow
\text{한 보호 그룹에서 손상되는 출력 symbol 수와 분포}.
\]

비트 오류 개수, 물리적 fault 개수, 오류 출력 개수를 서로 바꾸어 쓰지 않는다. 실제 근거 없이 독립 Poisson·독립 retry 성공 확률을 채택하지 않는다. Cell 밀도, refresh/온도·재발 시간, LPDDR6 FIT/BER, 저장 repair와 retry 정책은 OPEN이며 기존 논문 수치를 PIEC 측정치로 복사하지 않는다.

## 7. Arithmetic and Precision — 산술 조건

### FP 경로

**CONFIRMED 방향:** 초기 FP8 GEMV에서 기존 FP8 MAC 유지 + 고정밀 checksum 두 개 + 유일 후보 정정을 선택했고, 이후 V-ABFT를 참고한 FP 대응을 논의했다. [C00, C02; R03]

초기 두 checksum 선택은 이전 검토를 설명한다. **현재 연구 기준 r=3**은 그룹당 독립 논리 검사식 수이며 물리 checker lane 수가 아니다. 구체적 checksum/accumulator/신드롬 비트폭과 FP8 비트 동일성은 미정이다. FP의 반올림·format·scale에 따라 정확한 코드 보장 적용 범위가 달라진다.

- 정상 rounding에 따른 verification difference와 실제 fault를 구분하는 threshold가 필요하다.
- 입력·checksum·accumulator·검증·출력의 정밀도, 연산 순서, scale·quantization·saturation 위치를 먼저 정한다.
- 출력 quantization 이전 검증은 참고할 후보다. V-ABFT의 실험 결과를 모든 FP8 연산의 엄밀한 정정 보장으로 확장하지 않는다.
- FP에서 위치나 크기 추정이 불확실하면 retry로 보내는 정책을 검토한다.
- **CONFIRMED 방향 (2026-10-08):** threshold는 사전에 정해 metadata에서 읽으며 기존 checksum correction을 유지한다. rounding용과 모델 tolerance용 두 threshold를 필수로 구현하지 않는다. [D10–D12]
- **OPEN / 후속 검증 유예:** 최종 데이터 타입, 조건별 threshold 수치·보정 방법, residual 집계/scale, 품질 허용량, 정정 안전성, bit-exact 복구 요구. GPU sim을 포함한 대형 시뮬레이터 검증으로 남겼다. [D13]

### R coefficient bit 폭 sweep — 확정한 연구 방향과 미확정 구현

**CONFIRMED D23:** PIM과 PuM의 논리 checksum 3개 기준으로 저장된 R=CW 계수의 폭 b_R=13,14,15,16,17 bit와 더 넓은 후보(필요시 18/24/32 bit 등), 공통 폭과 row별 혼합 폭을 비교한다. 사용자는 최적 폭이나 특정 FP 포맷·물리 bit packing을 선택하지 않았다. R의 폭, checksum MAC의 누산 폭, Cy-z 신드롬 폭, 출력 폭을 혼동하지 않는다. 예를 들어 G=30, signed INT8, C행=(1,i,i²)에서 **정확한 정수 R**에는 행별 13/17/22 bit가 필요하다. 따라서 13~17 bit가 항상 r=3을 정확히 구현한다는 뜻이 아니다. PUM bit-serial bit-plane/명령·복원 비용과 PIM MAC 확장·전송·패딩을 함께 비교한다. 계수 rank와 faultable checksum 결과 및 threshold 검증은 OPEN이다. [상세 노트](10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#6-사용자-결정-그룹당-checksum-row-3개와-bit-폭-탐색).

### 사전 metadata threshold — 확정한 방향과 미확정 구현

- 하나의 허용 threshold T를 사용해 residual이 T 이하이면 결과를 사용하고, T를 넘으면 checksum 기반 correction을 시도한다. 정정 불가능하거나 불확실하면 retry한다. residual 집계와 decoder의 승인 조건은 아직 미정이다.
- T는 복구 시작 기준이다. 정정량은 checksum으로 추정한 오류량이며 T 자체를 빼거나 range 대표값으로 치환하지 않는다.
- 정상 rounding 수준과 task tolerance는 사전 평가에서 구분할 수 있지만, 실행 중 별도 두 기준을 요구하지 않는다. 사전 고정 scale로 여러 checksum을 비교하는 것은 두 종류의 tolerance를 채택하는 것과 다르다.
- tensor/layer/dtype/value-range별 table, 공유 profile ID, 구체적인 bit width·검증 위치는 구현 후보이며 아직 확정하지 않았다.
- **검토한 구현 후보:** host가 사전 T/profile을 선택해 memory controller를 통해 DRAM에 전달하고 DRAM은 보관·비교한다. 명령/register·설정 단위는 미정이다. V-ABFT도 host 생성/고정 weight 통계 재사용이 가능하므로 DRAM 통계 회로 제거를 모든 V-ABFT 대비 고유 이점으로 주장하지 않는다. [C07]
- **후속 연구 / 미검증:** weight 크기·scale·outlier·부호/상쇄·행/채널 분포와 입력 조건에 따라 T 및 공유 profile 가능성이 달라지는지 평가한다. 고정 weight는 사전 보정에 반영할 수 있으며 실행 중 통계 계산을 요구하지 않는다. profile 분할과 수치는 아직 선택하지 않았다. [D14, C07]
- 상세 논의: [사전 threshold 연구 노트](10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md). 후속 검증: [실험 큐 EXP-20261008-03](30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation).


### 정수·modular 경로

**PROPOSED:** 정수 GEMV로 decoder와 replay correctness를 먼저 확인한다. FP 연구 방향을 대체하는 결정은 아니다.

- 정상 연산의 overflow가 checksum 관계를 깨지 않도록 모든 중간 범위를 계산한다.
- Checksum coefficient는 원래 weight보다 넓어질 수 있다. bit-serial PUM에서는 계산 시간까지 늘어날 수 있다.
- 작은 modulus \(p\)에서는 \(\delta=kp\)가 보이지 않을 수 있으며, syndrome은 기본적으로 \(\delta\bmod p\)만 알려 준다.
- residue를 찾았다는 사실과 원래 INT32 출력을 정확히 복구했다는 사실은 다르다.
- modulus·복원 범위·추가 검증·재실행 조건을 확정하기 전에는 임의 크기 lane 오류의 정정을 주장하지 않는다.

## 8. Correction and Retry — 검토 중인 복구 흐름

**CONFIRMED:** 정정 불가능하면 retry. 아래의 구체적인 상태 관리와 판단 절차는 **PROPOSED**다.

1. 검증 전 출력은 다음 연산에 확정·노출하지 않는다.
2. FP 사전 threshold 방향에서는 residual이 저장한 허용 기준 T 이하이면 출력 group을 사용한다. 이것은 모든 통과 결과가 무오류라는 보장이 아니며 품질 검증은 후속 과제다.
3. 불일치 시 허용한 오류 모델 안에서만 정정을 시도하고, 오정정 방지 조건을 통과한 경우 승인한다.
4. 그 외에는 검증된 시작 상태를 복원한 뒤 해당 구간을 재실행한다.
5. 반복 실패 시 원인을 분리해 데이터를 재로딩하거나 실행 영역·방법을 바꾸고, 복구 한도를 넘으면 오류를 보고한다.

**구분해야 할 세 가지:**

- **일시적 계산 오류:** accumulator와 임시 상태를 초기화하거나 checkpoint로 복원한 후 재실행.
- **지속적인 저장 오류:** 출력 정정만으로 weight가 복구되지 않는다. 정상 원본에서 reload하는 등의 수단이 필요하다. 현재 OD-ECC를 사용하는 복구가 채택된 것은 아니다.
- **지속적인 lane·PUM 오류:** 같은 위치·조건의 반복 실행이 다시 실패할 수 있다. 재실행의 조건부 재실패율을 측정한다.

PUM primitive는 원본·임시 row를 바꿀 수 있으므로 명령 재발행만으로 retry가 완성된다고 가정하지 않는다. 누적 구간을 복원하지 않고 다시 MAC하면 정상 기여분까지 중복해서 더할 수 있다.

**OPEN:** checkpoint 위치, 보존 입력, retry 단위·상한, weight reload 비용, 영구 lane fault 처리, host fallback 여부.

## 9. Experimental Setup and Results — 확인된 산출물

### PIEC 현재 구현

| 항목 | 현재 상태 |
|---|---|
| 최종 simulator / repository / 실행 명령 | 미정 또는 확인되지 않음 |
| 최종 baseline architecture / 데이터 타입 / code | 미정 |
| 실제 PUM primitive fault injection | 완료 기록 확인되지 않음 |
| FP decoder·threshold calibration | 완료 결과 확인되지 않음 |
| 상태 복원·retry 구현 | 정수 T=0 software 모델의 제한된 repair/readback/retry 완료; native PIM/PuM 구현 OPEN |
| PIEC 성능·면적·전력·잔류 SDC | 입증된 결과 확인되지 않음 |

### 완료된 정수 software 증거 — 2026-10-21 확인

[완료 campaign README](30_experiments/2026-10-11_single_cell_mac_recovery/README.md)와 현재 queue를 main ada0149ac346caa61d0fe33d098f9755e9c74827에서 확인했다. EXP-20261008-01/02의 지정된 exact/operation-level campaign 및 EXP-20261011-01/02의 아래 범위는 DONE이다.

- EXP11-01: W8/R16, 정확한 정수 T=0, K64/K128; primary policy records244,480개, 보고된 wrong publication/misrepair0, 재발5376개는 제한된 복구 소진 후 DUE.
- EXP11-02: Stage0/K32만 DONE; physical initial executions10,710개, paired outcomes19,725개. 지원 후보6개에서 보고된 wrong publication/DUE/storage write0. 이전 K64 확장은 미실행.
- 정수 toy보다 발전한 제한적 software 증거지만 독립 물리 오류율 표본, FP8/PuM/전체 native 보호 또는 end-to-end 성능 입증이 아니다. 이번 기록에서 재실행·독립 재검증하지 않았다.
- 10월17–21일 새 report20개와 queue 제안이 추가됐으나 새 campaign 결과는 없다. D2·storage authority·indexed raw repair·capture reuse는 각 보고서의 조건부 분석/PROPOSED다. 10월20일 review는 PARTIAL로 보존한다.

### 기존 참고용 toy ABFT 실험

**REFERENCE — 과거 확인 기록:** 문서 v0.1 작성 당시 `PIMAT_ABFT_fault_sim.cpp`, `PIMAT_ABFT_fault_sim_sample_output.txt`의 코드 앞부분과 sample output을 확인했다. 두 파일은 2026-10-08 기준 이 GitHub 저장소에 없으며, 아래 수치는 이 저장소만으로 재현할 수 없다. 기존 산출물을 읽은 것이고 이번 문서 작성에서 재실행하지 않았다. PinMAT 계열의 참고 모델이며 현재 PIEC의 구현 완료로 간주하지 않는다. [R08–R09]

- Sample 설정: \(p=65521,\alpha=17,m=32,r=2,k=64\), fault mode별 20,000 trials, seed 1.
- Decoder의 centered lift 범위: \([-32760,32760]\).
- 2,096,640개 nonzero single-output **유한체 오류**의 exhaustive syndrome check 통과 기록이 있다. 임의 INT32 오류의 정확한 정정 증명은 아니다.

| Sample fault mode | CE | SDC | 해석 |
|---|---:|---:|---|
| mac-bounded-delta | 100% | 0% | 제한한 오류 크기 범위의 결과 |
| mac-bit | 46.835% | 53.165% | 큰 INT32 오류에서 modulo 크기 aliasing 노출 |
| weight-row-burst | 99.365% | 0.635% | 이 모델에서도 무제한 저장 오류 정정은 아님 |
| two-output | 0% | 0.050% | 나머지 99.950%는 DUE. 두 checksum의 다중 오류 오정정 사례 |

비율은 **각 mode의 전체 trials 기준**이다. 이 합성 fault 분포를 실제 DRAM 오류율·FIT·실제 workload SDC로 해석하지 않는다.

## 10. Next Actions — 연결된 실험 순서

**2026-10-29 우선:** [D27 집중 지시](10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md)에 따라 별도 정정기 기준 M,N,t,g,L 비교표와 선택 기준을 먼저 완성한다. 아래 D24/과거 구현 순서는 역사적 기록이며 현재 우선순위나 실행 지시가 아니다.

**최신 연구 방향 D24:** PIM은 진단 전 SECDED와 진단 후 erasure 정정+DED를 그룹별 data/checksum 손상 지지집합·독립 진단 조건과 함께 분석한다. PuM은 연산·migration 단계에서 q_g와 공통 참조 오류를 추적해 정정 성공 사건 비율 대 총 비용을 최적화한다. 두 경로에서 그룹당 r=3, R 저장 폭 13~17 bit 이상 비교를 유지한다. 이번 요청은 GitHub 연구 목표 기록이며 실험 실행/예약 상태 변경이 아니다.

**기존 우선 분석 D20/D23:** 전체 PU 중 단일 영구 MAC lane을 고정하고 W의 M×K/x 길이 K 및 data/checksum 전체 재사용으로부터 **그룹당 r=3** 기준 보호 그룹·총 R 행수·13~17 bit 및 이상 폭별 정정/검출·비용을 비교한다. PU 전체 고장으로 확대하지 않는다. [10월22일 차원·재사용 인계](10_workspace/active/2026-10-22_single_lane_gemv_reuse.md)

계속 유지하는 PuM 과제는 **각 동작→fault site→최종 data/checksum footprint→보호/복구 행동→전체 비용**의 표다. [D19, 동작별 인계](10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md)와 중간 checksum 검증 아이디어는 최신 footprint/경계 분석에 연결한다.

아래 구현 순서는 **PROPOSED**다. 아직 구현 완료 체크리스트가 아니다.

| 순서 | 달성할 목표 | 다음 단계로 넘길 산출물 |
|---|---|---|
| 1 | 대상 아키텍처·kernel·산술을 정하고, fault가 출력 몇 개로 전파되는지 확인 | mapping, fault scope, 보호 그룹, 오류 출력 분포 |
| 2 | 그 분포와 redundancy budget에 맞춰 checksum·decoder의 보장 범위 검증 | 정상·단일·다중·checksum 오류 결과와 오정정 반례 |
| 3 | 검출 전용+replay와 제한적 정정+replay를 같은 kernel에서 비교 | 복원 절차, reload, 반복 실패율, replay율 |
| 4 | 보호의 전체 비용과 잔류 오류를 평가 | 정상 실행 비용, 평균·tail latency, 전송·저장·복원 비용, SDC/DUE |

비교 후보는 무보호, 검출 후 replay, 제한적 정정 후 replay, 반복 실행, 적용 가능한 기존 ECC 기반 보호다. 같은 arithmetic kernel과 fault model을 사용한다.

성능뿐 아니라 **틀린 결과를 정상으로 승인한 비율**과 **오정정 후 승인된 비율**을 따로 기록한다. PUM 내부 fault를 평가할 때 최종 출력만 뒤집는 실험으로 대체하지 않는다.

**CONFIRMED — 후속 과제로 유예 (2026-10-08):** 사전 threshold의 조건별 선정·품질 영향·정정 안전성 검증은 GPU sim을 포함한 대형 시뮬레이터에서 나중에 수행한다. 작업 범위와 수치는 아직 미정이며 현재 대화나 야간 작업에서 자동 실행하지 않는다. 기록은 실험 큐 EXP-20261008-03에 연결한다.

## 11. Open Questions and Superseded Directions

### 우선 결정할 질문

현재 답할 질문은 §0·D27의 그룹 크기·checkpoint 선택과 외부 정정기의 비용 민감도다. 다음 목록은 과거 미해결 질문 보관용이며 FP/erasure/retry 재개나 PuD 내부 정정 우선 구현을 뜻하지 않는다.

1. LPDDR6-PIM의 디지털 PU를 주 대상으로 유지할지, PUM을 주 대상으로 삼을지, 둘을 공통 모델로 비교할지?
2. 최종 FP 타입·정밀도와 정수 correctness 모델의 역할은 무엇인가?
3. 확정한 W/R single-cell 및 현실적인 MAC/lane fault가 한 codeword의 몇 symbol 오류로 전파되는가? 구체적 MAC 주입 catalogue와 footprint는 무엇인가?
4. OD-ECC redundancy의 실제 사용 가능 공간에서 **r=3**을 물리적으로 어떻게 구현하고, 13~17 bit 및 이상 중 R row별 저장·누산·신드롬 폭을 어떻게 선택할 것인가?
5. 어떤 오류 집합에서 정정을 승인하고, 어떤 경우 retry·reload해야 하는가?
6. 초기 W/R 보호 주장의 정상/별도 보호 입력 x 경계를 어떻게 구현할 것인가? Scale·metadata·verifier의 정상 가정과 replay checkpoint는 어디에 둘 것인가?

### 바뀌었거나 현재 설계로 사용할 수 없는 내용

| 내용 | 현재 처리 |
|---|---|
| OD-ECC를 유지한 채 ABFT를 추가하는 초기 검토 | **SUPERSEDED:** 2026-10-06의 OD-ECC 미사용·redundancy 재사용 방향 우선 |
| PinMAT의 MAT 구성·MAC 수·CXL 용량·성능·면적·전력 설정 | **REFERENCE:** PIEC의 configuration·결과로 복사하지 않음 |
| Checksum 두 개면 임의의 lane fault를 안전하게 복구한다는 해석 | 보장 조건 누락. 출력 수·산술 범위·checksum 오류·오정정을 검증해야 함 |
| Checksum 3개/4개, SIMDRAM/MIMDRAM, 구체적인 tile 크기 | **변경:** 그룹당 r=3 연구 기준은 D23에서 CONFIRMED. r=4, 실제 포맷/폭·물리 checksum lane 배치·PuM 모델·tile 크기는 OPEN/PROPOSED |
| 모든 오류는 같은 명령을 한 번 더 보내면 해결된다는 해석 | 상태 복원·지속적인 데이터/하드웨어 오류 처리를 분리해야 함 |
| ABFT 검출·retry 자체가 최초라는 주장 | 관련 선행연구 검토 전에는 사용하지 않음 |
| RangeGuard 대표값 대체를 PIEC correction에 도입 | **사용자 제외:** checksum 기반 correction 유지. RangeGuard는 수치 중요도 중심 보호 원칙의 참고다. |
| 정상 rounding용·모델 tolerance용 두 실행 threshold가 필수라는 해석 | **SUPERSEDED:** 단일 허용 threshold 방향. 보정·평가에서 두 오차 원인을 구분하는 것은 가능하다. |
| 이번 threshold 검토에서 바로 calibration/sweep 실행 | **사용자 유예:** GPU sim·대형 시뮬레이터의 후속 과제. |
| 선행연구의 모든 fault와 selector/주소·제어 반례를 PIEC 필수 대상으로 확장 | **SUPERSEDED — 2026-10-10:** 초기 W/R single-cell + MAC 범위로 제한. 기존 반례는 보호 경계 참고이며 물리 fault 경로 검증이나 채택 결정이 아님. |

## 12. Sources — 자료와 역할

PDF 쪽수는 **파일의 물리적 PDF 페이지 번호(1부터)**다. 문헌의 주장과 PIEC의 결정을 구분한다. 아래 자료의 게시·채택 상태를 별도로 확인한 것은 아니다.

원래 첨부 파일명과 GitHub 경로는 다를 수 있다. R01–R07의 저장소 경로는 [참고자료 색인](50_references/README.md)에 연결했다. R08–R09는 현재 저장소에 없는 과거 외부 산출물이며 PIEC 실행 결과로 승격하지 않는다.

| ID | 자료 | 이 연구에서 참고할 내용 |
|---|---|---|
| R01 | `JC426^20241204^1891.99^Micron^LPDDR6_Specification.pdf` | 첨부 2024-12 버전. Packet·metadata: PDF p. 43, Link ECC: pp. 412–413, OD-ECC: p. 419 |
| R02 | `tg426_9^20260317^1899.99^Micron^LPDDR6_PIM_Standard_DRAFT.pdf` | 2026-03-17 제안 초안. Bank–PU: p. 13, lane 구성: pp. 18–20, OD-ECC 경로: pp. 35–36, RAS: pp. 54–55. 최종 표준으로 취급하지 않음 |
| R03 | `v-ABFT.pdf` | FP/mixed precision verification difference와 threshold, 출력 quantization 이전 검증. PUM 물리 오류·무제한 정정 보장 자료는 아님 |
| R04 | `ECC_Enabled_Reliable_and_Performant_Processing-in-Memory.pdf` | Bank-local detection, rank-level correction·write-back 후 retry: pp. 4–5. Cell/retention 및 신뢰성 모델: pp. 2, 7–8; bit/burst 평가: p. 10. 초기 cell 모델의 근거이나 전체 long-term DIMM taxonomy·rate·복구 방식은 채택하지 않음 |
| R05 | `RangeGuard.pdf` | RID 범위 복원·대표값 대체: pp. 1–3; SE/adjacent/region/full-block fault 평가: pp. 9–10. 초기 cell 공간 모델 참고. 대표값 대체와 DDR5 post-OD-ECC fault mixture는 PIEC에 채택하지 않음 |
| R06 | `_ISCA_27__PinMat.pdf` | ABFT 기본식: pp. 1–2, MAT·checksum 배치 및 modular 구성: pp. 5–7. 참고자료만 사용 |
| R07 | `Newton_A_DRAM-makers_Accelerator-in-Memory_AiM_Architecture_for_Machine_Learning.pdf` | Bank 근처 디지털 MAC·buffer, 입력 broadcast·reuse, tiling·명령 구조: pp. 3–5 |
| R08 | `PIMAT_ABFT_fault_sim.cpp` | 기존 참고용 유한체 decoder와 integer lift 한계. 코드 도입부 확인 |
| R09 | `PIMAT_ABFT_fault_sim_sample_output.txt` | 기존 합성 fault 실험의 설정·CE/DUE/SDC. 전체 sample output 확인 |
| R10 | [ApproxABFT, arXiv:2302.10469](https://arxiv.org/html/2302.10469v5) | 작은 checksum 불일치의 복구 생략과 layer별 threshold/block 조정 선행연구. 사전 tolerance threshold 자체만으로 신규성을 주장하지 않는다. 상세 비교는 현재 연구 노트에 기록. |
| R11 | [AVATAR, DSN 2015](https://istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf) | VRT의 high/low retention 상태와 시간에 따라 변하는 active weak-cell pool: pp. 1–2. 단기 fixed-cell 모델과 전체 VRT 시간 모델을 구분하며 실측률을 LPDDR6에 복사하지 않음 |
| R12 | [BEER, arXiv:2009.07985](https://arxiv.org/pdf/2009.07985) | Raw retention charge loss, true/anti-cell 논리 방향 및 칩별 layout 차이: pp. 4, 7. Raw cell fault와 OD-ECC 이후 오류를 구분 |
| R13 | [SIMDRAM extended abstract](https://arxiv.org/html/2012.11890v1) | 수직 bit-serial column lane 및 MAJ/NOT. PIEC GEMV 전체 fault containment나 선택 아키텍처의 증거가 아님 |
| R14 | [Ambit / In-DRAM Bulk Bitwise Execution Engine](https://arxiv.org/html/1905.09822v3) | 파괴적 TRA·scratch·초기화와 기존 ECC의 Boolean 연산 호환 한계 |
| R15 | [Count2Multiply author paper](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf) | §VII의 XOR-embedded primitive checking·row-wise ECC·checkpoint restart. 해당 fault model의 비교 대상으로 검토 |
| R16 | [PuDGhost official talk](https://people.inf.ethz.ch/omutlu/pub/PuDGhost-isca26-talk.pdf) | 비활성 행·동시 연산 column 데이터의 간섭. Talk/abstract 확인 범위이며 full paper 원문 전체 확인을 뜻하지 않음 |
| R17 | [Samsung ISCA2023 PIM tutorial](https://prism.sejong.ac.kr/dossa-5/dossa_paper/invite2_ISCA2023_tutorial_DOSSA-5_Samsung_PIM_release.pdf) | PDF pp.16–17, HBM PU의16-lane FP16 SIMD multiplier/adder 구성 |
| R18 | [SAITPublic/PIMSimulator, fixed commit3703d1f19c8f027360cc33a3243eb271e3bb6898](https://github.com/SAITPublic/PIMSimulator/tree/3703d1f19c8f027360cc33a3243eb271e3bb6898) | PIMKernel.cpp의preloadGemv/computeGemv와 KernelTestCases.h의fp16ReduceSum 확인. Simulator 전체 fault campaign 실행 증거가 아님 |
| R19 | [AME-PIM, arXiv:2604.27808v1](https://arxiv.org/html/2604.27808v1) | §§2.1/2.3/3.2.5/5의 HBM 구조·outer-product 및 기존 inner-product reduction 비교. PIEC 매핑/정정 보장의 증거가 아님 |
| R20 | [Tonchev coding theory notes](https://pages.mtu.edu/~tonchev/Coding-Theory-Tohoku-June-09) | Theorem2.12/2.16, parity-check 열 독립성과 distance 상한. 이번 D/M 수식은 조건을 명시한 자체 도출 |

**추가 비교 후보:** MIMDRAM·PULSAR는 구체적인 원문·매핑 검토가 남아 있다. SIMDRAM extended abstract·Ambit·Count2Multiply의 관련 절과 PuDGhost talk/abstract는 10월21일 논의에서 확인했으며, 자료별 열람 범위와 source-backed 사실/설계 추론은 [상세 인계](10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md)에서 구분한다.

### 확인된 관련 대화

아래는 검색으로 확인한 대화의 날짜와 주제다. 제목이 확인되지 않은 대화에 임의 제목이나 링크를 만들지 않는다.

| ID | 날짜 (KST) | 확인한 내용 |
|---|---|---|
| C00 | 2026-09-23 | FP8 GEMV·checksum 두 개의 검증 차이와 정정 보장 질문. 기존 FP8 MAC 유지 + 고정밀 checksum + 유일 후보 정정 방안 선택 |
| C01 | 2026-09-29 | PIM reliability·ABFT 연구 시작, 개념 학습, ECC와 ABFT의 역할·검사 위치 |
| C02 | 2026-10-02 | V-ABFT·FP 대응, LPDDR6-PIM 적용, 초기 OD-ECC 유지 검토 |
| C03 | 2026-10-06 오전 | OD-ECC redundancy 재사용, lane 전체 오류 목표, retry 허용, RowHammer 제외. Checksum 3개/4개는 assistant 제안 |
| C04 | 2026-10-06 오후 | PinMAT을 참고자료로 제한, PUM 적용 가능성 검토, 오정정·공통 입력 오류·상태 복원·checksum 비용 논의 |
| C05 | 2026-10-07 | Context 파일 생성 요청, 다른 프로젝트 대화 반영, 수동 파일 교체 방식 |
| C06 | 2026-10-08 오후 | RangeGuard 관점의 사전 threshold 논의. 대표값 대체 제외·checksum correction 유지·metadata 기반 단일 허용 기준을 명확히 했고, tensor/값 범위 등 조건별 검증은 GPU sim·대형 시뮬레이터 후속 과제로 유예. 사용자가 GitHub 기록을 명시적으로 요청. |
| C07 | 2026-10-08 16:41–17:11 | Host의 사전 threshold 선택·전달 후보, V-ABFT도 host에서 threshold를 생성할 수 있다는 비교 조건, weight 및 입력에 따른 profile 의존성을 논의. 사용자가 후속 연구 필요성과 GitHub 기록을 요청. |
| C08 | 2026-10-10 오후 | 사용자가 과도한 fault 범위를 우려하여 선행연구 기반 범위를 먼저 정하도록 요청. W/R raw single-cell의 한 번 손상·같은 weak cell 재발, 공통 입력 경계 및 MAC 추가 범위를 설명한 뒤 사용자가 “좋아 그럼 그렇게 github에 적어줘”로 채택·기록을 승인. 실험 실행은 요청하지 않음. |
| C09 | 2026-10-13 | 그룹별 보장·전체 비용 탐색을 GitHub에 인계하고 새 자동화를 만들지 말라고 요청. 실제 low-cost G/r 선택과 실험 실행은 미확정. |
| C10 | 2026-10-16–17 | OD-ECC 공존/대체 비교, 계수와 distance, detection/correction 오정정, LP6 4-lane 조건부 bound, 최초 진단과 remembered erasure를 설명. 구체적인 진단/code 구성은 선택하지 않음. |
| C11 | 2026-10-21 | PuM 각 동작의 위험 및 보호 가능성 분석과 ABFT 적용 모양을 요청. 이어 최근 논의·현재 밤연구 현황의 GitHub 갱신을 명시적으로 요청. |
| C12 | 2026-10-22 | LP6/HBM의 PU·MAC lane 용어 및 전체 PU의 lane1개 고장 범위를 명확화. 이어 PU 전체 고장을 우선 제외하고 큰 W의 전체 GEMV에서 lane 재사용과 W/x dimension을 반영해 분석·GitHub 업로드하도록 명시 요청. |
| C13 | 2026-10-23 | 그룹별 단일 정정/두 오류 검출과 checksum lane 전용·erasure를 논의한 뒤, 사용자가 물리 MAC lane 추가를 허용하고 30+2/32+2 두 안의 병렬 비교 및 GitHub 반영을 명시 요청. |
| C14 | 2026-10-23 | 두 체크섬을 유지하며 영구 lane의 신뢰 가능한 진단 후 erasure 복구와 추가 오류 검출의 결합을 질문하고, 이어 MAC unit(PU)마다 checker lane1개를 추가하는 물리32+8도 비교해 GitHub에 기록하도록 명시 요청. |
| C15 | 2026-10-23 | 신드롬 3개의 검출과 1개 정정 시 오정정 가능성을 재확인한 뒤 그룹당 checksum row 3개를 연구 기준으로 채택. PIM/PuM에서 checksum bitwidth 13~17 또는 그 이상을 조절해 최적치를 찾도록 GitHub 기록을 명시 요청. |
| C16 | 2026-10-23 | PIM의 목표를 영구 lane hard error에 대한 SECDED / erasure+DED로, PuM의 목표를 세분 그룹을 통한 연산·migration 오류 정정 최대화로 구분할지 논의. 조건부 수식과 fault-support·비용 경계를 설명한 뒤 사용자가 GitHub 업로드를 명시 요청. |

## 13. Manual Update — 다음 세션에서 사용할 방법

대화 시작 시:

> 프로젝트의 RESEARCH_CONTEXT.md를 읽고 현재 결정·가정·미확정 사항을 기준으로 이어가 줘. 오늘 할 일은 [작업 내용]이야. 필요한 참고자료의 원문도 확인해 줘.

대화 종료 시:

> 오늘 내가 확정한 결정과 검증된 결과만 RESEARCH_CONTEXT.md의 현재 상태에 반영해 줘. 제안은 PROPOSED로 남기고, 바뀐 이전 방향은 SUPERSEDED에 기록해 줘. Change Log에 날짜와 변경 이유를 추가한 전체 수정본을 줘.

수동 교체 시 같은 파일명으로 최신본 하나를 유지한다. 새 파일을 업로드했다는 사실이 다른 도구·로컬 코드·외부 원본을 자동 갱신한다는 뜻은 아니다.

## 14. Change Log — append-only

### 2026-10-07 — v0.1 생성

- 현재 대화와 확인 가능한 관련 이전 대화, 참고 PDF를 종합해 최초 context 작성.
- 초기 FP8 대화의 고정밀 checksum·유일 후보 정정 선택을 복원하고, 구체적인 정밀도·정정 보장과 구분.
- OD-ECC redundancy 활용, retry 허용, RowHammer 제외, PinMAT 참고자료 제한을 현재 사용자 결정으로 기록.
- LPDDR6-PIM 기반 논의와 PUM 적용 검토를 구분하고, 최종 아키텍처·checksum 개수·데이터 타입은 미정으로 유지.
- 두 checksum의 오정정, 공통 입력 오류, modular 복원 범위, 상태 복원 기반 retry 조건을 보존.
- 기존 toy sample 결과를 현재 PIEC의 검증 결과와 분리해 기록.

### 2026-10-08 — v0.2 저장소 정합성 점검

- GitHub 작업과 ChatGPT 프로젝트 업로드 사본의 갱신 경로를 구분.
- R01–R07의 실제 저장소 경로를 색인에 연결하고, R08–R09가 현재 저장소에 없다는 재현 한계를 명시.
- D00–D09, 연구 방향, 미확정 설계와 기존 toy 수치는 변경하지 않음. Nightly 복구 및 자동화 상태는 `10_workspace/CURRENT.md`와 감사 기록에서 관리.

### 2026-10-08 — v0.3 GitHub 저장 승인 원칙

- 사용자 요청에 따라 아이디어·분석·연구 노트의 GitHub 업로드는 명시적 저장 요청 또는 논의 후 구체적인 저장 제안에 대한 승낙이 있어야 한다고 기록.
- 기록이 유용하면 사용자에게 물어볼 수 있으나 승낙 전에 저장하지 않으며, main 직접 쓰기 지시와 저장 승인 범위를 구분.
- 기존 연구 결정 D00–D09와 연구 내용은 변경하지 않음.

### 2026-10-08 — v0.4 사전 threshold 방향 및 후속 검증 유예

- 사용자 확인에 따라 D10–D13을 기록: checksum correction 유지, 대표값 대체 제외, 사전 metadata 단일 허용 threshold, GPU sim·대형 시뮬레이터 검증 유예.
- 정상 rounding과 task tolerance의 분석상 구분을 두 실행 threshold의 필수 요구로 해석하지 않도록 수정.
- threshold 수치·metadata 형식·안전성·품질·성능은 미정/미검증으로 보존하고, 상세 노트·인계·실험 큐를 연결.
- ApproxABFT의 유사 선행 아이디어를 참고로 기록하며 신규성이나 PIM 효과를 입증한 것으로 처리하지 않음.
- 이번 저장은 사용자의 명시적 업로드 요청에 따른다. 예약 작업의 시간·활성 상태·지시문은 수정하지 않음.

### 2026-10-08 — v0.5 host 전달·weight 의존성 후속 연구

- 사용자 요청으로 D14와 C07을 기록하고 기존 노트 및 EXP-20261008-03을 확장.
- Host의 사전 profile 선택과 V-ABFT 통계 기반 생성의 차이, host 생성/weight 통계 재사용 baseline의 필요성을 명시.
- 실제 weight 구성·입력 조건별 T/profile 공유 가능성과 모델/정밀도/scale 변경 시 유효성을 후속 연구로 기록.
- 수치·프로토콜·품질 보장은 미확정이며 GPU/대형 시뮬레이터 검증 유예 유지. 실험이나 예약 설정은 변경하지 않음.

### 2026-10-10 — v0.6 초기 fault scope 및 cell 모델

- D15–D17/C08을 기록: 모든 prior-work fault의 합집합 대신 W/R raw single-cell + MAC을 초기 주 대상으로 제한.
- 한 번 발생해 rewrite까지 남는 저장 손상과 같은 weak/retention cell의 재발을 구분하고, polarity·주입 위치·정상 reference·분모 규칙을 연결.
- 공통 입력 x 오류의 ABFT blind case와 초기 보호 주장 밖 경계를 명시. 주소/열 선택·임의 제어 경로를 필수 대상으로 확장하지 않음.
- 출력 correction과 저장 repair/retry를 구분. 구체적 MAC catalogue, 물리 layout, rates, 복구 구현과 보장은 OPEN.
- 사용자 명시적 GitHub 저장 승인에 따라 active note·CURRENT·core 질문/우선순위를 갱신. 기존 실험의 결과·상태, 실험 큐와 예약 설정은 변경하지 않음. Threshold 검증 유예 유지.

### 2026-10-21 — v0.7 동작별 PuM 분석과 erasure·연구 현황 인계

- D18/D19와 C09–C11을 반영: 기존 그룹별 보장/비용 과제에 PuM 동작별 위험·전파·보호 행동 분석 요청을 연결.
- 최초 진단에 필요한 추가 정보와 remembered erasure의 차이, checksum-only lane bounds 및 수치적 syndrome 크기와 Hamming distance의 차이를 기록.
- 최근 문헌 확인 범위를 R13–R16에 색인. 특정 PuM/code/primitive fault 집합이나 OD-ECC 공존 설계를 채택하지 않음.
- 정수 software DONE 범위와 최신 밤연구의 조건부/PROPOSED/PARTIAL 상태를 정합화. 전체 native/FP8/PuM·품질 검증은 미완료.
- 사용자의 명시적 GitHub 갱신 요청에 따른 문서 인계. Queue 실행 상태, 과거 보고서, 완료 산출물, schedule은 변경하지 않으며 deferred FP/T/quality 실행도 승인하지 않음.

### 2026-10-22 — v0.8 전역 단일 영구 MAC lane·GEMV 차원/재사용

- D20/C12: 전체 P=N/2 PU 중 물리 lane1개의 영구 고장을 우선 분석하고 PU 전체 고장은 이번 primary 목표에서 제외한다는 사용자 지시를 반영.
- M 방향 출력 재사용과 K 방향 동일 출력 누산을 분리하고, group-local2checks와 전체 check 행 수를 구분. Data/check가 같은 자원을 재사용하는 조건부 rank/count와 global2checks 상쇄 반례를 active note에 기록.
- LP6/HBM의 실제 lane 단위·기본 inner-product/출력별-lane 후보를 구분하고 native footprint/비트폭/전체 비용은 OPEN으로 보존.
- 가벼운 support-size 산술2048개와 반례1개 확인 및45행 CSV를 기록. Native/FP fault campaign·최종 code 채택·품질·성능 결과로 승격하지 않음.
- 현재 연구 인계를 갱신하며 기존 campaign·queue·schedule과 FP/T/품질 검증 유예는 유지.

### 2026-10-23 — v0.9 기존 lane 전용과 물리 lane 추가 비교

- D21/C13: LP6 기본32 MAC lane에서30+2 예약안과 물리 lane2개 추가32+2안을 둘 다 비교하도록 승인한 사용자 연구 범위를 기록.
- 동일 단일 영구 lane/그룹당 값 최대1개·정확한 H 조건을 두고 M4096의 그룹137/R274 대128/R256, W8/R32 계수 저장 예시26.76% 대25%를 구분. 물리 lane +6.25%를 die 면적·실측 성능으로 해석하지 않음.
- 진단된 erasure와 one-check 재인코딩은 별도 후보이며, checksum 생성 lane과 verifier를 구분. Native LP6 배치·FP threshold·전체 비용은 OPEN.
- 사용자 명시적 GitHub 갱신 요청에 따라 active 비교·CURRENT·OPEN을 연결. 기존 PDF는 전 시점 산출물로 보존, queue/scheduler와 이미 완료된 실험 상태는 변경하지 않음.

### 2026-10-23 — v0.10 PU별 checksum lane 32+8 및 진단 후 erasure 여유

- D22/C14: 기존 30+2·32+2에 물리 checker lane8개를 PU당 하나씩 추가하는32+8도 병렬 비교하도록 승인한 범위를 기록. 8 물리 lane과 그룹당 검사식 수를 분리.
- Local4+1 검출/known-erasure, pair8+2 unknown 단일 정정, global32+8 및 checker pool2를 같은 M4096 기준으로 조건부 비교. r_total local/paired/global8=1024, pool2=256; W8/R32 예시 계수 저장은100%/25%, 실제 area·성능·precision 근거가 아님.
- 두 검사식을 유지하고 고장 lane을 **독립적으로 신뢰 가능하게 진단**한 경우 q_f=s1-f s0 잔여 검사로 erasure 정정 후 같은 그룹의 추가 미지 값 하나를 검출·거부할 수 있다는 exact-syndrome 도출을 기록. 동시 정정·첫 진단·FP threshold 보장은 아님.
- 사용자 명시적 GitHub 저장 요청에 따른 문서와 CURRENT/OPEN 연결. 기존 PDF·완료 실험·queue/scheduler/유예된 대형 검증 상태는 변경하지 않음.

### 2026-10-23 — v0.11 그룹당 r=3 및 PIM/PuM checksum 폭 탐색

- D23/C15: 그룹당 독립 논리 checksum row 3개를 이후 PIM/PuM ABFT 연구 기준으로 확정. 기존 r=2 분석·30+2/32+2/32+8 물리 안은 비교 기록으로 보존하며 r=3 물리 구현은 재설계 대상.
- 저장된 R 폭 13~17 bit와 필요시 더 넓은 폭, row별 혼합 폭을 평가 목표로 기록. FP 포맷·누산·검증·물리 packing/bit-serial 비용은 서로 구분. G30 signed INT8 (1,i,i²)의 exact 13/17/22 bit 사례를 조건부 예시로 추가.
- r=3의 이론적 검출·정정/erasure 분기와 3-symbol 오정정 위험을 문서화. Native/FP/PuM 결과, 실제 정밀도·threshold 수치·최종 hardware와 실험 실행은 미확정; 기존 유예 과제·queue·scheduler 변경 없음.

### 2026-10-23 — v0.12 PIM hard error와 PuM 연산·migration 보호 목표 분리

- D24/C16: PIM은 영구 MAC lane에 진단 전 symbol SECDED, 독립 진단 후 e=1 erasure 정정+추가 미지 오류 2개 검출·거부를 목표로 명시. e=1+t=1 동시 정정 정책과 혼동하지 않음.
- PuM은 실제 연산/이동 전파를 따라 그룹당 q_g≤1을 가능한 한 확보하여 전체 정정 성공 사건 비율을 높이는 방향. 이동된 데이터와 checksum 기준의 공통 손상, 중간 상태 복구 및 bit-serial/이동 비용도 검토. 임의 fault catalogue 확정은 아님.
- R 3개/그룹·13~17 bit 이상 폭 탐색 유지. 이론적 symbol 조건과 실측 FP/PuM 결과를 분리하고, 새 simulation/queue/schedule은 승인·변경하지 않음.

### 2026-10-27 — v0.13 미팅 결정 및 후속 4-lane 확정

- PIM을 Edge/Server 표의 bank당 PU1개와 사용자 지정 PU당 MAC lane4개로 연구한다. 16 banks/subchannel에서 64개 물리 lane, 61+3 그룹을 목표로 한다. Edge의 4-lane 구성은 초안의 확정 명세가 아니며 명령별 동시 동작은 검증 과제다.
- PIM erasure 검증과 FP를 제외하고, PuD는 retry 없이 DEC/TEC·중간 정정 및 MAJ binomial/전파 모델을 탐색한다. 최신 결정은 문서 첫 절이 우선한다.


### 2026-10-27 — v0.14 PuM 보호 비교 및 SEC–QEC/PIM BER 실행 인계

- D25: MIMDRAM+PIEC 대 MIMDRAM+C2M 보호 이식으로 비교 범위를 수정. native C2M counting 비교와 C2M+PIEC 제외.
- PuM SEC/DEC/TEC/QEC와 binomial→실제 F/Q 전파→decoder 결과·CI·goodput 실험을 요청. PIM simulator 선정·throughput은 보류하고 61+3 기능/확률·영구 lane 모델부터 진행.
- EXP-20261027-02/03/04를 사용자 요청에 따른 APPROVED VSC 인계로 등록. 현재 실험은 미실행, 기존 DONE/PROPOSED 항목·스케줄은 보존.


### 2026-10-28 — v0.15 PuDGhost BER와 output 정정 단위

- 사용자 요청대로 native C2M RAW를 XOR-ECC와 구분하고, 기존 same-MIMDRAM 보호 비교를 보존했다.
- output 단위 SEC–QEC, checksum 오류 포함, 그룹·조건부·전체 GEMV 분모와 중간 상태 복원 요구를 기록했다.
- PuDGhost Base9.2e-5의 실제 조건, command/MAJ 계수 정정, virtual C2M count, uniform/paper-pattern XOR 민감도를 재현 가능한 분석으로 저장했다.
- 기존 pilot 게시 상태를 반영했으며 native 실험·새 대형 실행·scheduler 변경은 수행하지 않았다.

### 2026-10-29 — v0.16 별도 정정기 기준 그룹·checkpoint 집중

- D27: 사용자가 밤 연구를 T=0에서 별도 정정기를 사용하는 PuD의 M×N별 g,L 선택 문제로 좁히도록 지시했다.
- PuD 정정 offload는 이후/간헐적 보조 아이디어, T>0는 보류로 명시했다. 외부 정정기·checksum 폭을 포함한 비교표와 선택 기준을 다음 산출물로 구체화했다.
- CURRENT를 간결한 현재 인계로 정리하고 일반적인 대안 탐색 절차를 이 질문 안으로 제한했다. 기존 보고서·실험 결과·승인 상태는 보존하고 새 실행·scheduler 변경은 하지 않았다.


### 2026-10-29 — v0.17 출력 품질·모델 tolerance 및 구현 계획 기록

- D28의 명시적 GitHub 저장 요청에 따라 최근 오류 상쇄, 그룹/전체 확률, 출력 비트/입력 정밀도, 품질 보장 조건과 문헌 비교를 하나의 active note로 정리했다.
- 한 출력 내부 상쇄를 인정하고 exact·quality outcome, DUE/오정정, 반환율과 전체 시도 분모를 분리했다. T=0과 출력 ε는 다른 변수다.
- 실제 decoder 잔류 오류 계측을 첫 최소 후속으로 제안하고 모델 민감도·g,L,h·외부 정정 비용 연결을 명세했다. 원문 확인 범위 및 이전 대화 수치의 미재현 상태를 보존했다.
- CURRENT/core/QUEUE/AGENT_WORKFLOW를 연결했다. 새 모델 품질 실험, 새 하드웨어, 최종 허용치 또는 scheduler 변경은 수행하지 않았다.

### 2026-10-30 — v0.18 작은 g·긴 L의 DEC/TEC 품질 경계와 무정정 비교

- D29: 최종 상대 L2 1% 성공률99/95/90%, raw DUE 출력, 전체 WX/bitplane 구분, 무정정 M0/M1 및 전체 비용을 현재 실험 계약으로 정했다. 2%/3%는 보조 결과로 함께 계산한다.
- EXP-20261030-03의 VSC 구현·제한된 단계별 실행 인계를 사용자 요청으로 승인 등록했다. 실행 계획 생성기는 실제 시뮬레이터가 아니며 서버 실행은 아직 시작하지 않았다.
- 재현 가능한 조건부 bitplane 수학 분석, 기존 작은 fixed-F 기록의 무정정 재분석, 설정/계획 검증을 추가했다. 이를 대형 전체-WX의 실측 경계로 표현하지 않는다.
- 기존 실험과 승인 상태를 보존하고 scheduler를 변경하지 않았다.


### 2026-11-01 — v0.19 CS-1 단일 p 및 SEC/DEC/TEC g,L 확장

- D30: 신규 주 실험 p1.7e-6 고정, 물리 CS calibration과 IID 이전 가정 구분.
- EXP-20261101-01에 DEC 통합 gate와 g2..64/L1..4096 후보, paired baseline/quality/latency/correction/area 지표를 인계.
- 완료/부분 결과 보존, 신규 서버 MC 및 자동 실행 없음.

### 2026-11-04 — v0.20 PuD ABFT GEMV 기준 구조 확정

- D31: 4K²·DEC g4/L4·L8·L12, MIMDRAM식 PuD 전체 트리, DATA/CHECK MAT 분할 병렬 연산과 출력 묶음별 순차 실행을 기본 기준으로 기록.
- 첫 L항 이후 모든 부모/root 검사, 정상 R 전처리·별도 공유 정정·원자적 feedback·raw DUE/no retry 유지.
- 구체적인 MAT 수·묶음/타일 크기와 L12 DAG·폭 및 성능 검증 범위를 구분. 진행 중 실험·설정·scheduler 변경 없이 문서와 CURRENT만 갱신.


### 2026-11-05 — v0.21 PIM SECDED 검토와 지속 게시 원칙

- D32의 PIM 가정·그룹 SECDED 요구와 PROPOSED g13/g29·L/placement를 구분했다. LP6/HBM과 최종 설계는 미정이다.
- 11월4일 동결 계수·폭·정적 매핑·4K 기능 MODEL1920조건 및 generic RTL4구성/88fixture의 실제 결과·분모·한계와 원본 SHA를 보존해 게시했다. balanced 전체4K fault/native/PDK·실모델 결과로 확대하지 않았다.
- D33에 따라 앞으로 큰 PIEC 논의는 별도 매회 확인 없이 main에 기록하도록 10월8일 저장 정책을 해당 범위에서 대체했다. 새 실험이나 scheduler 변경 권한을 추가하지 않았다.
- CURRENT/core/설계/실험 자료와 기존 실제 OPT operand 재사용 경로를 연결했다. 진행 중 PuD 작업·기존 승인 상태는 변경하지 않았다.


### 2026-11-05 — v0.22 PIM MAC와 작은 cell 및 PuD soft 오류 확률 검토

- D34의향후혼합오류평가요구와PROPOSED sweep수치를분리했다. 오류율의단위·기간·결함존재/활성화·물리calibration을구분했다.
- ApproxABFT/ReaLM공개코드/ECC-PIM/PuDGhost와permanent MAC문헌의서로다른분모를원문으로확인했다. 기존p를다른primitive의실측확률로전용하지않는다.
- 노출계산과기존1920case의활성화재집계·48bit/word동치/6dimensioncontrols를추가했다. 새faultMC/native/GPU실행은0회이고기존실험·예약을변경하지않았다.
- H1+다른역할의soft1은SECDED정정범위를넘어DUE가되므로품질·yield·전체검사비용과g/L선택을함께검토하도록기록했다.


### 2026-11-05 — v0.23 사전 게시 승인 복원과 PIM H0/H1 실제 데이터 요청

- D35에 따라 지속 자동 게시를 철회하고 현재 명시적 요청만 게시 승인으로 기록했다.
- D36의 낮은 p_eff 네 점·L>32·실제 decode W/X·부적격 그룹 제외 요구를 EXP-20261105-02에 구체화했다.
- g13/29/61과 q≤1 조건, p0 별도 gate, exact K/limb/상태와 conditional-F 가중·tail/CI·전체비용을 인계했다. 이전 synthetic gate를 새 실제-input 결과로 확대하지 않았다.
- 새 faultMC/GPU/native/server/scheduler 실행0회. 기존 결과와 PuD 작업을 보존했다.

### 2026-12-06 — v0.24 PuM ABFT 연구 시작

- PIMtegrity와 병행하는 새 PuM 연구의 시작일과 기존 PuM 자료의 역할을 기록했다.
- 그룹 크기 $g$와 검사 간격 $L$을 유지하고, Fig. 6·Table 3에 맞춘 첫 비교점과 새 PuM 설계 항목을 기록했다.
