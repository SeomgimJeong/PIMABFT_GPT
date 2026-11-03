# PIEC 기술문서

## MAT16 GEMV 논의와 실행 인계 — 2026-11-03

[지금까지의 MAT16·MOV·트리·정정기 논의](../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md)와 [gem5-CIMD에서 실제 구현·실행할 VSC 상세 지시](../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md)를 추가했습니다. DEC g4/L4·L8·L12 기본 평가군을 유지하며 구체적인 MAT 매핑은 잠정안입니다. 정적 검증을 완료했으며 gem5 빌드·실행은 후속 VSC 작업입니다.

## 최신 사용자 결정 — 2026-11-03

앞으로 DEC의 기본 평가군은 **g=4, L=4/8/12**로 둡니다. [기본 평가 설정과 L12 검증 메모](DEC_g4_L4_L8_L12_기본평가설정_20261103.md)에 사용자 결정, 기존 근거, L12의 미측정 상태와 구현 시 고정할 사항을 기록했습니다. 이 별도 결정 기록은 아래 11월 2일 Word/Markdown 개정본을 재생성하거나 실행 중인 실험을 변경한 결과가 아닙니다.

2026년 11월 2일 개정 2입니다. 사용자가 제공한 Word 기술문서를 보존 편집하고, 작은 g에서 여러 그룹을 동시에 검사하고 정정하는 구조를 추가했습니다.

- [Word 기술문서](PIEC_Design_Verification_20261102.docx)
- [GitHub에서 읽는 기술문서](PIEC_Design_Verification_20261102.md)

## 이번 개정의 내용

정상 검사 호출, alarm decoder 호출, CORRECTED 동작과 참값 복원 횟수를 구분합니다. 정상 검사 lane과 공유 alarm engine의 처리율, 유한 큐와 burst, ordered ring의 head-of-line blocking, 노드별 ready, 원자적 feedback, MAT와 전송 경로 중재를 분석합니다. 기존 CHECK 최대 폭과 253 MAJ의 범위도 명확히 했습니다.

작은 g 때문에 보호 그룹마다 정정기를 하나씩 두어야 하는 것은 아닙니다. 여러 정상 검사 lane과 소수의 공유 정정 engine이 우선 비교 후보이며, 필요한 병렬도는 요청률·점유 시간·burst·capture와 feedback 대역폭으로 정합니다. engine 1·2·4개는 후속 trace 비교 후보이며 최종 선택 또는 구현 완료 상태가 아닙니다.

## 증거의 범위

- 품질·기능·generic 합성 기준은 commit `cfc67a1705060da20bbb585d13db487bc9c60e8e`입니다.
- 기존 benchmark 표는 DEC/CS-1 proxy p=1.7e-6/4K²/P0의 각 설정 1회 기록입니다. 새 MC 또는 paired 모집단 비교와 구분합니다.
- 합산 core 점유 cycle은 저장된 solver steps에 현재 isolated core의 다음 수락 간격 `steps+4`를 적용한 파생 작업량입니다. 큐 대기·feedback·달성 MHz·전체 GEMV 지연 측정이 아닙니다.
- 현재 RTL은 정상 검사 입구 1개, 공유 alarm core 1개, Q16 ordered ring입니다. 다중 lane MODEL 시나리오와 복제 RTL의 합성 검증을 구분합니다.
- 이번 개정에서 새 MC, RTL 합성 또는 성능 trace 재생은 실행하지 않았습니다. 실행 중인 별도 실험의 프로세스·설정·결과와 scheduler를 변경하지 않았습니다.
- 기존 Word 수식 27개를 보존했고 수식 10개를 추가했습니다. 최종 Word는 27쪽, 표 13개, 그림 2개이며 렌더링 전 페이지를 확인했습니다. Markdown은 이 Word의 읽기용 변환입니다.

Word SHA-256: `788dcc8b14ab0df4e99b60877cd7987f8372d0d5d556b3144155d484dc565b18`.

## 기존 원본 근거

- [Checkpoint 비용과 카운터](../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155%2B0900/costs.csv)
- [RTL 정상 검사와 공유 alarm 구조](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/rtl/generate.py)
- [Isolated core cycle 검증](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/rtl/run.py)
- [MODEL 시나리오](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/timing/replay.py)
- [유한 자원 scheduler](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/timing/scheduler.cpp)

최신 실험 실행 상태는 [CURRENT](../10_workspace/CURRENT.md)와 해당 run의 실제 receipt를 확인합니다. 이 기술문서의 분석 제안을 새 실험 승인으로 취급하지 않습니다.

