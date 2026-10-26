# 2026-10-26 실행 결과

사용자가 선택한 **최신 r=3과 공통 검증** 범위의 10개 소프트웨어 단계를 구성하고 실행했다. [최종 전체 실행과 자동 분석](runs/20261026T161351_619472+0900/RESULT_ANALYSIS.md), [수치 JSON](runs/20261026T161351_619472+0900/results_summary.json), [실행 manifest](runs/20261026T161351_619472+0900/manifest.json)에 명령, 환경, 소스/바이너리 해시와 결과가 있다. 합산 단계 실행·검증 시간은 23.66초, 단계 출력은 약 52.73 MiB이다. 빌드 시간은 별도이며 이전 개발/UBSAN 실행도 보존했다.

## 실제 수행한 항목

| 항목 | 완료한 유한 행렬 | 결과 |
|---|---:|---|
| r3 기본 gate | 19,899개 erasure/DED 검사, 별도 rank/width/range/owner 검사 | 독립 검증 PASS |
| r3 영구 MAC 고장 | 5,778건 + 정상 대조군 27건 | 잘못된 출력·DUE·소스 write 모두 0 |
| 진단 후 erasure gate | 1,282,419개 논리 검사 | 외부 singleton/pair 오류 거부 PASS |
| SAME/CHECK0/1/2/SPARE 비교 | 25,272개 정책별 고장 기록 + 대조군 45개 | 잘못된 출력·DUE·소스 write 모두 0 |
| 공통 whole-word 복구 / 전송 | 논리 13,936개 + N/R/W 전송 2,112개, 별도 경계 대조군 46개 | 지원 범위에서 잘못 승인한 출력 0; opaque N 186개는 UNAVAILABLE |
| interleaving | window 6,174개 + adverse 대조군 12개 | 보장 범위 성공; 범위 밖 CONTIG 오승인 72개 보존 |
| raw single-cell 복구 | 43,200개 exposure × N/BE/BL = 129,600개 기록; R0 78개 재사용/대조 기록 | 모든 기록에서 원래 저장 바이트 복구, 이웃 보존 |
| audit-MAC write authority | 1,116개 = 정상 60 + 영구 768 + transient 288 | unsafe U 잘못된 write 12개; 안전 비교군 840개 write 0 |
| 파괴적 PuM Boolean 연산 | 336개 scalar 연산 | 독립 interpreter PASS; 전체 owner schedule 검증은 아님 |
| byte P/Q | 24,600개 raw32 mutation + 별도 witness 5개 | singleton 복구 PASS; 예상 다중 오류/대상 불일치 반례 보존 |

각 행은 논리 패턴, paired 정책, method 기록 등 서로 다른 단위다. 이를 합쳐 물리 고장 횟수나 오류율로 해석하면 안 된다. R0와 재실행 또한 새로운 독립 표본이 아니다.

## 연구에 반영할 해석

**r3의 선택된 정수 모델은 통과했다.** 고장 owner 하나를 full GEMV 전체에서 고정하고, product zero/sign 및 accumulator bit0/63 stuck0/1을 reset과 매 update에 적용했다. 출력 하나만 바꾼 시험이 아니다. 3,823개 고장 기록은 CORRECTED, 1,955개는 PASS였다. PASS는 주어진 입력에서 효과가 가려진 고장도 포함하며, 고장 장치가 정상이라는 뜻이 아니다. 실제 native limb/carry/merge 소유권은 아직 검증하지 않았다.

**진단 후 erasure 정책의 대수적 안전성과 실제 진단은 별개다.** SAME은 bad owner의 원래 역할을 생략하고, CHECK0/1/2는 특정 check를 생략하며, SPARE는 Pool32의 healthy spare를 사용한다. 이미 bad owner를 건너뛰는 SAME을 비용 기준으로 삼았다. 위치는 `GIVEN_MODEL_INPUT`으로 주어졌으므로 이 결과는 첫 고장 위치 진단 성공을 입증하지 않는다. check 하나를 지운 뒤 남은 두 residual을 검사하고, 외부 오류를 투영해 추가 교정하지 않는다.

**최대 coefficient 폭만으로 format을 선택하면 안 된다.** 아래는 M=K=4096에서 최소 정확 폭을 각 packing으로 저장했을 때의 R byte 수다. 모두 실제 native 메모리 측정이 아닌 해석적 계산이다.

| G | 코드 | 최소 signed bits | ideal bits packing (B) | byte packing (B) | 16/32-bit packing (B) |
|---|---|---|---:|---:|---:|
| 29 | P | 13/17/22 | 3,780,608 | 4,653,056 | 5,816,320 |
| 29 | M | 13/16/21 | 3,635,200 | 4,071,424 | 4,653,056 |
| 29 | C | 16/16/17 | 3,562,496 | 4,071,424 | 4,653,056 |
| 32 | P | 13/18/22 | 3,473,408 | 4,194,304 | 5,242,880 |
| 32 | M | 13/17/21 | 3,342,336 | 4,194,304 | 5,242,880 |
| 32 | C | 17/17/17 | 3,342,336 | 4,718,592 | 6,291,456 |

