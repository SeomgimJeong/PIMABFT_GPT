# 11월3일 MAT16 native 실행 사후 분석

**프로세스는 종료했지만 본 GEMV 실험은 미실행이다. 최종 상태는 PARTIAL_OR_FAILED다.**

시작은2026-11-03 23:27:35 KST,종료는23:48:43 KST,경과1267.94초(21분7.94초)다. 시간 상한은null이며 이동 검증의SIGABRT(returncode -6)로 종료했다. 기록된 peak owned RSS는7,841,243,136바이트(약7.30GiB)다. native_build의1178.64초에는 기존 pristine 빌드의 lock 대기가 포함된다. 빌드 캐시는 저장소 밖에 있다.

## 무엇을 실제로 검증했는가

| 범위 | 결과 | 해석 |
|---|---|---|
| 독립 HOST AP/AAP 기능 reference | PASS, signed8×8 전수65,536쌍과 CHECK10/11·wideADD | 실제 gem5 전수 실행과 구별 |
| 같은 guest의 HOST command schedule |96건 PASS | L4/L8/L12와 모드·tail·정정 의존성의 기능 control; timing 결과 아님 |
| pristine 및 확장 gem5 빌드 | PASS | pin/patch/두 ELF SHA 사후 재검증 |
| pristine upstream allocator/AND/NOT/ADD32 | 실제 gem5 PASS | 원본 ELF의 작은 기능 control |
| MAT16 allocator/geometry | 실제 gem5 PASS |16개의8MiB 물리 연속 mapping,1024행/1016 usable,상수·2MiB/8MiB 경계·pool exhaustion |
| signed 완성곱·가변폭 ADD | 실제 gem5 PASS |9개 RowOp 명령에서372개 검사; native INT8 전수검사는 아님 |
| LC/GB 이동 | 실제 gem5 FAIL | LC31bit 이동 처리 후 rank event counter assertion |
| native 정정 capture/feedback control | NOT_STARTED | 이동 gate 뒤 단계 |
| 작은 native GEMV 및 오류 control | NOT_STARTED |15case 모두 미실행 |
|4096² 네 모드 및 cancellation/tail | NOT_STARTED |18case 모두 미실행;4096² 주요12case 포함 |

`planned_native_GEMV_status.csv`는33개 예정case를 모두 NOT_STARTED로 표시한다. 실행되지 않은 timing은 빈칸이며0cycle 측정으로 취급하지 않는다. native throughput/latency/corrector overhead 및 L4/L8/L12 우열은 판정할 자료가 없다. 새 Monte Carlo 표본은0이다.

## 실패 메커니즘

원래 `native_validate/artifacts/movement_control/stdout.log`는 `DRAMInterface::respondEvent()`에서 `rank_ref.outstandingEvents > 0` assertion 실패를 기록했다. 마지막debug의명령은LC(kind1),전체558bursts다. 기록된 C++ source SHA와 일치하는 simulator header의 카운터 형식은 `uint8_t`로 최대255다.

동일한 frozen 이동 helper를 이용한 독립 정적 재현 결과는 다음과 같다.

| 이동 | 폭 | read 완료 이벤트 | write bursts | 전체 |
|---|---:|---:|---:|---:|
|LC|8|96|48|144|
|LC|19|228|114|342|
|LC|31|372|186|558|
|GB|8|32|16|48|
|GB|19|76|38|114|
|GB|31|124|62|186|

현재 확장은 한 event callback 안에서 전체 전송의 미래 완료를 예약한다. `doBurstAccess()`의 각 read는 카운터를 먼저 증가시키고,`respondEvent()` 감소 callback은 전체 예약 loop가 반환한 후 실행된다. 따라서 직렬 DDR 전송 MODEL에서도 host event reservation 수는 동시에 커진다. LC31bit에서 read만372개여서8bit 카운터를 넘는다. 다른 event가0이라고 둔 정적 control의 read 예약 값은372 mod256=116이며,추가 write/precharge event가 존재해도8bit 표현 범위의 결함은 남는다.

