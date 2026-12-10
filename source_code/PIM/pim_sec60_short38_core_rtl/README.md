# SEC60 최소 정정 코어

대상 주파수에 맞는 `rtl_1ghz` 또는 `rtl_1600mhz` 폴더를 사용한다. 각 폴더는 SV3개와 계수 헤더1개이며, top은 `sec60_fast_top`이다. 입력 DATA60·CHECK4에서 신드롬을 계산하고 필요한 후보 DATA 한 개를 MC에서 읽어 정정값을 반환한다.

ID·신드롬 보고 포트, 중복 patch-valid/status, 자식의 도달 불가 PASS/CHECK 분기, 중복 나눗셈 검사와 simulation assertion은 제거했다. 고정 primitive max-8 계수에서 정확한 방향 일치가 성립하면 나눗셈의 정수성이 이미 보장된다.

`rsp_status`는 0 PASS, 1 CHECK_CANDIDATE, 2 CORRECTED, 3 DUE다. **`rsp_valid && rsp_status==2`인 응답에서만 `patch_index/patch_value`를 사용한다.** 그 외 상태의 patch 필드는 의미가 없다. 요청은 한 개만 outstanding이며 MC가 원본 DATA를 응답 수락까지 보존한다.

signed41 입력 범위, 오류량 범위, signed32 정정값 검사와 ready/valid·reset·backpressure 처리는 메인 정정의 정확성을 위해 유지한다. 자식 `sec60_parallel_corrector`는 상위가 두 신드롬 모두 nonzero일 때만 호출한다.

검증 및 재현: [최소 코어 실험](../../../30_experiments/2026-11-12_sec60_main_core_cleanup). 이전 검증본은 `pim_sec60_short38_low_latency_rtl`에 보존한다.
