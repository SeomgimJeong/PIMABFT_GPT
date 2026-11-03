# Correction overhead 연동 계약 — MAT16 GEMV

상태: **실행 지시·인터페이스 설계**. 이 문서는 gem5-CIMD에서 먼저 정상 GEMV를 검증한 뒤, 같은 실행 그래프에 검사·정정·feedback 비용을 삽입하기 위한 계약이다. 기존 RTL의 기능 cycle 검증과 새 DRAM 연결부의 timing 모델을 구분한다. 달성 MHz, native MAT 경로, PDK 면적을 새로 측정했다는 뜻이 아니다.

## 1. 처음부터 남길 연결 지점

`GEMV 연산 → checkpoint_ready → capture → normal → alarm(필요 시) → retirement/feedback → node_committed → 부모 연산`을 하나의 의존성 그래프로 구현한다. 아래 이름은 **새 adapter의 인터페이스 이름**이며 upstream gem5-CIMD가 이미 제공하는 pseudo instruction이라고 가정하지 않는다.

| 연결 지점 | 의미와 필요한 처리 |
|---|---|
| `checkpoint_ready(node)` | DATA 4개와 CHECK 4개가 같은 항 구간의 완성된 정수 부분합으로 존재한다. raw 상태의 저장 위치·폭·버전을 고정한다. |
| `try_capture(node)` | capture buffer와 실제 읽기 자원을 확보한다. 실패하면 raw 행을 유지하고 producer를 멈춘다. |
| `normal_accept(request)` | tuple 전체가 준비되고 outstanding ring에 빈 칸이 있을 때 수락한다. 수락 시각과 producer 준비 시각을 별도로 기록한다. |
| `normal_complete(request)` | T=0 syndrome 결과를 분류한다. PASS도 ring head 순서의 retirement를 기다린다. |
| `alarm_accept/complete(request)` | nonzero syndrome 요청만 공유 정정기에 전달한다. 실제 support 탐색 수와 결과를 남긴다. |
| `try_retire(request)` | baseline은 Q16 ordered ring의 head만 완료한다. 정정 tuple의 쓰기가 끝나기 전에는 head를 제거하지 않는다. |
| `feedback_ack(request)` | 모든 DATA/CHECK의 논리적 commit과 실제 쓰기 완료를 확인한다. ACK 이전 부모·scratch 재사용을 금지한다. |
| `node_committed(node)` | PASS/raw DUE/정정 후 상태 중 확정된 tuple을 다음 ADD가 사용할 수 있다. |

두 자식의 `node_committed`와 해당 MAT·행·이동 경로 자원을 모두 확보한 뒤 부모를 실행한다. 이미 fault-free trace의 시각을 고정해 놓고 정정 시간을 끝에 더하는 방식은 이 계약의 실험이 아니다. 정정 지연이 부모·이후 capture·MOV 발행 시각을 바꾸는 **closed-loop** 재생이어야 한다.

## 2. 기준 디지털 구조와 clock

첫 연결은 `pipelined_normal_shared_alarm`, 정상 입구 1개, 공유 alarm core 1개, outstanding ring 16 entries, ordered retirement다. Q16은 16개의 정정기가 아니며, ring 밖의 capture buffer와 PuD에 남은 ready tuple은 각각 별도 용량으로 센다.

| 항목 | 기준값과 의미 |
|---|---|
| normal latency / II | 첫 정상 응답 1 cycle / 매 cycle 1개 수락 가능. 실제 input 공급·ring 공간이 전제다. |
| isolated alarm response | support를 m개 시도했다면 m+3 cycle. |
| isolated alarm 다음 수락 | m+4 cycle. 평균 제공 부하에는 이 점유량을 사용한다. |
| 전체 top 제어 | ring dispatch·core 연결·같은 edge의 수락/완료/retirement 차이는 기존 RTL testbench와 대조한다. 위 식만으로 전체 top latency를 대신하지 않는다. |
| 기준 clock | `corrector_clock_hz`를 명시적 config로 둔다. 500 MHz/1 GHz는 선택한 조건값이지 timing closure 결과가 아니다. |

