# MC read-buffer 기반 PIM SEC60 디코더

MC에 한 그룹이 모두 준비돼 있다는 사용자 전제에 맞춘 별도 RTL이다.
**MC의 기존 원본 DATA를 참조하고, 디코더 안에 그룹 payload를 다시 저장하지 않는다.**
검사 결과와 필요 시 한 워드의 정정 위치·값만 반환한다.

## 구조

RTL은 세 모듈이다. AXI/DMA/재시도/다중 그룹 큐를 새로 만들지 않고 한 그룹씩
처리하는 ready/valid 제어를 사용한다.

| 파일 | 역할 |
|---|---|
| `rtl/sec60_mc_top.sv` | 한 그룹 요청, 정상 판정, 공유 정정기, 응답 handshake |
| `rtl/sec60_mc_syndrome.sv` | 병렬 가중합과 균형 합산, 3개 산술 register level |
| `rtl/sec60_mc_corrector.sv` | 검증된 max-8 기울기 탐색·정확 시프트 정정기 재사용 |

기존 `pim_sec60_max8_rtl_v2`와 `Decoder_design/STEP2/SEC60`는 유지한다.
계수와 corrector의 출처·변경 범위는 `ORIGIN.json`에 기록했다. 기존 corrector는
module 이름만 바꾸고 `SHIFT_ERROR=1`로 인스턴스화한다.

```text
MC가 보관한 DATA60 + CHECK4 ─→ 3단 병렬 신드롬 계산 ─→ 정상/오류 판정
                                                └→ 공유 정정기
MC 원본 버퍼 ──후보 워드 응답───────────────────────────┘
                    결과: group ID, 상태, syndrome, 정정 위치/값
```

정상 요청은 수락 후 응답 valid까지 3사이클, 응답 handshake에서 다음
요청을 받는 정상 처리 간격 4사이클로 검증됐다. **실제 검증/합성 결과는 `RESULTS.md`를
확인한다.** 오류 처리 중에는 다음 그룹을 받지 않는 단순한 구성이다.

## MC와의 인터페이스 계약

* `req_valid && req_ready`: MC가 완성된 그룹을 한 번 전달한다.
* `req_data[32*i+:32]`: 논리 DATA `i`의 signed INT32, `i=0..59`.
  앵커 `k`의 두 위치는 `2*k`의 `(a,+b)`, `2*k+1`의 `(a,-b)`다.
  물리 뱅크 순서가 다른 경우 MC가 이 논리 순서로 제공한다.
  Tail도 60개 DATA를 검사하므로 padding과 실제 유효 DATA 개수 관리는 MC가 맡는다.
* `req_checks`: 낮은 비트부터 `C0_lo,C0_hi,C1_lo,C1_hi`, 각 signed INT32.
  정확한 CHECK는 `signed(lo)+(signed(hi)<<8)`로 복원한다.
* MC는 수락 edge에 2,048비트를 동시에 제공할 수 있어야 한다. 데이터가 SRAM에
  저장돼 있다는 사실만으로 이 포트 폭이 확보되는 것은 아니다. 좁은 버퍼 포트의
  gather/reorder 및 그 지연·면적은 이 core 밖 MC 통합 비용이다.
  첫 가중합 register는 수락 edge에 값을 캡처한다. 따라서 수락 이전 버퍼 접근·
  데이터 제시 시간은 3사이클 레이턴시에 포함되지 않으며, 입력→첫 register의
  조합 경로 자체는 DC의 input-delay 제약으로 분석한다.
* 요청 수락 후 외부 입력 버스는 다음 값으로 바뀌어도 된다. MC는 수락한 그룹의
  원본을 **`rsp_valid && rsp_ready`까지 변경하지 않고 보관**한다.
* 오류 위치 후보가 있으면 `raw_req_valid && raw_req_ready`로 group ID와 논리
  DATA index를 요청한다. MC는 해당 signed32 워드를 `raw_rsp_valid/raw_rsp_ready`로
  응답한다. 한 번에 후보 read 하나만 처리한다. 응답 지연은 가변이어도 된다.
* 최종 응답은 `rsp_valid`가 올라온 뒤 `rsp_ready`까지 안정적으로 유지한다.
  MC가 patch를 적용하고 payload를 방출하는 것은 외부 계약이다. 검사가 끝나기
  전에 미검증 DATA를 소비자에게 방출하지 않는다.
