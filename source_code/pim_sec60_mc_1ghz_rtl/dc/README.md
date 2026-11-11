# UMC28 native synthesis + setup STA

```bash
./run.synthesis --check
./run.synthesis
less LATEST_COMPLETED/metrics.json
less LATEST_COMPLETED/sec60_1g_top.area.rpt
less LATEST_COMPLETED/sec60_1g_top.timing.rpt
./run.open
```

기본 `native-flat`, 분석1ns, 최적화0.9ns다. `--period`와 `--optimize-period`로
각각 바꾼다. 더 짧은 주기로 최적화한 뒤 실제 분석 주기로 clock을 다시 설정하고
보고서·DDC를 저장한다. 단순 slack 환산이 아니다.

UMC28 35HSL LVT SSGWC0.9V/125°C, DC V-2023.12-SP5,
IO delay0.1ns, transition0.02ns, load2fF, ideal clock, uncertainty0,
ZeroWLM, `compile -map_effort high`. NAND2 기준은 `STQ_ND2_1`, 면적0.504다.

매 실행은 새 `OUTPUT` 디렉터리를 사용한다. RTL·라이브러리·실행 스크립트 SHA와
실제 설정을 보존한다. `LATEST_*`는 동시 실행에서도 atomic하게 갱신한다.
기본4cores, 최대63이면서 CPU 하나를 남긴다. 실행 시간 제한은 없다.

`set_max_area 0`는 최소화 목표다. ideal net min-capacitance와 이 목표의 표시가
남아 있으므로 `all_viol.rpt`도 확인한다. setup 이외의 물리 signoff는 수행하지 않았다.
