# 확률 단위 검토의 원문 근거

검토일2026-11-05. 아래는 본문·공개 코드와 확인 한계를 함께 기록한 것이다. 원문 PDF/추출 전문/스크린샷은 재배포하지 않는다.

## 연산 bit 민감도

**Xue et al ApproxABFT**, arXiv2302.10469v5,2025-04-21, *Approximate Algorithm-Based Fault Tolerance for Neural Network Processing*.

- 원문 https://arxiv.org/html/2302.10469v5 와 https://arxiv.org/pdf/2302.10469 . §VI-A,물리PDF p6.
- BER는 flip bit 수/전체bit 수이며 실험 범위1e-10…1e-6. multiplication/addition 출력의 operation-wise PyTorch 주입으로 linear layer의 계산 과정을 평가한다. 특정 PIM hardware engine의 실측값이 아니다.
- 서론의 우주 환경 per-bit/day 수치는 이 per-operation sweep과 다른 단위이며 현재 LP6/HBM의 calibration으로 쓰지 않는다.

## 완성 GEMM 출력의 선택 bit

**Xie et al ReaLM**, DAC2025, https://arxiv.org/html/2503.24053v1 , §§III-B/IV/VI-A. PDFv2 https://arxiv.org/pdf/2503.24053v2 .

- INT8 입력과 INT32 GEMM 출력에 대한 주입이며 일부 실험은 bit30으로 고정한다. 전압–BER 분석은14nm SA 합성,0.9V nominal,500ps clock,PrimeTime/HSPICE로 수행했다. LP6/HBM silicon lane 확률이 아니다.
- 공식 저장소 https://github.com/PKU-SEC-Lab/ReaLM_DAC25 , 확인 commit `dc86f2a129b9cfb75b0891a185eb4436fddcd833`.
- [main script L143](https://github.com/PKU-SEC-Lab/ReaLM_DAC25/blob/dc86f2a129b9cfb75b0891a185eb4436fddcd833/ReaLM-DAC/src/main_Llama2_LAMBDADA_WikiText2.py#L143): `0,1e-8,1e-7,1e-6,1e-5,1e-4,1e-3,1e-2`; content blob `45c8313a77499bad699507c12a0a9204684da164`.
- [injector L140–159](https://github.com/PKU-SEC-Lab/ReaLM_DAC25/blob/dc86f2a129b9cfb75b0891a185eb4436fddcd833/ReaLM-DAC/src/smoothquant/error_inject.py#L140-L159): 완성된 F.linear 출력을 scale로 나누어 정수로 되돌린 뒤, 같은 shape의 Bernoulli mask로 선택한 원소의 bit30을 XOR하고 scale을 복원한다. blob `fa627c6e63818cf6cbd2617ad6dc1fa666bd4c2c`.
- 따라서 p는 선택된 bit/완성 출력 원소당 확률이다. 모든32bit 각각의 BER나 내부4096항 각각의 MAC 오류 확률과 다르다. 코드와 논문이 모순이라고 주장하지 않는다.

## 영구 MAC 결함 밀도

**Zhang et al**, VTS2018, *Analyzing and Mitigating the Impact of Permanent Faults on a Systolic Array Based Neural Network Accelerator*. 원문 https://arxiv.org/pdf/1802.04657 .

- §4는 gate-level datapath 내부 stuck-at 고정 주입, §6.1은 위치를 균일하게 바꾼10회 반복, §6.2/Fig4는256×256 MAC의 faulty MAC 비율을 최대50%까지 비교한다.
- 이 값은 공간적인 결함 밀도다. 4/65536≈0.0061%가 매 연산 실패확률이라는 해석은 틀리다.

**STAR-PIM**, IEEE TCSI73(3),1990–2003,2026, DOI10.1109/TCSI.2025.3615631. 공개 기관 자료 https://yonsei.elsevierpure.com/en/publications/star-pim-self-test-and-repair-structure-for-processing-in-memory-/ .

- arithmetic unit 영구 고장의 진단·bypass·weight swapping을 다룬다. 공개 초록의 fault rate1%/3%는 본문 미확보로 정확한 분모·grid를 확정하지 않는다. 해당 수치와 test coverage를 per-MAC BER로 가져오지 않는다.

## 저장 cell와 VRT

**Jung, Lee and Erez**, *ECC Enabled Reliable and Performant Processing-in-Memory*, ISCA2026, DOI10.1109/ISCA66397.2026.00025.

- 제공 원문 `04-ECC_Enabled_Reliable_and_Performant_Processing-in-Memory.pdf`의§V-B,p8(인쇄138),Fig9/10,p9(인쇄139),TableII,p8을 직접 확인했다. 기관 서지 https://cris.technion.ac.il/en/publications/ecc-enabled-reliable-and-performant-processing-in-memory/ . 공개 초록만으로 아래 상세 수치를 확인했다는 뜻은 아니다.
- X≈1.4e-8은 **per stored bit/per refresh window**의 VRT retention 확률이다. ODECC의10^-6 개선비를 독립 binomial 모델로 역산한 평가 lower bound이며 raw 실측값이 아니다.
- Fig9/10 sweep은1e-8,1e-7,1e-6,1e-5. 단기에는 위치가1시간 미만 동안 stationary라 두고 N개bit 위치에 주입한다. 장기 component FIT 모델은 별도다.
- 일반적인 data-pattern/VRT 시간 의존성은 **Liu et al ISCA2013** 저자 원문 https://www.pdl.cmu.edu/PDL-FTP/NVM/dram-retention_isca13.pdf 를 참고한다. 과거 DDR3 측정을 현재 LP6/HBM 확률로 전이하지 않는다.

## PuD MAJ 오류

**Tokuda et al PuDGhost**, ISCA2026, https://arxiv.org/pdf/2606.19119 ,§10.1,PDF pp11–12,Fig20.

- Stage1의8192 random MAJ3 입력에서 오류0인 column만 통과시킨 뒤 Stage2에서128개 추가입력으로 평가한다. BER는 통과column에서의 Stage2 MAJ3 결과 bit 오류 비율이다. Base 평균9.2e-5가 본문에 있다.
- 기존 프로젝트의 CS-1 1.7e-6은 graph-IID proxy 표기를 유지한다. 본문에서 이 exact 숫자를 새 실측값으로 확인한 것은 아니다. 2.6e-6도 기존 sensitivity로 구분한다.
- 비참여 row·동시 column의 데이터 간섭을 다루므로 독립 radiation soft 발생률과 동일하지 않다.

## 조건부 fault injection의 선례

**SASSIFI**, NVIDIA, ISPASS2017, 공식 원문 https://research.nvidia.com/sites/default/files/pubs/2017-04_SASSIFI%3A-An-Architecture-level/2017-ISPASS-SASSIFI.pdf .

한 application 실행에 오류 하나를 넣고 instruction 출력 등에서 전파·SDC를 평가하는 조건부 방법을 설명한다. 이러한 coverage 결과만으로 실제 hardware 오류 발생률을 얻는 것은 아니다.

**V-ABFT**, https://arxiv.org/html/2602.08043v1 ,§6.1 및 제공03-v-ABFT.pdf p6. 선택한 BF16 bit의 single flip를 주입해 DR/FPR를 평가한다. e_max≈1e-6/1e-3은 검증 precision/rounding bound이므로 fault probability로 사용하지 않는다.
