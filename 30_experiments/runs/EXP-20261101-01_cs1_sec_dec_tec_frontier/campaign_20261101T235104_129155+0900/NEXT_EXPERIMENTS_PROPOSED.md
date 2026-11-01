# 후속 요청 — PROPOSED_NOT_LAUNCHED

신규 MC0회이며 이번 단일 batch를 재개하지 않는다. 기존 음성 결과와 raw seed를 보존한다.

1. TEC g8/L8, p1.7e-6, 같은 fully-PuM canonical graph/compact TEC K의 **fresh fixed2000**. 현재128/128allcuts는 단측 하한97.6868%이므로99% 인증이 아니다. 원래 확인 admission은약17805s로 남은14556s를 넘어 미배정됐다.
2. 같은 p·shape·정책에서 DEC g4/L2·g8/L1·g8/L2를 **새 고정128**로 비교한다. 작은g compact-prefix4 matrix hash를 고정하고 기존 positive-moment g64와 합치지 않는다. 현재 실제40bit shared/pipeline 회로를 source/spec hash로 바인딩할 수 있어 quality/latency/area를 함께 비교하기 좋다.
3. DEC g32/L1은 large-positive-moment family 안에서 g축 비교 후보지만 root47bit이므로 기존40bit hardware 면적을 전이하지 않는다. 필요할 때 실제폭 circuit을 별도 검증·합성한다.

처음 두 항목을 새 승인 batch의 후보로 검토하고, 실제고정16 timing/MC benchmark에 따라6h/16workers/RAM16GiB/output20GiB에 수용 가능한 범위만 미리 동결한다. 새 stage namespace를 사용하고 pilot/refinement/heldout·paired baseline을 합산하지 않는다. 실패한 SEC4/L1·DEC64/L1의 같은 확인 실험을 반복해서 성공 표본만 추가하지 않는다. 기존 continuation_proposal.json은 heldout 시작 전의 미배정 기록으로 그대로 보존한다.
