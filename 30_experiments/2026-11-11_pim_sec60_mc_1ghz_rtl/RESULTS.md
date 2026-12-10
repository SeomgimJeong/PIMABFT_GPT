# SEC60 MC 1GHz RTL — 2026-11-11

**1GHz 목표를 달성했다. 선택 구성 `native-flat`은 정상1사이클/1ns,
정정 가능한 DATA5사이클/5ns, 정상 II2사이클/2ns다.** UMC28 SSGWC0.9V/125°C,
0.9ns 최적화→실제1ns STA·DDC에서 **66,688.333 NAND2 환산, WNS+0.100ns,
TNS0, setup 위반0**이다. 최종 RTL과 실제 UMC mapped graph의 전체 기능 검증도 PASS다.

[소스/실행](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) ·
[설계 검토](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/DESIGN_REVIEW.md) ·
[비교 CSV](comparison.csv) · [JSON/출처](comparison.json) · [검증 요약](evidence/final_validation_summary.json).

## 결과와 선택

| 설계·매핑 | 정상 | DATA 정정 포함 | 정상 II | kGE | 분석 주기 / WNS |
|---|---:|---:|---:|---:|---:|
| 기존500MHz 권장 매핑 | 2ns | 10ns | 4ns | 45.210 | 2ns / +0.200ns |
| 기존 RTL을1GHz로 재합성, 여유 매핑 | 1ns | 5ns | 2ns | 66.281 | 1ns / +0.100084ns |
| 새 fused CSA, inferred adder 여유 매핑 | 1ns | 5ns | 2ns | 92.370 | 1ns / +0.100010ns |
| 새 fused CSA, carry-select 여유 매핑 | 1ns | 5ns | 2ns | 106.139 | 1ns / +0.100003ns |
| 새 fused CSA, prefix 여유 매핑 | 1ns | 5ns | 2ns | 102.559 | 1ns / +0.100011ns |
| prefix 산술 파이프라인 여유 매핑 | 3ns | 8ns | 4ns | 113.043 | 1ns / +0.144582ns |
| **선택 inferred 산술식＋정리한 계층** | **1ns** | **5ns** | **2ns** | **66.688** | **1ns / +0.100000ns** |

선택안의500MHz 기준 대비 면적 증가는 **47.509%**, 표의 검사·정정 시간 및 정상 II는
각각50% 감소다. 셀 면적33610.919679를 실제 NAND2 `STQ_ND2_1`의 면적0.504로
나눴다. leaf cell40,009개, sequential cell1,941개다. 면적은 MC payload 버퍼 제외다.

기존 RTL 자체도1GHz 재합성으로 통과했다. 따라서 이전 약556MHz는 **그때 선택한
고정 매핑**의 한계였고, 기존 RTL이1GHz로 합성 불가능했다는 뜻은 아니다.
새 설계만의 효과로 주파수 상승 전체를 주장하지 않는다. 같은0.9ns 최적화 대조군보다
새 코어는 약0.615% 크며, 범위 판정·오류 부호 처리와 명시적 가산기/파이프라인 비교
환경을 제공한다. 목표1GHz에서 가장 작은 수치는 기존 대조군66.281kGE이며,
선택한 새 코어66.688kGE와 이 차이를 그대로 공개한다.

초기 가산기/파이프라인12구성을 동일1ns 목표로 합성·비교했다. 그 소스는
Git **`c7f30fd1df19a3b339dbb5ca0bb5f2a2bee38587`**에 고정돼 있다. 이후 inferred
weighted 표현, native 연산 인라인, 미사용 비교용 하위 회로 제거를 순서대로 평가했다.
최종은 불필요한 weighted CSA/adder 계층을 제거한 P4다. 중간P2/P3는 독립 syndrome
oracle와 일정 도출 결과이며, 해당 중간 소스의 전체 top 회귀를 수행했다고 표시하지 않는다.
최종 P4는12구성 모두 전체 회귀를 다시 수행했다. 각25개 PPA 행의 소스 버전·검증
범위는 CSV/JSON에 구분했다.

## carry 경로와 레이턴시

기존500MHz 매핑에는34개의 `ADDF/CO`가 연속으로 이어지는 경로가 있었다.
선택 매핑의 보고된 최장10개 경로에는 이 carry 출력이0개이며,
최장 경로는 `req_data[705] → syndrome/leaf1_reg_5__31_`, 도착시간0.881650746ns다.
이는 긴 기존 ripple 경로가 다른 산술 매핑으로 바뀌었다는 증거다. 회로 전체에
carry 의존성이 없다는 주장이나 배치배선 후의 주파수 보장은 아니다.
[독립 STA/소스 대조](evidence/final_selected_carry_audit.json).

C0 요청 수락·가중합 캡처→C1 정상/CHECK 응답→C2 DATA 절댓값/범위→C3 공유 배수
→C4 정확 매치와 MC 후보 요청→C5 후보 응답·패치다. 정정 가능한 단일 DATA의
5사이클은 위치와 무관하다. DUE는 조기 범위·기울기·patch 범위 거절 시점에 따라 다르다.
다음 에지 응답 인계는 정상2ns, DATA6ns다. 출력 ns는 cycle×주기의 환산이다.

