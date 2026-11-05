# PIM 영구 MAC lane SECDED 설계와 검증

- 연구·검증일: 2026-11-04 KST. 사용자 요청에 따른 GitHub 게시일: 2026-11-05 KST.
- **완료:** exact integer 계수·폭·매핑 검증, synthetic W4096²/x4096의 전체 GEMV 기능 MODEL, generic RTL 합성 시제품과 고정 입력 SAT.
- **미실행:** native LPDDR6/HBM PIM timing·전력·PDK 면적, 실제 모델 기반 PIM fault campaign, balanced256 전체 4K 영구 고장 gate.
- **사용자 요구:** bank마다 MAC 하나와 독립 output lane 4개를 연구 가정으로 두고, 그룹별 SECDED로 최소 한 영구 lane 고장을 정정할 수 있게 g/L/강도·계수·회로 비용을 검토한다. LP6/HBM과 최종 g/L은 미정이다.
- **제안:** g13/g29를 주 비교군, g4/g5/g61을 reference로 둔다. 게시가 이 후보의 최종 채택이나 후속 서버 실행 승인을 뜻하지 않는다.

## 바로 읽을 파일

- [현재 논의와 상태](../../10_workspace/active/2026-11-05_pim_secded_study_and_publication.md)
- [설계 요약](../../20_design/PIM_SECDED.md)
- [상세 보고서 10쪽](artifacts/PIM_SECDED_Study_20261104.docx)
- [원본 검증 패키지 ZIP](artifacts/PIM_SECDED_Verification_20261104.zip)
- [VSC 실행 인계](VSC_TASK.md)와 [동결된 상세 지시문 299행](study/VSC_TASK.txt)
- [전체 K와 폭](study/coefficients/candidates.json), [계수 검토](study/coefficients/REPORT_KO.md)
- [4K 기능 검증](study/mapping/full_functional/README.md), [저장 case 감사](study/mapping/full_functional/envelope.json)
- [실제 RTL 합성 결과](study/hardware/RTL_SYNTHESIS_KO.md), [합성 표](study/hardware/rtl_trial/SYNTHESIS_SUMMARY.csv)
- [원문 근거와 적용 경계](study/literature/PRIMARY_SOURCES.md)

## 보장 계약과 결론

표기는 (g,L;t,D): g는 DATA 출력 수, L은 논리 내적 항 수, t는 미지 오류 정정 수, D는 총 오류 검출·거부 상한이다. 이번 SECDED는 t1/D2/r3이며 심볼은 DATA 또는 CHECK 정수 출력 하나다. H=[K|-I3]의 임의3열이 Q 위에서 독립인 exact integer 부호를 사용한다. 모든 runtime syndrome·비교는 충분히 넓고 정확해야 한다.

한 물리 lane이 같은 그룹에서 시간 재사용·window·CHECK limb 전체에 걸쳐 하나의 역할만 소유해야 한다(q≤1). 다른 독립 그룹에 그 lane을 재사용하는 것은 가능하다. 이 조건에서 영구 lane 하나의 고장은 L=4096에서도 한 심볼로 남는다. CHECK 조각은 같은 CHECK의 owner lane에서 계산하고 신뢰 가능한 외부에서 넓게 재구성한다. input/control·재구성·정정기·외부 commit 상태는 정상 가정이다.

짧은 독립 segment는 ACC reset 후 정정하고 trusted 외부 넓은 합으로 최종 출력에 반영하는 제안이다. prefix feedback이나 고장 ACC에 대한 재기록이 영구 고장을 치유한다고 가정하지 않는다. MOD32 materialization은 정상 CHECK가 signed32에 들어가는 L에서만 별도 계약으로 허용한다.

| g | compact R source bits | base128 CHECK limbs | balanced256 CHECK limbs | signed32 정상 CHECK 최대 L |
|---:|---|---|---|---:|
|4|10/11/11|2/2/2|2/2/2|21931|
|5|11/12/12|2/2/2|2/2/2|14601|
|13|12/14/14|2/2/2|2/2/2|2683|
|29|13/16/16|2/3/3|2/2/2|584|
|61|14/18/18|2/3/3|2/3/3|136|

g29의 두 조각 표현은 actual R 범위에 대한 검증이며 전체 signed16을 두 signed8로 항상 표현한다는 뜻이 아니다. base128 raw CHECK 포트는 2/3조각에서40/47bit, balanced256은41/49bit까지 필요하다. 정상 source 폭과 고장 raw 포트 폭을 혼동하지 않는다.

## 실제 결과와 분모

- augmented H 3열 determinant54,958개와 별도 projected pair8,922/K triple45,520 검사를 통과했다.
- 단일 심볼22,240개를 정정하고 두 심볼284,148개를 DUE로 거부했다. 3심볼 오정정 반례9개는 보장 밖 negative control이다.
- balanced256의 R 정수866,772개와 정상 window1,728개를 검사했다. 이는 native MAC schedule이나 balanced 전체 fault gate와 다르다.
- synthetic fullrange INT8 W[4096,4096]/x[4096], seed20261104에서 6profiles×64lane×5영구 고장 함수=**1920개 고유 조건** 모두 최종 출력 exact 복원. 실제 오염1880조건+padding40조건, DUE0/miscorrection0/max observed q1. profile은 g4/13/29/61의L4096, g13/61의L128이다. 이 run은 **base128** wide raw 보존이며 실모델 operand가 아니다.
- RTL 4구성의 comb48/serial24/parallel protocol16, 총88개 고정 입력 SAT를 통과했다. universal formal equivalence는 아니다.

| g | CHECK raw port | 병렬 primitive / FF | 직렬 primitive / FF |
|---:|---|---:|---:|
|4|40/40/40|4655 / 48|5766 / 179|
|13|40/40/40|17950 / 51|16247 / 198|
|29 mixed|40/41/41|45206 / 53|38693 / 206|
|61|40/47/47|110558 / 57|89059 / 222|

Yosys0.70 synth -noabc -flatten의 generic primitive 수이며 FF 포함/$scopeinfo 제외다. g29는 CHECK0 base128, weighted CHECK balanced256의 mixed 계약이다. core는 syndrome·분류·위치·오류 크기와 스타일별 register까지만 포함한다. capture/tuple buffer/queue/patch subtraction/fit guard/feedback/CDC는 제외했다. PDK 면적·NAND2 등가 면적·달성 MHz로 환산하지 않는다.

결정적 case 수를 물리 fault 확률·독립 MC 성공률로 쓰지 않으며, 과거 PIM 전체307,460 trials/primary permanent3456건과 합산하지 않는다. host 실행 시간은 PIM latency가 아니다. LP6/HBM native 명령 동시성과 scale/FP 산술은 별도 gate다.

## 보존과 재현

`study/`는 2026-11-04 동결 ZIP의105파일을 그대로 풀어 올린 것이다. `study/PACKAGE_MANIFEST.json`의104개 파일 및 Word 보고서 SHA256를 게시 전에 검증했다. 원래 라이브러리 파일을 수정하거나 결과를 재실행하지 않았다. 동결 README의 당시 미게시 문구와 원래 main snapshot은 역사적 provenance다. 현재 게시 상태는 이 README와 active note가 설명한다.

전체 재현 명령은 `study/README.txt`와 개별 receipt에 있다. 재실행이 필요하면 독립 복사본에서 수행한다. 일부 validator는 결과 파일을 덮어쓴다. tool binary/cache/font·원문 PDF 복제본은 포함하지 않았다. 기존 진행 중 PuD gem5 작업·QUEUE 승인 상태·scheduler는 이번 게시로 변경하지 않는다.
