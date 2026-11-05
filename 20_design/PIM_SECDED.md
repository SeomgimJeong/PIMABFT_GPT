# PIM 그룹별 SECDED 설계

2026-11-04 검토, 2026-11-05 게시. [전체 검증·보고서·코드](../30_experiments/2026-11-04_pim_secded_study/README.md)와 [현재 논의](../10_workspace/active/2026-11-05_pim_secded_study_and_publication.md)를 함께 읽는다.

## 사용자 요구와 제안의 구분

사용자 요구는 bank당 MAC 하나, MAC당 독립 output lane4개를 연구 가정으로 두고 최소 한 lane의 영구 고장을 그룹 SECDED로 정정하는 것이다. LP6/HBM은 미정이다. g13/g29 주 비교군, g4/g5/g61 reference와 wide L4096은 이번 분석의 제안이며 사용자 최종 채택으로 승격하지 않는다. 기존61+3 결과는 reference로 보존한다.

## 정수 부호

g개 DATA d와3개 CHECK c=Kd, H=[K|-I3]를 쓴다. R=KW를 정상 호스트에서 전처리하면 exact 정수에서 Rx=Kd다. H의 임의3열 독립성은 모든 미지1심볼 정정과 모든2심볼 DUE를 보장한다. 검사·정정기는 단일 오류 후보만 고치며, 3심볼은 오정정 가능, 4심볼 이상은 raw PASS도 가능하다.

K의 열을(1,a_i,b_i)로 두면 s0=Σd−c0, s1=Σa_i d_i−c1, s2=Σb_i d_i−c2다. DATA 오류는 e=s0와 s1=a_i s0/s2=b_i s0를 동시에 검사해 찾고 d_i−s0로 복원한다. 한 syndrome 성분만nonzero이면 CHECK 오류로 c_a+s_a를 적용한다. 가변 나눗셈이 필요 없다. 범위 실패·무일치에서 원래 tuple을 유지하고 DUE를 반환한다.

## 영구 lane 격리

물리 lane 하나는 같은 그룹의 전체 term/window/CHECK limb 동안 하나의 DATA 또는 CHECK 역할만 소유한다. 이 q≤1 조건이 영구 lane 고장을 단일 심볼 오류로 만든다. 다른 독립 그룹에 lane을 재사용할 수 있다. 역할별 bank 배치 g13은52DATA+12CHECK=13DATA bank+3CHECK bank로 분리할 수 있다. g29 두 그룹의58DATA+6CHECK를 bank별로 완전히 분리하려면17bank가 필요하므로16bank에서는 mask/hold/capture/staging 등의 ISA 조건을 확인한다. 이는 native 성능 판정이 아니다.

## g와 L의 비용

compact K의 source CHECK bits는 g13=12/14/14, g29=13/16/16, g61=14/18/18이다. 첫 행1 integer family의 계수 높이/L1/source width 하한을 달성하지만 전역 회로 면적 최적해는 아니다. INT8 CHECK는 더 넓은 R을 여러 signed8 limb로 계산해야 한다. g29 actual R 범위는 balanced256 두 limb에 들어가2/2/2가 되며 g61은2/3/3이다.

q≤1이면 L4096도 한 영구 lane 정정이 가능하다. 짧은 독립 segment는 정상 CHECK 폭과 서비스 빈도를 바꾸고 trusted 외부 merge가 필요하다. full-N wide assembly와 signed32 materialization을 분리한다. 후자의 power-of-two L 상한은 g13=2048/g29=512/g61=128이다. base128 faulty CHECK 포트40/47bit와 balanced25641/49bit를 clean 폭으로 잘라 버리지 않는다.

## 비용과 검증 경계

실제 전체4K 기능 gate1920조건은 base128/synthetic fixture/고정 lane의5고장 함수에서 exact 복원됐다. balanced256 full4K gate·실제 모델 PIM 캠페인·native 명령 timing은 미실행이다. 4구성 generic RTL 합성과88fixture는 core 경계만 검증하며 tuple buffer/queue/patch/feedback/fit guard는 별도다. 최종 선택은 동시 실행 조건, source/R 저장, 추가 MAC/명령, 결과 수집, finite corrector의 지연·처리율·실제 면적을 함께 비교한다.
