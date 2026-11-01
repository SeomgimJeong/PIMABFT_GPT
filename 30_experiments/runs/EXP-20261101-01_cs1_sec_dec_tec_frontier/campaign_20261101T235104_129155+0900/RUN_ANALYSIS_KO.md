# EXP-20261101-01 — CS-1 SEC·DEC·TEC 실험 결과

**PARTIAL_WITH_PRESERVED_RESULTS — 독립 감사 PASS. TEC heldout/일부 비용 분석은 예산 미배정이다.**

p=1.7×10^-6 하나에서4096×4096 signed INT8의 완성곱과 모든 reduction을 PuM 안에서 수행했다. T0, 별도 healthy corrector, no retry, whole raw DUE, corrected DATA+CHECK 원자적 feedback을 유지했다. p는 CS-1 그래프에서 옮긴 IID proxy이며 실제 MIMDRAM 물리 보장치가 아니다.

실제5869회/17607개 paired 출력을 완료했다: benchmark93, pilot55×16=880, refinement7×128=896, fresh confirmation2×2000=4000. 같은 W/x를 공유하는 정책·구성의 결과를 독립 표본으로 합산하지 않았다. Benchmark93은 고정 n1이고 pilot/refinement/heldout과 합치지 않았다.

**새2000회 확인 결과**

| 구성 | 1% 성공/n | 단측95% 하한–상한 | 2% 성공/n | 하한–상한 | 3% 성공/n | 하한–상한 | exact |
|---|---:|---:|---:|---:|---:|---:|---:|
| SEC g4/L1 | 1939/2000 | 96.239–97.556% | 1962/2000 | 97.517–98.574% | 1976/2000 | 98.316–99.171% | 0/2000 |
| DEC g64/L1 | 1957/2000 | 97.236–98.356% | 1963/2000 | 97.573–98.617% | 1969/2000 | 97.914–98.876% | 574/2000 |

SEC g4/L1은99% 목표를1/2% 기준에서 배제하고3% 기준은 미해결이다. DEC g64/L1은 세 기준 모두 단측 상한<99%로 배제된다. 하한≥99%를 충족한 fresh heldout 점은 없다. 이것은 이 두 설정의 pointwise 결론이며 SEC/DEC 전체의 불가능성은 아니다. 대응 M0/M1은 각 기준0/2000이었다.

DEC g64의 행렬은 `dec_positive_moments4_v1`이고 작은 g의 `dec_compact_prefix4_v1`과 별개다. 실제 matrix SHA는 [기계 요약](EXPERIMENT_SUMMARY.json)과 각 frozen profile에 기록했다.

DEC의 exact 비율574/2000이 높고 median 상대L2도0.005136%로 SEC의0.076839%보다 작았지만, 관측P99는9.424%로 SEC의4.641%보다 컸다. 중앙값·exact 횟수만으로 목표 확률99%를 판단할 수 없다.

**Refinement와 남은 후보**

| 코드 | g | L | 1% | 2% | 3% | exact |
|---|---:|---:|---:|---:|---:|---:|
| SEC | 4 | 2 | 123/128 | 125/128 | 126/128 | 0/128 |
| DEC | 64 | 1 | 127/128 | 127/128 | 127/128 | 37/128 |
| TEC | 8 | 16 | 127/128 | 128/128 | 128/128 | 54/128 |
| TEC | 8 | 32 | 121/128 | 126/128 | 127/128 | 0/128 |
| SEC | 4 | 1 | 125/128 | 127/128 | 127/128 | 0/128 |
| DEC | 64 | 2 | 119/128 | 120/128 | 120/128 | 0/128 |
| TEC | 8 | 8 | 128/128 | 128/128 | 128/128 | 111/128 |

TEC g8/L8은128/128로 세 기준을 통과했지만 단측95% 하한은97.6868%다. Fresh n2000이 예산 미배정이므로99% 인증도 관측 실패도 아니다. TEC g8/L16의1%는127/128, L32는121/128이었다. n16/n128의 P99는 탐색용 경험값이며 안정적인 모집단 tail 보장이 아니다.

