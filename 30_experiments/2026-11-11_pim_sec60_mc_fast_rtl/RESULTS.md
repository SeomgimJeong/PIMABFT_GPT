# SEC60 MC 저지연 RTL — 2026-11-11

**선택 RTL은 `short38`이다. 정상 판정 1사이클, 단일 DATA 정정 포함 5사이클이다.**
기존 MC-buffer 코어의 정상3·정정9~17사이클에서 단축했다. 권장 매핑은1.8ns
최적화 후 실제2ns로 STA·DDC를 저장하며, **45.210kGE, setup WNS +0.200006ns,
TNS0**이다. RTL·산술·합성과 실제 UMC mapped 전체 검증을 완료했다.

코드와 계약은 [README](../../source_code/PIM/pim_sec60_mc_fast_rtl/README.md),
설계 판단은 [DESIGN_REVIEW](../../source_code/PIM/pim_sec60_mc_fast_rtl/DESIGN_REVIEW.md),
실제 수치는 [comparison.csv](comparison.csv)·[comparison.json](comparison.json)에서 확인한다.

## 주 결과 — 500MHz

수락 C0부터 응답 `valid` 최초 발생까지다. MC 후보 읽기에 추가 대기가 없을 때다.
입력 그룹은 수락 전에 준비되며 C0에서 첫 가중합을 캡처한다.

| 구성 | 정상 검사 | 정정 포함 | 정상 II | 면적 NAND2 환산 | 2ns setup WNS |
|---|---:|---:|---:|---:|---:|
| 기존 MC-buffer, 실제2ns 재합성 | 3cycle / 6ns | 9~17cycle / 18~34ns | 4cycle / 8ns | 41,623 | +0.000540ns |
| 전달 단축 serial | 2cycle / 4ns | 7~15cycle / 14~30ns | 3cycle / 6ns | 41,542 | +0.000139ns |
| 30병렬·35/38비트 | 2cycle / 4ns | 7cycle / 14ns | 3cycle / 6ns | 44,723 | +0.000540ns |
| 조기 읽기 `early38` | 2cycle / 4ns | 6cycle / 12ns | 3cycle / 6ns | 44,738 | +0.000540ns |
| 합산 단축 `short38`, 2ns 최적화 | 1cycle / 2ns | 5cycle / 10ns | 2cycle / 4ns | 44,830 | +0.000013ns |
| **선택 `short38`, 1.8ns 최적화→2ns STA** | **1cycle / 2ns** | **5cycle / 10ns** | **2cycle / 4ns** | **45,210** | **+0.200006ns** |

선택 매핑은 기준 대비 면적 **8.617% 증가**, 정상 latency **66.7% 감소**,
정정 latency **44.4~70.6% 감소**, 정상 II **50% 감소**다.
1.8ns 최적화 행은 추가 면적을 사용한 별도 프로파일이며, 동일2ns 최적화11개 비교에
섞어서 우위를 주장하지 않는다. 실제 코어 셀 면적22785.671785를 같은 UMC NAND2
셀 `STQ_ND2_1`의 면적0.504로 나눴다. 표준셀 수는14,266, 순차 셀은1,941이다.

첫 valid 이후 다음 에지에 MC가 받으면 정상 인계는2cycle /4ns, 정정 인계는
6cycle /12ns다. 정정 사이클5는 **정정 가능한 단일 DATA 오류**의 값이며, DUE는
조기 범위 거절·기울기 불일치·정정 범위 초과에 따라 다른 시점에 반환된다.
MC 후보 요청 stall·응답 대기는 first-valid를 늘리고 최종 `rsp_ready` stall은
valid 이후 인계와 다음 요청 수락을 늦춘다. 지연모드 요약의 최대 추가 사이클은
**후보 요청 수락과 응답 대기를 합산한 지표**다.

## 비교한 11개 구성

모두 같은 RTL 해시에서 파라미터만 바꾸고, 동일 UMC/PVT/IO·2ns로 합성했다.

