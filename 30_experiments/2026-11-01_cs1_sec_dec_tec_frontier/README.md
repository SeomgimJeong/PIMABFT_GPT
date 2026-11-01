# CS-1 기준 SEC·DEC·TEC의 완전 PuD GEMV 설정 탐색

**EXP-20261101-01 — PARTIAL_WITH_PRESERVED_RESULTS; 사후 독립 감사 PASS (2026-11-02).**

단일 batch의 배정된 모든 stage가DONE:5869회/17607개 출력,
benchmark93 +pilot55×16 +refinement7×128 +fresh heldout2×2000.
SECg4/L1의1/2%와 DECg64/L1의1/2/3%는99%목표가 pointwise 배제됐고,
SEC3%는미해결이다. 지원점은0개이며 TECg8/L8의fresh2000은예산미배정이다.
TEC8/L8의refinement128/128은99%인증이아니다.

원래감사 TIME_CAP은보존했다. 같은frozen함수/같은3사전지정deep표본을
겹쳐실행한raw-only감사는05:17KST/1014.78초에PASS했다.
8150입력파일/95source불변,590641264event/144746innovation벡터를검증했다.
새MC·자동재시작·원래6hdeadline연장은없다.

- [한국어 분석](../runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md)
- [기계 요약](../runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json)
- [품질·MODEL·면적 결합](../runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/candidate_selection.csv)
- [독립 감사](../runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/postrun_audit_receipt.json)
- [후속 제안, 미실행](../runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md)

DEC64/L1 heldout만8000개MODEL timingrecord가완료됐다. 신규DEC g4/g8
shared/pipeline4종은실합성, 기존SEC/TEC6종은exact source/netlist/recipe/
tool-version검증재사용이다. DEC64는51bit root로40bit referenceRTL에미지원이며
그에맞는면적은없다. Generic cell/parameterizedMODEL이며native MIMDRAM,
PDKµm²/slack/달성MHz결과가아니다.

실행source commit `b5868c0`, 시작2026-11-01 23:51:04KST,
원래deadline2026-11-02 05:51:04KST. 완료/EOF신호로정리했고반복수동조회는하지않았다.
수동새batch는 `./run.sh full --workers 16` 또는sampling+감사전용
`./run.sh quality --workers 16`. 기본8/최대16개단일스레드worker,CPU2개reserve,
6h/RAM16GiB/raw20GiB/reserve3000s이며fresh run디렉터리를쓴다.
`./run.sh selftest`는작은계획제어, `./run.sh report --run ABSOLUTE_RUN_PATH`는
품질CSV/그림만재생성하며resampling은없다. 닫힌원본대신새출력디렉터리를권한다.

아래config/planning의미통합표기는인계시점등록이며실제qualification/status는
build/검증receipt와위실제결과를따른다. 과거source/run/frozen seed는보존한다.

2026-11-01 사용자 결정에 따라 앞으로 주 실험의 MAJ3 오류 확률은 **p=1.7×10^-6 하나**로 고정한다. PuDGhost Fig.21 CS-1의 그래프 기하평균 BER을 참고한 IID 출력 비트 오류 모델이다. 실제 MIMDRAM의 측정/보장 오류율로 표현하지 않는다. 기존 CS-2/다른 p의 결과와 완료된 실험 파일은 보존한다.

## 평가 범위

| 항목 | 이번 설정 |
|---|---|
| GEMV | 4096×4096, signed INT8 W와 x를 시행마다 독립 생성 |
| 정정 강도 | SEC(t1/r2), **DEC(t2/r4)**, TEC(t3/r6) |
| g | 2,4,8,16,32,64; g2는 작은 그룹 비교, g≥4가 주 대상 |
| L | 1,2,4,8,16,32,64,128,256,512,**1024,2048,4096** |
| 연산 | 완성된 정수 곱과 전체 균형 트리 reduction을 PuD 안에서 수행 |
| 검사 | 처음 L항을 합친 뒤 검사·정정하고, 이후 모든 상위 merge와 root도 검사 |
| 정정 불가 | 전체 raw DATA+CHECK tuple 유지, 재시도 없음 |
| 목표 | 최종 상대 L2≤1%/2%/3% 각각의 확률이 99% 이상인지 검증 |
| 비용 | 추가 GEMV 지연, 실제 정정/피드백 횟수, 정정기와 큐·제어 회로 크기 |

**L=4096은 root에서 처음 검사하는 극단 비교다.** 결과가 좋을 것으로 가정하지 않는다. L을 늘려도 upper merge/root 검사를 없애지 않는다. 비트별 검증으로 바꾸지 않는다.

