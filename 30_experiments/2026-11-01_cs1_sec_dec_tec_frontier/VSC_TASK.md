# VSC 인계: CS-1 고정 SEC·DEC·TEC g/L 확장

## 1. 현재 요청과 시작점

사용자는 2026-11-01 앞으로 CS-1의 p를 사용하고, DEC를 포함해 더 많은 g,L 설정을 실험하도록 GitHub에 반영하라고 요청했다. **신규 주 실험은 p=1.7e-6만** 사용한다. p2.6e-6과1e-6/9.2e-5는 이번 신규 실행 목록에서 제외하며 기존 증거는 그대로 둔다.

새 실험 ID는 `EXP-20261101-01`. base는 `1fb587bdddab172acb02e62150475838c30a5400`. 확인 당시 main의 최신 결과는 EXP31-03이며 새 fully-PUM DEC 통합 commit은 없었다. 시작 시 fetch/pull하고 사용자가 VSC에서 추가한 DEC 코드/요청이 더 있는지 확인하여 **보존·병합**한다. 새 DEC가 이 계획과 다르면 행렬·정정 정책·그래프 hash를 비교하고 variant를 구분한다. 오래된 EXP30-03 DEC의 외부 segment merge를 그대로 fully-PUM 결과로 사용할 수 없다.

이번 게시물은 구현·실험 범위 인계이며 서버 프로세스를 시작하지 않았다. VSC를 사용자가 수동 호출할 때 아래 구현 gate와 유한 자원 계약을 적용한다. 완성된 옛 run/config/frozen seed/결과를 수정하거나 재개하지 않는다.

## 2. 고정할 기능·fault 계약

- M=N=4096, fresh joint fullrange signed INT8 W/x. 최종 gold는 독립 Python int/NumPy int64 계산으로 교차 확인한다.
- `wx_pud_hierarchical_checked_tree` / `canonical_full_tree_v1`: 완성된 scalar product 및 모든 balanced growing-width reduction이 PUM 안에 있다.
- L은 처음 검사하는 subtree의 완성곱 항 수다. L2이면 두 완성곱을 먼저 PUM에서 더하고 검사·정정한다. 그 후 모든 upper merge/root도 검사한다.
- 비트별 검증 없음. `R=KW`를 정수로 먼저 생성하고 DATA/CHECK가 같은 x·interval을 계산한다. 각 source의 실제 signed 폭을 사용한다.
- 모든 DATA/CHECK active MAJ3 bit-output에 동일 IID p1.7e-6. MOV/COPY/NOT, 입력/control/capture/외부 정정기/피드백 전송은 정상이며 비용은 포함한다.
- T=0, no retry/no clipping/no gold substitution. DUE 또는 물리적으로 표현 불가한 patch는 원본 raw tuple 전체를 유지한다. 후보의 일부만 반영하지 않는다. 정상 후보는 DATA+CHECK 전체를 atomic commit하고 parent가 committed child를 소비한다.
- M0는 검사 없는 동일 canonical DATA 트리, M1은 검사 계산을 포함하지만 정정 없는 별도 상태 경로, P0는 실제 정정. g/L/code가 M0의 DATA 그래프·샘플러를 바꾸지 않아야 한다. 같은 fixture의 중복 baseline을 표본 수에 더하지 않는다.

## 3. DEC 구현 gate — 수학 검사 통과와 MC 준비는 별개

기존 EXP31-03의 backend/plan/capability/codegen은 SEC/TEC로 제한되어 있다. t=2라는 label만 추가하지 말고 **새 패키지 안에 독립 snapshot/adapter를 구현**한다. [predecessor_sources.json](predecessor_sources.json)에 base blob을 기록했다. 옛 frozen source의 pin을 조용히 바꾸지 않는다.

이 패키지의 `codes.py`는 SEC/TEC 행렬을 보존하고 다음 DEC 후보를 명시한다.

- g2/4/8: `dec_compact_prefix4_v1`, compact TEC K의 첫4행.
- g16/32/64: `dec_positive_moments4_v1`, K[a,i]=(i+1)^a, a=0..3.
- H=[K|-I4]. DATA/CHECK/mixed 오류를 합쳐 미지 정수 심볼2개까지 정정한다. 한 MAJ fault와 한 integer-symbol error는 다르다.

