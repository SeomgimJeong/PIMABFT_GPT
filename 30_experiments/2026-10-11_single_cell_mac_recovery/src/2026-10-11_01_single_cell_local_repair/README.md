# EXP-20261011-01 single-cell repair engine

이 폴더는 raw W8/R16 한 비트의 고정 방향 노출과 실제 코드 기반 복구를 검증하는 C++17 소스입니다. 실행 결과는 campaign의 `runs/EXP-20261011-01_cell_repair_epochs/<run-id>/`에 생성됩니다. 사용자 실행 스크립트와 컴파일·자원 제한·병렬 실행·전체 결과 요약은 campaign 공통 runner가 관리합니다.

`gate`와 `smoke`는 설치/구현 확인입니다. 전체 실험은 `deterministic` K64와 `followup` K128 10개 fixture이며, 설치 검증에서 자동으로 전체 실험을 실행하지 않습니다. 직접 engine을 사용할 경우 `--profile gate|smoke|deterministic --out DIR`; follow-up은 `--profile followup --fixture FILE --locations FILE --out DIR`입니다. Fixture 첫 줄은 `4 128`, 이후 row-major W512개와 x128개입니다. Locations는 중복 없는0..8191 좌표128개입니다.

`config.json`은 전체 행렬의 정확한 계획 수를 기록합니다. deterministic 기본8192 방향별 노출×3입력×4정책×2단위=196608, recurrence18432, epoch3840, 합계218880 primary cases입니다. 별도 clean10개(E4 포함)와 MAC24개가 추가됩니다. Follow-up은 fixture당2560 primary cases와34 controls입니다. Gate348/smoke924 primary cases는 전체 행렬을 대신하지 않습니다. 각 run의 metrics에서 planned/completed 일치를 검사하며 중간 실패는 nonzero와 `failure.json`으로 남깁니다.

저장소는 W row-major INT8 다음 R row-major little-endian INT16으로 구성합니다. R은 intended W에서 한 번 생성하며 손상된 W를 사용해 다시 encoding하지 않습니다. 읽기는 raw state를 바꾸지 않습니다. 임의 XOR 재발은 없으며0/1 exposure는 같은 cell을 해당 값으로 설정합니다. M0는 결과만 정정합니다. M1은 일반 residual이 있을 때 독립 full audit, M2는 odd-input probe 뒤 독립 candidate-column audit, M3는 epoch 전후 독립 audit으로 write를 허가합니다. Pristine image는 출력/최종 저장 상태의 사후 classifier에만 사용합니다. Runtime alarm·cell selection·write 권한은 code syndrome과 received bytes로 결정합니다.

복구는 논리 word 또는 aligned16-byte read-modify-write, fresh readback, complete candidate-column verification을 실제 state에 수행합니다. 16-byte mode는 매 논리 접근마다16bytes를 charge하며 캐시/합치기를 가정하지 않습니다. Payload 끝은16-byte boundary까지0 padding하고 unaffected unit bytes를 보존/확인합니다. Independent audit arithmetic은 의심 MAC 경로와 분리된 건강한 exact path입니다. 정책별 비용은 CSV의 task/audit/probe/repair/readback bytes와 products에서 비교합니다. 여기의 단위는 LPDDR6 native 명령이라는 주장이 아닙니다.

한 episode에 corrective rewrite1회와 computation retry1회만 허용합니다. RB/USE/LATER 재노출은 실제 write/readback/recovered-task 단계에 도달했을 때만 실행하고 그렇지 않으면 event_status=N/A입니다. 같은 input으로 later reuse를 한 번 실행하며 기존 state와 budget을 유지합니다. 모든 trial은 서로 독립적으로 intended image에서 시작합니다. 각 computation은 새로운 zeroed accumulator를 사용하며 retry는 명시적 reset/discard 이벤트를 기록합니다.

Queue의 epoch 설명은 "four"라고 적었지만 다섯 cut을 열거합니다. 다섯 개 모두 구현합니다: pre-audit 이전, 첫 task 중간(row3 column0 직전), 선택 operand read 직전, 마지막 epoch MAC 이후, 선택 word의 post-audit read 직후. E4 입력은 `[all1, onehot0, all0, alternating]`이고 실패 시 같은 입력을 replay합니다. Post-read 직후 mutation은 이미 완료된 output에 영향을 주지 않으며 later pre-audit에서 검출합니다. Follow-up E4는 동일 random input을4회 사용해 E1과 일치시킵니다.

Clean-storage MAC controls는 row1-product sign inversion(transient/persistent)과 balanced L0 multiplier zero(y1/z0)를 포함합니다. 이 controls에서 저장소 write는 항상 금지되어야 하지만 M0의 잘못된 output correction은 범위 밖 반례로 기록합니다. Secondary2-cell witness는 primary denominator에 포함하지 않습니다. 주소/selector/shared-x/FP8/physical timing/energy 실험은 아닙니다.

출력 `results.csv`는 모든 case별 숫자입니다. `metrics.json`은 실제 완료 수/strata/위반 수, `validator_cases.jsonl`은 독립 Python 재검증용 대표 raw images와 사건들, `cell_event_trace.jsonl`은 대표 trace입니다. 독립 validator receipt의 read는 `["read",kind,row,column,bytes,value]` compact array로 전체 순서를 기록합니다(kind0 task,1 probe,2 audit,3 repair,4 readback). 별도 trace 파일은 read arrays를 중복하지 않고 모든 exposure/write/reset/compute/publication 사건을 기록합니다. 비용은 전체 case의 전체 접근을 계수합니다. Full raw result를 duplicate하지 않습니다. `witness_cases.json`과 `audit_and_repair_cost.md`는 별도 controls/비용 가정입니다. Run README의 command/source commit/hash/runtime은 공통 runner가 실제 수행 후 작성합니다.
