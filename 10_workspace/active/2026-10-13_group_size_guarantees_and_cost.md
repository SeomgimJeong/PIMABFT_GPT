# Group 크기별 정정·검출 보장과 비용 — 다음 밤 연구 인계

- **날짜:** 2026-10-13, Asia/Seoul.
- **상태:** 사용자 요청에 따른 다음 연구 우선순위 기록. 최종 checksum 구성이나 실험 실행 승인이 아님.
- **기준 저장소:** SeomgimJeong/PIMABFT_GPT / main.
- **확인한 결과 head:** 80925bf04a8e5ebbcc788cf76ad8a523e9d4cdb1.
- **저장 요청:** 사용자는 “다음에는 각 그룹 사이즈마다 어느 정도의 오류 정정/detection 보장이 가능할지 탐색하도록 해”라고 지시했고, 이어 “새로 예약한거야? 그러지 말고 그냥 github에 기록해. 이거 지우고”라고 명시했다. 이 우선순위는 기존 밤 연구가 읽는 GitHub 인계로 전달한다. 별도 예약을 새로 만들거나 기존 예약의 시간·주기를 변경하지 않는다.

## 1. 비용에 관한 daytime 정정

G4/r2를 실제 설계의 기준으로 추천했던 assistant 설명은 철회한다. G4는 기존 정확한 정수 모델에서 저장 복구와 fault-domain 조건을 검증한 구성이지, 저비용 PIEC 설계가 선택됐다는 뜻이 아니다. 완료된 결과와 조건부 정정 증거는 보존한다.

G4의 column마다 W8 네 개와 R16 두 개를 저장하면 데이터 4B에 checksum 4B가 추가되어 100% payload 증가다. W8/R32 후보는 checksum 8B이므로 200%다. 이 계산은 맞지만, 이를 낮은 비용의 최종 설계 추천으로 연결한 것은 부적절했다. 추가 W 복사본이나 여러 번의 계산을 사용하는 대안도 전체 비용을 포함해 평가한다.

원래 방향은 OD-ECC redundancy 재사용 가능성을 포함해 낮은 비용의 checksum 보호를 탐색하는 것이다. 실제 재사용 가능한 array 용량은 OPEN이다. 외부 packet의 metadata/Link ECC를 모두 OD-ECC 저장 공간으로 합산하지 않는다. 특정 추가 용량 비율을 이미 확보한 물리 budget으로 취급하지 않는다.

## 2. 다음 연구의 첫 질문

> 각 group 크기에서 checksum 개수·정밀도·실제 MAC 배치에 따라 어떤 오류를 정정 또는 검출한다고 보장할 수 있고, 그 보장을 얻는 저장·계산·전송·복구 비용은 얼마인가?

최근 nightly 후보의 순위보다 이 질문을 먼저 검토한다. G4/r2나 P/Q, 넓은 R, 복제·재배치를 미리 선택하지 않는다. EXP-20261013-01 등 기존 PROPOSED 항목은 후보 증거로 유지하되, 작은 검사값 payload만으로 새로운 최우선 설계로 승격하지 않는다.

### 분석용 비교 범위 — 최종 구성 또는 campaign 승인이 아님

- **G:** 4, 8, 16, 32, 64, 128, 256. G2는 기존 local 비교 기준으로 필요한 경우 포함한다.
- **r:** 2를 초기 후보로 보고 3/4 등이 추가하는 보장과 비용을 비교한다. 필요한 경우 최소 r의 일반 조건을 도출하되 더 많은 checksum을 자동 채택하지 않는다.
- **산술·정밀도:** 정확한 정수/field의 보장부터 분리해 검토한다. 큰 G에서 R 범위와 필요한 비트폭을 다시 계산한다. R16/R32를 모든 G에서 충분하다고 고정하지 않는다.
- **배치:** 기존 local lane 재사용, 여러 PU/lane에 분산하는 후보, 필요한 경우 추가 관측/다른 owner에서의 recovery를 비교한다. 지원 명령·dispatch·이동이 불명인 경우 physical feasibility는 OPEN이다.
- **비용 우선순위:** 작은 G는 조건과 반례의 비교 기준이다. 낮은 비용을 목표로 더 큰 G를 먼저 검토하되, 큰 G 자체가 안전성을 증명하지 않는다.

