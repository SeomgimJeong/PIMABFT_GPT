# Request registration validation — 2026-10-27

실험 요청 등록 전에 실행한 경량 검사:

- `python3 tools/selfcheck.py`: **337 numerical/contract checks PASS**.
- n10000, p0/1e-6/1e-4/1에서 t4 CDF/SF와 f0..10 질량 일치 smoke PASS.
- 계획 JSON3개와 trial schema JSON parsing PASS.
- 신규 queue ID02/03/04 중복 없음, 필수 t=[1,2,3,4]와 r=[2,4,6,8], PIM simulator 보류·native timing 제외 contract 확인 PASS.
- 이 실험 폴더 문서의 상대 링크 대상 확인 PASS.
- throughput/C2M adaptation와 BER/QEC 명세를 별도 검토해 parity lifecycle·정수 폭·고정N/동적 path·tail/CI 경계를 보완.

이 검사는 확률 도구·계획 파일의 검사다. **native simulator build, GEMV/decoder 구현, SEC–QEC 실제 coverage, PuM throughput, PIM BER campaign은 아직 실행하지 않았다.** QUEUE의 APPROVED는 VSC에 보낸 요청 상태이며 DONE을 뜻하지 않는다.
