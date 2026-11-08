# 2026-11-08 새 요청 실행과 완료 결과 게시

사용자가 새 GitHub 요청의 수행과 완료 결과 push를 승인했다. 원격 main4147453까지 먼저 pull하고, 로컬 실험 인계와 로그 정책 수정은 보존해 병합했다. 진행 중인 gem55개와 원래 PIM baseline·actual 입력은 변경하지 않았다.

| 항목 | 현재 상태 | 결과·재현 |
|---|---|---|
| 새 PIM SECDED DUE 1회 재시도·비용 비교 | **원격 RUNNING**,39worker/CPU39예약. 실제 입력·동결 draw parity gate와 데이터/gold 검증 PASS. 전체 결과/독립 감사는 미완료 | [계약·코드](../../2026-11-08_pim_secded_retry/README.md), [실행·분모·한계](../../2026-11-08_pim_secded_retry/EXECUTION.md), [시작 검증](../../2026-11-08_pim_secded_retry/execution_artifacts/START_VERIFICATION.json) |
| 새 EXP-20261108-01 L4 비용·주소·의존성 분석 | **PASS_SCOPED_PROJECTION**, 실제 stage별 지연·속도 개선·물리주소·가격은 PARTIAL/UNIDENTIFIABLE | [결론](../../2026-11-08_l4_cost_projection/RESULTS_KO.md), [최종 감사](../../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/validation.json), [독립 검증](../../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/independent_validation.json) |
| 완료 gem5 성능 구성 | **15개 완료/gold·ROI·DRAIN PASS**,11개 원래구성+L1/2M0/M1네구성 | [결과표·CSV·소형 증거](../2026-11-08_gem5_completed_update/README.md), [게시 검증](../2026-11-08_gem5_completed_update/PUBLICATION_VERIFICATION.json) |
| L1/2 CHECK_ONLY/P0 재실행 | **4개 RUNNING**,각1코어·상세 로그 OFF·완료 baseline재사용 | [실행기](../../2026-11-08_gem5_L1_L2_resume/README.md), [PID/affinity검증](../../2026-11-08_gem5_L1_L2_resume/runs/run_20261108T172957_215935+0900/LAUNCH_VERIFICATION.json) |
| gem5 과다 상세로그 정리 | **DONE**,닫힌64파일/약214.45GiB삭제·결과264SHA보존·unit9/native5 PASS | [정리·설정·역사source](../../2026-11-08_gem5_log_cleanup/README.md), [검증](../../2026-11-08_gem5_log_cleanup/verification.json) |

## 새 PIM 재시도 실험

tera:8002의 `/home/wjdtjarla4/PIM_ABFT/2026-11-08_pim_secded_retry_tera8002/` 아래 별도 checkout/output에서 실행한다. Controller11304/start4614487570, main11307/start4614487586. 시작 관측17:48KST에는702/6000chunk였고, 이후 읽기 전용 확인에서4253chunk, 이어6,000/6,000 raw chunk를 확인했다. 요약·parity·독립 postrun 감사까지 완료된 최종 결과는 아직 아니다. `status.sh` 또는 원격 final receipt/독립 감사가 최종 권위다.

48,000개 기존 실제 OPT 확인 draw를 고정해 g13/29/61×L64…4096×H0/H1여섯 family와 무재시도/한번재시도를 비교한다. 물리 lane·영구 오류는 유지하고 재시도 soft 오류만 새로 표본화한다. 원래draw당42개paired replay라2,016,000row, 집계1,008구성·정책·p행이다. 내부 retry반복/정책/L/p를독립GEMV 표본으로추가하지않는다. 추가B8 MAC group/wave 비용과 실패/정확/SDC·품질을 별도로 기록한다. tail-only 상한은 신뢰구간이 아니다.

실제 gate는 역사재실행378셀, 기존완료raw54셀, Pythonliteral/decoder432checkpoint PASS다. full data gate는46파일SHA와24,576,000개INT64gold를검증했다. 독립review는조건부strata가중·hard유지·group/wave dedup·분모·negative controls와336row benchmark감사를통과했다. 전체chunk 독립후처리는full producer성공후수행하며추가표본을만들지않는다. 실제 bank mask/명령 timing·native latency·PDKarea·모델PPL은OPEN이다. raw는서버,코드·설정·gate·시작증거만지금게시한다.

## 완료 L4 분석과 gem5

L4의정확한whole-ROI차이는M1−M0=367.31944532075초,CHECK−M1=66.47852473325초다. 이차이를독립component service time으로간주하지않는다. 첫16output×256term의정적투영787명령·14literal AP/AAP template·508checkpoint와5,760semantic-maskinterleaving control이맞았다. capture첫두tuple의202별도read/119unique relativeburst는조건부중복제거기회일뿐이다. 별도cache7,616B·tags/ports/packing/대기와실제physical/timing근거가없어측정speedup을주장하지않는다. 새로운native/MC/생산자재실행은0이다.

게시한15개gem5구성은모두synthetic INT8·오류삽입0인정상경로다. L1/2의체크/P0최종지연과L12P0는현재미완료다. outercontroller가종료된원래run은실제nativechild와stale RUNNINGmanifest를구분했다. 공개결과는원본복원SHA·현재/보존실행source·정답·첫explicitROI·nativecounter·최종DRAIN으로검증했다. 원래상세로그를삭제한사실과필요mapping요약·원래source사본도연결한다. priorPIM/PuD결과와실패를없애거나모집단으로합치지않는다.

GitHub등록PIM요청의EXP-20261108-02와localgem5continuation의기존내부ID접두사는서로다른namespace다. 원래manifest문자열은그대로보존하고전체slug/run경로로참조한다. 이번게시가다른PROPOSED감사·scheduler·추가sampling·자동retry승인을뜻하지않는다.
