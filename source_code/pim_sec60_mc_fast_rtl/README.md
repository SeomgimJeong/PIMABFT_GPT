# SEC60 MC fast decoder — 500MHz, max-8

기존 MC 버퍼에 준비된 DATA60＋CHECK4(256B)를 검사하고 단일 DATA 오류의
`(index, corrected_value)` 패치를 반환한다. **선택 구성은 `short38`**이다.
DATA 복사 버퍼는 추가하지 않는다. 원본 payload 보존·패치 적용·최종 데이터
전송은 MC가 담당한다.

## 먼저 볼 파일

| 파일 | 역할 |
|---|---|
| [`rtl/sec60_fast_top.sv`](rtl/sec60_fast_top.sv) | 외부 MC 인터페이스, 정상 bypass·stall 보존·직접 정정 응답 |
| [`rtl/sec60_fast_syndrome.sv`](rtl/sec60_fast_syndrome.sv) | 가중합과 16:2 carry-save 합산 트리 |
| [`rtl/sec60_parallel_corrector.sv`](rtl/sec60_parallel_corrector.sv) | 공유 배수·30후보 병렬 판별·조기 읽기·정정 |
| [`rtl/sec60_serial_corrector.sv`](rtl/sec60_serial_corrector.sv) | 비교용 기존 이진 탐색기; 모듈 이름만 변경 |
| [`coefficients.json`](coefficients.json) | 체크섬 생성과 RTL에 공통인 **논리 max-8 계수** |
| [`DESIGN_REVIEW.md`](DESIGN_REVIEW.md) | 핸드오프 검토, 후보 선택 근거와 제외한 대안 |
| [`RESULTS.md`](RESULTS.md) | 실제 합성·검증 결과와 한계 |

## 바로 실행

```bash
./run.sh coefficients
./run.sh widths
./run.sh verify                   # 기본 short38, 새 출력 폴더
./run.sh synth --period 2 --optimize-period 1.8
# 1.8ns 목표로 셀을 최적화한 뒤, 실제 2ns clock으로 STA·DDC를 저장한다.
less dc/LATEST_COMPLETED/metrics.json
less dc/LATEST_COMPLETED/sec60_fast_top.timing.rpt
```

`verify`, `synth`, `dc-check`와 `dc/run.synthesis`의 기본 구성은
`SELECTED_VARIANT`의 `short38`이다. 하위 Python 검증기를 직접 호출할 때는
`--variant short38`을 명시한다. 비교 구성은 `tools/variants.py`에 고정돼 있다.

```bash
./run.sh verify --variant serial --output /새/출력/경로
./run.sh synth --variant parallel43 --period 2
./run.sh sweep --output /새/합성행렬/경로 --workers 3 --cores 4
./run.sh corrector --output /새/정정기검증/경로
./run.sh gate --dc-run dc/LATEST_COMPLETED \
  --rtl-run /위/verify/출력 --output /새/mapped검증/경로
```

`sweep`은 모든 비교안을 동일한 2ns 최적화 목표로 합성한다. 권장 최종 매핑은
별도로 1.8ns 최적화·2ns 분석을 사용해 여유를 확보한다. 두 결과를 혼동하지 않는다.
실행 시간 제한은 없고 worker×cores는 최대63이며 CPU 하나를 남긴다.
실행마다 소스를 복제하지 않으며 결과·명령·설정·SHA256만 새 폴더에 저장한다.

## 선택한 회로와 사이클

선택 파라미터는 `CORRECTOR=1, NARROW=1, EARLY_READ=1, MATCH_PIPE=0,
REGISTER_ZERO=0, LEAF_CSA=0, SHORT_SUM=1`이다. RTL 모듈 자체의 보수적인
기본 파라미터 대신 **아래 인스턴스 또는 제공 실행기의 선택 파라미터**를 사용한다.

```systemverilog
sec60_fast_top #(
    .CORRECTOR(1), .NARROW(1), .EARLY_READ(1), .MATCH_PIPE(0),
    .REGISTER_ZERO(0), .LEAF_CSA(0), .SHORT_SUM(1)
) decoder ( /* sec60_fast_top.sv에 명시한 MC 포트 연결 */ );
```

| 에지 | `short38`의 동작 |
|---|---|
| C0 | 요청 수락·첫 가중합 레지스터 캡처 |
| C1 | 16개 leaf를 compressor＋최종 덧셈으로 합산; 정상/CHECK 응답 |
| C2 | DATA 경로의 절댓값·부호 캡처, 큰 값의 조기 DUE 판정 |
| C3 | 두 신드롬의 공유 배수 등록 |
| C4 | 30개 방향 동시 비교·후보 인덱스와 오차 선택·MC 읽기 요청 수락 |
| C5 | 후보 DATA 수락·signed34 정정·signed32 범위 검사·패치 응답 |

