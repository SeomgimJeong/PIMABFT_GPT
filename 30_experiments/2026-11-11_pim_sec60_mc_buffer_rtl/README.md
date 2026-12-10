# PIM SEC60 — memory-controller read-buffer RTL

**EXP-20261111-02 — DONE_FUNCTIONAL_AND_REFERENCE_PPA.** 독립 RTL 및 실제 UMC
mapped graph 각 4,890건, 폭 구간 증명, 두 합성 비교, DDC 재로딩·수동 설치 보존을
완료했다. [기계 판독 요약](SUMMARY.json), [증거 SHA256](EVIDENCE_MANIFEST.json).

사용자 요청(2026-11-11): 기존 MC read buffer에 완성 그룹이 있는 경우를 위한
별도 단순 RTL을 작성하고, 기존 SEC60 수동 UMC flow를 새 이름으로 복사해 연결하고,
검증 후 GitHub에 게시한다.

유지 소스와 재현 방법: [pim_sec60_mc_buffer_rtl](../../source_code/PIM/pim_sec60_mc_buffer_rtl/README.md).
실제 결과와 범위: [RESULTS](../../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md).

```bash
./run.sh verify
./run.sh install
./run.sh dc-check
./run.sh synth
```

실제 데이터/버퍼는 MC 소유이며 decoder가 raw 그룹을 복제하지 않는다. 단일
outstanding, 병렬 full-group checker, 기존 공유 exact corrector와 candidate read,
status/patch 응답만 구현한다. read 도착 중 누산하는 streaming controller나
여러 오류 대기열은 이 버전의 범위가 아니다. 기존 설계와 완료 결과는 보존한다.
