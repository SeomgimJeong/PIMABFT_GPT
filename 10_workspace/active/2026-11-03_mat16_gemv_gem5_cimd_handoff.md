# MAT16 4K² GEMV 논의 및 gem5-CIMD 실행 인계 — 2026-11-03

상태: **사용자 요청에 따른 논의 기록·VSC 구현 인계. gem5 실행 결과 아님.**

사용자 요청은 지금까지의 MAT 병렬 곱·reduction·공유 정정기 논의를 저장하고, 최신 MIMDRAM 계열 시뮬레이터에서 잠정 GEMV를 실행한 뒤 correction overhead를 연결할 수 있도록 상세 지시문을 만드는 것이다. [실행 지시문](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [소스 감사](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/SOURCE_AUDIT.md), [correction 계약](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md)을 함께 읽는다.

## 1. 무엇이 확정이고 무엇이 잠정인가

| 항목 | 현재 의미 |
|---|---|
| 기본 평가군 | 사용자 확정 DEC g=4, L=4/8/12. [원래 결정](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) 유지 |
| 산술·복구 정책 | signed INT8 W/x, 정확 정수 T=0, 정상 호스트 R=KW 전처리, 완성곱·전체 reduction PuD, 별도 검사·정정기, no retry, DUE/표현 불가 후보는 전체 raw tuple 유지 |
| 첫 물리 예시 | 16 MAT, 512열/MAT, 1024행/MAT, 출력 16개씩, 128항/MAT 및 256항 타일. **잠정 매핑**이며 native 구현·물리 행 할당 완료 아님 |
| 시뮬레이터 | 기억하던 새 도구는 **[gem5-CIMD](https://github.com/tud-ccc/gem5-CIMD)**. stable의 소스 감사 기준은 `f430790813eaefdd092335f1a03c632cb6c53a85` |
| 기존 MIMDRAM | `CMU-SAFARI/MIMDRAM@23495f10950d891a95a0b8a05d0a6a88e92de154`는 산술 µProgram/원래 설계 비교 자료. 새 도구와 같은 commit으로 혼동하지 않음 |
| 지금 검증한 범위 | 공개 소스 지원 범위와 정적 매핑·폭·검사 수. gem5 빌드·native GEMV·새 MC·새 RTL 합성 미실행 |
| 후속 실행 경계 | VSC에서 작은 기능 gate → MAT 이동·DAG → 4K² p0 → 유한 correction 서비스 순서. 기존 DEC/SEC campaign과 scheduler 변경 없음 |

## 2. 이번 재검토에서 바로잡은 실행 전제

1. gem5-CIMD는 **allocator의 256행과 controller 기본 1024행이 불일치**한다. 앞선 1024행 예산이 곧바로 지원된다는 뜻이 아니다. 목표 1024행 geometry를 명시적으로 일치시켜 검증하거나 별도256행 매핑을 만들고 두 결과를 분리한다. 단지 Python 설정 숫자 하나를 바꾸어 MAT16 지원이 생겼다고 판단하지 않는다.
2. 공개 `rowmult(n)`의 기능 경로는 결과를 n비트로 mask한다. `rowmult(8)` 호출만으로 16비트 완성곱이 생기지 않는다. µProgram의 2n 출력 설명과 기능 모델을 따로 확인해야 한다.
3. 기존 API/µProgram 폭은 4/8/16/32/64 중심이다. CHECK10/11과 18~31비트 부분합은 자동 지원되지 않는다. 폭별 실제 µProgram 확장 또는 명시적인 padding 기준선을 구현한다. padding은 산술·행·MAJ 비용을 함께 바꾼다.
4. MAT 범위별 MIMD, 4비트 LC/GB 이동, MAT scoreboard, 외부 tuple capture/feedback이 모두 준비됐다고 가정하지 않는다. gem5-CIMD 산술 지원은 완전한 MIMDRAM reduction 지원의 증거가 아니다.
5. 아래 capture payload는 **유효 정수 비트 수**다. 실제 전송량은 burst padding, 비트 평면, CHECK gather, metadata, RMW와 경로 공유를 더해 산출한다.

이 문제를 이유로 계획을 감사 보고서만으로 끝내지는 않는다. VSC 지시문은 필요한 simulator 확장과 그 기능·timing 검증까지 작업 범위로 둔다. 구현이 막힌 기능은 정확한 원인과 최소 재현을 남기고, 다른 경로의 성공을 목표 매핑의 성공으로 바꾸지 않는다.

## 3. 16 MAT 작업영역과 전체 저장공간

16×512×1024비트 = **1 MiB**는 동시에 쓰는 계산 작업영역이다. W 전체만 16 MiB, DEC g4의 packed R은 21.5 MiB이므로 backing storage는 별도로 필요하다. 16 MAT 안에 전체 4K² W/R이 상주한다는 예시는 아니다.

GEMV를 다음처럼 나눈다.

\[
256\text{ 출력 묶음}\times16\text{ 내적 타일}=4096\text{ 곱셈 타일 실행}.
\]

출력 묶음 b=0..255는 출력 16b..16b+15를 계산한다. 타일 t=0..15는 k=256t..256t+255를 계산한다. 모든 16 MAT를 같은 묶음에 쓰므로 검사 대기를 다른 16 MAT 계산으로 무료 은닉할 수 없다.

| MAT | 역할 | 해당 source 폭 |
|---|---|---:|
| 0/1 | G0의 DATA 출력 0..3 | 각 8비트 |
| 2/3 | G1의 DATA 출력 4..7 | 각 8비트 |
| 4/5 | G2의 DATA 출력 8..11 | 각 8비트 |
| 6/7 | G3의 DATA 출력 12..15 | 각 8비트 |
| 8/9 | G0..G3의 CHECK0 | 10비트 |
| 10/11 | G0..G3의 CHECK1 | 11비트 |
| 12/13 | G0..G3의 CHECK2 | 11비트 |
| 14/15 | G0..G3의 CHECK3 | 11비트 |

표의 출력 번호는 b=0일 때다. 각 쌍의 짝수 MAT는 타일 앞 128항, 홀수 MAT는 뒤 128항이다. 한 MAT 열은 c=4h+u, h=0..127, u=0..3으로 둔다. DATA에서는 u가 보호 그룹 안의 출력, CHECK에서는 u가 서로 다른 G0..G3다.

DATA 쌍 j=0..3, 쌍 안 위치 v=0/1이면

\[
i=16b+4j+u,\quad k=256t+128v+h,\quad MAT=2j+v.
\]

CHECK a=0..3의 MAT는 8+2a+v이며 열 4h+j가 그룹 j의 체크값을 담는다. 따라서 한 타일은 **DATA 4096곱 + CHECK 4096곱**이다. 이것은 배치된 scalar product 개수이며 한 MAJ 명령에서 완성곱 8192개가 끝난다는 뜻이 아니다.

현재 compact K는 기존 code registry의 DEC g4와 동일하게 고정한다.

\[
K=\begin{pmatrix}1&-1&-1&-1\\1&2&-2&1\\3&-2&1&2\\2&2&-3&-1\end{pmatrix},\qquad H=[K\mid-I_4].
\]

K, H, solver 후보 순서, source 폭, DAG를 hash로 묶는다. 임의 Vandermonde 행렬로 교체한 결과를 기존 DEC g4 pilot과 합치지 않는다.

## 4. source 준비와 행 용량

한 출력 묶음의 16개 타일을 서로 다른 source 행에 미리 둔다면 다음과 같다.

| 역할 | W/R source 행 | x source 행 | 합계 |
|---|---:|---:|---:|
| DATA8 | 128 | 128 | 256 |
| CHECK10 | 160 | 128 | 288 |
| CHECK11 | 176 | 128 | 304 |

묶음당 W64 KiB + R86 KiB + 복제 x128 KiB = **278 KiB**다. 같은 역할 MAT를 재사용하면 x 배치를 유지하고 다음 묶음의 W/R150 KiB를 교체할 수 있다. 실제 명령이 x/source를 파괴하지 않는다는 증명이 전제다.

이전 대화의 분석 예산은 다음과 같이 보존한다.

| 역할 | source | frontier | scratch | 별도 product | 합계 |
|---|---:|---:|---:|---:|---:|
| DATA8 | 256 | 102 | 216 | 16 | 590 |
| CHECK10 | 288 | 110 | 232 | 18 | 648 |
| CHECK11 | 304 | 114 | 240 | 19 | 677 |

이 숫자는 특수 compute 행·DCC·제어 행과 모든 값의 생존 구간을 포함한 실제 allocator 증명이 아니다. **native256에 들어간다는 주장은 철회하고, 1024행 변형의 provisional budget으로만 사용한다.** 행 할당기는 source 보존, 파괴적 MAJ, sign extension, 이동 staging, capture 중 보존, feedback RMW까지 실제 생존 구간을 검사해야 한다.

초기 W/R 적재 완료와 실제 compute 작업영역 상주를 구별한다. backing→16 MAT로 다음 출력 묶음을 공급하는 runtime 비용은 steady GEMV에 포함한다. 전체 backing 적재/호스트 R 생성은 별도 init 비용으로 보고한다. 계산 타일만 재어 전체 GEMV라고 부르지 않는다.

## 5. 한 256항 타일의 실행

1. DATA8×x8, CHECK10/11×x8의 **signed 완성곱**을 PuD로 만든다. source를 보존한다.
2. 각 bit plane에서 오른쪽 자식의 4열 묶음을 LC-MOV로 임시 행의 왼쪽 자식 열에 정렬한다. 예: 4..7→0..3, 12..15→8..11.
3. 같은 열의 다른 행에 놓인 피연산자를 ADD해 2항 합을 만든다. L4에서는 아직 검사하지 않는다.
4. 같은 방식으로 4항 합을 만들고 G0의 DATA4 + CHECK4를 모아 검사한다. L8은 8항까지 기다린다.
5. PASS/raw DUE 또는 정정값의 원자적 commit 후에만 해당 값을 쓰는 부모를 실행한다.
6. 8→16→32→64→128항으로 반복하며 **첫 검사 이후 모든 부모를 검사**한다.
7. 각 짝수 MAT의 128항 합을 홀수 MAT로 GB-MOV한 뒤 256항 합을 만들고 검사한다.

| 노드 항 수 | 네 그룹 전체 검사 수/타일 (L4) |
|---:|---:|
| 4 | 256 |
| 8 | 128 |
| 16 | 64 |
| 32 | 32 |
| 64 | 16 |
| 128 | 8 |
| 256 | 4 |
| 합계 | **508** |

q항 노드의 선언 폭은 DATA 16+ceil(log2 q), CHECK0 18+ceil(log2 q), 나머지 19+ceil(log2 q)다. 첫 L4 tuple은 4×18+20+3×21=**155비트**, L8은 163비트다. 128항 자식은 DATA23/CHECK25·26비트다.

쌍별 4열 이동을 각 비트마다 발행하는 직렬 GB 스케줄의 카운트는 4×23+25+3×26=**195 GB-MOV/타일**이다. 실제 공유 가능한 명령 범위와 버스 자원 검증 전의 구체적인 한 스케줄이며 최적값은 아니다. 짝수 source→홀수 destination은 비연속 집합이므로 세 개의 폭별 연속 명령 범위만으로 모든 쌍을 동시 실행한다고 가정하면 안 된다.

앞서 논의한 LC 이동 수도 그대로 보존하되 비용 모델로 확정하지 않는다.

| source 폭 | 첫 L4까지 LC-MOV/MAT | 첫 L8까지 | 128항 전체 |
|---|---:|---:|---:|
| DATA8 | 1568 | 1856 | 2152 |
| CHECK10 | 1760 | 2080 | 2406 |
| CHECK11 | 1856 | 2192 | 2533 |

이는 자식 bit plane을 임시 행으로 정렬하는 직접 구현의 과거 정적 계산이다. native lowering에서 독립 재계수하고 행·열 주소별 trace로 검증한다. 같은 이동을 동일 MAT 범위에 방송할 수 있으므로 이 수에 MAT 수를 무조건 곱하지 않는다. 반대로 유효 ADD 수가 줄었다고 MAT-wide ADD 시간이 그 비율로 줄지도 않는다.

## 6. 시간 타일을 합치는 frontier

256항 결과는 홀수 DATA MAT1/3/5/7 및 CHECK MAT9/11/13/15의 같은 열에 남긴다. 같은 크기 부분합끼리 병합하는 binary-counter 방식으로 보관한다.

| 완료 타일 | 보관 상태 |
|---:|---|
| 0 | 256 |
| 1 | 512 |
| 2 | 512+256 |
| 3 | 1024 |
| 7 | 2048 |
| 14 | 2048+1024+512+256 |
| 15 | 4096 |

타일14 뒤의 범위는 [0,2048), [2048,3072), [3072,3584), [3584,3840)다. 마지막 [3840,4096)을 만든 뒤 512→1024→2048→4096항으로 합치며 각 부모를 검사한다. 같은 열/다른 행이므로 정렬용 LC/GB-MOV는 필수는 아니지만 AAP 복사·부호 확장·행 점유·검사·feedback은 필요하다.

미완료 frontier는 최대 네 개라는 뜻이다. 현재 타일과 병합 출력용 scratch, capture 중 유지되는 원본까지 네 개로 제한된다는 뜻은 아니다.

| 구성 | 한 출력 묶음 검사 수 | 전체 GEMV 검사 수 | 유효 capture |
|---|---:|---:|---:|
| g4/L4 | 508×16+4×15=8188 | **2,096,128** | **341,578,752bit =40.71936MiB** |
| g4/L8 | 252×16+4×15=4092 | **1,047,552** | **179,049,472bit =21.34436MiB** |

유효 payload는 각 노드의 폭 합을 합산한 값이다. 실제 물리 전송 바이트와 분리한다.

## 7. capture·공유 정정기·feedback

첫 체크포인트 준비량은 그룹4×256/L이므로 L4는256tuple, L8은128tuple이다. **동시에 준비된 값**이지 한 cycle에 검사기가 수락한 값이 아니다. Q16은 전부 저장할 수 없으며 MAT 행에 값을 남기고 capture를 늦춰야 한다.

기존 기능 검증 RTL 기준은 normal lane1/II1/첫 응답1cycle, shared alarm core1, Q16 ordered ring이다. m개 후보 검사 시 isolated alarm 응답은 m+3cycle, 다음 수락 간격은 m+4cycle다. 기존 계수표로 평균 점유를 계산하면 다음과 같다.

| g4 | 기존 n16 pilot 평균 alarm/GEMV | alarm 점유 합/GEMV | normal II1 연속 공급 대비 평균 부하 |
|---|---:|---:|---:|
| L4 | 19056.125 | 170040.1875cycle | 약8.1% |
| L8 | 18900.125 | 172233.3125cycle | 약16.4% |

이것은 새 gem5 측정이 아니며 단계별 alarm burst 분포를 말하지 않는다. MAT마다 정정기를 복제할 필요성을 보여주는 수치도 아니다. 공유 core1로 시작하고 실제 critical path에서 alarm 대기가 클 때 core2를 비교한다. normal II와 응답 latency, queue 용량과 engine 개수, 평균 부하와 HOL stall을 구별한다. 500MHz/1GHz는 sensitivity이며 achieved clock이 아니다.

CHECK MAT의 네 열은 서로 다른 그룹이다. G0만 기다려도 MAT-wide 다음 ADD는 G1..G3와 함께 묶일 수 있다. 첫 구현은 안전한 **16-MAT 단계 barrier**로 둔다. 노드별 ready/독립 retire는 별도 최적화이며 CHECK 공유 자원을 깨지 않고 가능함을 입증한다. feedback은 target 4bit word의 다른 그룹 열을 보존하는 RMW·merge 또는 검증된 mask 제어를 실제로 모델링한다.

## 8. 외부 전송 하한의 적용 범위

기존 대화의19.2GB/s는 설명용 채널 값이며 gem5-CIMD 기본 DDR4_2400_8x8/1200MHz와 대응한다. 이를 LPDDR6 native timing으로 부르지 않는다. MIMDRAM식8칩/64B line/128 MAT 분산에서 한 칩의16 MAT만 유효하고 MAT당4bit를 제공하면 최대8B/64B가 유효하다. 같은 가정의 유효 상한은2.4GB/s다.

| 구성 |19.2GB/s 완전 packing 이상 하한 |2.4GB/s 유효 경로 이상 하한 |
|---|---:|---:|
| L4 |2.224ms |17.791ms |
| L8 |1.166ms |9.326ms |

둘 다 실제 성능 예측이 아니다. 후반 reduction의 sparse 열, bit plane 분산, 실제 mapping, 명령, 방향전환, feedback을 더하면 더 느려질 수 있다. controller 근처와 bank 근처 검사기는 이동 경로가 달라지며, 위치를 바꾸면서 같은 전송 모델을 몰래 재사용하지 않는다.

## 9. L12와 128 MAT 확장 제안

L12는128항/MAT와256항 타일 경계를 넘는다. 예를 들어 [120,132), [252,264)는 각각 MAT와 시간 타일 경계다. 검사·정정된12항 합을 나중에4항+8항으로 역분해할 수는 없다.

제안은 **120유효항/MAT·240항/타일**, MAT당480열 사용이다. 4096=17×240+16이므로18타일이다. 전체 leaf는341개의12항+마지막4항, 총342개이며 모든 binary 부모를 검사하면 그룹당683개, 전체 **699,392개 검사**다. 끝16항도12+4로 나누고 각 leaf를 검사한다.

12항 내부는 예를 들어8+4로 구성할 수 있지만 이것은 신규 DAG 제안이다.240항 내부20leaf 및18개 시간 타일의 병합 순서까지 명시한다. power-of-two 트리를 단순 인수 변경해 L12라고 부르지 않는다. L12의 품질·row budget·command count·traffic은 신규 검증 대상이다.

후속128 MAT안은 DATA8 MAT0..63/CHECK10 64..79/CHECK11 80..127의 폭별 범위와64+64 두 cohort다. 전체 DATA32768+CHECK32768 scalar product slot이 배치된다. 첫 준비 tuple은 L4 2048/L8 1024개다. 별도16MAT 타일을 여덟 번 복제한 것과 command range·buffer·CHECK coupling이 다르다. 같은 ordered ring이 두 cohort를 막을 수 있으므로 overlap은 검증 전이다. MAT16 구현 후의 확장 후보로 보존한다.

## 10. 선행연구에서 가져오는 것

| 연구 | 참고할 설계 | 이번 적용의 한계 |
|---|---|---|
| [MIMDRAM, HPCA2024](https://arxiv.org/abs/2402.19080) | §4.1 이동·벡터 reduction, Fig.6, MAT 범위·4bit LC/GB 이동 | 논문 기구와 공개 simulator의 실제 구현을 구별. 우리 local-first·외부 DEC는 별도 설계 |
| [SIMDRAM, ASPLOS2021](https://arxiv.org/abs/2012.11890) | §4.2/Fig.5의 파괴적 MAJ 행 할당과 AAP/AP µProgram | 자체 arithmetic만으로 bitline간 reduction이 생기지 않음 |
| [gem5-CIMD,2026](https://arxiv.org/abs/2610.08186) | 최신 gem5 기반 arithmetic/allocator/address mapping/refresh | MAT16·LC/GB·외부 검사기를 ready-made로 제공한다는 뜻 아님 |
| [MVDRAM,2025](https://arxiv.org/abs/2503.23817) | 저비트 GEMV 배치·타일링과 입력/출력 변환 비용 | processor와 분담하는 경로가 있어 완전 PuD reduction과 동일하지 않음 |
| [LISA,HPCA2016](https://people.inf.ethz.ch/omutlu/pub/lisa-dram_hpca16.pdf) | inter-subarray row movement의 별도 공급 경로 후보 | 추가 연결 구조. 기본 gem5-CIMD에 존재한다고 가정하지 않음 |

이번 인계는 확정 설계·새 성능 결과의 승격이 아니다. 다음 산출물은 버전 고정 simulator 확장, 실제 행/열 할당, 명령 trace, p0 GEMV 정답, capture·commit·MAT stall이 포함된 실행 receipt다.