현재 `rtl/generate.py`는 representable CORRECTED head에 `out_ready && feedback_ack`를 요구한다. PASS, DUE, unmaterializable 후보는 원래 raw tuple을 유지하는 retirement 경로다. g4/t2 기존 calibration의 isolated fixture에는 m=0/1/8/36이 포함되고, generated source SHA는 `d87de2baccf1dda6967665c78891e43ad61450e5455cd7f80caa75f072acf924`다. 정확한 cycle 대응은 참조한 source SHA와 simulator adapter SHA를 묶고, 같은 입력/ready/ACK 패턴으로 RTL과 비교한다. time-shared normal II4 경로는 별도 ablation이며 기준에 섞지 않는다.

gem5 tick을 유일한 시간 저장 단위로 쓴다. DRAM clock, controller clock, corrector clock, 각 clock의 위상과 tick period를 manifest에 기록한다. 수락·완료를 해당 clock edge로 올림하고, 같은 tick의 이벤트 우선순위를 고정한다. `cycle × ns`와 서로 다른 domain의 cycle을 직접 더하지 않는다. CDC가 필요하면 유한 FIFO·전달 지연을 별도 파라미터로 두고, 아직 RTL로 검증하지 않은 CDC는 MODEL이라고 표시한다.

## 3. Capture는 유효 payload와 실제 전송을 따로 센다

DATA/CHECK의 폭은 저장 tuple마다 전달한다. 현재 g4 compact DEC의 source 폭이 `[8,8,8,8,10,11,11,11]`일 때, n항 부분합의 보수적 signed 폭은 source 폭+8+ceil(log2 n)이다. 실제 채택한 코드 행렬·곱/ADD 구현의 폭 증명으로 최종 확정한다.

| 예시 | 논리 payload | 40bit × 8-role transport |
|---|---:|---:|
| 4항 노드 | 155bit | 320bit + metadata |
| 4096항 root | 235bit | 320bit + metadata |

첫 연결부의 정정기 위치는 **controller 쪽 MODEL sensitivity**로 명시한다. 이는 최종 물리 배치를 확정하는 결정이나 검증된 locality가 아니다. Bank 근처 offload와 비교할 때 경로·포트·대역폭·버퍼를 각자 선언하고 같은 결과표에 위치를 남긴다.

유효 bit 수를 8로 나눈 값이 DRAM 읽기량은 아니다. 다음을 주소별로 계산한다.

1. 각 role의 MAT/chip/row/column/bit-plane와 capture 순서를 정한다.
2. 실제 address mapping, rank/chip 조직, burst 크기와 정렬로 읽을 transaction을 생성한다.
3. transaction 안의 유효 mask를 기록한다. 같은 burst에 들어오는 역할은 합칠 수 있지만 필요한 일부만 읽었다고 전체 burst 비용을 지우지 않는다.
4. 연속 bit-plane 접근·행 교체·read/write turnaround·refresh와 controller queue를 native memory path에 반영한다.
5. DRAM 읽기 후 transposition/gather·serial/parallel 변환이 필요하면 회로·buffer·지연을 계상한다. 기존 HFF의 4bit 이동과 외부 DDR transaction을 같은 단위로 취급하지 않는다.

논문의 특정 8-chip/128-MAT cache-line 분산을 유지하며 한 칩의 16 MAT만 유효하다면 64B 중 최대 8B만 유효할 수 있다. 이것은 해당 mapping의 조건부 상한이다. 다른 조직을 채택하면 주소 열거로 다시 계산하며, 19.2 GB/s 같은 channel 명목값을 논리 payload에 바로 적용하지 않는다. 외부 capture 경로가 아직 구현되지 않았으면 `capture_backend=parameterized_model`로 표시하고 `native_capture=false`를 남긴다.

MAT16의 L4 첫 checkpoint에서 준비될 수 있는 256개 tuple은 Q16으로 한 번에 들어가지 않는다. 미수락 노드는 PuD 행에 유지하고 조금씩 capture한다. `ready_backlog`, `capture_buffer_occupancy`, `ring_occupancy`를 각각 측정한다. 공간 부족 시 drop·자동 PASS·0/정상값 대입을 금지한다.

