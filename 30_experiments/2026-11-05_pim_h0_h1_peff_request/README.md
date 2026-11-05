# PIM H0/H1 × p_eff × g/L 실제 W/X 실험 요청

2026-11-05 KST · **EXP-20261105-02 / USER_REQUESTED_VSC_HANDOFF / NOT_STARTED**

사용자가 앞선 검토용 계획을 수정하여 GitHub에 실험 요청을 게시하도록 명시했다. 이 요청은 기존 별도 원인별 확률 탐색보다 이번 PIM 평가에 우선한다. PuD 실험과 기존 완료 자료는 보존한다. 현재 게시 작업에서는 fault MC·GPU·native·서버 작업을 시작하지 않았다.

## 수정한 범위

| 축 | 이번 실험 요청 |
|---|---|
| 주 sweep `p_eff` | **1e-12, 1e-11, 1e-10, 1e-9**. 사용자 표기의 `10^12`는 확률 범위와 앞선 대화에 따라 `10^-12`로 해석 |
| `p_eff=0` | soft 오류가 없는 H0/H1의 정확성 gate와 비용 대조군. 주 확률 sweep에 합산하지 않음 |
| `g` | **13, 29, 61 DATA + 3 CHECK**. 사용자의 작은-g 제외 요청을 반영한 실행 후보 집합이며 최종 최적값의 확정은 아님 |
| `L` | **64, 128, 256, 512, 1024, 2048, 4096**. L≤32 제외 |
| H0/H1 | 영구 고장 없음 / 같은 물리 MAC lane 하나의 같은 고장을 GEMV 전체에 유지 |
| 실제 입력 | 기존 SmoothQuant OPT-6.7B decode 수집물. 6개 projection, 각각 W[4096,4096], X[1000,4096] INT8 |
| 부호 | exact INT SECDED, r=3, 1개 DATA/CHECK 출력 심볼 정정·2개 검출/거부, T=0 |

**g와 hard-error 보장의 관계:** 작은 g 자체가 단일 lane 정정을 불가능하게 하는 것은 아니다. 기존 g4/L4096도 소유권을 제한한 모델에서 통과했다. 보장의 실제 조건은 `H=[K|-I3]` 임의 3열 독립과 **한 physical lane이 같은 group의 DATA/CHECK 역할을 최대 하나만 소유하여 q≤1**이라는 점이다. 이번에는 작은 비교군을 덜어낸 g13/29/61을 사용하며, 각 매핑이 이 조건을 통과해야 한다. 이를 “g<13이면 수학적으로 정정 불가”라고 해석하지 않는다.

주 그리드는 **3g × 7L × 4p × 2H = 168 nominal 조건**이다. H1의 5개 고장 함수를 각각 평가하면 **504 mode family**다. 별도 p0 gate는 42 nominal 조건/126 family이며 반복된 gate를 독립 MC 표본으로 세지 않는다. M0/M1 대조군은 이 숫자와 구분한다.

## 확률과 상태의 계약

`p_eff`는 **활성 B8 MAC update 직후 ACC32의 각 bit에 발생하는 독립 후보 flip 확률**이다. 한 update는 8개의 scalar product를 누산한다. 이 값은 cell~output 영향의 통합 추상화이며 실제 물리 cell BER/측정 lane SER가 아니다. W·곱셈·adder·ACC 각각에 같은 p를 중복 적용하지 않는다. DATA와 CHECK의 실제 limb update를 모두 노출하며 idle/hold는 제외한다.

H1 함수는 기존 `product_zero`, `product_negate`, `ACC_bit0_stuck0`, `ACC_bit0_stuck1`, `ACC_sign_stuck1`을 각각 고정한다. ACC stuck 제약은 reset과 매 update에 유지하고 soft 후보가 같은 bit의 영구 제약을 해제하지 않게 한다. H1이 이미 한 심볼을 오염시킨 구간에서 다른 심볼까지 오염되면 SECDED의 동시 정정 보장을 넘는다. 짧은 L이 whole-GEMV 충돌률을 반드시 줄인다고 가정하지 않는다.

기능 기준안은 **L항별 독립 reset segment → 검사/정정 → trusted 외부 INT64 합산**이다. DUE면 해당 tuple의 raw DATA를 보존하고 flag를 남긴 채 고정 workload를 끝까지 처리한다. 재시도는 없고 DUE가 한 번이라도 있으면 최종 accepted=false다. 이 두 가지는 앞선 계획의 기준안으로 유지하며, 실제 native feedback/reset/recovery 채택은 별도다.

## 실제 데이터의 출처

[DECODE_README](../real_int8_wx_capture/DECODE_README.md), [완료·검증 결과](../real_int8_wx_capture/RESULTS_DECODE_20261104.md), [원본 복원 방법과 SHA](../real_int8_wx_capture/evidence/README.md)를 따른다.

- run: `capture_decode_full_20261104T105323_489142Z`
- modules: layer0/15/31의 q_proj/out_proj
- 1,000개 decode step과 32개 prompt를 여섯 모듈이 공유한다. 6,000개 독립 prompt가 아니다.
- GPU 서버 원본: `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/data/capture_decode_full_20261104T105323_489142Z`
- controller에서는 같은 관리 폴더의 `server/data/` mount로 접근할 수 있다.
- `PIM_ABFT_DECODE_DATA`로 경로를 전달하고 completion·manifest·파일별 hash·dtype/shape·gold를 확인한다. 데이터가 없으면 `BLOCKED_DATA_UNAVAILABLE`이며 난수 대체나 모델 재수집을 하지 않는다.

## VSC가 해야 할 작업

[VSC_TASK.md](VSC_TASK.md)의 상세 계약에 따라 기존 검증된 coefficient/decoder를 재사용하고 실제 입력 loader·통합 injector·fixed-lane 상태·희소 표본화·ledger를 구현한다. `config.json`이 이번 범위를 고정하며 `frozen_codes.json`에 K를 동결했다.

```bash
python3 30_experiments/2026-11-05_pim_h0_h1_peff_request/generate_plan.py
```

위 명령은 그리드·노출·확률 weight를 재생성하는 **계획 생성기**다. PIM 시뮬레이터나 실험 실행기가 아니다. 실제 실행기는 VSC 구현 과제다. 구현 후 gate → discovery → 후보 동결 → held-out confirmation 순서로 수행한다. discovery는 nonzero F/family당 128회, confirmation은 최대 3개 g/L 후보에서 nonzero F/family당 fresh fixed 2000회가 제안 표본 수다. 낮은 네 p는 같은 조건부 F 표본을 Binomial(E,p)로 재가중하며 복제 표본으로 세지 않는다.

결과는 정확 복구·DUE·wrong acceptance·최종 상대 L2 1/2/3%·actual correction 수·정상 검사와 전체 MAC/저장/merge 비용을 함께 보고한다. 실제 LP6/HBM latency는 플랫폼과 native 명령·정정기 service를 선택한 뒤 평가한다. Python runtime을 PIM latency로 쓰지 않는다. 저장된 synthetic1920 gate와 generic RTL을 새 실제 W/X+soft 오류의 완료 결과로 승격하지 않는다.

GitHub 게시 승인은 **이번 요청에 한정**된다. 이후 기록은 사용자의 사전 승인을 받는다. 자동 실행·재개·scheduler 변경은 요청하지 않는다.
