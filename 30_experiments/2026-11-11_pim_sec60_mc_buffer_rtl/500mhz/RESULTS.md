# MC SEC60 — 500MHz 재합성 (2026-11-11)

**500MHz / 2ns 목표의 nominal setup STA PASS.** 여유는 **+0.000540ns = +0.54ps**로 매우 작다.
같은 RTL·UMC28 SSGWC 0.9V/125°C·IO 조건에서 clock target만 5ns→2ns로 바꾸어
`compile -map_effort high`를 다시 수행했다. RTL/라이브러리 SHA가 모두 같다.

| 항목 | 200MHz 기준 | 500MHz 재합성 |
|---|---:|---:|
| 목표 주기 | 5ns | 2ns |
| 셀 면적 (library units) | 20809.487823 | 20977.991825 |
| NAND2 환산 | 41288.666 GE | 41623.000 GE |
| Leaf cells | 11038 | 11158 |
| Sequential cells | 2093 | 2093 |
| Worst reported setup slack | +1.985234ns | +0.000540ns |
| Setup 위반 경로 | 0 | 0 |

면적은 **0.8097% 증가**했다. 같은 RTL을 2ns 목표로 재최적화한 결과이며,
이전 5ns 매핑을 고정해서 추정했던 3.014766ns와는 다른 게이트 연결이다.
새 임계 경로는 `req_data[608]`에서 `syndrome/leaf1_reg_4__40_`까지다.
입력 외부 지연0.1ns를 포함한 도착시간1.976287ns, setup0.023173ns,
요구 도착시간1.976827ns이므로 slack은0.000540ns다.

2ns 조건의 사이클 환산은 정상 판정3cycle=**6ns**, 무stall 정상 II4cycle=**8ns**,
빠른 MC 후보 응답에서 단일 DATA 정정9..17cycle=**18..34ns**다.
요청 수락→응답 valid 기준이며 최초 버퍼 접근·그룹 수집·최종 payload 전송은
제외한다. 후보 read 대기는 판정 지연을, 최종 rsp_ready 대기는 retirement를 늘린다.
사이클 수는 같은 RTL의 기존 검증값이며 새2ns mapping의 기능/gate simulation을
추가 수행한 결과는 아니다.

## 검증과 해석

- 실제 새 합성/STA 종료0, source/library 동일, source drift0, DC error0.
- 새 DDC를 별도 DC 세션에서 재열고 clock period가2ns임을 확인했다.
  면적과 full-precision setup slack이 원래 보고서와 정확히 같다.
- ideal clock, uncertainty0, ZeroWLM, 배치배선/기생 미반영이다. **0.54ps 여유를
  실제 배치배선 이후의500MHz 동작 보장으로 해석하지 않는다.**
- max_area0 목표 표시와 ideal N13 min-capacitance 위반1건은 이전과 동일하게 남는다.
  reset recovery/removal·전체 PVT signoff는 수행하지 않았다.
- DATA 입출력 버퍼를 추가하지 않았다. 면적은 MC 버퍼/포트/출력 비용을 제외한
  신드롬 계산+위치 탐색+정정+제어 core다.

## 재현과 원본

```bash
cd /home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN
./run.synthesis --period 2
```

기본 `config.tcl`은5ns로 유지하고 이번 실행에서만 override했다.
원본 결과: `/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN/OUTPUT/20261111T090442Z_full_a8Lug9`.
[면적](evidence/sec60_mc_top.area.rpt), [STA](evidence/sec60_mc_top.timing.rpt),
[실제 metrics](evidence/metrics_500mhz.json), [출처/비교](comparison.json).
이 후속 결과는 로컬 보존이며 GitHub 신규 게시를 수행하지 않았다.