## 4. Feedback과 물리 lockstep

성공 정정은 전체 DATA+CHECK tuple에 대해 논리적으로 원자적이어야 한다. 기준 feedback 경로는 전체 tuple 쓰기를 계상한다. 일부 필드만 실제로 바뀌는 경우에도 **candidate 변경 수**, **commit 변경 수**, **physical write 양**을 따로 기록한다. dirty-field 최적화는 별도 검증한 mode로만 추가한다.

CHECK MAT의 네 열은 서로 다른 보호 그룹을 담는다. 한 그룹 CHECK만 쓸 때 나머지 그룹을 보존하는 검증된 mask 또는 read-modify-write/merge 경로가 필요하다. 동일 row에 대한 중첩 feedback은 직렬화하거나 안전하게 병합한다. RMW의 read와 write, 행 보존, padding을 모두 센다. mask 경로를 찾지 못했다면 쓰기 비용 0으로 두지 말고, 보수적 RMW 모델 또는 BLOCKED 상태를 사용한다.

현재 MAT-wide 명령 모델에서는 G0의 정정 대기가 공유 CHECK MAT에서 G1~G3의 다음 ADD도 막을 수 있다. 첫 구현은 16-MAT cohort의 다음 동일 단계 명령을 필요한 모든 열이 commit된 뒤 발행하는 보수적 barrier를 사용한다. 노드별 ready만으로 MAT의 서로 다른 열을 서로 다른 명령으로 진행할 수 있다고 가정하지 않는다. 이후 더 세밀한 scheduling은 column mask, operand 재배치, 물리 자원 중재가 구현된 경우만 별도 실험한다.

PASS는 raw를 유지하므로 원칙적으로 데이터 writeback이 없다. DUE·표현 불가 후보도 **전체 raw DATA+CHECK**를 유지한다. 후보 일부를 반영한 뒤 실패 처리하거나, DATA만 되돌리고 CHECK를 남기면 안 된다. raw 유지 이후 해당 retirement가 완료되면 부모 진행을 허용한다. no retry 정책을 유지한다. PASS/DUE의 물리 쓰기 생략과 ring/의존성 완료 비용 생략을 혼동하지 않는다.

## 5. 이벤트 식별자와 provenance

논리 노드 ID는 physical row 주소와 분리한다. 최소 schema는 다음과 같다. 큰 W/x·tuple 본문은 별도 압축 파일에 두고 hash로 참조할 수 있다.

```json
{
  "schema": "piec_gemv_checkpoint_v1",
  "run_id": "...", "trial_id": 0, "policy": "P0",
  "node_id": "batch0:g0:k0:n4", "group_first_output": 0,
  "output_batch": 0, "k_start": 0, "terms": 4,
  "tree_hash": "...", "children": ["...", "..."],
  "matrix_hash": "...", "input_hash": "...", "code_variant_hash": "...",
  "arithmetic_graph_hash": "...", "microprogram_hash": "...",
  "mapping_hash": "...", "simulator_commit": "...", "adapter_commit": "...",
  "widths": [18,18,18,18,20,21,21,21],
  "physical_owners": [
    {"role": "D0", "channel": 0, "rank": 0, "bank": 0,
     "chip": 0, "subarray": 0, "mat": 0, "rows": [0],
     "columns": [0], "allocation_epoch": 0, "value_version": 0}
  ],
  "ready_tick": 0, "capture_start_tick": 0, "capture_done_tick": 0,
  "normal_accept_tick": 0, "normal_done_tick": 0,
  "alarm_accept_tick": null, "alarm_done_tick": null,
  "retire_eligible_tick": 0, "feedback_start_tick": null,
  "feedback_ack_tick": null, "committed_tick": 0,
  "outcome": "PASS", "solver_supports_tried": 0,
  "raw_tuple_hash": "...", "committed_tuple_hash": "...",
  "logical_payload_bits": 155, "physical_read_bytes": 0,
  "physical_write_bytes": 0, "traffic_backend": "native_or_model",
  "outcome_source": "p0_healthy_or_saved_trace_or_synthetic"
}
```