계수 minor 검사는 이미 별도 수행했지만, 아래 통합 검증은 새로 수행해야 한다.

1. 신규 codegen과 producer, reference, event codec, reporting, timing, RTL capability가 t2/r4와 matrix hash를 실제 지원하는지 확인한다. tail은 선언된 parent K의 앞 actual-g 열을 유지한다.
2. 모든 ≤2심볼 support의 DATA/CHECK/mixed 정정, 0오류 PASS, 양/음·0·경계 크기, 정상적인 nonzero intended codeword translation을 독립 Fraction/RREF reference와 비교한다. DEC에서 1·2심볼 오류를 DUE로 받아들이는 구현은 gate 실패다.
3. >2심볼은 DUE/오정정/미검출이 가능하다. 정정 반경 초과를 모두 DUE로 강제하지 않는다. failed candidate가 raw를 일부 덮어쓰지 않는지 확인한다.
4. source/root/syndrome뿐 아니라 determinant/adjugate/numerator/division/recheck/patch와 feedback/child ADD의 범위를 증명한다. 코드 생성 Python BigInt와 runtime signed128/다중정밀도를 구분한다. 검증되지 않은 overflow/truncation은 실행 불가로 처리한다.
5. 작은 shape p0 gold, 명시적 fault-site trace의 독립 literal MAJ 재생, corrected-child를 쓰는 상위 노드, raw DUE 상속, valid-wrong PASS 전파를 검증한다. gold는 offline 평가에만 사용한다.
6. tiny controls와 고정된 심층 감사 표본을 sampling 전에 선언한다. stage별 sample-ID completeness, sparse trace completeness, root 재구성, code/source/build hashes를 독립 검증한다.

gate 미완료 셀은 `IMPLEMENTATION_PENDING` 또는 `UNAVAILABLE_DECODER`다. 미측정 셀을 실패율100%나 성능0으로 채우지 않는다. 큰-g TEC16/32/64는 이전과 같이 미지원이며 새 검증 없이 양의 모멘트로 대체하지 않는다.

## 4. 탐색 범위와 실제 배정

g={2,4,8,16,32,64}, L={1,2,4,8,16,32,64,128,256,512,1024,2048,4096}. g2는 reference, g≥4 주 대상. g4/L2를 유지한다. CSV의 234셀 중117은 선행 SEC/작은TEC 재검증,78은 DEC 구현 gate,39는 큰TEC 미지원이다.

93개 coarse 요청은 `planning/pilot_requests.json`에 순서대로 있다. 먼저 각 code에서 g4/L2·g8/L1·g8/L2를 평가하고 세 강도를 순환 배정한다. 추가 목록은 작은 g4/8의 L1..128, SEC/DEC의 g16/32/64에서 L1/2/4/8/16/32, g2/L2와 g8/L512·L4096 극단점이다. 다른 셀은 frontier 주변 적응 후보로 남긴다. **같은 g에서 L만, 같은 L에서 g만** 바꾼 비교를 포함한다. g/L에 대한 전역 단조성은 가정하지 않는다.

- Benchmark: 별도 namespace의 고정 n1, 품질 추정 표본과 합치지 않는다. 지원/시간/RAM/disk를 측정한다.
- Pilot: 시간 수용 가능한 요청을 결과 관측 전에 동결, 셀별 n16. 최대96 producer. DEC gate 통과 시 반드시 DEC g4/L2·g8/L1·L2의 기본 비교를 우선 수용한다.
- Refinement: 유망점과 같은 code의 one-axis 인접점을 새 n128로 평가, 최대18 producer. 지원되는 각 code에 최소 한 자리부터 배정하고1/2/3%별 비용 후보를 분리한다. 선정은 탐색 결과를 사용할 수 있으나 새 stage 표본 전 목록/ID/namespace를 동결한다.
- Confirmation: 새 고정 n2000, 최대9 distinct producer. code별 유망한 epsilon 중 가장 엄격한 기준의 후보를 우선 예약하고,2/3%에 더 저렴한 다른 후보가 있으면 추가한다. 같은 profile의 여러 epsilon은 하나의2000 벡터로 평가한다. 상한95%가99% 미만인 셀을 단지 예약을 채우려고 재선정하지 않는다.
- 탐색·refinement·confirmation namespace는 독립이다. 같은 stage에서는 공통 W/x trial IDs로 paired 비교하고 data/check fault seed 경계를 기록한다. 성공한 표본만 재시도/추가하지 않는다. 실행 중 조기 합격/실패 중단으로 fixed n을 바꾸지 않는다. 자원 중단이면 PARTIAL이다.