따라서 C의 낮은 peak 폭은 G29 byte packing에서는 M과 동률이고, G32에서는 오히려 더 많은 byte를 쓴다. owner 재배치에 따른 source read 절감량과 transition break-even도 CSV에 계산했지만, native routing 비용·실행 시간·에너지는 UNKNOWN이다. 이번 결과만으로 C나 특정 erasure 정책을 최종 채택하지 않는다. checked128 verifier는 실제 constant-times-syndrome 경로와 full recheck까지 보수적 최대 91 signed bits로 계산됐다. 폭이 넘치는 syndrome 제곱식 shortcut은 사용하지 않았다.

**interleaving은 허용된 footprint에 의존한다.** INTERLEAVE의 L<=D 조건 2,667개 기록은 모두 처음에 원래 batch로 복구됐다. 전체 main window에서는 INTERLEAVE가 2,667/3,087개를 처음에 복구하고 나머지 420개는 DUE 후 한 번 reload했다. CONTIG는 처음에 495/3,087개를 복구하고 2,520개를 reload했지만, q>=3인 72개는 잘못된 tuple을 정상 교정으로 승인해 reload도 발생하지 않았다. 이는 거리4 코드의 지원 범위 밖 반례이며, 이를 숨기거나 DUE를 CE로 세지 않았다. persistent stride 대조군 6개는 reload 후에도 DUE였다. 실제 PIM 전송이 이 contiguous complete-slot 조건을 만족하는지는 OPEN이다.

**numerical recheck만으로 저장 write를 허용하면 위험하다.** audit 경로가 고장 난 unsafe U는 pristine storage에 잘못된 write를 12번 수행하고 같은 고장 경로의 재검사도 통과했다. 독립 parity veto, 독립 audit 비교, 보호된 trusted path, parity-clean에서 audit을 실행하지 않는 경로는 이번 모델에서 저장값을 손상시키지 않았다. TW/PL은 보호 또는 비도달 경로의 정상 대조군이다. raw N/BE/BL의 복구 성공은 보호된 원본 정보·정확한 capture·sole-cell 가정 아래의 결과이며, 모든 chronology/recurrence 상황으로 확장한 결론이 아니다. 별도 freshness 대조 30개에서는 재노출 없는 15개가 fresh replacement와 최종 전체 audit 후 publish했고, readback 전 재발한 15개는 한 번 write 후 DUE로 종료했다.

**whole-word 코드도 인코딩 전 오류와 검사 후 손상을 막지는 못한다.** checkpoint 대조군은 잘못된 accepted source, coherent codeword, shared preparation, dirty destination으로 parity를 재생성하는 경우의 escape와 마지막 검사 뒤의 손상을 그대로 남겼다. block별로는 고쳤지만 global 한 번 교정 정책이 거부한 W 전송 14개도 별도 집계했다. retained source가 필요한 R 비교군에서는 한 번의 보호된 reload로 충분한 경우가 있어, 추가 byte parity의 비용과 이점을 같은 publication 의무에서 다시 판단해야 한다.

## 검증과 남은 범위

- 모든 완료 stage의 CSV/JSON 기록을 독립 Python BigInt/다른 GF 구현으로 재계산했다. 잘못 바뀐 observation을 validator가 거부하는 테스트도 포함했다.
- [최종 artifact 감사](validation/final_artifact_audit.json)는 10개 stage 계획/완료 상태, 현재 공유 소스 해시110회 비교, 성공한 child command23개, artifact154개와 상대 링크86개를 확인했다. [파일별 checksum inventory](validation/final_artifact_inventory.json)도 보관했다.
- [18개 unit test](validation/unit_tests.log)가 통과했다. [UBSAN r3 gate+MAC 실행](runs/20261026T160502_405648+0900/manifest.json)도 통과했다. UBSAN과 최종 full은 동일한 C++ source SHA를 사용하며 서로 다른 UBSAN/release 빌드 flag를 각각 기록했다. report/runner의 이후 자동 분석 추가는 별도 source hash에 기록된다.
- PuM은 scalar Boolean 산술만 검증했다. 전체 G4 S/A/V graph, primitive fault/source epoch와 native schedule은 완료로 표시하지 않았다.
- P/Q Part B는 완료했다. native profile Part A는 OPEN이고, Part C의 전체 operation adapter는 미실행이다. [보관 trace 조사](validation/pq_trace_input_inventory.json)상 F4 physical event는 필요한 2,055개 중 165개만 남아 있으므로 전체 관측을 만들어 넣지 않았다.
- 사용자의 범위 선택에 따라 예전 r2 전용 대형 비교와 optional chronology/query 행렬은 이번 실행에서 제외했다. 기존 DONE 결과는 보존했다. FP8/T calibration·task quality·native PIM·GPU·RTL은 실행하지 않았다.

재실행은 [README의 명령](README.md#run)을 사용한다. 다음 실행도 출력만 새 timestamp에 쌓이고 자동 분석된다. 원래 제안의 native 및 미실행 부분은 [실행 범위표](README.md#execution-scope)에 남아 있다.
