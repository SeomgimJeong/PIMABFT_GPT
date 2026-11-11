# SEC60 MC decoder — 1GHz

**선택 구성은 `native-flat`이다. 1GHz에서 정상1사이클·DATA 정정 포함5사이클·
정상 II2사이클을 유지한다.** 0.9ns 목표로 최적화하고 실제1ns로 STA·DDC를 저장한
결과는66.688kGE, setup WNS+0.100ns, TNS0이다. 배치배선 전 UMC28 결과다.

기존500MHz 설계와 별도 패키지이며 DATA60/CHECK4(256B), max-8 계수와 MC
인터페이스를 유지한다. DATA 복사 버퍼는 없다. MC가 원본을 보존하고 이 코어는
상태·신드롬과 `(index, corrected_value)` 패치만 반환한다.

## RTL과 결과

| 파일 | 역할 |
|---|---|
| [rtl/sec60_1g_top.sv](rtl/sec60_1g_top.sv) | MC 계약·정상 bypass·stall 보존·정정 응답 전달 |
| [rtl/sec60_1g_syndrome.sv](rtl/sec60_1g_syndrome.sv) | 가중합의 산술식 추론, 선택적 산술 파이프라인, 16:2 합산 |
| [rtl/sec60_1g_corrector.sv](rtl/sec60_1g_corrector.sv) | 30방향 병렬 비교·직접 범위 검사·부호를 합친 패치 산술 |
| [rtl/sec60_1g_adder.sv](rtl/sec60_1g_adder.sv) | native / carry-select / parallel-prefix 가산기 |
| [coefficients.json](coefficients.json) | 생성기·RTL 공통의 max-8 논리 계수 |
| [DESIGN_REVIEW.md](DESIGN_REVIEW.md) | carry 병목·후보 비교·선택 근거·대조군 |
| [RESULTS.md](RESULTS.md) | 실제 결과·검증·재현 경로 |

가산기를 명시적으로 크게 만드는 안과 파이프라인 안까지 비교했지만, 이 라이브러리의
1GHz 목표에서는 산술식을 합성기에 노출하는 `native-flat`을 선택했다. 추가 산술
파이프라인은 선택 구성에서 사용하지 않는다. 비교 후보는 `tools/variants.py`에 있다.

선택 파라미터는 `ADDER_KIND=0, ADDER_BLOCK=6, LEAF_PIPE=0, REDUCE_PIPE=0,
MATCH_PIPE=0, EARLY_READ=1`이다. 실행기는 `SELECTED_VARIANT`를 읽는다.
RTL 직접 인스턴스에도 이 파라미터를 명시한다. 모듈의 기본 파라미터는 비교용 prefix
파이프라인 구성이라서, 파라미터를 생략한 직접 인스턴스는 선택 구성과 다르다.

```systemverilog
sec60_1g_top #(
  .ADDER_KIND(0), .ADDER_BLOCK(6), .LEAF_PIPE(0),
  .REDUCE_PIPE(0), .MATCH_PIPE(0), .EARLY_READ(1)
) decoder ( /* sec60_1g_top.sv의 MC 포트 연결 */ );
```

## 실행

필요 환경은 Python3, Icarus, native Design Compiler와 로컬 UMC library다.
VCS는 빠른 추가 검증 경로이며 실제 서버에서 라이선스·실행을 확인했다.

```bash
./run.sh coefficients
./run.sh widths
./run.sh guard
./run.sh verify                 # 기본 native-flat, Icarus 전체 회귀
./run.sh verify-vcs             # 같은 fixture, compiled VCS 경로
./run.sh synth                  # 기본1ns 분석, 0.9ns 최적화
less dc/LATEST_COMPLETED/metrics.json
less dc/LATEST_COMPLETED/sec60_1g_top.timing.rpt
```

```bash
./run.sh synth --period 1 --optimize-period 0.9
./run.sh verify --variant prefix-pipe --output /새/검증/폴더
./run.sh verify-all --output /새/VCS행렬/폴더 --workers 2
./run.sh sweep --output /새/합성행렬/폴더 --workers 3 --cores 4
./run.sh gate-vcs --dc-run dc/LATEST_COMPLETED \
  --rtl-run /verify-vcs/출력 --output /새/mapped/폴더
```

`sweep`은 비교를 위해 최적화·분석 주기를 모두1ns로 명시한다. 선택 최종 프로파일은
별도로0.9ns 최적화→1ns 분석을 사용한다. 설정은 `dc/config.tcl`에서 확인한다.
현재 `sweep`은 최종 P4 소스의 파라미터 비교다. 과거 P1 면적표를 재현하려면
`c7f30fd`의 RTL과 해당 설정을 사용해야 한다. 같은 variant 이름도 소스가 다르면
다른 회로이며, 실행 manifest의 source SHA를 함께 확인한다.
시간 제한·자동 재시작은 없고 worker×cores는63 이하이며 CPU 하나를 남긴다.
매 실행에는 출력과 작은 설정·실행 스크립트 사본·SHA를 기록하고 RTL을 복제하지 않는다.