* reset은 진행 중 요청·후보 read를 취소한다. MC도 해당 read 응답을 폐기해야 한다.
  reset 이전 응답을 새 요청에 재사용하는 epoch/tag 큐는 추가하지 않았다.

| 상태 | 의미 |
|---|---|
| `0 PASS` | 두 syndrome 모두 0; raw DATA 사용 |
| `1 CHECK_CANDIDATE` | 한 syndrome만 0; 단일 CHECK 오류 후보, DATA patch 없음 |
| `2 CORRECTED` | 정확한 방향/나눗셈/signed32 범위를 통과한 DATA patch |
| `3 DUE` | 후보 없음·비정수·정정 범위 초과; DATA patch 없음 |

보장 범위는 정상 CHECK 기준 단일 DATA 심볼 오류와 기존 max-8 SEC 모델이다.
다중 오류는 DUE뿐 아니라 코드 방향 alias/오정정이 가능하며 DEC/SECDED 보장이 아니다.
이 실험은 read-buffer·제어·ID·후보 read·정정 이후 전달 경로가 정상이라는 가정이다.
수락 이후 MC 버퍼 변경, 주소/태그 오류, post-check 이동 오류의 보호를 입증하지 않는다.

## 재현

```bash
cd source_code/PIM/pim_sec60_mc_buffer_rtl
./run.sh widths
./run.sh verify
./run.sh dc-check
./run.sh synth
```

기본 기능 검증은 날짜가 붙은 새 `30_experiments/2026-11-11_pim_sec60_mc_buffer_rtl/runs/`
아래에 저장된다. `run.sh synth`의 결과는 소스 폴더의 `dc/OUTPUT/`, 아래 수동
작업 폴더에서 실행한 결과는 해당 폴더의 `SYN/OUTPUT/`에 각각 저장된다.

Icarus Verilog와 Python3.10 이상이 기능 검증에 필요하다. 합성은 라이선스가 설정된
Synopsys Design Compiler와 사용자가 지정한 UMC `.db`를 참조한다.
proprietary 셀 라이브러리는 복제하거나 GitHub에 넣지 않는다.

실제 합성 회로의 기능/사이클도 비교하려면 같은 RTL fixture와 local UMC Verilog
모델을 사용한다. 아래 결과 경로는 기존 결과가 없는 새 이름으로 지정한다.

```bash
./run.sh verify --output runs/my_rtl
./run.sh synth
./run.sh gate --dc-run dc/LATEST_COMPLETED --rtl-run runs/my_rtl --output runs/my_gate
```

Gate 검증은 실제 vendor reset/set cell 모델을 먼저 확인하고, 두 stall mode의
전체 cycle CSV를 RTL과 byte 단위로 비교한다. 셀 지연은 0으로 지정하는 기능
검증이며, SDF 타이밍 시뮬레이션이 아니다. vendor 모델은 서버 파일을 참조한다.

기존 SEC60 작업 폴더를 기반으로 별도 수동 실험 폴더를 설치한다.

```bash
./run.sh install
cd /home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN
./run.synthesis
./run.open
```

`SYN/config.tcl`에서 클록·IO·부하를 조정한다. 기본 UMC SSGWC·0.9V·125°C,
5ns, ideal clock, uncertainty0, IO delay0.1ns, transition0.02ns, load2fF다.
실제 라이브러리 단위를 읽어 부하를 환산한다. `run.synthesis`는 DC의 합성과
내부 STA 보고서 생성을 수행하며, 배치배선·기생 추출·PrimeTime signoff는 포함하지 않는다.
NAND2 환산 기준은 동일 UMC 라이브러리의 `STQ_ND2_1` 셀이다.

원본 DATA snapshot·슬롯·출력 serializer가 빠진 **추가 decoder core 면적**이므로,
기존 전체 SEC60 top의 89.58kGE와 동일한 시스템 경계의 개선율로 비교하지 않는다.
MC 버퍼/접근 포트/패치/추가 점유 비용은 별도로 포함해야 한다. 수락→판정 지연은
그룹의 최초 read 수신 시간과 최종 payload 출력 시간을 제외한다. 정정 경로에서는
후보 read request/response 대기가 판정 지연에 포함되며, MC 응답이 느리면 증가한다.

실행별 출력·바이너리·대형 vector/netlist/DDC/SDF는 서버에 두고, Git에는 RTL·실행
스크립트·compact 검증/면적/타이밍 보고서만 보관한다. 시간 제한과 자동 재실행은 없다.
