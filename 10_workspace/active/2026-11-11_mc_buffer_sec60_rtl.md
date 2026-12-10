# MC read-buffer 기반 SEC60 RTL — 사용자 승인 구현·게시

사용자가 MC에 완성 그룹이 준비된 경우의 새 단순 RTL, 기존 SEC60 수동 UMC flow의
별도 사본, 검증 후 GitHub 게시를 요청했다. 이번 작업에 대한 게시 승인이며
이후 작업의 상시 게시나 새 야간 실험 실행 승인을 뜻하지 않는다.

[구조·인터페이스·재현](../../source_code/PIM/pim_sec60_mc_buffer_rtl/README.md),
[결과와 범위](../../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md),
[EXP-20261111-02 compact evidence](../../30_experiments/2026-11-11_pim_sec60_mc_buffer_rtl/README.md).

구현은 DATA60/CHECK4 full-group 입력, 3개 산술 register level, 한 outstanding,
외부 후보 워드 read, 공유 exact SEC 정정기, status/patch 응답의 세 RTL 모듈이다.
MC가 기존 원본을 응답 handshake까지 보관하며, 디코더에 payload 사본·출력
serializer·AXI·재시도·대기 그룹 큐를 만들지 않았다. 실제 MC 버퍼 포트/gather/
patch/출력 및 추가 점유 비용은 별도이고 2,048bit 입력 접근은 통합 전제다.

UMC28 SSGWC 0.9V/125°C, 5ns, 같은 IO 제약에서 최종 **41.2887kGE**, setup
slack **+1.985234ns**다. 산술 enable MUX만 제거한 같은 MC-core 대조에서 면적
7.7966%를 줄였고 latency/II는 같다. 정상 수락→응답 valid는3cycle/15ns,
무stall 정상 II4/20ns, 단일 DATA 정정9..17cycle/45..85ns다. 정정 값은 즉시
valid를 제공하고 ready까지 유지하는 MC 후보 응답 모델의 값이며 후보 대기는
추가된다. 최종 rsp_ready 대기는 retirement와 다음 수락을 지연시킨다.

독립 정수/Fraction oracle과 실제 최종 UMC netlist/vendor functional 모델에서
각4,890 fixture, 연속 정상128그룹과 reset 취소12상황을 통과했다. 두 mode의
전체 cycle CSV가 byte 단위로 같다. 60위치 단일 DATA 오류480종은 각각 두 mode에서
원본을 복구했다. 다중 오류 alias는 보장 범위 밖으로 명시했다.

수동 폴더는 `/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER`다.
기존 SEC60 skeleton을 복사하되 기존 OUTPUT은 제외하고, 새 canonical RTL에
연결했다. 설정/결과 보존과 DDC 별도 재로딩을 확인했다. 실제 library/model/
netlist/DDC/raw fixture는 서버 보존, 소스와 compact 결과만 게시 대상이다.

MC buffer/control/ID와 이후 이동·patch가 정상이라는 계약의 SEC prototype이다.
실제 MC 통합, post-check 이동 오류 보호, 배치배선/기생 추출 및 signoff는 OPEN이다.
max_area0 목표 표시와 ideal N13 min-capacitance 위반1건을 setup 통과와 구분한다.
