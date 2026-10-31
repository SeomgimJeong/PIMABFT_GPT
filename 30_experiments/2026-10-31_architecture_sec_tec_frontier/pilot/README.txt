Bounded actual 4K^2 SEC discovery probe — 2026-10-31 KST

Architecture: all signed full Wx products and balanced-tree reduction inside each fresh L-term block execute in faultable PuD. Corrected block data then merge in healthy external integer logic. This external merge is part of the declared architecture and must not be described as all-PuD final reduction.
Code: integer systematic SEC with r=2 checks. First row all1; second row uses distinct nonzero signed slopes -g/2,...,-1,1,...,g/2. Data and checks are independently faultable. Actual exact syndrome decoder; on DUE, original raw received values remain. No range guard, clipping, retry or gold-assisted correction.
Producer: reused original Engine sampled IID MAJ flips and literal three-MAJ fulladder. Optimized signed product uses29b+21 active MAJ sites for source widthb. Each tree level adds one signed bit. Sources,COPY,NOT,capture,external arithmetic/corrector healthy.
Input: fresh uniform signed INT8 W/x pertrial; paired W/x and semantic data fault streams across configs/rates. Four trials per noisy cell, not a 99% certification.
Rates: p1e-6 sensitivity; p9.2e-5 Base-IID transfer. p1.7e-6/p2.6e-6 are graph-based GEMV-IID proxies passed from primary literature review, NOT physically reproduced CS1/CS2 conditions.

Key results (success counts <=1% / <=2% / <=3%; all of4):
p=1e-06,g16,L16: M0 0/0/0, maxE2=7.30006%; SEC 1/4/4, maxE2=1.71028%
p=9.2e-05,g16,L16: M0 0/0/0, maxE2=65.4281%; SEC 0/0/0, maxE2=65.419%
p=1e-06,g4,L1: M0 0/4/4, maxE2=1.55045%; SEC 4/4/4, maxE2=0.0449141%
p=9.2e-05,g4,L1: M0 0/0/0, maxE2=14.2177%; SEC 0/0/0, maxE2=5.10355%
p=1e-06,g8,L4: M0 0/0/1, maxE2=3.54146%; SEC 4/4/4, maxE2=0.682833%
p=1.7e-06,g8,L4: M0 0/0/0, maxE2=4.64329%; SEC 4/4/4, maxE2=0.652276%
p=2.6e-06,g8,L4: M0 0/0/0, maxE2=5.46231%; SEC 4/4/4, maxE2=0.988202%
p=9.2e-05,g8,L4: M0 0/0/0, maxE2=32.0768%; SEC 0/0/0, maxE2=26.1653%

Validation: 204 exact supported singletonerrorcontrols, all213 2-column parity-check minors, 65,536 clean signedINT8 products and one explicit finalsum signfault;3smallp0 GEMVs. Independent saved-vector audit32noisy+3p0;4hashverified4096^2 inputfixtures evaluated by NumPy integer GEMV. All PASS.
M0 is a genuine natural-width no-check companion whose data producer graph is identically reused: checker computations do not alter data semantic fault streams. Its MAJ count excludes checker operations. M0/P0 are paired outputs, not independent trials. Checksum generation and external service are not timed.
Noisy runs completed at8profiles×4=32 attempts;3p0 controls. Observed4/4 cannot certify99% success. Wrong-accepted labels retain codeword errors even when final numericalqualitypasses.

Reproduce: python3 run.py; python3 run_extra.py base; python3 run_extra.py gemv_graph_proxy; python3 audit.py. Requires g++, Python3, NumPy. engine_validation.json was produced by compiling/running validate_engine.cpp.
Root directory source is separate from the existing repository; no GitHub changes were made by this subtask. Parent owns final publication.