### 저장 비용의 참고 계산

checksum 계수 row를 저장하는 구성의 논리 payload 증가율은

\[
\alpha_{\mathrm{storage}}=\frac{r\,b_R}{G\,b_W}.
\]

아래는 **W8, r=2, R32를 가정한 용량 산술 예시**다. FP32 checksum의 수치 안전성이나 native 실행 가능성을 입증하는 표가 아니다.

| G | 데이터 bytes/column | checksum bytes/column | 데이터 대비 추가 payload |
|---:|---:|---:|---:|
| 4 | 4 | 8 | 200% |
| 8 | 8 | 8 | 100% |
| 16 | 16 | 8 | 50% |
| 32 | 32 | 8 | 25% |
| 64 | 64 | 8 | 12.5% |
| 128 | 128 | 8 | 6.25% |
| 256 | 256 | 8 | 3.125% |

일반적으로 사용 가능한 추가 payload 비율 a가 확인되면 G >= r*b_R/(a*b_W)라는 용량 조건을 출발점으로 삼는다. b_R가 G에 따라 달라질 수 있으며 padding, metadata, copies, audit, transport는 추가다. 이 조건은 correction/detection 또는 hardware 성능의 보장이 아니다.

## 3. 보장 분석에서 반드시 구분할 것

1. **code의 오류 symbol 수와 물리 fault 수.** 한 stored bit 또는 한 MAC lane fault가 실제 data/checksum 좌표 몇 개에 영향을 주는지 추적한다. 최종 출력 word 하나를 바꾸는 주입으로 persistent lane coverage를 대신하지 않는다.
2. **검출 전용과 정정을 켠 decoder.** nonzero syndrome으로 검출 가능한 오류 수와, 단일 후보 정정을 시도한 뒤 오정정 없이 reject할 수 있는 오류 범위는 다르다. r=2의 단일 정정 능력을 두 symbol의 안전한 rejection으로 확대하지 않는다.
3. **위치를 아는 erasure 복구와 위치를 모르는 오류 정정.** 각각 실제 H=[C|-I]의 independence/rank와 competing support를 확인한다. checksum 개수만으로 보장을 선언하지 않는다.
4. **MAC의 완전한 영향 경로.** product/reset/update, widened operand의 모든 plane, partial, combine, reconstruction, result write까지 final-coordinate support에 포함한다. shared partial/recombiner가 두 check 또는 data와 check를 함께 오염시키는 경우를 검토한다.
5. **출력 복구와 저장 복구.** W/R rewrite·fresh readback·재발 예산을 따로 평가한다. x에 의해 출력 residual에 드러나지 않는 latent stored bit와, canonical R을 읽지 않는 대안의 관찰 공백을 명시한다.
6. **retry 요청과 실제 완료.** persistent lane은 reset만으로 정상화되지 않는다. 검출이 실제 발동하고 건강한 다른 경로에서 재실행될 조건, 동일 오류 재발과 복구 한도 소진 시 종료를 구분한다. 모든 지원 범위 밖 오류가 자동으로 retry된다고 주장하지 않는다.
7. **증거의 종류.** 수학적 조건부 보장, 완료된 software 모델에서의 관측률, native PIM 지원, FP8/T/품질 미검증을 분리한다. zero observed SDC를 보편적 안전성으로 해석하지 않는다.

각 불가능 또는 제한적인 보장에는 최소 반례를 붙인다. 반례의 initiating fault가 현재 범위 안인지 먼저 분류한다. 안전 조건이 성립하는 경우에는 어떤 배치/독립성/산술/저장 상태 가정이 필요한지 적는다.

## 4. 유지할 범위와 후속 검증

