# EXP-20261031-03 실행 결과 — 2026-11-01

**상태: PARTIAL_WITH_PRESERVED_RESULTS. 저장된 탐색 결과의 독립 감사는 PASS.**

4096×4096 signed INT8의 전체 곱셈과 reduction을 PuM 안에서 수행하는 SEC/TEC 계층 트리를 비교했다. 완료된 1,325회에서 정책별 3,975개 출력을 얻었다. 새 독립 heldout 2,000회/구성은 시작하지 않았으므로 99% 성공 목표를 확정한 구성은 없다.

**실행과 실패 경계**

- benchmark 60회, pilot 55구성×16=880회, refinement benchmark 1회, refinement 6구성×64=384회. M0/M1/P0는 paired 정책이며 세 배의 독립 표본으로 합산하지 않는다.
- 공식 단일 launch는 16:39:15 KST에 시작했다. 탐색 후 timing screen이 수백만 이벤트를 expanded Python dict로 동시에 적재하면서 AS 한도에 걸렸다. 이후 cleanup/manifest 저장도 메모리 부족으로 실패하여 exit1/EOF로 종료했다. 원래 상태와 stdout은 [postmortem](postmortem/)에 보존했다.
- 재시작·추가 MC·자동 resume 없이, 같은 원본 로그를 bounded streaming 방식으로 재생했다. 기존 모든 1,325회에 대한 5,300개 MODEL timing 기록이 완료됐고 원본은 변경되지 않았다. 원래 22:39:15 KST의 6시간 deadline은 연장하지 않았다.
- sampling 당시 16개 단일 스레드 worker, 원래 RAM16GiB/output20GiB 한도를 적용했다. 사후 streaming은 4 native worker/총 AS8GiB 이내, 독립 감사는 4CPU/RSS4GiB 이내, 단일 순차 RTL 도구는 실제 RSS8GiB 이내로 제한했다. RTL 실제 최대 합산 RSS는 약3.10GiB였다.
- Stage0 원본 재생은 IDs0,1,2만 완료하고 나머지13개는 원래 시간 admission 한도로 남았다. 이 재생은 새로운 MC 표본이 아니다.

**품질과 지연**

다음은 별도 refinement n64의 P0 결과다. 성공은 최종 상대 L2≤1/2/3%이며 exact integer E,Q로 판정했다. 같은 각 구성의 M0/M1은 세 기준 모두 0/64였다. 지연은 같은 PuM 자원에 배정한 canonical M0와 비교한 MODEL 값이고, 실제 MIMDRAM native 측정값이 아니다. 공통 명목 clock은500MHz이며 M0는77.098038ms다.

| 코드 | g | L | p | 1% | 2% | 3% | MODEL 평균 ms | M0 대비 | 평균 CORRECTED | 평균 DUE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SEC | 8 | 1 | 1.7e-06 | 63/64 | 63/64 | 64/64 | 113.080 | +46.67% | 11,306.3 | 216.97 |
| TEC | 8 | 2 | 2.6e-06 | 64/64 | 64/64 | 64/64 | 190.077 | +146.54% | 27,195.5 | 0.19 |
| SEC | 4 | 1 | 2.6e-06 | 54/64 | 56/64 | 57/64 | 134.287 | +74.18% | 20,816.4 | 357.78 |
| TEC | 8 | 1 | 1.7e-06 | 64/64 | 64/64 | 64/64 | 190.326 | +146.86% | 17,906.0 | 0.00 |
| SEC | 8 | 1 | 2.6e-06 | 47/64 | 52/64 | 53/64 | 113.084 | +46.68% | 17,272.4 | 516.56 |
| SEC | 8 | 2 | 1.7e-06 | 60/64 | 61/64 | 62/64 | 112.817 | +46.33% | 11,255.2 | 466.03 |

64/64의 정확한 단측95% 하한도95.427%다. Pilot16/16의 하한은82.925%다. 탐색과 refinement를 합치거나 성공한 구성만 골라 99% 보장을 주장하지 않는다. n16/n64의 P99는 경험적 진단값이며 안정적인 tail 보장으로 해석하지 않는다.

TEC g8/L1의 낮은 p와 g8/L2의 높은 p는 세 기준에서64/64여서 후속 확인 후보가 된다. SEC g8/L1은 낮은 p에서63/64, 높은 p에서47/64로 달랐다. 이는 해당 채널·g·L의 관측이며 SEC 전체의 불가능성을 뜻하지 않는다. SEC의 수치 성공은 bit-exact 복구와도 구분해야 한다.

SEC g8, p1.7e-6에서 L1→L2는 normal check 수를 절반으로 줄였지만 MODEL 평균 지연은113.080→112.817ms로 약0.23%만 줄었다. CORRECTED는약11,306→11,255회로 거의 같고 DUE는약217→466회로 늘었다. 같은64개 seed의1% 성공도63→60이었다. 따라서 체크 수 감소를 GEMV latency 감소나 repair 감소와 같은 비율로 환산할 수 없다.

