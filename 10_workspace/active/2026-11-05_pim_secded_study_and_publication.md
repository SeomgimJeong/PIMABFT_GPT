# PIM SECDED 논의와 검증 결과 및 지속 게시 원칙

- 연구·검증일2026-11-04, GitHub 게시일2026-11-05 KST.
- 사용자 요청: “일단 지금까지 내용 github에 업로드해. 앞으로도 큰 대화 줄기가 있으면 업로드해줘.”
- [보고서와 재현 자료](../../30_experiments/2026-11-04_pim_secded_study/README.md) · [설계 요약](../../20_design/PIM_SECDED.md) · [VSC 인계](../../30_experiments/2026-11-04_pim_secded_study/VSC_TASK.md).

## CONFIRMED 사용자 요구

PIM으로 논의를 확장한다. LP6/HBM은 아직 선택하지 않고 bank마다 MAC하나, MAC마다 독립 output lane4개를 연구 가정으로 둔다. PuD처럼 g/L/correction strength를 표현하며 그룹당 SECDED로 최소 한 미지 영구 MAC lane의 고장을 고칠 수 있는 그룹 구성·계수·회로 크기·실험을 검토한다. 현재 내용을 GitHub에 게시하고 앞으로도 PIEC의 큰 논의가 정리되는 시점마다 기록하도록 지속 승인했다.

## 분석 결론과 제안

- 표기(g,L;t,D), DATA g/CHECK3, 미지1정정·2검출/거부인 정수 output-symbol SECDED. H=[K|-I3] 임의3열 독립을 실제 검사했다.
- 한 physical lane이 같은 그룹의 term/window/limb 전체에서 한 역할만 소유하는 q≤1을 요구한다. DATA/CHECK를 포함한다. 다른 독립 그룹으로의 재사용은 허용한다.
- g13/g29 primary와 g4/g5/g61 reference, 넓은 raw 재구성의 L4096을 첫 비교로 제안했다. 최종 g/L/플랫폼·prefix/segment·corrector 배치와 공유 수는 미정이다.
- g29 balanced256의 실제 CHECK source 범위는2/2/2 signed8 limb에 들어간다. g61은2/3/3이며 compact source bits14/18/18로 기존moment14/19/25보다 작다. 계수 폭 최적성이 회로 면적 최적성은 아니다.
- 영구 lane도 q≤1이면 full-N 정정이 가능하므로 PuD L4/8/12를 PIM에 복사하지 않는다. 짧은 L은 누산 폭·ACC 상태·관측/서비스 비용으로 결정한다. 고장 ACC 재기록과 동일 lane retry는 영구 고장을 제거하지 않는다.

## 완료한 근거와 한계

augmented minors54,958; singleton22,240정정; double284,148DUE; balanced R 정수866,772개 및 정상window1728검증. 4K synthetic INT8 W/x 한fixture, g4/13/29/61 L4096 및g13/61 L128,64lane×5fault함수의1920조건 모두최종출력exact: 실제오염1880+padding40, DUE0/miscorr0/maxq1. base128 넓은 raw 경로이며 물리 확률/독립MC/실제 OPT 결과/native 성능이 아니다.

g4/13/29mixed/61의 실제 Yosys generic 합성과88개 고정입력SAT fixture가 완료됐다. 병렬primitive4655/17950/45206/110558; 직렬5766/16247/38693/89059. FF포함/$scopeinfo제외, g29raw40/41/41 계약이다. syndrome·분류·위치·오류 크기 core 경계이며 capture/tuplebuffer/queue/patchapply/fitguard/feedback/CDC 및PDK/MHz는 미검증이다. 전체formalproof가 아니다.

원본 ZIP104파일·보고서SHA를 검증한뒤 보존해 게시했다. study의당시README/원래main해시는11월4일provenance로유지한다. 저장소에이미있는실제OPT decode operand는후속검증에재사용가능하지만이번1920분모에섞지않는다.

## 다음 실험은 PROPOSED

g29 balanced/mixed full4K permanent gate → 기존실제OPT operand·scale검증 → LP6/HBM ISA/자원기능표 → native 명령trace와finitequeue/corrector/full-drain 비용비교. detailed VSC_TASK.txt에구현계약·A–F gates·출력스키마를명시했다. 이게시요청으로새서버실험을시작하거나QUEUE상태·기존PuD작업·야간우선순위·scheduler를바꾸지않는다.

## 2026-11-05부터 적용할 게시 원칙

PIEC에서 중요한연구방향·설계결정·검증결과·실험인계등큰대화줄기가정리되면별도매회승인없이main에저장한다. 핵심논의와근거,미확정사항과다음단계를한topic파일로정리하고CURRENT/필요한core/context를갱신한다. 작은질문을모두로그로만들거나무관한개인대화를수집하지않는다. 제안은PROPOSED,사용자결정은CONFIRMED,검증결과는조건·분모·한계와함께기록한다. 새실험실행·예약·범위확대승인은별도다.
