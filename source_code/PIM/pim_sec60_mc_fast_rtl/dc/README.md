# Native DC + pre-layout STA

```bash
./run.synthesis --check
./run.synthesis --period 2 --optimize-period 1.8
less LATEST_COMPLETED/metrics.json
less LATEST_COMPLETED/sec60_fast_top.area.rpt
less LATEST_COMPLETED/sec60_fast_top.timing.rpt
./run.open
```

기본 variant는 `../SELECTED_VARIANT`의 short38이다. `--variant serial` 등으로
동일 인터페이스의 비교안을 고른다. 기본 clock은2ns다. `--optimize-period 1.8`은
셀 최적화 때만1.8ns를 사용하며 이후 실제2ns clock으로 보고서와 DDC를 저장한다.
옵션이 없으면 분석 주기와 최적화 주기가 같다.

UMC28 35HSL LVT SSGWC0.9V/125°C, DC V-2023.12-SP5,
input/output delay0.1ns, input transition0.02ns, load2fF, ideal clock,
setup uncertainty0, ZeroWLM, `compile -map_effort high`다.
NAND2 환산은 같은 라이브러리 `STQ_ND2_1`의 실제 면적0.504를 사용한다.

`config.tcl`은 이 작업 폴더의 설정이다. 매 실행마다 새 `OUTPUT` 폴더에 설정·스크립트·
소스와 라이브러리 SHA·명령·상태·실제 리포트를 남긴다. 소스 복사·기간 제한·자동 재시작은 없다.
각 합성은 기본4cores이며 최대63이면서 논리 CPU 하나를 남기도록 검사한다.

setup STA 결과는 배치배선 전 nominal 결과다. 추출 기생·clock tree·전체 PVT·
recovery/removal·PrimeTime signoff·SDF 시뮬레이션은 포함하지 않는다.
`set_max_area 0`는 면적 최소화 목표이며 달성 가능한 물리 제한이 아니다.
