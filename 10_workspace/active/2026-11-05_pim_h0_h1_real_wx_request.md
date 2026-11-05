# PIM H0/H1 실제 W/X 실험 요청 — 수정 범위

2026-11-05 KST. 사용자 명시적 GitHub 게시 요청에 따른 기록이다. **USER_REQUESTED_VSC_HANDOFF / NOT_STARTED**이며 새 fault MC/GPU/native/server 실행은 하지 않았다.

## 사용자 수정과 구체 실행안

- 사용자: p_eff를 `10^12에서10^-9`로 sweep. 확률과 앞선 문맥에 따라 **10^-12,10^-11,10^-10,10^-9**로 해석한다.
- 사용자: MAC hard error를 보장하지 못하는 작은 g 제외. 구체 실행안은 **g13/29/61 DATA+3CHECK**로 축소했다. 정확한 이 세 값은 assistant의 구현 선택이며 사용자가 하나씩 최적값으로 확정한 것은 아니다.
- 사용자: **L≤32 제외**. 실행안은 **64,128,256,512,1024,2048,4096**이다.
- 사용자: **이전에 추출한 실제 W/X**로 평가. 기존 실제 OPT-6.7B single-token decode6projection×각1000개 INT8입력과 savedINT64gold를 재사용한다.
- 유지: 영구고장없는H0 / whole-GEMV동안같은lane·고장함수하나를유지하는H1,5종함수별평가. soft는activeB8update직후각ACC32bit의통합candidateflip이며원인별p를중복주입하지않는다.

작은g자체가한lane정정을불가능하게하지는않는다. 기존g4/L4096도소유권을제한한모델에서통과했다. 필수보장조건은그룹당q≤1과H의임의3열독립,충분한산술폭·reset·limb·state계약이다. g13/29/61도이gate에실패한매핑은실행후보로승격하지않는다. hard1+다른symbol의soft1은단일정정반경을넘으므로둘다항상정정한다고주장하지않는다.

## 실행 인계

[EXP-20261105-02 요청](../../30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md), [상세 VSC 지시](../../30_experiments/2026-11-05_pim_h0_h1_peff_request/VSC_TASK.md), [설정](../../30_experiments/2026-11-05_pim_h0_h1_peff_request/config.json), [계획 검증](../../30_experiments/2026-11-05_pim_h0_h1_peff_request/generated/PLAN_VALIDATION.json).

주그리드168nominal/504고장modefamily,p0는별도gate다. 실제입력/정수gold/소유권·폭/상태·새tailgate→조건부F탐색128/F/family→최대3개g/L후보동결→heldout24prompt에서fresh2000/F/family확인을조직했다. 표본수는제안이며실제실행수가아니다. low-p에서사용하지않은tail과stratumCI를포함하고공유H0·여러p·pairedL표본을복제집계하지않는다. 이전초안의1e-6tail은H0의희귀다중오류신호를덮을수있어1e-12로강화했다.

L항독립resetsegment와trusted외부정확합,rawDUE+flag+continue/no retry는기능기준안이다. prefixfeedback은별도구조다. 정상check·MAC·CHECK저장/폭·merge·alarm/patch/DUE와최종L2·wrongaccept/yield를같이보고한다. LP6/HBM선택·native명령·정정기service/queue/대역폭은미정이며Python시간을nativePIMlatency로사용하지않는다.

기존synthetic1920조건은해당구현의결정적기능근거다. 기존tail은actualDATA만decode하고paddedDATAfault를건너뛰었으므로이번full-gissue/decode를그대로검증한결과가아니다. 실제W/X·새p/injector·모든새g/Lgate가필요하다. 기존EXP-20261105-01 saved-decode endpoint audit 및PuD작업은별개로보존한다.

## GitHub 운영 원칙 정정

사용자의 최신 지시 **“앞으로 github에 기록하는건 나에게 요청하고 나서 해. 메모리에 적어놔.”**가 이전 큰 논의 자동 게시 지시(D33)를 철회했다. 이후 기록은 사전 승인을 받는다. 현재 사용자가 수정된 실험 요청을 올리라고 명시한 것은 **이번 요청과 관련 context/current/queue/정책 정리의 게시 승인**이며, 자동 게시 권한의 복원이 아니다. 별도 영구 메모리 API의 저장 성공을 주장하지 않으며 저장소의 운영 지침에 이 정책을 남긴다. 게시·서버 실행·실험 범위 확대·scheduler 변경을 구분한다.