위 tick 0과 주소 0은 schema 예시일 뿐 측정치가 아니다. 각 role의 전체 bit-plane 소유자를 빠짐없이 표현하고 `rows:[0]` 같은 placeholder를 실제 결과 파일에 남기지 않는다. 수락 시 pin한 allocation epoch·value version을 feedback 직전에 대조한다. 불일치면 stale response를 재사용된 주소에 쓰지 말고 명시적 오류로 중단한다. `node_id` 재사용·누락·중복 반영도 실패다. cancellation/reset 후 epoch를 갱신하고 남은 응답을 검증한다.

## 6. 저장 오류 trace를 연결하는 규칙

초기 healthy p0 실행은 모든 checkpoint를 생성하고 overhead hook을 통과한다. 이후 아래 source를 명시적으로 구분한다.

| source | 허용되는 의미 |
|---|---|
| healthy p0 | 산술·mapping·normal/capture/commit의 clean 비용과 기능 검증 |
| synthetic alarm | 큐 포화, 순서, backpressure, 긴 검색/ACK 등 deterministic protocol 검증. 품질 확률이나 실측 alarm 빈도로 쓰지 않음 |
| 기존 저장된 P0 event | 같은 코드·입력·노드 DAG·폭·policy의 실제 solver/outcome/state delta를 재사용한 timing sensitivity. 기존 MC 표본 수를 늘리지 않음 |
| 새 native fault 실행 | 실제 primitive와 active-bitline fault site가 연동된 별도 기능·확률 실험. 이 초기 timing 연결부의 필수 조건은 아님 |

기존 `state_delta_v1`에는 nonzero syndrome·state innovation·local fault 등 sparse event만 저장될 수 있다. **전체 정상 검사 노드 DAG와 모든 PASS 준비 시각**을 재구성하고 sparse alarm을 덮어써야 한다. alarm만 리스트로 읽어 정상 경로의 부하·capture traffic을 계산하지 않는다. 헤더/footer·CRC·code variant·kernel·input/source SHA와 completed trial ID를 검증한다. 손상되거나 끝이 없는 trace는 실패로 남긴다.

같은 logical graph라도 scheduling이 바뀌면 도착 시각은 새 의존성으로 다시 계산한다. LC/GB 이동, 산술 폭·명령 DAG, faulty site, L12 grouping이 바뀌면 기존 bit-primitive 품질 표본과 동등하다고 할 수 없다. 이때는 `TIMING_PROXY_REUSED_OUTCOMES`라고 표시하거나 새 기능 모델을 준비한다. L12를 L8/16 trace로 대체하지 않는다. 재생만으로 99% 품질을 새로 입증하지 않는다.

## 7. 비교 mode와 보고 지표

우선 `M0_DATA_ONLY`, `M1_MATCHED_CHECK_COMPUTE_BYPASS`, `CHECK_ONLY_HEALTHY`, `P0_FULL`을 구현한다. M0는 같은 16 MAT 한도와 같은 W/x에서 DATA만 계산하는 실제 무보호 baseline이며, 줄어든 CHECK 공간을 어떻게 활용하는지 명시한다. M1은 DATA/CHECK arithmetic과 mapping을 유지하되 검사·정정 비용을 우회하는 diagnostic이고 기존 RTL의 실재 mode로 부르지 않는다. CHECK_ONLY_HEALTHY는 전체 capture·normal·retirement 비용을 포함한 clean 경로다. P0_FULL은 같은 경로에 저장된 또는 synthetic alarm과 feedback을 연결한다.

모든 mode에서 source 준비 R=KW·W/R 이동, 최초 x 배치·재사용, source-free GEMV와 cold end-to-end 시간을 따로 보고한다. `P0−M1`은 overlap 이후 makespan 차이이며 alarm service 합계와 같지 않다. `CHECK_ONLY_HEALTHY−M1`은 정상 검사 경로의 비용을 파악하기 위한 비교다. scheduling이나 물리 자원 차이가 있으면 동일 조건 차이로 가장하지 않는다.