동일 refinement fixture에서 DEC g64/L1→L2는1% 성공127→119,2/3%127→120이었다. Normal term 수는 절반이지만 DUE는 평균14.51→69.15회, full feedback은약1.487→1.962MB로 증가했다. 큰 L을 비용 개선으로 단순 환산할 수 없다.

전체234셀은102미배정,53discovery,2heldout,38benchmark-only,39큰TEC 미지원이다. Pilot은SEC19/DEC18/TEC18셀이다. 더 큰L 후보도 포함했지만234셀 전체를 n16 이상 측정한 것은 아니다. [Coverage](coverage_universe.csv)는 미측정·미지원·측정0%를 구분한다.

**지연 MODEL과 비용**

시간 admission을 통과한 DEC g64/L1 heldout2000회만 재생하여8000개 timing record를 얻었다. SEC g4/L1의 heldout timing은 미배정이다. 공통 명목 clock500MHz의 parameterized finite-resource MODEL이며 실제 MIMDRAM/native/달성 주파수 측정이 아니다.

| 항목 | MODEL 값 |
|---|---:|
| M0 평균 | 77.098038ms |
| M1 진단 bypass 평균 | 105.944100ms |
| P0 group 평균 / P99 | 105.996124 /106.027862ms |
| P0−M0 평균 | +37.4823% |
| P0−M1 group net critical path | 52.024272µs |
| P0 global 평균 /P99 | 106.004892 /106.045703ms |
| R=KW source 준비 prefix | 16.777216ms |
| P0 source 준비 제외 평균 | 89.218908ms |
| W 재사용10/100/1000 비용 감도 | 90.896630 /89.386680 /89.235685ms |

P0−M1은 overlap 이후의 순수 critical-path 증가이며 decoder service 시간의 합이 아니다. Global의60.792218µs 차이는 group M1을 뺀 값이므로 barrier 차이도 포함한다. Source prefix는 healthy weighted-term의 parameterized proxy이며 native lowering이 아니다. Fixed-W 값은 비용 상각 감도이고, 새 fixed-W 조건부 품질 확률을 측정한 결과가 아니다.

**DEC g64의 CHECK root는51bit다.** 공통 ring의 검증된 규칙을 투영한 MODEL이며 g64/51-bit RTL 기능·주파수·면적 검증은 없다. 원래 timing의 공통 `WHOLE_RTL_RING_FUNCTIONAL_CYCLE_MATCH` 라벨을 이 profile 자체의 RTL 검증으로 읽으면 안 된다. [검토 기록](final_reviews/timing_rtl.json)을 함께 본다.

Fresh DEC64/SEC4의 평균 MAJ는 약5.959B/8.396B, CORRECTED는9552/13626회였다. 반면 full feedback은약1.489/0.200MB로 DEC가7.45배, normal weighted terms는약134.2M/67.1M으로2배였다. 적은 정정 횟수만으로 latency나 회로 우세를 주장할 수 없다. `miscorrected`/`wrong_accepted`는 physical-fit 이전 후보의 점수이고 실제 committed harmful write는 `published_wrong_tuples`와 innovation/commit을 따로 봐야 한다.

**실제 신규 DEC 회로와 검증된 기존 회로**

| 코드·g | shared normal | pipeline normal | 근거 |
|---|---:|---:|---|
| SEC·4 | 61792 | 64082 | 기존source/netlist 해시·recipe·tool version 검증 재사용 |
| SEC·8 | 92122 | 96962 | 동일 |
| DEC·4 | 146976 | 152334 | 신규 실제 합성 |
| DEC·8 | 205896 | 218764 | 신규 실제 합성 |
| TEC·4 | 미측정 | 242656 | 기존source/netlist 해시·recipe·tool version 검증 재사용 |
| TEC·8 | 미측정 | 358513 | 동일 |