MC가 한 사이클 뒤 후보를 돌려주는 무대기 모델이다. 500MHz에서는2ns,
1GHz에서는1ns 응답이라는 차이가 있다. 실제 MC SRAM latency가 고정이라면 필요한
대기를 추가해야 하며, 표의50% 개선을 실제 시스템 전체의50% 성능 향상으로 해석하지
않는다. MC의 그룹 수집·버퍼·포트·patch 적용·payload 이동은 코어 외부다.

## 계수와 기능 검증

max-8 계수 SHA256은
`0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`다.
DATA `2k/2k+1`은 `(a,+b)/(a,-b)`, CHECK는 `C0_lo,C0_hi,C1_lo,C1_hi`이며
`C=lo+256hi`다. max-7 CHECK/R은 사용하지 않는다. 실제 W/X의 BER 재평가는 이번 범위가 아니다.

- 가산기294,728 입력·3,536,736 구현 대조 PASS. 소폭은 exhaustive,
 33/34/35/38/41 등 실제 폭은 극단값·carry·borrow·난수·짧은 마지막 block을 포함한다.
- 정정기6,141벡터×12조합=73,692 transaction PASS. signed guard 대수181,929건 PASS.
- 최종12구성:2,937 fixture×2 stall modes×12=70,488 평가,
 정상·혼합 연속 처리3,072응답, reset768회 중 실행 중 취소696회 PASS.
 같은 fixture를 적용한 결정적 검증이며 독립 물리 BER 샘플 수가 아니다.
- 선택 native는 Icarus/VCS 모두 전체 검증 PASS. 실제 UMC 선택 graph는
 5,874 fixture＋256연속 응답＋64reset 시퀀스(실행 중 취소58) PASS.
 두 모드 전체 CSV가 같은 VCS RTL 결과와 byte 단위로 일치했다.
- vendor 모델의 진짜 비동기 reset/set smoke PASS. 원본DATA bus 변경, 요청·raw·응답
 stall, MC 지연, 같은 에지 turnover, CHECK 오류,60 DATA 양·음 오차, signed32 극단값,
 2^32/2^35 경계, fractional/mismatched slope, patch 범위 초과와 다중 오류 alias를 포함한다.

Icarus/VCS는 testbench의 t0 clock 초기화에 따른 절대 cycle 원점이1 다르다.
ID·상태·patch·읽기 수·상대 latency는 동일하며, 세 절대 시간 열에 같은 상수만
차이나는지 엄격히 확인했다. 원본 CSV를 바꾸지 않는다. 초기 prefix의 지연모드 교차
검증은8개 연속 fixture chunk로 전체2,937개를 각 엔진에서 한 번씩 검사했다.
chunk마다 reset/RNG가 재시작되므로 monolithic stall 궤적과 구분해 영수증에 남겼다.
최종 선택 native의 두 모드는 monolithic 전체 교차 검증이다.

## 조건·재현·한계

UMC28 35HSL LVT SSGWC0.9V/125°C, DC V-2023.12-SP5, VCS V-2023.12-SP2,
IO delay0.1ns, transition0.02ns, output load2fF, ideal clock, uncertainty0,
ZeroWLM, `compile -map_effort high`다. worker×cores63 이하로 CPU 하나를 남겼고
실행 시간 제한은 사용하지 않았다.

setup 위반0이다. `set_max_area 0` 최소화 목표와 ideal net min-capacitance 표시1건은
남는다. 배치배선·추출 기생·clock tree·전체 PVT·recovery/removal·PrimeTime signoff·
SDF 시뮬레이션을 수행하지 않았다. 표준셀 corner 결과를 DRAM 공정 실칩 보장으로 해석하지 않는다.
신뢰된 decoder/MC 대응을 가정하며 다중 오류 alias는 SEC의 한계로 남는다.

```bash
cd source_code/PIM/pim_sec60_mc_1ghz_rtl
./run.sh verify-vcs
./run.sh synth              # 기본1ns분석/0.9ns최적화/native-flat
./run.sh gate-vcs --dc-run dc/LATEST_COMPLETED --rtl-run /verify-vcs/출력 --output /새/출력
./run.sh install
```

실제 로컬 원본은 `runs/`, 공개 compact 증거는 `evidence/`, 입력 계획은
`case_plan.json`이다. 공개 `.rpt`·`.log` 줄끝 공백·마지막 빈줄 정리 전후 SHA는
[evidence_normalization.json](evidence_normalization.json)에, 공개 SHA는
[evidence_sha256.json](evidence_sha256.json)에 보존한다. 원본 report는 변경하지 않았다.
DDC·netlist·벡터·실행 바이너리·proprietary library/model은 Git에 넣지 않는다.
설치 때 소스를 한 번 복사하며, 각 실행은 RTL을 복제하지 않고 출력만 만든다.

STEP2 독립 사본:
`/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/2026-11-11_224304_SEC60_MC_1GHz`.
그 사본의 기본 `verify-vcs`와 **옵션 없는 `SYN/run.synthesis`**를 재실행해
같은1/5사이클·66.688kGE·+0.100ns를 확인했다. 자동 생성 DesignWare 모듈 이름이
달라 netlist text는 동일하지 않으므로, 사본의 실제 netlist도 별도 UMC 전체 회귀로
검증했다. 두 모드 RTL trace는 canonical 결과와 byte 단위로 일치했다.
[사본 재현 영수증](evidence/workspace_reproduction.json).