무대기 정상 첫 `rsp_valid`는 C1, 연속 정상 수락 간격은2사이클이다.
정정 가능한 단일 DATA 오류의 첫 `rsp_valid`는 C5다. 응답을 다음 에지에 받으면
정상 인계는 C2, DATA 정정 인계는 C6이다. 후보 읽기 요청이 막히거나 MC 응답이
늦으면 해당 대기만큼 늘고, 최종 응답 stall은 첫 valid 이후 인계를 늦춘다.

RTL 주석의 C2/C3 일정은 기본 `SHORT_SUM=0` 기준이다. `SHORT_SUM=1`에서는
신드롬·정정 경로가 한 사이클 빨라진다. 검증은 선택 파라미터별 실제 에지를 센다.
첫 leaf는 수락 에지 C0에 캡처되므로 MC의 데이터 제시·setup 시간과 그룹 수집은
이 latency 측정 전에 있다. 입력→첫 레지스터 경로는 STA에 포함한다.

## 계수·표현 계약

- 기준은 `310d1fd`의 max-8 배열이다. 계수 파일 SHA256:
  `0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`.
- 논리 DATA `2*k`의 열은 `(a,+b)`, `2*k+1`은 `(a,-b)`다. 물리 bank 재배치와
  혼동하지 않는다. 30쌍은 기약이며 부호를 포함한60개 방향이 모두 다르다.
- `req_checks`의 낮은 비트부터 `C0_lo,C0_hi,C1_lo,C1_hi` signed32다.
  `C = signed(lo) + 256*signed(hi)`로 복원한다. 64비트 이어붙이기가 아니다.
- **max-7로 생성한 CHECK를 그대로 넣지 않는다.** 실제 W/X 평가를 연결할 때는
  이 max-8 배열로 `R=KW`와 CHECK를 재생성하고 캐시 키에 계수 해시를 넣어야 한다.
- 전체 신드롬은 signed41을 유지한다. DATA 경로의 `abs(S)>=2^35`는 먼저 DUE로
  거절하고 35비트 절댓값·38비트 교차곱을 사용한다. 오류량은 signed33까지 필요하며,
  최종 뺄셈은 signed34, 출력 범위는 signed32로 검사한다.
- 38비트 구성은 복구 불가능한 큰 오류량을 MC 읽기 전에 DUE로 거절할 수 있다.
  기존43비트 구성과 상태·패치는 같지만 일부 DUE의 읽기 횟수는 다르다.

## MC 인터페이스

외부 포트와 상태 코드는 기존 MC-buffer 설계와 같다.

- `req_valid && req_ready`에서 DATA60/CHECK4와16비트 ID를 수락한다. MC는 수락한
  원본을 응답 handshake까지 유지해야 하지만 **입력 버스 자체는 즉시 바꿔도 된다**.
- 정확한 DATA 후보가 있으면 `raw_req_valid/ready`로 `(id,index)` 한 개를 요청한다.
  MC는 이후 `raw_rsp_valid/ready`로 해당 signed32 원본 워드를 공급한다.
  같은 에지 요청·응답 소비는 지원하지 않는다. 무대기는 다음 에지 응답을 뜻한다.
- `rsp_valid && !rsp_ready`에서 ID·상태·신드롬·패치 전체가 안정적으로 유지된다.
  기존 응답 인계와 다음 요청 수락은 같은 에지에 가능하다.
- 상태0 PASS,1 CHECK_CANDIDATE,2 CORRECTED,3 DUE. 패치는 CORRECTED일 때만 유효하다.
  CHECK_CANDIDATE는 CHECK 자체의 복구 완료를 뜻하지 않는다.
- 하나의 outstanding 그룹만 처리한다. MC 응답 포트에는 ID가 없으므로 reset 때
  이전 후보 응답도 MC가 취소해야 한다.

SEC의 수학적 판정은 유지했다. 다중 오류가 한 DATA 방향으로 alias되어 오정정되는
경우나 영 신드롬이 되는 경우를 별도 fixture로 확인하며, SECDED 보장을 주장하지 않는다.
디코더·MC 제어·그룹 대응·검사 후 이동은 신뢰 경계다. MC 버퍼·포트·배선·패치 적용·
payload 전송 면적과 지연은 코어 결과에 포함하지 않는다.

## STEP2에 독립 사본 설치

```bash
./run.sh install
# 새 STEP2/YYYY-MM-DD_HHMMSS_SEC60_MC_FAST_500MHz 경로가 출력된다.
cd /출력된/경로/SYN
./run.synthesis --period 2 --optimize-period 1.8
./run.open                    # Design Vision, DISPLAY/X11 필요
```

설치 때만 소스를 한 번 복사한다. `RTL→rtl`, `SYN→dc`는 같은 사본 내부의 별칭이고
기존 SEC60/SEC60_MC_BUFFER는 바꾸지 않는다. 원본 `.db`와 vendor 모델은 로컬 경로를
참조하며 저장소나 사본에 복제하지 않는다. `COPY_ORIGIN.json`으로 설치 당시 파일을 확인한다.
