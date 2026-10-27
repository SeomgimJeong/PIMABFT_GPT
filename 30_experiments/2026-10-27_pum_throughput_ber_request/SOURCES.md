# Source provenance and implementation entry points

정적 검토: 2026-10-27 KST. upstream simulator build와 실험은 이 등록에서 실행하지 않았다. 본 폴더의 helper 수치 검증만 별도 수행한다.

## Current project state

- https://github.com/SeomgimJeong/PIMABFT_GPT : 등록 전 inspected main `a19a2c30a84ff23db483b3644ebc7d0f6199c5a2`.
- `AGENT_WORKFLOW.md`, `RESEARCH_CONTEXT.md` v0.13, `10_workspace/CURRENT.md`, `00_core/`와 기존 QUEUE를 읽고 신규 요청을 연결한다.
- 2026-10-27 미팅의 INT/PIM61+3/PuD no retry를 유지한다. 이번 사용자 후속 지시는 비교를 MIMDRAM+PIEC vs MIMDRAM+C2M으로 바꾸고 PuM SEC–QEC를 모두 요청하며 PIM simulator 선정을 보류한다.
- 이전 ZIP은 검토·준비 패키지이며 native C2M 비교/C2M+PIEC 선택지와 PIM simulator 선정 권고가 이번 지시로 대체된다. 실행 도구·기록 schema만 필요한 부분을 재사용했다.

## MIMDRAM and gem5-CIMD

- Paper: https://arxiv.org/html/2402.19080v1 . §4.1.1 MAT 이동·reduction, §6.1 ISA, §7 Table3 GEMM 등. GEMV 독립 benchmark는 없음.
- Original code: https://github.com/CMU-SAFARI/MIMDRAM . MAT-MIMD/LC-MOV/GB-MOV reference. 구현 시 실제 checkout SHA를 추가 pin한다.
- New framework paper: https://arxiv.org/html/2610.08186v1 . gem5v25, 16ops, allocation/co-location/refresh. native MIMDRAM의 전체 MAT 기능이 자동 이식됐다고 확인하지 않음.
- New code: https://github.com/tud-ccc/gem5-CIMD , stable @`754789f1062b4d1c4d7c51da14a06c8f6175cb0a`.
- `src/mem/ambit_microprograms/README.md`: AP/AAP는 timing, RowOp 기능은 별도 AbstractMemory 경로. mul microprogram은2n output.
- `src/mem/ambit_microprograms/verify.py`: AP/AAP/MAJ/DCC의 bit-parallel functional interpreter 출발점.
- `src/mem/abstract_mem.cc::perform_rowop`: packed C++ 기능 결과, ROWMULT n-bit truncation 확인. exact INT 계약 수정 필요.
- `src/mem/dram_interface.cc::executeAmbitMicroprogram`, `parseRowToken`, `apBank/aapBank`: 명령 timing/counters, symbolic row mapping의 한계 확인.
- `tests/test-progs/cim/src/cim_core.*`, `configs/cim/cim.py`: workload/library와 initial TimingSimpleCPU. O3는 별도 검증 후 사용.

## C2M protection source

- Author PDF: https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf . HPCA2026.
- §VII-A–D / Fig11–12: complementary nonlinear operations→XOR FR→ECC, fault truth tables, repeats, detection→checkpoint replay.
- §VIII-C / Fig17: RCA+ECC 비교와 MAJ-based ECC가 RCA에도 적용된다는 설명. **이번 MIMDRAM+C2M 보호 이식의 직접 근거**.
- TableI의 per-bit detection/residual과 counter-specific operation count를 generic MIMDRAM MAJ에 고정 배수로 대입하지 않는다.
- 원문 likely/unlikely data-dependent faults와 이번 common iid stress 모델을 구분한다. C2M native Johnson counter/NVMain 환경을 이번 비교군으로 구현하지 않는다.
- 이식의 nonlinear parity lifecycle 및 필요시 bank re-encode는 명세에서 설명한 검증 대상/구현안이다. 원문이 그 generic adapter 비용을 이미 입증했다는 주장이 아니다.

## PIM probability scope

- 제공된 LPDDR6-PIM 2026-03-17 초안의 Mobile/Edge 상세 차이를 보존한다. 1PU/bank×4lanes/PU는 사용자 연구 구성이며 64 동시 실행 증거는 아님.
- 제공된 ECC Enabled Reliable and Performant Processing-in-Memory 원문 §IV–V는 저장 VRT/운영 오류 보호의 참고다. 이번 PIM-C는 우선 abstract storage BER이며 원문 VRT/CodewordFlip 시스템 재현 완료가 아니다.
- PIMSimulator/AttAcc/LP6 native backend 선택은 **사용자 지시로 보류**. 이번 확률 실험의 prerequisite로 사용하지 않는다.

## Tool validation boundary

`binomial_sweep.py`는 기존 helper를 재사용했다. 독립 337개 numerical/contract check 및 이번 t4/f10 smoke를 실행해 통과했다. 이 결과는 코드 거리·정정률·native timing 검증이 아니다. reweight 출력 completion interval은 미측정 f 질량만 반영하고 MC CI를 포함하지 않는다.