| variant | 정상 cycle | 정상 II | 정정 cycle | kGE | 결과 해석 |
|---|---:|---:|---:|---:|---|
| serial | 2 | 3 | 7~15 | 41.542 | 전달 단계만 단축 |
| parallel43 | 2 | 3 | 7 | 46.070 | 보수적인43비트 교차곱 |
| parallel38 | 2 | 3 | 7 | 44.723 | 범위 증명 후35/38비트 |
| early38 | 2 | 3 | 6 | 44.738 | 후보 읽기와 오류량 선택 겹침 |
| pipe38 | 2 | 3 | 8 | 44.877 | 매치 벡터 한 단계 추가 |
| earlypipe38 | 2 | 3 | 7 | 44.891 | 추가 단계＋조기 읽기 |
| zero-reg | 2 | 3 | 7 | 44.733 | 최종 덧셈 뒤 영점 플래그 등록 |
| csa38 | 2 | 3 | 6 | 70.462 | 첫 가중합까지 CSA로 전개 |
| **short38** | **1** | **2** | **5** | **44.830** | **기존 leaf 보존＋뒤의 합산 단계 단축** |
| short-csa38 | 1 | 2 | 5 | 70.504 | leaf 전개의 면적 증가 대비 추가 이득 없음 |
| short-csa-zero38 | 1 | 2 | 5 | 71.057 | 두 행의 조기 영점 판정, 추가 사이클 이득 없음 |

구간 선택 후5후보 비교와 DATA60 복사·내부 후보 선택은 검토만 했다.
30개 병렬 비교의 면적이 허용 범위이고 반복·구간 경계 제어가 필요 없으므로
주 구현으로 선택했다. DATA1920비트 복사본은 기존 MC 버퍼를 재사용하려는
경계에 불필요해 추가하지 않았다. 미구현 대안의 면적·주파수 우열은 주장하지 않는다.

## 계수와 검증

기준 커밋은 `310d1fd20ddb9644b3ac8d22c511605e1d66bb73`이다.
max-8 계수 SHA256은
`0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`다.
DATA `2k/2k+1`에 `(a,+b)/(a,-b)`를 적용하며 CHECK는
`C0_lo,C0_hi,C1_lo,C1_hi`, 복원은 `lo+256*hi`다.
max-7 CHECK/R은 직접 재사용하지 않는다. 이번 검증 CHECK는 독립 정수 모델에서
max-8로 생성했다. 기존 실제 W/X의 신뢰성 실험을 max-8로 다시 실행한 결과는 아니다.

- 계수 JSON↔RTL 헤더 및60개 기약 방향·정확한 복구 축 검사 PASS.
- signed32 전체 입력에서41비트 신드롬 범위,35/38비트 축소 및 signed33 오류량·
  signed34 patch 증명 PASS. 별도 프런트엔드 대수 검증159,460건 PASS.
- 독립 정정기 검증:6,141 벡터×8조합=49,128 transaction PASS.
- 전체 RTL: **2,937개 고정 fixture×11구성×2 stall 모드=64,614회 평가**,
  정상·혼합 연속 처리2,816회, reset 시퀀스594회(실행 중 취소528회) PASS.
  같은 fixture를 반복 적용한 기능 검증이며 독립 물리 BER 표본 수가 아니다.
- 모든60 DATA 위치의 양·음 오차·signed32 양 끝·2^32/2^35 경계, 단일 CHECK,
  비정수/비일치 기울기, patch 범위 초과, 다중 오류 alias를 포함한다.
- 입력 버스 즉시 변경, 후보 request stall, 늦은 raw 응답, 외부 response stall,
  PASS/CORRECTED/CHECK/DUE 혼합의 같은 에지 turnover, reset 단계별 취소를 검사한다.
- 기본 실행기 `./run.sh verify`가 실제 `short38`을 선택하고1/5사이클을 재현했다.

