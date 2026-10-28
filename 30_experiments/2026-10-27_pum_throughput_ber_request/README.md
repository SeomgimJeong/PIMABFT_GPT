# VSC experiment request: MIMDRAM protection throughput and PuM/PIM BER

요청일: **2026-10-27 KST**. 실행 상태: **bounded pilot17,234 jobs 완료, 실패0; 전체 요청은 PARTIAL**. native gem5 build는30min+단회10min cap에서 미완료로 종료했다. 대형/정밀도/native 및 비용 교차검증 미완료를 구분했다. [실제 실행·검증·결과 위치](EXECUTION.md). 아래의 인계 시점 설명과 원래 조건은 보존한다.

## 1. 최신 사용자 요청과 비교 범위

이번 요청은 이전 `PIEC_Simulator_Handoff_20261027.zip`의 비교·실험 범위를 수정한다. 이전 ZIP 전체를 복사하지 않고 필요한 확률 도구와 결과 schema를 이 디렉터리에 풀어 넣었다. **VSC는 이 디렉터리의 명세를 현재 실행 기준으로 사용한다.**

| 항목 | 이번 실행 기준 |
|---|---|
| PuM throughput | 동일한 MIMDRAM GEMV에서 **MIMDRAM+PIEC 대 MIMDRAM+C2M**. 무보호 MIMDRAM은 정규화 기준 |
| MIMDRAM+C2M의 의미 | MIMDRAM의 bit-serial 산술·배치·MAT 구조에 C2M §VII의 ECC 검사/복구를 이식한 `C2M_ECC_adapted`; native Johnson-counter 산술로 바꾸지 않음 |
| 제외 | **C2M+PIEC**, native C2M 대 MIMDRAM 시스템 비교, PIM 시뮬레이터 신규 선정·설치·throughput 실험 |
| PuM 확률 | **SEC / DEC / TEC / QEC 전부 필수**: 미지 data/check 출력 symbol t=1/2/3/4개 정정 후보 |
| PIM 확률 | 기존 **61 data+3 check SECDED 목표**, 1PU/bank×4 lanes/PU의 선언된 기능 매핑, persistent lane 및 iid BER; native PIM simulator에 의존하지 않음 |
| 공통 | INT only, 정확 T=0 주결과; 기존 T>0 정수 threshold는 별도 부실험; data와 checksum 모두 faultable |
| 복구 | PIEC PuM은 **no retry**; 정정 불가는 DUE. C2M 이식 비교군의 native-style replay는 그 비교군에만 허용·비용 포함. PIM은 first-attempt 정정/거부를 주평가하고 DUE 이후 복구는 이번 실험 밖 |

C2M 원문 §VIII-C, Fig.17은 RCA+ECC를 포함하고 §VII 보호가 RCA에도 적용된다고 설명한다. 따라서 이 비교 방향에는 원문 근거가 있다. 다만 이식한 보호 명령열·ECC/parity 상태·checkpoint를 검증해야 하며, 논문의 counter-specific 비용 표를 MIMDRAM에 그대로 곱하지 않는다.

## 2. VSC에서 바로 시작하는 순서

1. 저장소의 `AGENT_WORKFLOW.md`, `RESEARCH_CONTEXT.md`, `10_workspace/CURRENT.md`, 이 문서와 [VSC_TASK.md](VSC_TASK.md)를 읽는다. 기존 완료 결과·과거 노트를 보존한다.
2. **EXP-20261027-02**: MIMDRAM 기능/시간 기반과 C2M 보호 이식을 구현하고 p=0 throughput부터 재현한다. [상세](PUM_THROUGHPUT.md)
3. **EXP-20261027-03**: 같은 기능 모델에 SEC/DEC/TEC/QEC decoder와 PuM primitive BER sweep을 붙인다. 작은 exact reference부터 모든 t를 확인한다. [상세](BER_PROTOCOL.md)
4. **EXP-20261027-04**: PIM 61+3 기능 모델·오류 전파·binomial/BER sweep을 구현한다. PIM 시뮬레이터를 찾는 일로 이 단계를 지연시키지 않는다.
5. 기능·시간·통계 검증을 통과한 설정만 확대한다. 각 실험의 부분 완료/미완료를 분리하고 결과/재현 명령을 저장한다.

사용자는 이번에 GitHub 실험 요청 등록을 명시했다. VSC는 이 요청 범위의 구현과 bounded 단계별 실험을 진행할 수 있으며, 별도의 반복 승인 절차를 새로 만들지 않는다. 이 인계는 현재 ChatGPT에서 실험이 실행됐다는 뜻이 아니다. 스케줄 생성·수정은 요청 범위에 없다.

## 3. 코드 강도와 확률의 단위

| 이름 | t: 미지 오류 symbol 정정 목표 | 최소 checksum 후보 r | 추가 1개 오류까지 안전 거부하려는 선택 후보 |
|---|---:|---:|---:|
| SEC | 1 | 2 | 3 (SECDED) |
| DEC | 2 | 4 | 5 |
| TEC | 3 | 6 | 7 |
| QEC (quadruple error correction) | 4 | 8 | 9 |

표는 **필요 checksum 수와 실험 후보**다. 정확 산술에서 실제 `H=[C|-I_r]`의 필요한 열 독립성·decoder를 확인해야 보장이 성립한다. t는 MAJ fault 수나 bit 수가 아니라 **틀린 data+checksum 출력값 수**다. PIM의 r3 SECDED를 PuM r2 SEC와 혼동하지 않는다.

`N`개 고정 iid fault 기회에서 `F~Binomial(N,p)`. 실제 기능 모델로 `F → Q_data,Q_check → decoder outcome`을 구한다. 고정 trace는 f별 조건부 결과를 얻어 binomial 재가중할 수 있다. fault에 따라 재실행/명령 수가 달라지는 전체 C2M 경로와 faultable correction 경로는 direct MC를 쓴다. [BER_PROTOCOL.md](BER_PROTOCOL.md)에 분모·tail·CI·표본수를 명시했다.

## 4. 포함 파일과 확인 상태

- [PUM_THROUGHPUT.md](PUM_THROUGHPUT.md): 비교군, C2M 이식, 명령·자원·throughput 모델.
- [BER_PROTOCOL.md](BER_PROTOCOL.md): PuM SEC–QEC와 PIM SECDED의 binomial·BER 실험 명세.
- [VSC_TASK.md](VSC_TASK.md): 실행 단계, 구현할 CLI, 검증 관문, 자원 제한, 결과 계약.
- [SOURCES.md](SOURCES.md): 논문과 확인한 코드 SHA/경로.
- `configs/*.json`: 실행기가 읽도록 구현할 계획 계약. native simulator 설정이 아니다.
- `tools/binomial_sweep.py`, `tools/selfcheck.py`: 작동하는 확률 보조 도구. 실제 decoder/시뮬레이터를 구현한 것은 아니다.
- `schemas/trial.schema.json`: 결과 기록 형식. 고정 f·영구 fault 시행은 p=null을 쓸 수 있다.

이전 확률 도구의 337개 수치/입력 계약 검사와 이번 요청의 t=4·f=10 smoke가 통과했다. [등록 전 검사](VALIDATION.md)를 참고한다. 원격 source 정적 검토와 확률 helper 검증은 native simulator 실행·PIEC 정정률·throughput 결과와 별개다.
