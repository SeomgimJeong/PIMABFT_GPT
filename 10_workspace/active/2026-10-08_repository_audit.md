# main 정합성 감사 — 2026-10-08

**대상:** SeomgimJeong/PIMABFT_GPT, `main` 기준 커밋 `279dc92c5705ba3f5c5742196e43a05bfc5a1fed` (2026-10-08 11:57:39 KST).
**결론:** 파일 복구는 이루어졌으나 원래 nightly 4-pass는 순차 검토를 완성하지 못했다. 연구 제안과 실제 실행 결과는 대체로 구분되어 있다. 실제 자동화 활성 상태는 별도 확인이 남는다.

## 실제 점검 범위

- 해당 커밋의 recursive tree가 truncated=false임을 확인하고, Markdown **24개 전부**를 읽었다.
- README.md, AGENT_WORKFLOW.md, RESEARCH_CONTEXT.md, 00_core/*, CURRENT.md, active/nightly/meetings, 20_design, QUEUE.md/runs, 40_paper, 50_references, 90_archive를 모두 대조했다.
- PDF **19개, 총 911페이지**의 파일 파싱과 텍스트 추출이 성공했다. 모든 파일의 표제/첫 페이지와 파일 식별 정보를 확인했다. 인용 정합성은 LPDDR6 pp.43/412–413/419와 LPDDR6-PIM pp.13/18–20/35–36/54–55 등 관련 페이지를 읽어 점검했다. 911페이지 전체를 정독하거나 모든 문헌 주장을 독립 재현한 것은 아니다.
- [Main 연구](https://chatgpt.com/c/6abc9170-8b50-83e8-af03-a24140fdc6a1), [PIEC Night Explore](https://chatgpt.com/c/6ac66f63-a864-83ee-b4a3-b824618db32e), [PIEC Night Stress](https://chatgpt.com/c/6ac689ba-4438-83ee-9f33-d828742e624d), [PIEC Night Alternatives](https://chatgpt.com/c/6ac6a57f-7920-83ee-8fc2-e8a22817f508), [PIEC Night Synthesis](https://chatgpt.com/c/6ac6c2e1-167c-83ee-8bd9-fcab4582e06e)의 접근 가능한 기록을 읽었다. 일부 assistant 응답은 본문 대신 content-reference로 반환되어 실행 상태를 확인할 수 없었다.
- GitHub 커밋 이력, PR #1–#3의 merged 상태, branch 목록, Actions 실행 목록을 직접 조회했다. 감사 시점 branch는 main 하나이며 Actions runs는 0개였다. .github/workflows도 없다. 이는 외부 ChatGPT 자동화가 비활성이라는 증거가 아니다.
- 아래 GF(257) 열 독립성과 기존 오정정 반례를 가벼운 감사 계산으로 재확인했다. EXP-20261008-01/02의 fault-injection/Monte Carlo는 실행하지 않았다.

## 심각도별 발견 사항

P0=확정 결정/검증 결과의 중대한 훼손, P1=연구 전달·자동 실행 신뢰성의 주요 문제, P2=상태/출처/수학 문서 오류, P3=구조·이식성 개선.

| ID | 등급 | 문제와 영향 | 조치 / 남은 상태 |
|---|---|---|---|
| A01 | P1 | 02는 01을, 03은 01/02를, 04는 01/02/03을 main에서 읽지 못했다. 네 파일의 존재만으로 완성된 self-review를 주장할 수 없다. | 04의 원래 PARTIAL 기록을 보존하고, 회수된 세 보고서를 대조한 daytime addendum 추가. CURRENT에서 원래 순차 검토의 불완전성을 명시. |
| A02 | P1 | Synthesis는 저장 차단 후 paused를 보고했으나 뒤이어 사용자 재활성화 요청이 있다. 현재 scheduler 상태 및 자동화 prompt의 main 직접 저장 반영 여부가 불명확하다. | 아래 타임라인과 CURRENT에 요청/실제 상태를 분리. 실제 ACTIVE/PAUSED와 다음 scheduled run의 쓰기 성공은 미검증. 자동화를 임의 변경하지 않음. |
| A03 | P2 | CURRENT는 “None yet; first full four-pass” 및 10월 7일 Today/tonight 지시를 유지한다. 네 보고서와 두 실험 제안이 다음 세션에서 빠질 수 있다. | 최신 네 보고서, 두 PROPOSED ID, 회수 이력, 아직 실행 결과 없음으로 갱신. dated 10월 7일 handoff는 역사 자료로 보존. |
| A04 | P2 | README에는 4-pass 목표가 있지만 실제 활성 상태와 구분이 없고, workflow에 최신 main 직접 저장 결정·read-back·write failure 처리가 없다. | README에 01/03/05/07 KST 명시, 목표 일정과 scheduler 상태 구분. workflow에 main 직접 저장·SHA 충돌 확인·저장 후 재조회·PARTIAL/fallback 규칙 추가. 실제 자동화 prompt 갱신은 미검증. |
| A05 | P2 | RESEARCH_CONTEXT의 R08/R09 toy 코드·출력은 현재 repo에 없다. 기록된 통계와 exhaustive 결과를 이 저장소만으로 재현할 수 없다. 원 첨부명과 repo PDF 경로도 달라 출처 추적이 어렵다. | 과거 외부 산출물임을 명시하고 R01–R07의 실제 경로 색인 추가. 기존 통계는 삭제·수정하거나 새 검증 결과로 승격하지 않음. |
| A06 | P2 | Explore는 일반 B_f에 대해 HB_f 자체의 injectivity를 요구한다. B_f에 종속 열이 있으면 불필요하게 강한 조건이다. | H가 im(B_f)에서 injective, 즉 rank(HB_f)=rank(B_f)로 정정. r≥rank(B_f) 하한과 기존 후보 판단은 유지. |
| A07 | P3 | 50_references README는 flat 구조를 지시하지만 실제로 ECC/PIM-ECC/PUM에 19 PDFs가 있다. ECC Enabled PIM이 두 경로에 중복 저장된다. | 실제 구조·R04 기준 경로를 안내. 두 PDF는 bytes/다운로드 watermark가 다르며 watermark 제외 추출 본문은 일치함을 확인. 원본 삭제/이동 없음. |
| A08 | P3 | 00_core ROADMAP의 BF16 확장·순서가 확정 연구 계획으로 읽힐 수 있다. canonical은 초기 FP8 선택과 최종 precision 미정을 구분한다. | 순서를 PROPOSED로 표시하고 FP8 방향과 BF16/integer 검토 모델의 관계를 명시. |
| A09 | P3 | MIMDRAM의 긴 파일명은 긴 Windows checkout 경로에서 기본 Git checkout을 실패시킨다. | Git longpaths/객체 읽기로 검사 완료. 연구 자료 파일명을 임의 변경하지 않음. Linux 실행 목표에는 직접적인 장애가 아님. |

**P0 발견 없음:** D00–D09 사용자 결정의 임의 변경, PROPOSED 실험의 DONE 위장, PIEC 성능 결과 날조는 확인되지 않았다. 템플릿/빈 폴더 자체를 중단 또는 실패로 판정하지 않는다.

## nightly 저장 실패와 paused Synthesis 타임라인

모든 시간은 2026-10-08 KST.

| 시간 | 확인된 사실 |
|---|---|
| 01:10:52 | Explore가 별도 branch에 저장됨: `9a34234`. |
| 03:03:32 | Stress가 별도 branch에 저장됨: `1f241a2`; main에서 Explore 입력 없음. |
| 05:02:14 | Alternatives가 별도 branch에 저장됨: `fa19973`; main 갱신 실패 및 앞선 보고서 입력 누락을 응답에 기록. |
| 07:08경 | Synthesis 응답이 GitHub write blocking, summary/queue fallback, 자동화 중지를 보고. 이 기록은 실제 차단 원인(권한/도구 정책/서비스)을 확정하지 않는다. |
| 11:43:43–46 | 임시 write test 생성 `7f364f4` 및 제거 `eaa1449`. |
| 11:54:29–41 | [PR #1](https://github.com/SeomgimJeong/PIMABFT_GPT/pull/1), [#2](https://github.com/SeomgimJeong/PIMABFT_GPT/pull/2), [#3](https://github.com/SeomgimJeong/PIMABFT_GPT/pull/3) merged; 세 보고서가 main에 들어감. |
| 11:57:01–39 | summary 회수 `f6cd52d`, queue 제안 추가 `279dc92`. 입력 누락을 그대로 둔 partial 원문을 저장했으며 실제 통합 완료는 아니었음. |
| 11:58경 | Synthesis 대화에서 사용자가 “재활성화해… 앞으로도 별도 branch… 대신 main에 바로 써”라고 명시. |
| 12:01경 | 사용자가 불필요 branch 삭제 요청; 감사 시 branch는 main만 존재. |

과거 branch에 저장된 01–03을 “아예 생성/저장되지 않았다”고 표현하면 부정확하다. 04는 자동 저장 실패 후 수동 회수되었다. 수동 쓰기 성공은 다음 예약 실행의 권한·모델·도구 경로가 같음을 증명하지 않는다.

현재 자동화 상태를 확인할 전용 scheduler 조회가 없고, 확인용 ChatGPT 브라우저는 로그인 상태가 아니었다. 대화의 idle은 실행 중이 아니라는 뜻일 뿐 schedule의 PAUSED/ACTIVE가 아니다. 따라서 “계속 paused” 또는 “재활성화 완료” 둘 다 단정하지 않는다. 사용자 재활성화 요청은 명확하며 재확인 승인을 요구할 사안이 아니다.

## 사용자 결정과 assistant 제안

| 구분 | 유지할 내용 |
|---|---|
| 사용자 결정 D00–D09 | PIM reliability + ABFT, OD-ECC 미사용/redundancy 활용 방향, 안전한 correction + retry, MAC-lane 전체 고장 복구 목표, RowHammer 제외, PinMAT 참고자료 한정, PUM 적용 검토. 초기 FP8 MAC + 고정밀 checksum 두 개 선택은 최종 전체 code/checksum 수 확정과 구분. |
| 확인된 운영 지시 | 10월 8일 main 직접 저장, 기존 세 nightly branch 병합, 불필요 branch 삭제, Synthesis 재활성화 요청. |
| PROPOSED | 최종 checksum 3/4개, r/G/precision, 정수 첫 correctness 모델, BF16 비교, cross-PU/S16 mapping, remap/quarantine/host fallback, storage-integrity 분리, ranked candidates, EXP-20261008-01/02. |
| 검증 한계 | 아직 PIEC 물리 매핑·실행 코드·retry 구현·FP calibration·성능/면적/에너지·잔류 SDC 결과 없음. 작은 수학 확인을 hardware 검증이나 queue 실행으로 해석하지 않음. |

## 구조·링크·실험 정합성

| 영역 | 실제 상태와 판단 |
|---|---|
| 00_core | ROADMAP 1개와 빈 OPEN_QUESTIONS/CLAIMS_EVIDENCE 템플릿. 현재 연구 질문은 context/CURRENT/nightly에 있음. 빈 evidence 표를 검증 완료로 오해하지 않도록 유지. |
| active | 10월 7일 dated handoff 존재. 이번 감사 기록으로 10월 8일 복구 상황 연결. |
| meetings | README만 존재하며 CURRENT의 “없음”과 일치. 교수 제안은 자동 CONFIRMED가 아님. |
| 20_design | README만 존재. 아직 안정화된 설계 문서 없음; 삭제/복구가 필요한 흔적은 없음. |
| QUEUE / runs | 실제 ID 2개는 모두 PROPOSED; summary와 G/r/seeds/faults/목표 경로가 일치. runs에는 README만 있음. Required outputs는 미래 경로이며 broken existing result link가 아님. |
| 40_paper | README/PAPER_NOTES 템플릿 2개. 확정 원고/기여/그림 없음; evidence 기반 paper workflow와 일치. |
| 50_references | R01/R02 원 첨부는 이름이 바뀐 repo PDF와 byte-identical. R04–R07 중 Newton/RangeGuard/PinMat 및 지정 R04도 첨부와 동일. V-ABFT는 bytes는 다르지만 8페이지 추출 텍스트가 모두 일치. 파일명의 `_ISCA_27__`를 출판 상태로 해석하지 않음. |
| 90_archive | README만 존재. archive가 비었다는 사실로 삭제된 연구 자료가 있다고 추정하지 않음. |
| 로컬 project sources | 읽기 전용으로 유지. GitHub 문서 갱신이 ChatGPT 프로젝트의 업로드 사본을 자동 바꾼다고 주장하지 않음. |

기존 문서의 파일 참조는 대부분 클릭 링크가 아닌 backtick 경로였다. 실제 root 경로와 doc-relative 경로를 구분해 존재를 확인했고, source basename과 템플릿 경로를 실제 missing file로 섞어 판정하지 않았다. 이번에 추가한 상대 Markdown 링크는 해당 파일/폴더 존재를 재검증한다.

Nightly 외부 문헌 링크는 [V-ABFT](https://arxiv.org/abs/2602.08043), [FORTALESA](https://arxiv.org/abs/2503.04426), [FLARE](https://arxiv.org/abs/2605.08594), [Grid-like codes](https://arxiv.org/abs/2508.04355), [SProbe](https://arxiv.org/html/2609.19743v1), [FP-Sketch](https://arxiv.org/html/2609.19758v1), [GPU error patterns](https://arxiv.org/abs/2605.04213)의 실제 title/대상을 확인했다. [TR-ABFT publisher 기록](https://www.mdpi.com/2079-9292/15/12/2715/notes)은 확인했지만 본문은 429 응답으로 재검증하지 못했다. IEEE의 classic ABFT/FSA endpoint는 본문을 반환하지 않아 해당 내용의 독립 검증은 보류했다. 접근 제한을 broken citation 또는 논문 부재로 단정하지 않는다. 이 문헌의 저자 주장과 PIEC 검증 결과를 구분한다.

## 가벼운 수학 감사

GF(257), j=1..G, C_j=(1,j,j²), H=[C|-I_3]의 모든 세 열 조합에서 determinant가 0이 아님을 확인:

| G | 확인한 3-column 조합 | 종속 조합 |
|---|---:|---:|
| 4 | 35 | 0 |
| 8 | 165 | 0 |
| 16 | 969 | 0 |
| 32 | 6545 | 0 |

rank 3이며 네 열은 종속이므로 해당 full code의 d_min=4. 이것은 이 field/signature/codeword 가정에 한정된 확인이다. 임의 물리 lane fault, checksum 독립성, INT32 residue lift, FP threshold에 대한 정정 보장이 아니다.

재현 가능한 작은 확인식:

```python
from itertools import combinations
def det(a, b, c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])
          - a[1]*(b[0]*c[2]-b[2]*c[0])
          + a[2]*(b[0]*c[1]-b[1]*c[0]))
for G in (4, 8, 16, 32):
    H = [(1, j, j*j) for j in range(1, G+1)]
    H += [(-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    assert all(det(*cols) % 257 != 0 for cols in combinations(H, 3))
```

기존 r=2 반례도 재확인: 정상 (10,20,30), 오류 (11,20,31), 오정정 (11,18,31)은 같은 sum=60/weighted=140을 통과하지만 quadratic check는 362≠360이다.

## 최소 수정 목록과 남은 확인

- README.md / AGENT_WORKFLOW.md: 일정·실제 상태 구분, main 직접 저장과 실패 처리.
- CURRENT.md: 실제 네 보고서 및 두 PROPOSED 실험 인계.
- 04_summary: 원래 PARTIAL 상태 보존 + 회수된 01–03의 문서 대조 addendum.
- QUEUE.md: partial Synthesis/수동 회수 출처만 보완; status/parameters 유지.
- RESEARCH_CONTEXT.md / 50_references/README.md: 사본 갱신과 출처 경로·외부 toy 산출물 구분.
- ROADMAP.md: PROPOSED 표시.
- 01_explore: 일반 B_f의 정확한 injectivity 조건.
- 이 감사 기록: 문제·증거·한계를 보존.

사용자 결정 표 D00–D09, 두 실험의 승인 상태와 수치 조건, 기존 PDF/회의/설계/논문 자료는 보존한다.

남은 운영 확인은 실제 네 scheduler의 시간/활성 상태/prompt와 특히 07:00 Synthesis 재활성화 여부다. 다음 예약 실행에서 main의 선행 보고서를 읽고 저장된 commit을 다시 읽는지 확인되어야 원래 전달 문제가 해결됐다고 판정할 수 있다.
