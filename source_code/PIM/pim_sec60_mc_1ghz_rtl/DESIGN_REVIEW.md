# SEC60 MC 1GHz 설계 검토 — 2026-11-11

최종 선택은 **P4 `native-flat`**이다. DATA60/CHECK4를 이미 보유한 MC 버퍼를
재사용하며, 추가 DATA 복사본 없이 **정상1사이클·단일 DATA 정정5사이클·정상 II2사이클**을
유지한다. 실제1ns 분석에서 각각 **1ns·5ns·2ns**의 사이클 예산이다.
0.9ns 목표로 최적화한 뒤 실제1ns clock으로 분석한 매핑은 **66.688kGE,
setup WNS +0.100000ns, TNS0**이다. 추가 파이프라인은 최종 선택에 사용하지 않았다.

[전체 결과](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md) ·
[비교 CSV](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/comparison.csv) ·
[선택 매핑](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/evidence/synthesis/selected/metrics.json) ·
[독립 감사](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/evidence/final_selected_carry_audit.json).

## 실제 병목과 바뀐 매핑

이전500MHz용 선택 매핑의 최장 경로는 `req_data[225] → leaf1[1][40]`이었다.
full-adder의 carry 출력이34단 이어졌으며 이 구간만 약1.477ns를 사용했다.
이는 해당 매핑에 대한 관측이며, RTL 자체의 불변 최고 주파수라는 뜻은 아니다.

최종1GHz 매핑의 최장 경로는 `req_data[705] → leaf1[5][31]`다. 입력 지연0.1ns를
포함한 실제 도착시간은 약0.881651ns다. 보고된 최장10개 경로에는
`STQ_ADDF/CO` carry 출력이0개다. 넓은 가감산이 AO/OA 계열 논리와 XOR로
매핑되어 이전34단 carry 경로가 실제 최장 경로에서 사라졌음을 확인했다.
모든 비임계 경로에서 ripple 구조가 완전히 사라졌다는 전역 보장은 아니다.

`ADDER_KIND=0`은 합성기가 전체 표현을 보고 가산 구조를 선택하는 native inference다.
명시적인 prefix나 carry-select를 쓰지 않아도 강한 타이밍 목표 아래에서 빠른
매핑이 만들어질 수 있다. 수동 가산기 구조를 지정하는 것만으로 더 작고 빠른
회로가 보장되지는 않아 실제 면적·STA를 기준으로 선택했다.

## 단계별 후보와 공정한 비교

| 단계 또는 대조군 | 최적화→분석 주기 | 면적 kGE | 실제 판정과 용도 |
|---|---|---:|---|
| 기존500MHz용 선택 매핑 | 1.8→2.0ns | 45.210 | 정상1·정정5사이클, 2ns 분석 |
| **기존 RTL의1GHz 재합성 대조군** | 1.0→1.0ns | **65.718** | 1ns setup PASS |
| 같은 기존 RTL의 여유 확보 매핑 | 0.9→1.0ns | **66.281** | WNS 약+0.100084ns |
| P1 fused-CSA native-flat | 1.0→1.0ns | 89.951 | 1ns PASS, 비교 체크포인트 |
| P1 carry-select-flat | 1.0→1.0ns | 97.910 | 1ns PASS, 비교 체크포인트 |
| P1 prefix-flat | 1.0→1.0ns | 101.847 | 1ns PASS, 비교 체크포인트 |
| P2 inferred weighted leaf＋이전 비교용 하위 블록 | 1.0→1.0ns | 95.551 | 미사용 조합 하위 블록 면적이 남음 |
| P3 native 산술 인라인＋같은 비교용 하위 블록 | 1.0→1.0ns | 94.727 | 인라인만으로 잔여 면적을 제거하지 못함 |
| P4 선택 경로만 남긴 native-flat | 1.0→1.0ns | **66.097** | WNS +0.000311ns |
| **최종 P4 여유 확보 매핑** | **0.9→1.0ns** | **66.688** | **WNS +0.100000ns** |