정적 overflow는 재현됐고 마지막 native558-burst trace 및 assertion 위치와 일치한다. 원래 abort 순간의 정확한 카운터 값·추가 event 수는 로그에 없으며,카운터 확장만으로 모든 runtime 문제가 해결됨을 검증한 상태는 아니다. 다음 수정에서는 충분한 폭·event lifecycle·증감 균형을 함께 검증해야 한다. 같은 bulk 예약 구조의 checkpoint capture/feedback도 검사 대상이다. assertion을 제거하거나 이동을 건너뛰어 성공으로 처리해서는 안 된다.

## 결과의 연구적 의미

signed full-product/CHECK 폭과1024행 매핑이 실제 확장 gem5에서 작은 control을 통과했다는 구현 근거는 얻었다. 그러나 full GEMV의 행 lifetime,LC/GB 보존,정정 후 dependent progress,finiteQ16 연동,측정 ROI의 end-to-end 동작은 아직 전체 검증되지 않았다. HOST96건 PASS가 이 native 통합 실패를 대신하지 않는다.

MAT/chip 선택의 이상적 제어 지연,LC/GB 직렬 DDR 전송,500MHz 가정 정정 서비스/whole-batch barrier는 선언된 MODEL이다. 실행 이후에도 이들이 물리 회로·전체 RTL transport의 측정값으로 바뀌지는 않는다. 과거 MC의 graph/RNG와 이번 AP/AAP graph 사이의 호환성도 OPEN이다.

11월4일 pull한 EXP-20261104-01은 L12의 faulted-state ADD→narrowing→raw/corrected feedback 계약을 읽는 별도 PROPOSED 정적 감사다. 이번 p=0 산술 control 통과는 그 계약을 해결하지 않는다. 기존120/240 L12를 자동 변경하지 않았고,새 제안이나 추가 native 실험은 실행하지 않았다.

## 저장 trace 감사와의 관계

EXP-20261103-01의 원본 저장 trace 감사는 종료했고독립 decode·gzipCRC/EOF·저장 root exact 비교는PASS다. 검증수 V=8,387,584,alarm A=19,088,단독alarm service work=168,261이다. 마지막 값은sum(m+4)이며전체 GEMV 경과cycle이 아니다. 저장P0 root squared error는0이다.

물리 payload/destination 할당·owner/version·최종 consumer·전체 handshake timing이 없어 ordered/2×8shard/node-ready의 실제 동일자원 timing 비교는UNIDENTIFIABLE이다. 따라서 최종상태 PARTIAL_RECONSTRUCTABILITY_GATE를 유지한다. 이 단일 저장 표본과 toy protocol control에서99% 품질 또는 실제 speedup을 주장하지 않는다.

## 재현·후속 순서

1. `30_experiments/2026-11-04_mat16_run_review/run.sh`로 저장 receipt·47source SHA·binary SHA 및 정적 counter probe를 재검증한다.
2. 별도 수정에서 event counter 용량과 lifecycle을 고치고LC/GB6controls·checkpoint를 실제 gem5에서 재실행한다.
3. native controls와 작은15case를 통과한 후 새로운 run ID로4096²12case 및 대조6case를 수행한다. 원래 실패결과를 덮어쓰지 않는다.
4. 신뢰성 결과를 이식하기 전에는 제안된L12 arithmetic/full-return 계약과native fault graph 호환성을 검증한다.

현재 실행코드·원래 source/config/raw는 유지했고재실행하지 않았다. 이번 사후 검증은47source drift0,stage stdout/stderr SHA,기록된 두 ELF SHA,geometry receipt·PASS markers를 확인했다. 세부 기계판독 결과는POSTRUN_AUDIT.json과movement_event_probe.json에 있다.

로컬 원본 출력은1,179,763,485바이트(약1.10GiB)이며 대부분RowOp debug log다. 큰debug·ELF·binary fixtures는 로컬에 보존하고Git에는 작은JSON/CSV/로그·정확한원본inventory/SHA·실패trace tail을 게시한다. 실행마다 source/build를 복제한 용량이 아니다.
