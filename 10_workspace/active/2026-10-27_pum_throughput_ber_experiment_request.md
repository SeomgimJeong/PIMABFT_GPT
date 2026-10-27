# 2026-10-27: approved VSC experiment request

사용자는 **PuM throughput을 MIMDRAM+PIEC 대 MIMDRAM+C2M 보호 이식으로 비교**, **PuM SEC·DEC·TEC·QEC 전체 확률 실험**, **PIM simulator 선정은 보류하고 PIM binomial/BER 기능 실험**을 요청했다. GitHub 상세 등록을 명시 승인했다.

- [VSC 시작 문서](../../30_experiments/2026-10-27_pum_throughput_ber_request/README.md)
- [PuM throughput](../../30_experiments/2026-10-27_pum_throughput_ber_request/PUM_THROUGHPUT.md)
- [PuM/PIM BER](../../30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md)
- [구현·실행 단계](../../30_experiments/2026-10-27_pum_throughput_ber_request/VSC_TASK.md)
- [실험 큐](../../30_experiments/QUEUE.md): EXP-20261027-02/03/04, APPROVED, 미실행.

같은 MIMDRAM의 bit-serial 산술·물리 자원을 유지하면서 C2M §VII/§VIII-C RCA+ECC 방식을 적용한다. native C2M counting 시스템이나 C2M+PIEC를 비교군으로 넣지 않는다. C2M 이식의 FR/parity lifecycle·copy·encode·replay와 PIEC의 wide checksum·gather·decode·commit 비용을 실제 trace에 반영한다. 이식 최적화 미완료와 보수적 reference adapter의 비용은 따로 보고한다.

PuM은 t1/2/3/4, r2/4/6/8 후보를 모두 구현·검증하고 QEC의 큰 비트폭·decoder scalability를 명시한다. PIEC no retry, INT only, PIM61+3와 erasure 제외는 유지한다. 어떤 코드의 거리·99%·throughput도 아직 검증 결과가 아니다.

이전 ZIP의 필요한 helper/schema는 실험 폴더에 풀어 재사용했고 충돌하는 비교/시뮬레이터 선정 내용은 새 요청으로 대체했다. 기존 결과와 nightly reports는 보존한다. 현재 ChatGPT에서는 요청 등록과 helper 검증만 하며 native simulation·밤작업 schedule은 실행하지 않는다.