- 초기 cell 모델은 정상 encoding 이후 W/R의 raw single-cell/single-bit 손상이다. rewrite까지 유지되는 손상과 정상 rewrite 후 같은 weak/retention cell/polarity에서의 재발을 구분한다.
- MAC 오류는 별도 평가한다. shared x, metadata, verifier 및 정상 address/control의 경계를 명시한다.
- 주소 decoder/column selector, 임의 control, RowHammer, burst/다중 셀 또는 simultaneous cell+MAC를 새 primary target으로 추가하지 않는다.
- 초기 FP8 방향, checksum correction/retry, 사전에 정한 여유 있는 metadata 수치 threshold 하나를 유지한다. host 준비·전달 방향과 실행 중 평균/분산 기반 threshold 생성 금지를 보존한다.
- tensor/값 범위/dtype/layer별 T, FP correction과 task quality의 GPU·대형 simulator 검증은 계속 사용자-DEFERRED다.
- 이 요청은 문헌·수학·배치·비용 탐색을 지시한다. 대형 job, 새 server campaign 또는 기존 실험 재실행을 승인하지 않는다. 필요하면 lightweight 단독 산술 확인과 그 실제 범위만 기록하고, 무거운 검증은 PROPOSED로 인계한다.

## 5. 기존 증거를 읽는 방법

- [10월8일 full 결과](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md): G=4/8/16/32, r=2/3의 지정된 integer/field 조건. MAC 결과의 checksum은 이상적인 independent exact-wide oracle이며, retry는 요청이다.
- [10월12일 완료 campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md): 단일 셀 K64/K128 저장 복구·재발, MAC Stage0/K32의 faultable-checksum 실행과 실제 software recovery. 두 실험은 DONE이지만 정확한 정수 T=0 증거다. paired/policy 비교 기록은 독립 물리 오류율 표본이 아니다.
- [10월11일 synthesis](../nightly/2026-10-11_04_summary_single_cell_mac_footprint.md), [10월12일 synthesis](../nightly/2026-10-12_04_summary_native_checksum_recovery.md), [10월13일 synthesis](../nightly/2026-10-13_04_summary_native_word_checks.md): 조건부 배치·native 산술·저장 관찰과 비용의 분석. 해당 밤의 PROPOSED 표시는 결과 upload 이전 snapshot일 수 있으므로 현재 queue/run 상태와 구분한다.
- P/Q의 80B→8B는 특정 retained outer-check payload 비교다. 추가 W 복사·row work·전송·수치 T 연결 비용이 사라지는 것이 아니다.

## 6. 밤 연구의 산출물

| G | r / b_R / code | 배치·fault footprint | 저장 단일 bit 정정·관찰 범위 | MAC 정정 보장 | MAC 검출·안전 reject 보장 | 필요 가정 | 최소 실패 반례 | 저장·계산·전송·복구 비용 | 증거 상태 |
|---|---|---|---|---|---|---|---|---|---|

표를 채울 때 “실험 정정률”과 “보장”을 별도 열 또는 설명으로 구분한다. 확정적인 보장이 없으면 이유와 추가로 필요한 조건을 적는다. 더 큰 G를 보호하는 데 필요한 independent domains, extra checks/observations 또는 recovery가 budget을 넘으면 그 조합을 명시한다.

기존 Explore / Falsify / Alternatives / Synthesis 순서를 활용한다.
- Explore: G/r/배치별 correction/detection 조건과 용량 bound.
- Falsify: in-scope MAC와 W/R 반례, checksum 고장 및 실제 retry 경계.
- Alternatives: 동일 fault scope와 budget에서 다른 grouping/code/schedule을 비교.
- Synthesis: 보장과 비용을 함께 비교하고, 미확정 native 조건을 남긴 채 다음 검증 후보를 최대 세 개로 좁힌다.

최종 G/r/precision, 실제 redundancy budget 또는 native 구현을 이 기록에서 선택하지 않는다.