현재6시간에 전부 들어온다고 약속하지 않는다. 시작 전 각 stage의 실제 FIFO/chunk scheduling과 같은 비용 추정으로 admission한다. 신규 sample 채택이 없는 셀까지 coverage 표에 남긴다. stage 예산 부족이면 결과·미실행 목록을 게시하고 자동 추가 batch를 만들지 않는다.

## 5. 판정과 분석

최종 E2=||yhat-y||2/||y||2. 1%/2%/3% 각각 success count와 단측95% exact Clopper–Pearson lower/upper를 제시한다. fresh confirmation lower≥0.99이면 그 셀/epsilon을 지지한다. n2000에서는 실패12개 이하면 단측95% 하한이99% 이상이다. 다중 셀에서 고른 전역 최대 g/L나 전역 최저 비용의 동시 보장은 별도로 다룬다.

최소 산출물: coverage 전234셀 상태, M0/M1/P0 quality, L2 median/P90/P95/P99/max, exact output 수, source/code/build/seed hash, correction actions와 true repairs·miscorrections·DUE·valid wrong PASS, 단계별 새 오류/상속 상태. n16/n128 P99를 안정적인 tail 추정으로 표현하지 않는다. MC확률과 보수적 수학 하한은 별도 표로 낸다.

비용은 우선 **추가 레이턴시·정정 횟수·정정기 크기**다. M0/M1/P0를 같은 자원으로 재생한다. M1 bypass는 진단 모델임을 명시하고 P0−M1은 overlap 뒤 net critical-path 증가로 해석한다. 정상 검사·DATA/CHECK 계산·alarm·queue/backpressure·원자적 feedback을 포함한다. source R=KW 준비 비용과 고정 W에서 재사용 가능한 비용을 분리한다. 합성은 g4/8의 SEC/DEC/TEC를 우선 같은 transport/queue/guard 조건으로 비교하고 가능한 shared-alarm/pipeline 변형을 낸다. DEC generic-cell 수를 SEC/TEC의 중간값으로 추정하지 않는다. 실제 PDK/native timing/achieved MHz가 없으면 UNAVAILABLE/MODEL이다.

## 6. 이전 MemoryError 재발 방지 및 실행 계약

EXP31-03은 event dictionary 확장 중 메모리 실패로 confirmation0이었다. 신규 runner는 먼저 현재 bounded packed/streaming importer의 실제4K 고정 trace가 메모리 상한 안에 드는지 확인한다. 정상 DAG는 implicit하게 유지하고 필요한 sparse event만 읽는다. quality trial 결과를 즉시 원자적으로 저장해 후처리 실패와 분리한다. quality-only stage를 실행 가능한 단위로 두고 timing/RTL 분석을 후순위 독립 후처리로 제공한다.

1회 수동 실행 최대6h, worker16개(각1thread), CPU2개 reserve, 전체RAM16GiB, raw출력20GiB, 게시 reserve3000초. 기존 프로세스와 중복하지 않는다. 자동재개·자동추가실행·시간연장·scheduler변경은 없다. 미완료 검증/지원/예산은 상태로 남긴다.

결과는 `30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/<unique-run-id>/`에 저장한다. 코드/config/선정 및 admission/검증·감사/raw checksums/집계·한국어 분석을 함께 main에 게시하고 QUEUE/CURRENT/실험 index를 실제 상태로 갱신한다. 새 결과가 없으면 본 인계를 실행 완료로 표시하지 않는다.