**실제 RTL 합성**

Icarus의 전체 tuple·오류 처리·물리 width fallback·backpressure/feedback 검증과 기능 cycle 교정 후, 동일 Yosys0.70 generic flow로6개 변형 모두 합성했다. 큐·readiness·normal/alarm·commit 제어를 포함한다. 다음 단위는 가중치 없는 generic 1-bit primitive 개수다. DRAM array와 외부 PuM 인터페이스 전체 면적, PDK 기반µm²/slack/달성 MHz는 측정하지 않았다.

| 코드 | g | 정상 경로 | generic 1-bit cells | 기능 검증 cases |
|---|---:|---|---:|---:|
| SEC | 4 | time_shared | 61,792 | 123 |
| SEC | 4 | pipelined_normal_shared_alarm | 64,082 | 123 |
| SEC | 8 | time_shared | 92,122 | 139 |
| SEC | 8 | pipelined_normal_shared_alarm | 96,962 | 139 |
| TEC | 4 | pipelined_normal_shared_alarm | 242,656 | 469 |
| TEC | 8 | pipelined_normal_shared_alarm | 358,513 | 1065 |

정상 경로의 기능 cycle 측정에서 SEC shared는 II4/첫 응답5cycles, pipeline은 II1/첫 응답1cycle이었다. 이는 주파수 closure가 아니다. 동일 g의 pipeline 기준 TEC/SEC generic cell 비율은 g4 약3.79배, g8 약3.70배다. 실제36개 g4/g8 p/L profile에만52개 area binding을 제공하며, g2/16/32/64에 면적을 외삽하지 않았다. M1 bypass의 RTL mode는 구현하지 않았으므로 P0의 area·RTL calibration을 전이하지 않았다.

**검증 및 범위**

- [독립 감사](postrun_audit_receipt.json): 1,325개 physical record/3,975개 출력,1098개 quality·CI 행,29,346개 coordinate-level innovation 벡터,219개 event stream/179,692,016개 기록 검증 PASS. 입력2190개는 byte/SHA 동일했다.
- 같은 사전 지정4개 code-strength/channel 표본에서 독립 input hash/NumPy gold/Fraction decoder/전체 node-state 복원을 통과했다. 모든 MC node를 독립 복원했다고 주장하지 않는다. Stage0는3/16의 partial coverage다.
- 처음 sequential 감사의900초 TIME_CAP도 그대로 보존했다. 같은 검증 함수와 같은4개 표본을 병렬화한 별도 감사는 약794초/최대RSS약1.50GiB에서 PASS했다.
- 최초 controller 종료 시 frozen source44개는 모두 동일했다. 이후의 메모리·정리·표기 보강은 사후 수정으로 별도 hash/patch를 기록했으며 producer/scheduler/RTL 수학 소스와 원본 오류 결과를 바꾸지 않았다.
- p1.7e-6/2.6e-6은 graph-IID 전이 proxy다. W/x/control/COPY/MOV/NOT/capture/외부 corrector/feedback은 healthy 가정이다. 실제 DRAM 오류 채널·실제 모델 정확도/PPL·native MIMDRAM timing의 인증 결과로 확대하지 않는다.

**산출물과 다음 요청**

- [기계 판독 요약](EXPERIMENT_SUMMARY.json), [품질과 정확 CI](frontier.csv), [개별 policy 비용](costs.csv), [coverage](coverage_universe.csv), [28개 품질 그림](figures/).
- [실제 n별 MODEL 지연](timing_postmortem/latency_summary.csv), [실제 회로 면적](rtl_postmortem/rtl/area.csv), [g/L/p·quality·latency·area 결합](candidate_selection.csv). 결합은 stage/job/profile/policy를 정확히 맞췄다.
- [latency/repair/area Pareto](latency_repair_area_pareto.csv)는99% heldout 지원점이0개여서 비어 있다. 이 공백은 실행하지 않은 확인 실험을 통과로 처리하지 않은 결과다.
- 지원180셀 중61셀에 draw가 있으며55셀만pilot/refinement를 확보했다.119셀은 draw가 없고 larger-g TEC60셀은UNAVAILABLE_DECODER다. 미할당은 관측 실패와 구분한다.
- [후속 제안](CONTINUATION_PROPOSAL.md)은 PROPOSED_NOT_LAUNCHED다. 새 승인과 고정 계획으로 heldout과 남은 Stage0를 분리하며, 이번 오류 종료를 자동 재시작하지 않았다.

원본 vector/event와 생성 binary는 서버에 남기고 Git에는 해시·복원 index·compact CSV/JSON·검증·그림·분석을 저장한다. 공용 source를 모든 trial/run마다 복제하지 않는다.
