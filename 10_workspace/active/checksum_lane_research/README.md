# Checksum lane 연구 기록

INT8 MAC lane에 체크섬을 표현하는 방법과 UINT8 scale을 반영한 4~5 CHECK lane 정정 설계를 누적 기록한다.
사용자는 2026-11-15 Asia/Seoul에 “github에 폴더 하나 만들고 거기다가 이런 논의들 쭉 기록해놔.”라고 요청했다.
이 주제의 후속 논의는 날짜별 기록과 이 색인을 갱신하여 이어간다.
새 실험 실행과 설계 채택은 각각의 사용자 지시 및 검증 상태에 따라 기록한다.

| 날짜 | 기록 | 상태 |
|---|---|---|
| 2026-11-15 | [Modulo 원리, UINT8 scale, 4~5 CHECK lane, 계수 및 L 최적화](2026-11-15_modulo_uint8_scale_4_5_lanes.md) | 조건부 수학적 보장 및 Python 산술 검증 완료, 구현 후보 |

| 구성 | 물리 CHECK lane | 확인한 조건부 보장 |
|---|---:|---|
| 일정한 scale 구간에서 출력의 몫·나머지 복원 + 기존 정수 SEC | 4 | 한 DATA ACC32의 임의 값 손상 정정 |
| 정확한 합 3 + mod239 또는 mod251 1 | 4 | modulus의 배수를 제외한 모든 오류량 정정, 정상 범위로 배수 일부 추가 복원 |
| 정확한 합 3 + mod63157 2 | 5 | modulus의 배수를 제외한 모든 오류량 정정, 한 DATA의 임의 5비트 반전 정정 |
| 서로 다른 두 modulus의 2+2 구성 | 4 | 별도로 정의한 오류 집합에서 신드롬 충돌 여부에 따라 결정 |

보장은 정상 scale 메타데이터와 정정기, 정상 계산의 정확한 정수 산술, 명시한 단일 출력 오류 모델을 전제로 한다.
Scale 분리 구성은 구간 안에서 lane별 scale이 일정하거나 공통 정수 인수와 CHECK packing을 사전에 인증해야 한다.
실제 scale block 길이, unity scale 지원, checkpoint 인터페이스, RTL/PPA 및 실제 모델 fault campaign은 OPEN이다.

Python 3.10 이상과 표준 라이브러리로 아래 산술 검증을 재현한다.
이 폴더에서 실행하면 각 명령이 JSON 결과를 출력한다.

~~~sh
python scripts/scale_factored_sec.py
python scripts/four_lane_coefficients.py
python scripts/five_lane_verification.py
~~~

| 재현 코드 | 게시 시 재실행 결과 |
|---|---|
| [Scale 분리 4-lane](scripts/scale_factored_sec.py) | [결과 JSON](results/2026-11-15_scale_factored_sec.json) |
| [계수·1-byte modulus·후보 검사](scripts/four_lane_coefficients.py) | [결과 JSON](results/2026-11-15_four_lane_coefficients.json) |
| [5-lane modulus·비트 오류 보장](scripts/five_lane_verification.py) | [결과 JSON](results/2026-11-15_five_lane_verification.json) |

실행 환경, 명령 및 코드 SHA-256은 [검증 manifest](results/2026-11-15_manifest.json)에 있다.
확률 모델에 따른 하한과 fault-injection 검증 건수는 본문에 각각의 조건과 함께 기재했다.
후속 기록에서는 달라진 가정, 증명·반례, 코드·실행 근거, 남은 구현 조건과 사용자 결정을 갱신한다.

관련 기존 구현은 [SEC60 max-8 계수](../../../source_code/pim_sec60_mc_buffer_rtl/coefficients.json)와 [정수 정정기](../../../source_code/pim_sec60_mc_buffer_rtl/rtl/sec60_mc_corrector.sv)이다.
