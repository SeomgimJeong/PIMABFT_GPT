# EXP31-03 후속 요청 — PROPOSED_NOT_LAUNCHED

이번 요청으로 새 실험이나 재시작을 수행하지 않았다. [기계 판독 계획](continuation_proposal.json)은 신규 승인 전까지 표본0이다.

1. 수정된 bounded-memory importer로 실제4K, fixed16-ID timing screen과 hardware/시간/용량 admission을 먼저 완료한다. 그 뒤 TEC g8/L2·p2.6e-6, TEC g8/L1·p1.7e-6, SEC g8/L1·p1.7e-6의 fresh fixed n2000을 우선 검토한다. 탐색 표본과 합산하지 않는다.
2. 높은 p의 SEC reserved stratum은 g2/L2 및 g4/L2의 추가 고정 pilot/refinement부터 확인한다. 이미 낮은 성공률/상한을 보인 g4/L1·g8/L1로 빈 자리를 채우지 않는다. TEC g8/L4·L8의 비용 절감 후보와 g4/L2 reference도 n64 미할당을 구분한다.
3. 남은 Stage0 원본 IDs3–15는 승인된 원본 seed/namespace/legacy graph를 그대로 재생하고 새 MC와 분리한다. 기존 한 CPU/900초에서는3개만 admission됐으므로 더 빠른 독립 복원기 또는 별도 명시적 시간 예산 검토가 필요하다. 현재6h를 연장하지 않는다.

후속 batch도 최대6h/16개 단일 스레드 worker/20GiB를 기본 제안으로 두되, 실제 측정한 지연 재생·RTL·독립 감사 비용까지 합쳐 시작 전에 수용 가능한 구성만 고정한다. g/L·quality에 대한 전역 단조성이나 범용 최대값은 가정하지 않는다.