단위는 가중치 없는 Yosys generic1-bit primitive 개수이며 normal/alarm·queue·readiness·commit 제어를 포함한다. DEC를 SEC/TEC의 중간값으로 추정하지 않았다. 동일g·40bit transport·queue16에서 실제 새DEC4종을 합성하고 Icarus 기능/cycle 검증을 수행했다. 재사용6종은 새 합성이라고 세지 않으며 과거WASM SHA는UNRECORDED, 현재 도구SHA는 별도 기록했다. µm²/PDK/slack/달성MHz는UNAVAILABLE다.

실제 heldout profile에 area가 연결된 것은 SEC g4/L1의2styles뿐이다. 나머지8rows는REFERENCE_ONLY이고 DEC64에 g4/g8 면적을 전이하지 않았다. 품질·지연·matchedarea가 함께 지원하는 점은0개다.

**실행·검증·재현 경계**

- 단일 공식 launch는2026-11-01 23:51:04KST 시작,2026-11-02 04:55:48KST에 완료 신호/EOF로 종료됐다. 원래05:51:04KST deadline/16개 단일 스레드 worker/RAM16GiB/raw20GiB를 연장하지 않았다.
- 모든 배정된benchmark/pilot/refinement/confirmation chunk는DONE이다. TEC heldout과 나머지 후보는 관측 실패가 아니라 사전runtime/bytes admission 미배정이다.
- 공식 gate는 independent decoder18,230건·추가rawfallback15건,266parent/tail/67584solver의 정수 연산 증명,546명시적MAJ site·45M0 불변성·root-only/codec controls,새4Kp0 3개와 기존4K trace의 bounded memory 검증을 포함했다.
- 첫 saved-run audit는 모든 vector/CI/envelope 뒤 사전 지정3개 deep sample 중 TIME_CAP1380s가 났다. 원래negative와manifest는 [postmortem](postmortem/)에 보존했다. 같은 함수·같은3표본의 raw-only 후속 감사는05:17KST,1014.78초에서 PASS했다. 5869개physical record/17607개 출력,1413개CI행,144746개coordinate-level innovation,815개 stream/590641264개 event,8150개 입력 파일 무변경과 같은3개심층표본을 검증했다. 4CPU/최대RSS약1.14GiB, 원래deadline 이내이며 [최종 감사](postrun_audit_receipt.json)에 연결했다.
- 원래95개 source는 EOF 시점까지 모두동일했고 source/config/seed와 과거run은 수정하지 않았다. Main/resource_tracker 경고는 감사 cap cleanup 후 IPC helper 재생성 경고로 보존했으며 추가 MC나 producer 재실행으로 세지 않는다. 실제 ID·중복·CRC·벡터 감사 결과를 최종 근거로 사용한다.
- 새 MC/자동재시작/자동추가batch는0이다. 사후 감사는 새MC0회이며 원래 TIME_CAP도 삭제하지 않았다.

**읽을 파일과 후속 요청**

[기계 요약](EXPERIMENT_SUMMARY.json) · [품질/정확CI](frontier.csv) · [개별 비용](costs.csv) · [결합표](candidate_selection.csv) · [MODEL](timing/latency_summary.csv) · [회로](rtl/area.csv) · [품질 검토](final_reviews/quality.json).

다음 우선 후보는 TEC g8/L8의 fresh fixed2000이다. 작은 DEC g4/L2·g8/L1/L2를 새 고정128로 비교하면 실제40bit 회로와 품질을 함께 판단할 수 있다. DEC32/L1은 같은 large-moment family의 한 축 비교 후보지만 root47bit의 하드웨어는 별도 미지원이다. [원래 미배정 제안](continuation_proposal.json)과 [결과 기반 후속 제안](NEXT_EXPERIMENTS_PROPOSED.md)은 미실행 상태다.