기존 RTL도1ns로 다시 합성하면 목표를 달성했다는 대조군 결과를 함께 공개한다.
따라서 이번 작업을 “새 RTL이 있어야만1GHz가 가능했다”는 근거로 사용하지 않는다.
같은0.9ns 최적화·1ns 분석 조건에서 최종 새 코어는 기존 RTL 대조군보다 약0.615%
크다. 최소 면적을 우선할 때는 기존 RTL 대조군도 유효하다. 새 코어는 범위 검사와
patch 부호 처리를 명시하고, 가산기·파이프라인 선택을 재현 가능한 형태로 분리했다.

### 불필요한 회로 제거

P2/P3는 inferred weighted 결과를 선택했지만 이전 fused-CSA 비교용 인스턴스를
같은 합성 계층에 남겨 두었다. `report_area`에서 출력에 사용하지 않는
`g_leaf_*__weighted_sum*` 하위 블록이 여전히 면적에 포함되는 것을 확인했다.
이 숫자를 inferred 산술 자체의 필수 비용으로 해석해서는 안 된다.

최종 P4는 해당 대안의 term0/term1·CSA5·weighted_sum 인스턴스와 reduce5 모듈을
활성 RTL에서 제거했다. 실제 선택 매핑의 면적 보고서와 netlist에도 해당 이름이
없음을 별도로 확인했다. 비교 소스는 활성 `rtl/` 밖의 `comparisons/`와 Git
체크포인트에 보존한다. 출력 선택 MUX만 상수화하는 대신 불필요한 설계 인스턴스를
처음부터 활성 합성 대상에 만들지 않는 구성이다.

## 가산기·파이프라인 선택

명시적 `sec60_1g_adder`는 native / block carry-select / dense parallel-prefix를
같은 a+b+cin 계약으로 제공한다. 폭1, 작은 폭,33~44비트 등의 덧셈과 carry-out을
독립 검증했다. 실제 계수 연산의 부호 확장과 시프트는 그 전에 완료한다.

최종 P4 weighted leaf는 signed41 native expression으로 제시한다. `ADDER_KIND`는
pair/final 합산과 corrector의 명시적 가산기 선택을 제어하며, 최종 weighted leaf를
P1의 fused-CSA 블록으로 다시 바꾸는 파라미터는 없다.

`LEAF_PIPE`는 signed33 pair와 weighted leaf를 나누고, `REDUCE_PIPE`는16:2
compressor와 최종 CPA를 나눈다. 정상 레이턴시는 `1+LEAF_PIPE+REDUCE_PIPE`,
정상 II는 그보다1사이클 크다. `MATCH_PIPE`는 기울기 비교와 인덱스 선택을 나누며,
`EARLY_READ`는 매치 단계에서 MC 후보 요청을 발행한다.

선택 설정은 다음과 같다.

```text
ADDER_KIND=0, ADDER_BLOCK=6,
LEAF_PIPE=0, REDUCE_PIPE=0, MATCH_PIPE=0, EARLY_READ=1
```

기본 RTL 파라미터의 pipelined 설정과 구분한다. 제공 실행기는
`SELECTED_VARIANT`의 native-flat을 사용하며 직접 인스턴스화할 때도 위 설정을
명시해야 정상1·정정5사이클이 재현된다.

같은1GHz에서 파이프라인으로 정상3·정정8사이클이 되면 ns도3·8로 늘어난다.
더 높은 주파수가 꼭 필요할 때는 다시 의미가 있지만, flat 구성이 이미1GHz를
통과한 이번 선택에서는 추가 단계를 넣지 않았다. 이 판단은 목표1GHz의 결과이며,
1.6GHz 달성이나 최종 전체 시스템 최적성을 보장하지 않는다.

## 계수·폭·정확성

계수 파일은 기준0817916의 canonical max-8과 같다. SHA256은
`0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`다.
논리 DATA `2k/2k+1`은 `(a,+b)/(a,-b)`이며 CHECK 순서는
`C0_lo,C0_hi,C1_lo,C1_hi`, 복원은 signed `lo+256*hi`다.
max-7 CHECK/R을 직접 입력하면 안 된다.