## 선택 구성의 일정

| 에지 | 작업 |
|---|---|
| C0 | 요청 수락·첫 가중합 캡처 |
| C1 | 최종 신드롬·정상/CHECK 응답 |
| C2 | DATA 경로 범위 검사·35비트 절댓값 캡처 |
| C3 | 공유 배수 등록 |
| C4 | 30방향 정확 비교·오류량 선택·MC 후보 요청 수락 |
| C5 | 후보 워드 수락·signed34 패치 계산·범위 검사·응답 |

MC 후보 요청과 다음 에지 응답에 추가 대기가 없는 기준이다. 정상 first-valid1ns,
정정 가능한 DATA first-valid5ns, 정상 II2ns다. 다음 에지 응답 인계는 각각2ns·6ns다.
숫자는 사이클×주기 환산이며, 출력의 세부 전파시간은 STA를 참조한다.
원본 그룹 제시·setup·수집은 C0 전에 있으며 입력→첫 레지스터 경로는 STA에 포함한다.
MC 요청/응답 대기는 first-valid를, 최종 응답 stall은 인계·다음 수락을 늦춘다.
500MHz와1GHz의 한 사이클 MC 응답은 각각2ns·1ns라는 서로 다른 시간 가정이다.
실제 MC 지연이 고정이라면 필요한 wait cycle을 별도로 넣어야 한다.

선택적 정상 사이클은 `1+LEAF_PIPE+REDUCE_PIPE`, 정정 가능한 DATA 사이클은
`정상+5+MATCH_PIPE-EARLY_READ`다. 추가 파이프라인은 DATA 복사본 대신 산술
부분합·carry-save 두 행·매치 벡터만 저장한다.

## 데이터·계수·프로토콜

- 기준 max-8 계수 SHA256은
  `0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`다.
  논리 DATA `2k/2k+1`은 `(a,+b)/(a,-b)`다. 60개 부호 방향은 모두 다르다.
- CHECK 네 signed32 limb는 낮은 비트부터 `C0_lo,C0_hi,C1_lo,C1_hi`이고
  `C=lo+256*hi`로 복원한다. 64비트 이어붙이기가 아니다. max-7 CHECK/R은
  재사용하지 않고 실제 모델 연결 시 max-8로 재생성한다.
- pair 산술은 signed33, 전체 신드롬은 signed41이다. DATA 경로의 큰 범위는
  full signed41 비트에서 직접 거절하고, 절댓값35·교차곱38·패치34비트를 사용한다.
  signed32 원본·정정값 차이의 절댓값은 `2^32-1` 이하로 검사한다.
- 오류 부호를 패치의 add/subtract 선택에 합쳐 별도의 오류량 부호 반전 carry를 없앴다.
- `req_valid&&req_ready`에서 그룹과16비트 ID를 수락한다. MC는 원본을 응답 인계까지
  유지하지만 입력 버스 자체는 즉시 바꿔도 된다. raw 후보 읽기는 DATA 인덱스0..59
  한 개만 요청하며, 같은 에지 요청·응답 소비는 지원하지 않는다.
- `rsp_valid&&!rsp_ready` 동안 모든 응답 필드를 유지한다. 기존 응답 인계와 다음
  요청 수락은 같은 에지에 가능하다. 한 그룹만 outstanding이다.
- reset은 작업을 취소한다. raw 응답에는 ID가 없으므로 MC가 이전 응답도 flush해야 한다.
- 상태0 PASS,1 CHECK_CANDIDATE,2 CORRECTED,3 DUE다. CHECK_CANDIDATE는 CHECK 자체의
  복구 완료가 아니다. 다중 오류 alias·영 신드롬은 SEC의 한계로 남는다.

MC buffer/port·실제 SRAM 반환·patch 적용·최종 payload 이동은 코어 면적과 지연의
외부 경계다. 현재 결과는 UMC28 standard-cell pre-layout setup이며 DRAM 공정의
배치배선·추출 기생·clock tree·전체 PVT·recovery/removal·물리 signoff를 포함하지 않는다.

## STEP2 독립 사본

```bash
./run.sh install
cd /출력된/날짜_시간_SEC60_MC_1GHz/SYN
./run.synthesis
./run.open                      # Design Vision, X11/DISPLAY 필요
```

설치 때 소스를 한 번 복사한다. 사본의 `RTL→rtl`, `SYN→dc`는 같은 사본 내부 별칭이다.
`REPORTS/`에는 compact 결과를, `COPY_ORIGIN.json`에는 설치 해시를 남긴다. 기존
SEC60/500MHz 폴더는 바꾸지 않는다. `.db`·vendor 모델은 로컬 경로만 참조한다.
`comparisons/`는 탈락 후보의 작은 소스 기록이며 기본 RTL 빌드에 포함하지 않는다.
