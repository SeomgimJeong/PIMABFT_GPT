# EXP-20261110-04 — max-8 SEC RTL v2

**DONE_FUNCTIONAL_AND_REFERENCE_PPA / 2 ns TIMING_OPEN.** 이전 실험 완료 확인 후 새 폴더에서 실행했다. 사용자가 중앙 트리 공유, power-of-two shift 정정, 계수별 폭 축소 및 추가 최적화 시도를 승인했다. 이전 완료 소스와 결과는 [ORIGIN.json](../../source_code/PIM/pim_sec60_max8_rtl_v2/ORIGIN.json)의 SHA 목록으로 보존한다.

- [v2 소스·재현 설명](../../source_code/PIM/pim_sec60_max8_rtl_v2/README.md)
- [고정된 34개 후보](../../source_code/PIM/pim_sec60_max8_rtl_v2/campaign.json)
- [현재 실행](../runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/)

뱅크/row-fold 독립 검증795300결과, 정확 폭 함수971경계, 공유 정정기24190입력×두 복구 방식×stall 설정과 기존 구현 대조를 통과했다. 22개 구조의 초기88회 probe는 모두 PASS이며 이 결과는 최종 전체 캠페인과 구분한다.

완료한 최종 검증은 483개 기능 fixture(기존471개 유지+near-zero12개), 모든 선택 구조와 기존40조합,64개 연속 그룹,독립 CHECK 도착과 공유 row·syndrome pipe·후보 pipe 내부 단계 reset을 포함한다. 합성은 같은Nangate45typ/2ns/IO0.1ns/2fF/8word출력 경계의34개 전체top이다.34개 단일스레드worker,CPU0..62범위·63예약,인위적시간/RAM상한·자동재시도 없음이다.

잠정 선정은 공통clock과 정상II≤8·최대간격≤8·LOCAL4대비 정상판정+4사이클 이내에서 전체면적 최소다. 두 슬롯 비교를 기본으로 제시하며 pipeline으로II가악화되는구조의 세 슬롯 대조는 별도행이다. 같은2nsWNS와 library cap/slew 제약을 만족하지 못한 결과는 timing-qualified 최종안과 구분한다.

RTL입력은 MAC후ACC32snapshot이며 실제DRAM공정/읽기포트/배선/PIM실행/오류확률MonteCarlo를 측정하는 작업이 아니다. DUE는 원본DATA를 반환한다. Git게시,새MC,gem5또는PuM재개는 수행하지 않는다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-10_pim_sec60_max8_rtl_v2
./run.sh all --mapped-sim
```

## 완료 결과

68개 구성×9 workload=612회,50524개 그룹의 RTL 검증과34개 전체top 합성/STA가 완료됐다. 이전471fixture/280workload/20920그룹의 v1 동작 호환성과23개 스위치별 예상 cycle차이 대조가 PASS다. 선택 POOL16+shift와모든추가파이프라인을켠LOCAL4 row-fold의두실제매핑그래프에서 각각611그룹(483기능+64정상stream+64축/엇갈린도착)을실행했고 세CSV모두RTL과byte단위같다. 두그래프의독립STA netlist cell/pin/port 대조도PASS다.

- LOCAL4기준117712.980,정상판정5,II8.
- 제안3개동시113705.424:면적3.40%감소,판정6,II8.
- 추가뱅크row-fold+후보pipe94397.548:19.81%감소,판정6,II8.
- 전체cycle-feasible최소POOL16+shift84954.016:LOCAL4대비27.83%감소,판정7,II8. **동일POOL16기준85249.276대비추가절감은0.3463%**다. 과거v1최소86521.820은다른source/합성문맥으로같은인과대조로사용하지않는다.

34개모두2ns미충족이며최종timing-qualifiedwinner는없다. 최선WNS도−0.799645ns(POOL16/3slots/두파이프라인)다. 이전실험소스27파일은원본SHA그대로이며v2동결6개SHA도유지됐다.

[전체결과](../runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/RESULTS.md) · [CSV](../runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/ppa_latency.csv) · [조건부파라미터](../../source_code/PIM/pim_sec60_max8_rtl_v2/recommended_params.json).

Gate helper를범용화하며남아있던구형고정assert및ABC가제거한내부coverage노드참조로생긴두도구실패시도는`failed_mapped_helper_attempt1/2`에보존했다. 둘다gate시뮬레이션시작전의도구오류였고RTL/PPA실패가아니다. 수정후새증거에서두회로모두PASS했다. Gate에서그내부candidate-wait counter만UNAVAILABLE로표시하며기능assertion/reset/stimulus는유지했다. 현재실행/검증작업은모두끝났고Git게시를수행하지않았다.
