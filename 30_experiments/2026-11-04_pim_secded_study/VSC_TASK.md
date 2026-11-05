# VSC PIM SECDED 후속 실험 인계

2026-11-05 게시. **상세 구현 지시는 [동결된 VSC_TASK.txt](study/VSC_TASK.txt)의 299행**을 따른다. 아래는 게시 시점의 현재 저장소와 연결하는 보충 안내다.

1. RESEARCH_CONTEXT와 AGENT_WORKFLOW, CURRENT 및 이 실험 README를 먼저 읽는다. 이미 통과한 source/config/input/K/width/owner hash의 결과를 재사용한다. 원본 검증물을 단지 게시를 위해 다시 실행하지 않는다.
2. 우선 g13/g29와 reference g4/g5/g61, wide raw L4096 및 유효한 짧은 segment L을 비교한다. r3 SECDED, q≤1, exact integer와 trusted 외부 merge가 첫 기능 계약이다. g29 balanced/mixed 전체4K permanent fault injection은 아직 미래 gate다.
3. 실제 decode operand는 이미 저장소의 [수집 안내](../real_int8_wx_capture/DECODE_README.md)와 [검증 결과](../real_int8_wx_capture/RESULTS_DECODE_20261104.md)에 있다. 블록0/15/31 q_proj/out_proj의 W4096²/X1000×4096/INT64 reference를 우선 재사용하고 source/input hash와 scale 의미를 확인한다. 이번 PIM study의 synthetic fixture를 실제 OPT 결과로 표시하지 않는다.
4. LP6/HBM 선택 전 bank/PU/output ACC·datatype·scale·bank-set·lockstep·lane mask·reset/readout/writeback 기능 표를 확정한다. native64lane 동시 실행이나 FP16의 exact integer CHECK를 가정하지 않는다. PuD gem5-CIMD 경로를 bank-MAC PIM 구현으로 부르지 않는다.
5. 모든 term/window/limb에서 lane 소유권을 감사하고, 불법 재사용·두 심볼 DUE·3심볼 오정정·공통 입력/제어 boundary controls를 구분한다. 한 lane 영구 고장을 같은 lane에서 retry하는 것은 수리가 아니다.
6. 실제 normal check/repair/patch/capture/finite queue/backpressure/final drain을 포함한 시간과 area를 기록한다. generic core cell 수와 전체 subsystem 또는 PDK 면적을 구분한다. 원래 RTL의88개 fixture는 universal formal proof가 아니다.
7. 단계별 출력·판정·자원과 provenance는 동결 지시문 A–F 및 스키마를 따른다. 기존 PuD gem5 실행을 중단·변경하지 않는다. **이번 업로드 요청은 새 native/GPU/MC campaign 실행이나 scheduler 승인이 아니다.**