필수 출력은 GEMV 완료 tick/ns, 정상/check/alarm/CORRECTED/DUE/표현 불가 횟수, 참값 복원·오정정(기능 reference가 있을 때), 실제 support 수와 core 점유, payload/transaction/read/write/feedback 양, 각 단계의 준비~수락~완료~commit 대기, ring/capture/backlog 최대 및 분포, HOL stall, MAT/cohort별 compute·MOV·capture·feedback·dependency stall, C/A/global/HFF 경로 점유, 마지막 drain 시간이다. 중첩된 자원 busy 시간을 더해 전체 지연이라고 보고하지 않는다.

여러 입력을 실행했을 때만 P50/P95/P99와 표본 수를 함께 보고한다. 단일 deterministic GEMV의 노드 지연 P99를 전체 GEMV 실행 지연 P99로 부르지 않는다. 주 비교가 성공한 뒤 정상 lane·alarm engine·Q16/32/64를 한 축씩 sensitivity로 늘린다. 복제 회로의 합성 면적·timing은 별도 근거가 없으면 MODEL/OPEN이다.

## 8. 필수 검증과 중단 기준

1. 모든 PASS 동시 도착과 Q16 포화: 수락 전 raw 유지, 수락 요청 exactly-once, 손실/중복 없음.
2. 앞의 긴 alarm 뒤 여러 PASS: baseline의 ordered HOL과 처리 완료/commit의 차이를 확인.
3. 둘 이상의 동시 alarm: core1 직렬화, queue 순서·가변 support 수·DUE 검색 점유 확인.
4. 같은 그룹 두 자식과 부모: 부모가 두 commit 전에 실행하지 않고 independent node만 허용됨을 확인.
5. delayed/reordered ACK 및 CHECK RMW: 이웃 그룹의 비변경 열 보존, partial tuple 가시성 없음.
6. epoch mismatch·scratch 재사용·reset/cancel: stale write 금지, 정확한 failure receipt 보존.
7. DUE·표현 불가 후보: raw 전체 동일 hash, no retry, 부분 candidate commit 없음.
8. 같은 tick에서 ring full/pop/push 및 core ready/valid: source RTL testbench와 cycle 단위 대조.
9. 최종 clean output은 independent signed integer GEMV와 동일. deterministic saved trace는 검증된 reference P0 결과 hash와 동일.
10. 전체 검사 수와 role·주소·폭·payload 합계가 독립 mapping/count 검증과 일치. L12는 별도 DAG·tail 검증 전 실행하지 않음.

native 지원이 없는 경로, 기능 불일치, 깨진 provenance, 미해결 주소 충돌은 BLOCKED/PARTIAL로 남긴다. 이미 통과한 단계와 유효 raw 결과는 보존하고 누락을 자동 PASS로 메우지 않는다. 최대 실행 시간은 현행 정책대로 `null`이며, 이 문서가 새로운 시간 cap·자동 재시도·background scheduler를 만들지는 않는다.

## 근거 경로

- [`기타/PIEC_Design_Verification_20261102.md`](../../기타/PIEC_Design_Verification_20261102.md): “현재 RTL과 MODEL에서 가능한 동시 처리”, “권장 병렬 구조와 원자적 반영”, “큐와 데이터 이동이 만드는 병렬성의 한계”.
- `30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/rtl/generate.py`: `service_top` ordered ring·feedback ACK, normal latency/II metadata. 실제 연동 때 live source SHA를 pin한다.
- `30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/timing/replay.py` 및 `timing/README.md`: 기존 MODEL/reference 경계, finite-service replay와 sparse event 검증.
- `30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/events.py`: 현재 `state_delta_v1`·geometry·source/partial width semantics. 과거 `30_experiments/2026-10-31_pum_tree_latency_area/src/events.py` 사본과 혼동하지 않고 실제 재사용 source hash를 확인한다.
- `30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/rtl/g4_t2_pipelined/calibration.json`: g4/t2 pipeline normal1/II1 및 alarm response/occupancy의 기능 cycle calibration.