## 구현 상태를 구분한 후보 목록

[전체 후보 CSV](planning/search_catalogue.csv)는 234개 요청을 기록한다. SEC 78개와 작은-g TEC 39개는 검증된 선행 구현의 재검증 대상이고, **DEC 78개는 새 producer/decoder 통합 검증 대상**이다. 큰-g TEC 39개는 여전히 `UNAVAILABLE_DECODER`다. 수학적 행렬이 있다는 이유로 실행 가능하다고 표시하지 않는다.

93개 1차 요청을 [기계 판독 인계](planning/pilot_requests.json)에 SEC→DEC→TEC 순환으로 배치했다. 각 code의 g4/L2, g8/L1, g8/L2를 먼저 비교하며, 이후 g/L 축을 각각 넓힌다. 실행 불가·시간 미배정은 별도 상태로 남긴다. 234개를 모두 측정했다는 뜻이 아니다.

DEC는 작은 g2/4/8에서 기존 compact TEC 행렬의 첫 4행을 사용하는 후보, 큰 g16/32/64에서 양의 노드 1..g의 0..3차 모멘트 후보를 명시했다. [정확 계수 코드](codes.py)와 matrix hash를 고정한다. 사용자가 VSC에서 추가한 DEC의 행렬이 다르면 별도 code variant로 보존하며, 기존 DEC라는 이름만 보고 표본을 합치지 않는다. 더 큰 g의 모멘트 계수는 체크섬 폭과 solver 비용이 커질 수 있다.

## 표본과 비용 분석 순서

1. DEC의 구조/정정/산술 폭/실제 피드백/독립 reference를 검증하고, 선행 SEC·TEC와 canonical M0 불변성을 재검증한다.
2. 사전 benchmark 뒤 시간·메모리·용량 안에서 **고정 n16 탐색**, 유망점과 한 축씩 바꾼 이웃을 **새 고정 n128**로 비교한다. stage별 namespace를 나누고 표본을 합치지 않는다.
3. 각 code·오차 기준의 유망 후보를 동결하여 **새 고정 n2000**으로 확인한다. 단일 설정/오차 기준의 단측95% Clopper–Pearson 하한≥99%를 판정 기준으로 쓴다. 여러 후보 중 전역 최적이라는 동시 보장은 별도다.
4. 품질 표본·벡터와 sparse event를 먼저 보존한다. 지연 재생은 bounded-memory streaming으로 수행하며, 큰 Python event dictionary를 한꺼번에 만들지 않는다. RTL/타이밍 부재 때문에 이미 유효한 품질 결과를 잃지 않는다.

각 조건의 통과 횟수/신뢰구간, L2 중앙값/P90/P95/P99/최대, exact 횟수를 함께 낸다. n16/n128의 표본 P99를 안정적인 모집단 P99로 표현하지 않는다. 같은 W/x의 M0/M1/P0와 다른 g/L에서 중복된 M0는 독립 표본으로 세지 않는다.

레이턴시는 M0, M1 진단 bypass, P0를 분리하고 P0−M1이 겹쳐 실행된 뒤의 순수 critical-path 증가임을 명시한다. 고정 W에서 R=KW 재사용 시 source 준비 비용을 별도 상각한다. 공통 자원·정확한 역할별 폭에서 SEC/DEC/TEC의 공유 solver와 파이프라인을 비교한다. generic cell 수, PDK 면적, native MIMDRAM 타이밍은 별개다.

## 지금 실행 가능한 준비 검증

```bash
cd 30_experiments/2026-11-01_cs1_sec_dec_tec_frontier
python3 prepare_plan.py --validate-codes
```

이는 후보 생성 및 정확 행렬 minor 검사만 수행한다. **Monte Carlo, DEC producer 통합, RTL 합성을 실행하지 않는다.** [preflight 결과](planning/preflight.json)에 수행 범위를 기록했다. 서버용 구현/실행의 구체적인 요구사항은 [VSC_TASK.md](VSC_TASK.md)를 따른다.

실험은 사용자 서버에서 수동 실행한다. 1회 최대6시간/단일 스레드 worker16개/메모리16GiB/출력20GiB이며 stage 시작 전 실제 소요시간을 보고 admission한다. 제한에서 PARTIAL을 보존하고 자동 재시작·추가 실행·scheduler 변경을 하지 않는다. 필요한 추가 batch는 미실행 요청으로 남긴다.