**Mapped 검증 상태: 모두 PASS.** 기존2ns 매핑과 early38·short38·선택 headroom graph를
실제 UMC vendor 모델로 검사했고, 두 stall 모드의 전체 cycle CSV가 RTL과 byte 단위로
일치했다. 새3개 graph 각각5,874 fixture＋256연속 처리 응답과54reset 시퀀스를 확인했다.
vendor async reset/set smoke도 모두 PASS다. zero-delay 기능 검증이며 SDF 검증은 아니다.
권장2ns 보고 매핑과1.8ns 최적화 검증 graph는 첫 module부터 EOF까지 Verilog 내용이
완전히 같음을 [해시 영수증](evidence/selected_netlist_identity.json)으로 보존했다.

## 합성 조건과 경계

UMC28 35HSL LVT SSGWC0.9V/125°C,
`um28nchllogl35hsl140f_ssgwc0p9v125c.db`, DC V-2023.12-SP5,
`compile -map_effort high`, IO delay0.1ns, input transition0.02ns, load2fF,
ideal clock, setup uncertainty0, ZeroWLM이다. 비교 합성은3worker×4cores=최대12cores로
수행했고 어떤 실행에도 시간 제한을 두지 않았다.

모든2ns 비교의 setup 위반은0이다. `set_max_area 0` 최소화 목표와 ideal net의
min-capacitance 표시1건은 남으며 `all_viol.rpt`에 보존한다. 배치배선·추출 기생·
clock tree·전체 PVT·recovery/removal·PrimeTime signoff를 수행하지 않았다.
코어의 setup 여유+0.200ns를 실제 DRAM 공정·칩의 주파수 보장으로 해석하지 않는다.

MC 버퍼·포트·후보 읽기의 실제 SRAM 지연·패치 적용·최종 payload 전송은 코어 면적과
first-valid latency에 포함하지 않는다. 신뢰된 디코더/MC 대응을 전제하며 다중 오류
alias나 영 신드롬은 SEC의 한계로 남는다. CHECK_CANDIDATE는 CHECK 복구 완료가 아니다.

## 재현과 파일

```bash
cd source_code/PIM/pim_sec60_mc_fast_rtl
./run.sh coefficients
./run.sh verify
./run.sh synth --period 2 --optimize-period 1.8
./run.sh gate --dc-run dc/LATEST_COMPLETED --rtl-run /verify/출력 --output /새/gate/출력
./run.sh install
```

전체 비교는 `./run.sh sweep --output /새/출력 --workers 3 --cores 4`로 합성한다.
소스는 [source_code/PIM/pim_sec60_mc_fast_rtl](../../source_code/PIM/pim_sec60_mc_fast_rtl),
원본 실행은 이 폴더의 로컬 `runs/`, 공개 증거는 `evidence/`다.
DDC·netlist·벡터·실행 바이너리·proprietary library/model은 Git에 넣지 않는다.
설치 때 소스를 한 번 복사하고, 매 실행에는 소스를 복제하지 않는다.
공개 `.rpt`는 줄끝 공백·마지막 빈줄만 정리했으며, 실제 원본은 로컬 실행 폴더에
그대로 보존한다. [원본·공개 해시 대응](evidence_normalization.json)과
[공개 증거 체크섬](evidence_sha256.json)으로 두 표현을 구분한다.

핸드오프에서 오래된5ns 환산과 임계 경로 설명을 보완했고, 기존 실제2ns 매핑을
기준으로 사용했다. 초기 DDC 재분석 보조 도구는 design의 area 속성이 없어서
JSON 기록에 실패했다. `report_area` 파싱으로 수정 후 새 폴더에서 재분석 PASS했으며,
실패 원본도 로컬 `runs/short38_target1p8_sta2`에 보존한다. RTL과 셀 매핑은 바뀌지 않았다.

STEP2 독립 사본은 `/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/2026-11-11_210851_SEC60_MC_FAST_500MHz`다.
그 사본에서 기본 `verify`와 `SYN/run.synthesis --period 2 --optimize-period 1.8`을
다시 수행해1/5사이클·45.210kGE·+0.200006ns를 재현했다. RTL 해시와 실제
netlist 본문도 canonical 결과와 같았다. [사본 재현 영수증](evidence/workspace_reproduction.json).