- Pair의 합·차는 signed33이다. 독립 signed32 extrema를 모두 포함한다.
- 30개 weighted leaf의 수학적 최소 정보 폭 합계는1,085비트다. 최종 P4 RTL의
  leaf 선언·표현은 signed41이고 합성기의 최적화에 맡긴다. 1,085를 실제 RTL 선언
  비트 수 또는 최종 물리 플롭 수라고 보고하지 않는다.
- 전체 신드롬은 signed41이다. arbitrary signed32 DATA60/CHECK4에서 정확한 범위는
  S0 `[-1011464797951,1011464797994]`,
  S1 `[-1024349699729,1024349699986]`이다.
- DATA 경로에서는 부호 확장과 low35 패턴으로 `abs(S)>=2^35`를 먼저 거절한다.
  통과한 값의 절댓값35·교차곱38비트가 정확하다. PASS/CHECK는 full41로 분류한다.
- 정정 가능한 signed32→signed32 변화는 `|e|<=2^32-1`이다. 오류량 크기32비트와
  부호를 따로 저장하고 patch 단계의 signed34 가감산에 부호를 접는다.
  최종 signed32 범위 검사와 정확한 나눗셈 검사는 유지한다.

최종12개 설정의 VCS 기능·프로토콜 검증과 선택 설정의 Icarus 검증을 별도로
보존한다. 모든60 DATA 위치, signed32 양 끝값, 큰 오류량·신드롬 경계, CHECK limb,
비일치 기울기·다중 오류 alias·입력 버스 변경·요청/응답 stall·reset을 포함한다.
동일 fixture의 여러 설정·시뮬레이터 반복은 독립 물리 BER 표본 수가 아니다.

최종 선택 매핑의 실제 UMC mapped 검증도 PASS다. 두 stall 모드의 전체 cycle trace와
RTL 결과를 대조한 영수증을 함께 보존한다.

## 버전·재현·해석 범위

P1 source는 Git `c7f30fd`에 체크포인트했다. P2/P3 비교용 syndrome은
`comparisons/inferred_hierarchical_syndrome.sv`와
`comparisons/inline_with_comparison_children_syndrome.sv`에 있다.
최종 활성 syndrome은 P4이며 위 비교 블록을 포함하지 않는다.

같은 `native-flat`/`prefix-flat` variant 이름도 소스 버전이 바뀌면 같은 회로가
아니다. P1의89.951/101.847kGE 등을 재현할 때는 c7f30fd source와 해당 실행 설정을
사용하고, 최종66.688kGE는 현재 P4 source와0.9→1ns 설정으로 재현한다.
리포트의 source SHA와 실제 설정을 함께 비교해야 한다.

독립 감사는 선택 SDC의 실제 `create_clock -period 1`, 같은 UMC28 SSGWC0.9V125°C
라이브러리 해시, current RTL 해시, 미사용 weighted 하위 블록 제거, 기능 검증
영수증을 확인했다. setup uncertainty0, IO delay0.1ns, transition0.02ns, load2fF,
ideal clock, ZeroWLM 조건이다. NAND2 환산 기준은 같은 라이브러리의 STQ_ND2_1
면적0.504다.

원본 그룹의 수집·보존·후보 SRAM read·patch 적용·payload 이동은 MC 경계다.
추가 MC 대기는 latency에 반영해야 하고 reset 때 이전 후보 응답은 MC가 취소해야
한다. 디코더는 DATA payload를 복제하지 않는다. 다중 오류 alias는 SEC의 한계로
남고 CHECK_CANDIDATE는 CHECK 복구 완료가 아니다.

이 결과는 표준셀 코어의 배치배선 전 nominal setup 결과다. clock tree·추출 기생·
전체 PVT·recovery/removal·PrimeTime signoff·SDF 타이밍·실제 DRAM 공정 보장은
포함하지 않는다. +0.100ns를 확보했어도 물리 구현 이후의 여유는 다시 확인해야 한다.
