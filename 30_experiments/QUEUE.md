# Experiment Queue

## EXP-20261110-03 — PIM 60+4 max-8 on-die SEC RTL과 fetch sweep

**USER_REQUESTED / NOT_STARTED.** [VS Code Codex 구현 지시](2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md). 실제 RTL·독립 정수 대조·합성을 수행해 LOCAL4/LOCAL2 및 공유 경로의 전체 면적, 정상·오류 지연, 지속 II를 비교한다. 산술·매핑·판정·성공 기준과 결과 경로는 지시문을 따른다.

## EXP-20261110-02 — PIM 60+2 SEC의 네 오류원 동시 sweep

**USER_APPROVED / DONE / 독립 감사 PASS — 2026-11-10 16:22KST.** [명세](2026-11-10_pim_sec60_mixed_fault_sweep/README.md) · [재현·가중 추정량](2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md) · [완료3024행](2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md). H0, 실제 OPT/24-prompt split, 60 DATA+CHECK당2전용lane, W/mul/ACC/readout144조합×L7=1008조건이다. 2000독립root/160000조건부node/3360000수치leaf를63worker로 수행하고 모든 raw 수치·BER·가중치·root moment·분모·SHA 감사를 통과했다. 원격 read EPERM으로 중단한 첫940완료root는 보존하며 새 통계에 합치지 않는다. 원본 SHA 공용 로컬 cache/63동시읽기/1680leaf재현 후 새 run을 완료했다. 자동 재개/재시도·scheduler·GitHub 게시는 없다. config의 NOT_STARTED는 원래 요청 상태다.

## EXP-20261110-01 — PuM DEC g4 L1·L2의 MAJ·AAP·MOV·W 저장 오류

**CANCELLED_BY_USER — 2026-11-10 15:39KST.** 사용자 지시로 실행 중인 mixed campaign과 one-shot 후속 관리자를 종료했다. 완료4512회/564chunk와63중단chunk 증거를 보존했다. g8는 이미60000회 DONE으로 유지했다. 현재 PuM 실행0개이며 자동 재개/재시도는 없다. [중단 기록](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/execution_artifacts/USER_CANCELLATION_20261110.json). 아래 QUEUED/WAITING은 이전 기록이다.

**USER_APPROVED / QUEUED_AFTER_G8 — 2026-11-10 01:02KST.** [실험 명세](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) · [고정 설정](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) · [구현·검증·재현·모델 범위](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md). 실제 OPT INT8 W/x 10쌍, DEC g4, L=1·2, 무재시도. 최초 W 저장 1e−9, MAJ3 1.7e−6, AAP·LC/GB-MOV 목적지 각1e−10, 혼합40000조건이다. 독립 literal 전파·기존 MAJ parity/decoder/DAG·보고서·one-shot 제어 PASS 후 대기 PID3790325/start1999460451을 띄웠다. `WAITING_G8`이며, g8의 pidfd 종료 알림과 60000회 DONE/최종 감사/source SHA 확인 후 실제 입력·대조60개 gate를 거쳐 본 배정한다. 아직 후속 본 표본은 시작하지 않았다.

source30개 동결, worker최대63/CPU1개 예약/기존gem5 CPU0·1 보존 시61개, 시간·RAM 상한 없음/디스크 guard다. 완료 후 CSV·DUE 포함/조건부 L2/NMSE·paired MAJ-only/L 비교·노출을 자동 생성한다. 실패 시 원인 보존·중단하며 자동 재시도·재개·정기 스케줄·git 게시는 없다. `./run.sh queue-status`로 확인하며 대화는 종료해도 된다. 원래 config의 NOT_STARTED는 요청 당시 기록이다.


---

#### 2026-11-10 synthesis refinement — EXP-20261110-01 SMALL occurrence/consumer gate

- **Supplement status:** PROPOSED. This is one proposed SMALL-validation refinement of the existing unique parent EXP-20261110-01, not a new experiment ID, approval, implementation choice or full-MC launch. Parent USER_REQUESTED_VSC_HANDOFF / NOT_STARTED and all existing config/source/status records remain unchanged.
- **Gate key:** EXP-20261110-01:SMALL:occurrence_consumer_v1.
- **Priority:** HIGH — identify whether one eligible copy event reaches multiple DEC roles and measure its post-decoder consequence before interpreting the planned mixed experiment.
- **Decision question:** Are runtime copy destinations private or shared at each checkpoint, and do their literal state/decoder effects justify keeping local DEC alone or considering a separately priced clean-input guard/root monitor?
- **Related:** [Nov10 synthesis](../10_workspace/nightly/2026-11-10_04_summary_mixed_copy_containment_and_clean_input_guards.md), [parent README](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [fixed config](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json).
- **Executor/dependencies:** user's VS Code Codex on Linux after daytime review/approval of this supplement, using the parent SMALL validation, pinned input manifest, compact K/decoder, AP/AAP functional reference and movement mapping named by the parent README. Record actual source/config/build/input/seed hashes and semantic event binding. Do not assume these source bodies or actual sites were audited tonight. Small functional gate scripts/helpers may be created with recorded source/build bindings; no production optimization is authorized. No new probability sweep, full actual-input MC, native/gem5/RTL/synthesis job or simulator build, live polling, active-run mutation, source-tree scan or scheduler action is requested by this supplement.
- **Scope:** deterministic functional gate and abstract comparator fixtures only. Do not implement/adopt an operand guard, erasure decoder or root witness in the production baseline, change trust domains, or relabel ordinary faultable MOV as healthy. Preserve prior completed MAJ-only results, EXP-20261109-01_capture_snapshot_progress and unrelated PIM/gem5/PuM work by full slug/run namespace.

**Exact parent configuration.** Actual fixed OPT decode10pair, M=N4096 signed INT8; DEC g4,t2/r4,L1/L2, K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4], exact T0. DATA8/CHECK10,11,11,11, products16/18,19,19,19 and actual growing signed raw/candidate/committed widths; nominal clean root DATA28/CHECK30,31,31,31. Preserve real field fit and full40bit transport; do not silently clamp corrupted state to a nominal clean bound. MAT16,512columns/MAT,128terms/MAT,256terms/tile, DATA/CHECK partition, all upper/root checks, Q16/whole-cohort parent/feedback rules stay fixed.

Healthy clean W0/x0 define gold and precomputed R0=KW0 BEFORE W overlay. W_INIT p1e-9/stored INT8 bit over134217728sites, once/trial with all flips retained for the trial. MAJ3 p1.7e-6/logical result bit, one corrupted result coherently written to its destructive recipients. AAP,LC_MOV,GB_MOV each p1e-10/effective eligible destination-bit write, current source read then destination XOR. Destination state must reach the actual following consumers; no implicit refresh from gold or automatic clearing by an ordinary read. Resolve and record the README's “next read or overwrite” wording with the literal reference's read/write semantics and a two-read-before-overwrite control; do not hide a destructive-read restoration or invent reset behavior.

Initial x/R storage, external corrector, capture and atomic feedback are healthy. Runtime x/R copies and AAP-lowered constants/scratch are eligible by purpose; independent INIT/NOT faults, permanent lane, retention/read-disturb, address/control/cache upset channels are not added. Compound MAJ+copy counts MAJ once and only actual subsequent copy writes as AAP; MOV's ACT/RD/WR/PRE are not four independent injections. Healthy capture/feedback sharing an opcode must remain excluded by phase/purpose.

**Trials/seed requirements.** This supplement generates0new Monte Carlo draws and0statistical trials. Use exact fixed destination flips with all other masks0, and deterministic scalar/finite-field controls. Parent main namespace remains legacy MAJ `real_decode_dec_g4_main_20261105_v1`, new streams `real_decode_dec_g4_mixed_fault_20261110_v1`/W_INIT,AAP,LC_MOV,GB_MOV. The planned main denominator remains20000fixture/rep base draws shared over2L→40000mixed fixture-L evaluations, M0/M1/P0 paired only on verified common sites. An optional40000new-engine MAJ-only reference uses the same base draws and is not extra independent evidence. No parent statistical work is executed by this proposed SMALL supplement.

**A. One bounded occurrence→version→consumer ledger.** Use first tile, outputs0..15,terms0..255 and L1/L2; keep actual source/destination bit planes, masks, widths and address types. A symbolic address is not a physical address. For each relevant event record operation/channel,phase/purpose,source version,destination MAT/row/column/bit/write generation,destructive fanout,subsequent read versions until overwrite/authorized repair,checkpoint node/group/global interval and transitive DATA/CHECK role mask.

Include W overlay, private DATA/CHECK copies, possible shared x/R, partial sum/carry/constants/scratch and explicit healthy capture/feedback exclusions. Record unknown mapping or consumer coverage as UNBOUND; immediate MAT labels do not prove transitive isolation. Numeric Q is actual nonzero wrong symbols at a particular group/checkpoint, distinct from structural may-depend roles and total affected nodes.

Bind at most one lexicographically first eligible event per channel/site class/L to a deterministic destination-bit flip where the frozen SMALL fixture exercises that bit. Record unavailable classes rather than inventing a shared site. Required site classes: private DATA,private CHECK,shared-x candidate,shared-R candidate,partial-sum/carry,constant/scratch. For x-copy kernel controls, use an actual numeric x bit0 carrying1 if such a site exists. Otherwise retain only the labelled abstract consumer-topology control.

Compare source/destination before copy, post-copy-fault destination, first and second consumer before overwrite, explicit overwrite and feedback/parent use. Never substitute pristine source/gold for already dirty runtime state. Collect raw error/Q_DATA/Q_CHECK/syndrome, selected candidate/fit/status, full published tuple and DATA residual, then the small root after continuation. Classification: null/masked,<=2symbol restored,visible DUE,miscorrection,wrong PASS; multiple categories can occur across later nodes.

**B. Fixed exact controls, not actual OPT samples.** Use M16,N256 signed INT8 sparse fixtures with x0=1 and all other x entries0, first group column0 equal to each w below, all other W contributions0. Compute clean K and use normal zero siblings to root; test both L1/L2. A full4096zero-sibling embedding is algebraic, not a new full run.
1. w=(8,1,5,1),Kw=(1,1,29,2). Conditional dirty-copy consumer mask0xb0 (CHECK0/1/3),x1→0 yields raw(8,1,5,1;0,0,29,0),Hraw=(1,1,0,2). Unique t2 candidate(DATA0=1,CHECK2=3) publishes(7,1,5,1;0,0,26,0),raw DATA SSE0→published SSE1/gold norm²91. Relative L2=1/sqrt91=10.4828483672%,zero syndrome,no DUE. This is Q3 outside t2; actual native copy-site reachability remains UNBOUND unless A binds it.
2. w=(1,0,0,0) with the same mask publishes0 with100%DATA error and no DUE. w=(1,2,3,4) with that mask instead gives DUE and preserves the exact raw DATA. Same initiating bit/Q/role mask need not give the same status.
3. For w=(1,0,0,0) and(1,2,3,4), enumerate256possible consumer masks each, not256equiprobable sites. Expected counts exact PASS/CORRECTED,wrong CORRECTED,wrong PASS,DUE are128/120/8/0 and37/36/1/182. All8single+28double integer supports check all4equations/divisibility; no decoder oracle/fault-location input.
4. Full sharing on w=(1,2,3,4): clean tuple(w;Kw)=(1,2,3,4;-8,3,10,-7),one shared x1→0 gives wrong zero codeword/syndrome0/100%DATA error. More K'W0 rows using the same dirty x do not distinguish it. Private copies with actual Q<=2 under clean-entry/otherfault0 must retain existing correction.
5. W_ONLY chronology/persistence: cleanW→R0/gold→single fixed W bit overlay,all transient masks0; retain dirty W through reads while repaired numeric partials/parents follow actual feedback. Dirty re-encoding of R must be a negative control. Do not generalize this isolated result to mixed quality.

**C. Two abstract comparators only, with separate trust/cost labels.** Apply to the above small typed paths, not production or full Monte Carlo.
- Guard comparator: compare/healthy-patch actual x destination against canonical x0 after the last shared eligible write and before consumers, with version/lease binding. Negative controls: guard before that write, a later unguarded shared copy, and two compared replicas from one dirty ancestor. A successful ideal guard is labelled TRUST_EXTENSION_UNIMPLEMENTED until an actual healthy operand read/repair path exists. Charge S actual destination-byte reads,8Scompares,actual bursts,canonical x4KiB if additional,patch/barrier/lease/stall cost; S is UNKNOWN until site binding. Do not assume one scan/GEMV or restore from the fault injector's gold oracle.
- Monitor comparator: exact clean-input root projection expected=v^T x0,observed=a^T ypublished,v=W0^T a mod primeq,after the final eligible output movement. Pure monitoring leaves numeric result/local DUE unchanged. Test canonical x0 versus dirty runtimex', stale model/input/output version, later unchecked MOV,all-ones cancellation and modulus alias. Over F17 and4coordinates,enumerate17^4=83521vectors: errors(-1,0,0,0),(-1,-2,-3,-4),(1,-1,0,0) each have4913zero dots; error(17,0,0,0) has83521. These are exact algebraic controls,not GEMV trials.
For a future q=2^61-1 verifier, prove range/no integer-to-field alias and randomness/error independence. A/v use64KiB per projection; online8192modular terms and preprocessing16777216terms/cleanW pass are operation counts,not latency. Exact wide products with modular reduction are required. Healthy a/v/verifier/input/output holding are extra charged resources; no automatic reject/retry,root-witness adoption or q^-k/system-reliability claim.

**Metrics/decision criteria.** Required per-site eligibility/version/consumer/masking/overwrite and raw→candidate→published→root records,64bit-or-wider exposure and flip counters per channel/purpose,policy/L mapping and MAJ-only parity status,conditional guardable cuts/remaining uncovered cones,monitor detection versus numeric quality,complete cost/unknown-field table. Do not compute final P0 E2 from raw column norms or Q alone.

PASS_SCOPED_GATE requires consistent all-zero/new-channel-zero state and semantic-site mapping,correct exact controls,unaltered full raw-DUE/fit/feedback,explicit lifetime resolution and honest UNBOUND fields. A literal bound site showing fanout>2 or wrong-CORRECTED changes the containment claim and motivates priced prevention/monitor comparison; absence of a shared site with complete within-window consumer proof is also valuable. Missing site binding yields PARTIAL/UNBOUND rather than no risk or a fabricated native failure. Integrity/state/parity contradictions are FAIL with minimal trace. If old MAJ semantics differ, preserve old results and qualify the parent plan's separate paired new-engine MAJ-only reference; do not force replay equality or pool the two engines.

Only prefer a later guard if relevant shared cones exist and can be covered by a justified/priced healthy cut with later unguarded cones controlled. A monitor is competitive for SDC detection only; without a new separately reviewed output policy it does not improve raw L2 or the99%quality target. If no actual eligible shared site or costs are known, keep comparators unselected. No new g/L/code/erasure/retry/trust-policy selection is made by this gate.

**Resources/output.** One CPU worker/thread,reserve one logical CPU,BLAS/OMP1; noGPU/model load. Small sparse M16×N256/literal and finite algebraic controls should be seconds–minutes once dependencies exist; exact engine/parser cost and RSS remain UNKNOWN until measured. Overall/stage/tool wall caps=null,no fixed RAM/AS cap. Supplement output<=1GiB and free disk>=20GiB guards; parent full-run64GiB guard/63worker maximum remains unchanged. Preserve PARTIAL on missing evidence/resource/user cancellation,no automatic retry/resume or source/build/cache/array duplication.

Required future directory:
`30_experiments/runs/EXP-20261110-01_pum_dec_g4_L1_L2_mixed_faults/<unique-run>/validation/occurrence_consumer_v1/`

Save approval/config/source/input/seed bindings; event_eligibility_and_consumer_versions.csv; two_read_overwrite_feedback_controls.json; raw_candidate_published_root.jsonl.gz; abstract_mask_and_witness_controls.json; guard_monitor_trust_and_cost_or_OPEN.csv; common_site_parity_or_new_reference.json; coverage_and_UNBOUND.json; decision.md; resource_receipt.json; exact commands/compact scripts. These are future artifacts. Later publication follows D35's explicit task approval scope. Supplement remains PROPOSED.

## 2026-11-09 사용자 승인 — 완료 PIM 두 실험 결과 게시

[완료표·분석·검증·재현](publication/2026-11-09_pim_highp_and_sec62_DONE/README.md). **g61/L4096 high-p 실험 DONE/독립 감사 PASS:294000 최초 draw,9261 chunk,54행. 62+2 SEC 저장·연산 실험 DONE/독립 감사 PASS:8000 독립 root,500 chunk,전체1008행/범주 포함5040행.** 원래 output/report SHA와 완료 receipt, 모든 셀·분모·가중 집계를 검증해 결과와 재현 코드를 게시한다. 대형 raw와 입력은 서버에 유지한다. PuM g8와 gem5는 계속 실행 중인 별도 작업이며 source/출력을 보존한다. 새 simulation·자동 resume·scheduler 변경은 없다. 아래 두 PIM의 RUNNING/NOT_STARTED는 원래 실행·요청 당시 기록이다.

## EXP-20261109-03 — PuM g8 actual OPT 승인 실행

**USER_APPROVED / RUNNING — 2026-11-09 22:46:12KST 본 배정 시작.** [구현·재현·검증·시작 증거](2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/EXECUTION.md). 이 서버에서 기존 실제10쌍×L1/2/4×2000=60000회, M0/M1/P0=180000출력을 수행한다. g8 compact DEC/check4, p1.7e-6, T0/no retry/전체 raw fallback을 유지한다. 독립 decoder·DAG·literal·폭/fit/rank 및 전체 실제 입력/R 검증과 actual benchmark60개 PASS, 기존g4 DATA seed40000행 확인 후 실행했다. 같은 시행 ID의 M0 최종4096좌표와 DATA stream을 기존g4와 매번 대조한다.

Controller3680776/start1998633716, run=`campaign_20261109T224455_496090+0900`; 22:47:28KST 실제61 worker를 CPU2…62에 각1개 고정하고 기존gem5 CPU0/1·예약CPU63을 보존했음을 확인했다. 총7500chunk, source27개 동결, 시간/고정RAM/AS 상한 없음/free20GiB·output64GiB guard다. 완료후 L2/NMSE·CI·DUE/root flag·정정/feedback비용·paired g4차이를 자동 정리한다. 본 전체 완료/최종 감사는 아직 미확인이다. 새 난수 입력·native gem5·자동 resume·scheduler·GitHub 게시는 없다. 아래 원래 NOT_STARTED는 이번 실행으로 대체한다.

## EXP-20261109-02_pim_sec_62plus2_storage_compute_sweep — 승인 실행

**USER_APPROVED / RUNNING — 2026-11-09 22:22:35 KST, tera:8002, 39 workers/CPU39 예약.** 최신 main d44becd의 요청을 [코드·재현·검증·지표](2026-11-09_pim_sec_62plus2_storage_compute_sweep/EXECUTION.md)로 구현했다. SEC62+2의 owner·limb·폭, 공유 x의 SDC, W/x 중첩, SEC 오정정과 tail을 검증했다. Synthetic 1,104셀, decoder 258개, actual 16,128개 복구 조건과 독립 36셀, 9,072-leaf pipeline 감사 PASS 후 시작했다. p_storage=1e-9, p_op 7점+0, L 7점, H0/H1에서 M0/RAW/SEC를 무재시도로 비교한다. 저장 오류 4범주에 각 2,000개, 총 8,000개 독립 root와 root별 조건부 compute node 9개를 사용한다. 전체 요약 1,008행, 범주별 요약을 포함하면 5,040행이다.

Controller16462/start4624781381이며 **22:24:32 KST에 실제 39 workers와 234/500 chunk, 오류 없음**을 확인했다. 전체 chunk 후 독립 audit와 CSV를 자동 생성하며, 전체 완료는 아직 미확인이다. 시간·고정 RAM 상한 없이 여유 디스크 20 GiB를 지키고 기존 run/gem5를 보존한다. 자동 resume, scheduler 변경, GitHub 게시는 없다. 이전 NOT_STARTED는 원래 요청 시점이다. 같은 날 짧은 번호를 공유하는 g61 high-p 실험은 17:26:40 DONE/감사 PASS이며 전체 slug로 구분한다.

## EXP-20261109-02 — LP6 g61/L4096 p_eff1e-8/1e-7/1e-6

**USER_APPROVED / RUNNING — 2026-11-09 16:55:16KST, tera:8002 39workers.** [전체계약·실행·재현·검증](2026-11-09_pim_lp6_g61_highp/README.md). 명시적답변“정정 OFF·1회·2회만 비교”를적용한다. OFF는실제정정전DATA/DUE N/A이며이전SECDED무재시도와다르다. actual OPT 확인입력/g61/L4096/H0+H1다섯모드/p3점/정책3개/54최종행, F별2000회·Fmax13/34/146·총294000최초draw를사용한다. retry는zero질량정확적분+covered positive조건부4표본/단계tail1e-12 estimator다. synthetic/actual24셀840수치/기존16000최초draw재현·source/input preflight 및39실제worker/CPU39예약PASS,초기151/9261chunk관측이다. 완료후전체numeric독립감사와DUE·wrong-return·분모별L2/NMSE·재발행비용CSV자동생성,현재완료미확인이다. 시간/고정RAM상한없음/free20GiBguard·단회status·기존run/gem5보존·GitHub별도승인정책을유지한다.

## EXP-20261109-03 — PuM DEC g8 실제 OPT L1·L2·L4

**USER_REQUESTED_VSC_HANDOFF / NOT_STARTED.** [상세 계약](2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/README.md) · [고정 입력·조건](2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/config.json). 기존 실제 OPT W/x 10쌍과 MAJ3 p=1.7e−6을 유지한다. DEC g8, L1/2/4, 30조건 × 2,000회 = 60,000 시행이다. 실제 fixture 경로와 검증된 g8 DEC를 통합한 후 g4 동일 L과 품질·검사·정정·feedback을 비교한다. 실제 OPT 입력만 배정한다.

## EXP-20261109-02 — PIM 62+2 SEC 및 저장·연산 오류 sweep

**USER_REQUESTED_VSC_HANDOFF / NOT_STARTED.** [상세 계약](2026-11-09_pim_sec_62plus2_storage_compute_sweep/README.md). 62 DATA + 2 전용 CHECK lane의 SEC, 기존 L 7점, 실제 OPT INT8 W/x, H0/H1. W/x 저장 bit당 p_storage=1e−9 고정, B8 ACC32 update/bit당 p_op=1e−12…1e−6 sweep. 64-lane 소유권·CHECK limb 정수 폭·tail·저장 오류 지속성 gate 후 DATA-only 대비 L2·DUE·SDC·오정정과 작업량을 측정한다.

## 2026-11-09 사용자 승인 PIM 최종 결과 게시

[연속L2·DUE·비용 최종 분석과1512행·paired504행·Excel·그림](2026-11-09_pim_retry_l2_mc/RESULTS_KO.md). EXP-20261109-01은DONE/결과검증PASS이며최대1회·2회측정과무재시도기준을게시한다. 실행source15개와보고서/완료receipt·전체coverage·L2분모분해검증,기존1008셀parity및원격6000chunk수치검증을보존한다. 최신요청은게시승인범위이고새simulation/재시작0이다. 아래RUNNING·미게시문구는당시기록이며대형raw와gem5출력은별도유지한다.

## 2026-11-09 14:57:52KST 완료 — EXP-20261109-01 PIM retry L2

**DONE / 결과검증PASS**,39분52초,6000/6000chunk·1512행,무재시도/최대1회/최대2회paired결과와연속SSE/L2/NMSE전체저장. [최종결과·수치분모·재현·검증](2026-11-09_pim_retry_l2_mc/README.md). 전체raw수치·가중summary재구성및기존1008셀parity검증PASS,소형완료결과SHA확인후로컬보존·대형raw원격유지. 아래RUNNING은시작시점이다. gem5 L1두구성은아직실행중이며GitHub게시정책은별도유지한다.

## EXP-20261109-01 — 사용자 승인 PIM 최대1회·2회 재시도와 연속 L2 전체 측정

**RUNNING / 2026-11-09 14:18KST / tera:8002 39workers,CPU39예약.** [별도측정코드·실행·검증·재현](2026-11-09_pim_retry_l2_mc/README.md). 아래최대2회요청을기반으로사용자가1회·2회모두의L2/DUE측정을명시적으로승인했다. 최초draw48000/1차seed/기존kernel을동결하며무재시도기준도동일산술에서기록한다. 전체1512행에연속SSE·absolute/relativeL2·NMSE·Linf와수락/거부분모,각roundMAC비용을저장한다. synthetic104164leaf및actual27셀/1232leaf·기존1회와upstream2회parityPASS후실행했고39실제worker/1073chunk를관측했다. 완료·독립postrun감사는미완료,시간/RAM/AS상한없음/free20GiBguard·단회status·기존gem5와원본보존·GitHub별도승인정책을유지한다.

## EXP-20261109 — PIM SECDED DUE 최대 2회 재시도

**USER_REQUESTED_HANDOFF / READY_FOR_SERVER / SYNTHETIC_PASS.** [실행기·검증·재현](2026-11-09_pim_secded_retry_twice/README.md). 완료된 1회 재시도 캠페인의 동결 최초 draw와 raw chunk를 재사용한다. 같은 lane의 영구 고장을 유지하고, 1차 재시도 뒤 남은 DUE 구간만 새 일시 오류로 한 번 더 계산한다. 기존 1,008행과 새 504행의 최종 DUE·L2·두 라운드 재발행 비용을 비교한다. 새 실제 OPT 결과는 실행 후 기록한다.

## 2026-11-09 완료분 확인·게시

[최신 결과·CSV·검증·재현](publication/2026-11-09_completed_results/README.md). 이전 사용자 요청의 완료분 게시를 수행한다. **EXP-20261108-02_pim_secded_retry DONE/독립 감사 PASS(11월8일18:32:55KST)**: 6,000chunk,48,000고정 first draw,2,016,000paired outcome,1,008집계행 및기존72셀parity PASS다. **기존 gem5 L4/8/12 네 모드12개와 cancellation/tail대조6개 모두PASS.** L12P0와6대조가새완료분이며이전15개와합쳐4096²본구성16개+대조6개를검증했다. L1/2 CHECK_ONLY/P0네개는11:49KST계속실행중이다. 과거stale root manifest와실패·중간snapshot을보존하고실제stage receipt를완료근거로쓴다. 새실험/추가sampling/재시작0이며아래야간제안의PROPOSED상태는그대로다.

## 2026-11-08 새 요청 수행·완료 결과 게시

사용자명시적요청으로main4147453의두과제를수행했다. **EXP-20261108-01완료/PASS_SCOPED_PROJECTION**,최종audit_20261108T085456_717951Z·source/ELF/ROI/정확control5760/독립검증/20outputSHA PASS이며실측분해·physical주소/가격·speedup은PARTIAL/UNIDENTIFIABLE로남긴다. [결론](2026-11-08_l4_cost_projection/RESULTS_KO.md).

**EXP-20261108-02_pim_secded_retry RUNNING**,tera8002의별도checkout/output에서39worker(CPU0..38,39예약)·동결48000actualdraw/2,016,000pairedrow·1008집계계획,actual378+archived54+literal432 및fullgoldgate PASS다. 전체결과/독립postrunaudit미완료,raw원격보존·소형gate/시작증거게시. [실행·분모·재현](2026-11-08_pim_secded_retry/EXECUTION.md).

[완료15gem5결과·CSV·검증](publication/2026-11-08_gem5_completed_update/README.md)과로그정리/quiet설정/역사source/local재실행코드도검증해함께게시한다. 현재원래L12P0와quietL1/2네process는계속진행중이다. 이전상태는역사기록이며다른PROPOSEDaudit·baseline·scheduler는보존한다. [전체게시인덱스](publication/2026-11-08_execution_update/README.md).

## gem5 L1/2 local continuation — 사용자 승인 CHECK_ONLY·P0 네 구성 병렬 재실행

**RUNNING_FULL / 2026-11-08 17:31KST 네native process확인.** [실행·재현·선택정책](2026-11-08_gem5_L1_L2_resume/README.md), [시작receipt](2026-11-08_gem5_L1_L2_resume/runs/run_20261108T172957_215935+0900/LAUNCH_VERIFICATION.json). CPU0/1/2/3에한구성씩고정/CPU63예약,동일guest/native ELF·input·MAT16/DEC/Q16을재사용한다. 기존M0/M1네완료result보존·입력/ROI/ELF/source59SHA·기존14native gate와current quiet qualification재확인·선택검증4PASS후미완료네구성만새output에서처음부터실행했다. 상세debug옵션OFF·시간/고정RAM상한없음,완료event로집계한다. 기존L12P0 PID2912054유지·새MC/주입/GitHub게시/scheduler변경0이다.

## 2026-11-08 사용자 승인 로그 정리·기본 디버그 OFF — 완료

[삭제명세·설정·실제재검증·source전환](2026-11-08_gem5_log_cleanup/README.md). 닫힌대형debug64개/214.45GiB삭제,결과264SHA보존,입력·source·수치표본·재사용build및live L12P0유지. 이후GEMV/일반control의HugePage/RowOp로그는default OFF이고allocator mapping만1705bytes로보존한다. unit9/native5와동일ELF·physical mapping검증PASS다. 원래source를기록된logging-only경로로전환했으며과거SHA/사본을보존한다. 본실험은기존11/12완료+L12P0실행중,L1/2네구성완료+네구성disk guard중단이다. 이번정리에서본실험재시작·MC·GitHub게시·scheduler변경0이다.

## EXP-20261107-01 — 사용자 요청 gem5 L1/2, 8구성 병렬 실행

**RUNNING_FULL / 2026-11-07 18:33KST 실제8process 확인.** [실행·재현·정확한변경·현재상태](2026-11-07_gem5_mat16_L1_L2_parallel/README.md), [시작receipt](2026-11-07_gem5_mat16_L1_L2_parallel/runs/run_20261107T182534_844537+0900/LAUNCH_VERIFICATION.json). L1/L2×M0/M1/CHECK_ONLY/P0,동일4096²synthetic seed20261103 W/x·MAT16/g4/DEC·기존native ELF/config를재사용한다. 8개서로다른physical core의CPU0/1/2/3/5/6/7/8에한process씩고정,CPU63예약/BLAS1/시간·고정RAM상한없음이다. 기존L4/8/12실행·source50개·공유cache qualification·입출력·자원/scheduler를변경하지않았다.

L1/2허용과최대256개descriptor batch분할만별도guest로확장했다. 큰wave의MAT payload와전체ACK후부모진행/Q16은유지한다. host12/native14·기존L4네모드회귀검증과source/input SHA·독립gold PASS후본8구성을동시에시작했다. 최초statusCLI준비중단은본실험0개로별도보존했다. 새MC/무작위오류삽입0,본결과미완료/GitHub신규게시없음이며아래야간감사제안의승인·실행상태는변경하지않는다.

## EXP-20261108-02 — PIM SECDED DUE 1회 재시도 및 비용 평가

**2026-11-09 확인 DONE / 독립 postrun 감사 PASS:** [최종 결과·1,008행 CSV·감사](publication/2026-11-09_completed_results/README.md), [39-worker 원격 실행·검증·정확한 분모](2026-11-08_pim_secded_retry/EXECUTION.md). 실제 입력 gate와 전체 data/gold 검증,6,000/6,000raw chunk,요약·기존72셀 parity 및 독립 postrun 감사까지11월8일18:32:55KST완료했다. 아래 READY/NOT_STARTED는 원래 인계 시점이다.

**USER_REQUESTED_HANDOFF / READY_FOR_SERVER / ACTUAL_OPT_NOT_STARTED.** [실험 계약·실행기·검증](../30_experiments/2026-11-08_pim_secded_retry/README.md).

- 기존 실제 OPT INT8 4K GEMV 확인 draw 48,000개, g13/29/61 각각 L64/128/256/512/1024/2048/4096, H0와 H1 5종, 기존 p_eff 4점. 최초 시도를 고정해 무재시도와 실패 그룹·구간당 1회 재시도를 비교한다.
- 같은 lane과 영구 고장을 유지하고 soft 오류를 재표본화한다. 기존 결과에 대한 최초 DUE·통과 정확·SDC parity를 gate로 둔다. 최초/최종 DUE, SDC, 통과 품질, 재발행 그룹·구간 및 wave·구간 수, 추가 B8 MAC 작업량/비율, 재검사 횟수를 남긴다.
- Synthetic 4K 검증 PASS. 실제 OPT 및 native 성능은 실행 전이다. 사용자 요청의 범위는 실험 재구성과 GitHub 인계다. 실행 방법과 출력 위치는 연결된 README를 따른다.

## 2026-11-07 gem5 완료분 게시 — campaign RUNNING 유지

사용자 요청으로 [완료7구성·분석·CSV·검증·재현](publication/2026-11-07_gem5_completed_cases/README.md)을 게시한다.17:58KST 기준 L4네모드와L8 M0/M1/CHECK_ONLY는PASS, L8 P0실행중·L12/대조미완료다.정상synthetic W/x에서 CHECK_ONLY/M0는L4 2.667051배/L8 2.539813배,검사횟수2,096,128/1,047,552회다.본7+smoke15/동결source50/ELF/전체inputSHA·독립W@x/K@W·게시298파일검증PASS다.기존MC완료게시·실행중프로세스·표본·자원·scheduler를보존했고새simulation0회다.추가야간제안은PROPOSED그대로이며아래이전gem5 snapshot은역사적시점이다.

## 2026-11-06 로컬 최종 결과와 live gem5 게시

사용자의 “다 push” 요청으로 [최종 결과·CSV·검증·재현·현재상태](publication/2026-11-06_local_L1_L2_and_gem5/README.md)를 추가했다. DEC g4 L1/2 실제/난수44,000회/5,500job는DONE(08:16:17KST), source26개/최종reportSHA/모든job감사receipt·fingerprint와게시bytes검증PASS다. gem5는smoke15case와full L4 대조군3case완료/P0_FULL실행중을live확인해snapshot으로구분한다. 이전MIDRUN기록을덮어완료로오인시키지않고최신완료자료를별도보존한다. 새실험/재시도/진행중프로세스/scheduler변경0이며아래새야간제안의PROPOSED상태는유지한다.

## 2026-11-05 19:24 KST 실행 결과 게시 — 최신 실행 상태

사용자의 현재 push 요청으로 [완료 결과·중간 기록·코드·재현 안내](publication/2026-11-05_execution_update/README.md)를 정리했다. 아래 항목의 과거 미시작/대기/실행 중 문구보다 이 완료 receipt를 우선한다. 새 PIM 요청은 그대로 미실행이다.

| 실행 | 상태·확인 표본 | 게시 자료 |
|---|---|---|
| 실제 OPT decode DEC g4 L4/8/12 | DONE, 60,000/60,000;10쌍×3L×2,000 | [보고서](publication/2026-11-05_execution_update/real_decode_L4_L8_L12_DONE/report/report.md), [L2/NMSE·난수 비교](publication/2026-11-05_execution_update/README.md) |
| EXP-20261102-02 난수 DEC | DONE,12셀×2,000=24,000;독립 감사/최종 요약 PASS | [분석](publication/2026-11-05_execution_update/DEC_RANDOM_DONE/RESULT_ANALYSIS.md) |
| EXP-20261102-03 난수 SEC | DONE,4셀×2,000=8,000;독립 감사/최종 요약 PASS | [분석](publication/2026-11-05_execution_update/SEC_RANDOM_DONE/RESULT_ANALYSIS.md) |
| 실제·난수 DEC g4 L1/2 | RUNNING, snapshot11,312/44,000;qualification/benchmark PASS | [실행 코드](2026-11-05_dec_g4_L1_L2_random_real/README.md), [snapshot](publication/2026-11-05_execution_update/L1_L2_RUNNING_SNAPSHOT/manifest.json) |
| EXP-20261103-02 gem5-CIMD 재실행 | RUNNING;native controls/smoke DONE,full RUNNING | [snapshot](publication/2026-11-05_execution_update/GEM5_RUNNING_SNAPSHOT/manifest.json) |

실제·난수/캠페인별 모집단과 paired 정책을 구분한다. 게시 중 동결 source와 실행 프로세스는 변경하지 않았고 새 simulation0회다. 원시 로그·벡터·build는 서버에 보존하며 원본 경로와 hash·압축 복원 방법을 게시 자료에 기록했다. 이번 요청의 게시 승인 범위만 적용하며 D35를 유지한다.

## EXP-20261105-02 — PIM H0/H1 p_eff1e-12…1e-9 실제 decode W/X g/L 평가 요청

**2026-11-06 사용자 요청 결과 게시:** [완료 보고서·전체 CSV·그림·검증·seed/job plans·원시 해시](publication/2026-11-06_pim_h0_h1_peff_DONE/README.md). 신규 실행0회, 서버 원본 보존. 아래 “GitHub미게시”는11월5일당시의역사기록이며 이번 명시적요청으로 게시한다. 새11월6일후속제안의승인·실행은변경하지않는다.

**DONE_FUNCTIONAL_MC — 2026-11-05 20:58:15 KST / 사후 검증 PASS.** [완료 분석·분모](2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md). 아래 시작 기록의 RUNNING을 대체한다. Discovery384job·129,024설정 outcome와 g61/L4096·g13/L512·g29/L512의 heldout 확인6,000job·288,000설정 outcome 완료. nonzeroF/family128/2,000회, 별도F0control·H/L/p pairing을 구분한다. 전체 최종 vector1,251,072개 독립 감사 및 source15개·binary·모든 저장 chunk/binding/report SHA PASS. 원격 run의 completion/DONE과POSTRUN_VERIFICATION을 보존했다. native latency·모델PPL은 OPEN, GitHub신규게시는 미수행이다. 아래는 시작 당시와 원래 요청 등록 시점의 기록이다.

**RUNNING_FUNCTIONAL_MC — 2026-11-05 사용자 tera:8002 실행 승인.** [실제 실행 코드·재현·검증](2026-11-05_pim_h0_h1_peff_mc/README.md). 연결 폴더 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/`, `./status.sh`.40logical CPU에서1개 예약/39workers/BLAS1/시간·고정RAM·AS 상한없음. 원본 SHA·24,576,000개 실제 gold, 새 p0 H1 40,320건+H0 126건, 독립 decoder/state·literal tuple·synthetic/reporter gates PASS. Discovery129,024설정 outcome DONE(nonzeroF112,896+F0control16,128). 사전 규칙으로 g61/L4096·g13/L512·g29/L512를 동결한 뒤 heldout24prompt 확인을 진행한다. 각 nonzeroF/family fresh2000이며 여러p/H/L의 pairing을 기록한다. 현재 run은 `campaign_20261105T204411_259231+0900`, 전체 완료는 원격 completion을 확인한다. native latency·모델PPL은 OPEN, 기존PuD/scheduler 보존, 이번 GitHub 신규 게시는 미수행이다.

아래는 원래 요청 등록 당시의 범위·상태 기록이며 실행 상태는 위 문구를 따른다. 원래 요청/config/K를 변경하지 않았다. [전체 요청](2026-11-05_pim_h0_h1_peff_request/README.md), [상세 VSC 지시](2026-11-05_pim_h0_h1_peff_request/VSC_TASK.md), [설정](2026-11-05_pim_h0_h1_peff_request/config.json), [정적 계획 검증](2026-11-05_pim_h0_h1_peff_request/generated/PLAN_VALIDATION.json).

- 질문: 고정 lane 하나가 없는 H0와 whole-GEMV 동일 lane·함수의 H1에서 낮은 통합 p_eff를 더할 때 어떤 g/L이 exact/quality/yield와 정상검사·MAC/저장/정정비용의 균형을 보이는가?
- 축: g13/29/61(작은 비교군 제외), L64/128/256/512/1024/2048/4096, p_eff1e-12/1e-11/1e-10/1e-9. 원문의10^12는10^-12로해석. p0는별도정확성gate. 168nominal/504mode family.
- 실제 입력: 이미추출한 OPT-6.7B decode W4096²/x4096 INT8,6projection/각1000input. 새GPU수집·난수주평가를하지않는다. 데이터/hash가없으면BLOCKED다.
- 계약: r3 exactINT SECDED,T0,base128동결K,한group한lane당한역할(q≤1),B8 ACC32bit당통합flip,dirty상태전달,hardclamp지속. L항독립resetsegment/외부정확합,rawDUE/flag/continue/no retry. H1hard1+다른soft1의동시정정은보장하지않는다.
- 단계: 실제입력/소유권/폭·p0새gate(기존tail차이포함)→conditional-F discovery128/F/family→최대3g/L후보사전동결→heldout24prompt fresh2000/F/family확인. 표본수와segment/DUE는기준안이며목표99%를새로채택하지않는다. Binomial(E,p)재가중·tail<=1e-12·stratum CI·공유표본dedup를필수로한다.
- 출력: uniqueledger·정확/quality/DUE/wrongaccept·actualpatch·정상check/MAC/저장/merge비용·module/mode/role표·CI/tail·Pareto. nativeLP6/HBM시간은OPEN또는명시적MODEL로구분한다.
- 실행: VSC사용자호출후구현/gate부터. 현재게시에서신규faultMC/GPU/native/server0회. 시간상한null,기본worker1/BLAS1로profile,현재CPU/RAM/디스크/공유lock보존. 자동retry/resume/scheduler변경없음.
- 결과경로: `30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff/<unique-run>/`. 기존EXP-20261105-01 decode endpoint audit와별개이며PuD진행중작업을변경하지않는다.
- 게시: 이번요청은승인됨. 이후GitHub기록은사용자의사전승인을받는다.

## 2026-11-04 사용자 요청 — 실제 OPT INT8 decode GEMV operand 수집

**DONE / COMPLETE_REAL_W8A8_DECODE / 독립 감사 PASS.** [재현 코드·환경](real_int8_wx_capture/DECODE_README.md), [결과](real_int8_wx_capture/RESULTS_DECODE_20261104.md), [검증 메타데이터와 NPY 복원](real_int8_wx_capture/evidence/README.md). 공개 SmoothQuant W8A8 OPT-6.7B를 batch1로 실행하여 블록0/15/31 q_proj/out_proj의 W4096²와각1000개 actual INT8 single-token activation을 수집했다. WikiText-2 raw test32prompt/1000greedy decode step, hook[1,1,4096]/32layer canonical KV+1, prefill/warmup 제외. 저장된24,576,000 INT64 raw outputs를 두 차례 재계산했고 별도 감사의48scalar dots와6000hook rows도일치했다. 선택한4단계×6모듈의full-prefix INT8비교98,304개도일치했다.

초기 prefill 수집은 별도 역사적 결과이며 decode로 재표기하지 않는다. 원본 W/X/Y는 전용 GPU 서버에 보존하고 코드·설정·검증 기록·분석을 게시한다. CPU0–62/GPU0/실제reference6worker, 시간/RAM상한없음. 이번 완료는 operand 확보이며 새 ABFT/MC/gem5/정확도/성능 실험은 수행하지 않았다. 기존 gem5 재검증 실행은 변경하지 않는다.

## EXP-20261103-02 — gem5-CIMD MAT16 4K² GEMV 및 correction-overhead 연동 인계

**2026-11-04 이벤트 관리 수정 / ACTUAL_NATIVE_GATES_PASS / RUNNING_SMALL_GEMV.** [수정·재검증](2026-11-04_mat16_event_repair/VALIDATION_20261104.md),[새 run](runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/manifest.json). 수정commit0123611,checked64-bit/lifecycle ledger·ACK DRAIN·refresh deadline/phase를 수정했다. 실제LC/GB8case(eventpeak1986)와256offers×2epochs=512(eventpeak87268,4outcomes각128)가통과했고 ACKdata대기/ledger불일치0을확인했다. 정상주기refresh는허용한다. 현재small15case→모두PASS시4096²12case+대조6case를순차실행한다. 원래실패run/ELF는보존하며 아래PARTIAL상태는11월3일원래run이다. 새MC0,기존MODEL·Q16·L12범위유지,시간/RAM/AS상한없음,CPU1개예약/gem51/build2.


**PARTIAL_OR_FAILED / 종료 — 2026-11-03 23:48:43 KST, 11월4일 사후 검증·분석.** [분석](runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900/postrun_review_20261104/RESULT_ANALYSIS_KO.md), [기계판독 검증](runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900/postrun_review_20261104/POSTRUN_AUDIT.json). 실제 upstream/확장 빌드, pristine control,1024행 allocator16 physical mappings, signed 산술372검사는PASS다. LC31bit 이동에서372read 완료를 예약하는 동안 uint8_t outstandingEvents가 overflow하는 정적 결함을 재현했고 native558-burst trace/assertion과 일치했다. 정정 native control·작은 GEMV15case·full/대조18case는 NOT_STARTED. 본4096²/throughput결과는 없다. 원래source47개·두ELF·stage로그SHA를 재검증하고 원본을 보존했다. 이번 분석에서 수정·native재실행·MC를 시작하지 않았다. EXP-20261104-01은 별도 PROPOSED로 유지한다. 아래 시작 인계의 RUNNING/GEM5_NOT_STARTED 문구는 역사적 기록이며 현재상태를 대신하지 않는다.

아래는 원래 인계의 범위 기록이다. 당시 사용자 요청으로 [상세 VSC 지시](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [소스 감사](2026-11-03_gem5_cimd_mat16_gemv/SOURCE_AUDIT.md), [correction 계약](2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md), 설정과 독립 정적 검증기를 게시한다. 실제 gem5 build/run·새 MC·RTL·서버 프로세스는 이번 기록에서 시작하지 않았다.

의사결정 질문: 잠정16MAT에서4096² signed INT8 DATA/CHECK 완성곱·전체 reduction을 실행할 때 LC/GB-MOV, source staging, capture/feedback, normal II1/shared alarm1/Q16 ordered commit 중 무엇이 GEMV critical path인가? g4/L4·L8·L12의 추가 latency·검사/정정 수·MAT stall을 구별한다. 최종 config/매핑의 채택이나99% 품질을 뜻하지 않는다.

대상은 gem5-CIMD stable `f430790813eaefdd092335f1a03c632cb6c53a85`. allocator256/controller1024행과 hugepage mapping, signed full-product, 실제폭, MAT 선택/LC·GB 이동, row 생존과 closed-loop correction을 확장·검증해야 한다. 순서는 upstream smoke→산술·이동 gate→M1 p0 작은fixture/4K²→clean finite service→protocol alarm/호환 저장 trace→L12 별도 graph다. source와 기능/timing 차이를 확인한 뒤 실제로 구현하며 host GEMV/fixed-delay replay를 native 성공으로 바꾸지 않는다.

출력은 `runs/EXP-20261103-02_gem5_cimd_mat16_gemv/<unique-run>/`의 version/config/command/row/DAG/trace/검증/stats/분석이다. 전체/stage시간상한null. gem5 1개·build2thread부터 현재CPU affinity/예약1개·전역설정/현재RAM·디스크를 확인해 진행한다. 기존 DEC/SEC campaign·scheduler·frozen sample은 변경하지 않는다. 결과와 무관하게 완료/부분/실패를 보존하고 task-scoped code/config/results를 main에 게시·read-back한다. 새 nightly job·자동 실행·재시작을 만들지 않는다.

## EXP-20261102-03 — DEC 다음 작은 SEC g/L fresh fixed2000

**USER_APPROVED / QUEUED_AFTER_DEC — SEC 본 MC NOT_STARTED.** 사용자가 SEC를 현재 DEC 다음에 구성·실행하도록 요청했다. [실행/코드](2026-11-02_sec_small_group_confirmation/README.md),[설정](2026-11-02_sec_small_group_confirmation/config.json). 기본 g2/4 × L1/2,4셀×2000=8000회,benchmark4회는 별도다. g1은qualified code/table/engine에서 미지원이며 g2/L1이 최소다. 과거SECg4/L1의1%1939/2000,g4/L2의ref123/128은 범위 선정 참고이며 신규 표본에 합치지 않는다.

4096² fresh signedINT8 W/x,CS-1 p1.7e-6 graph-IID,PuM 내 완성곱/전체reduction,SEC t1/2checks/signedslopes,T0/별도정정기/no retry/whole raw DUE/원자적 full-tuple feedback. M0/M1/P0 구분,1/2/3% 정수 품질 cut·셀별95% 단측 exact CP·99%목표,각셀 전벡터/CI/event envelope 감사+사전고정 benchmark0 full-node reconstruction,확인2000개 전체MODEL8000records/셀 및 g2/g4 shared/pipeline genericRTL4종을 수행한다. native timing/물리BER/PDK/실제clock/modelaccuracy는 별개 OPEN이다.

최대63 one-thread workers,CPU1개예약,RAM/AS/전체·단계시간상한없음. MODEL 동시 수는 가용 물리메모리로 정하며 고정16GiB 예산은 없다. 각셀output20GiB/전체80GiB/free20GiB 보호. 진행 중인 DEC의 소스·표본은 유지하고 DEC 전체 DONE/독립검증/요약해시/controller 종료 및 공유lock 해제를 확인해 SEC를 시작한다. Linux pidfd로 종료 알림을 기다리며 새로운 반복 scheduler나 암묵적 재시도는 없다.

대기 기록: `runs/EXP-20261102-03_sec_small_group_confirmation/queue_20261102T220029_407651+0900/`;예정 출력: 같은 상위폴더 `campaign_after_dec_20261102T220029_407651+0900/`. 준비검증9개+실제공유lock제어 및 validation-only 기능검증 PASS,본 MC0. 실패/미완료를 DONE으로 바꾸지 않는다. 사용자 후속 수동 확인 시 실제 결과를 분석·게시한다.

## EXP-20261102-02 — 작은 DEC g/L의 fresh fixed2000 확인

**최신 사용자 승인 자원 전환: DRAINING → 최대63 workers / RAM·AS 상한 없음.** 기존 완료confirmation1152개+benchmark1개를 보존하고 진행 중16chunk를 마무리한 후 같은 run의 미완료ID만 이어간다. [전환 코드/검증](2026-11-02_dec_resource_resume/README.md). 기존 native 소스107개,행렬,고정12셀×2000,seed/namespace 불변;재개 검증5개 PASS. CPU1개예약/디스크보호 유지,전체·단계시간상한없음. 실제 전환 상태는 run/resource_changes/20261102_63_workers_unlimited_RAM의 drained/continuation/transition_failure receipt를 따른다. 아래16worker/RAM16GiB 시작 기록은 역사적 조건이다.

**RUNNING — 2026-11-02 16:54:49 KST.** [실행 manifest](runs/EXP-20261102-02_dec_small_group_confirmation/campaign_20261102T165449_993381+0900/manifest.json), PID2318637/start_tick1936053149,16workers/RAM16GiB/전체·단계시간상한없음. 검증 후 고정12셀×2000을 실행하며 완료·부분·실패는 실제 receipt로 판정한다. 종료 후 결과 검증/분석/게시 예정.

**2026-11-02 최신 승인: AGENT_EXECUTION_REQUESTED.** 사용자가 에이전트에게 직접 전체 실행하고 종료 후 정리·push하도록 지시했다. 아래 수동 실행 대기 문구를 대체하며 고정12셀/각2000회/시간 상한 없음/기존 자원 보호 조건은 유지한다. 실제 상태와 경로는 실행 기록으로 갱신한다.

**APPROVED / IMPLEMENTED_FOR_MANUAL_LAUNCH — 본 MC NOT_STARTED.** 사용자가 DEC64/L1에서 수행한 비교를 작은 g/L에서도 요청했고, 이후 앞으로1회 최대 실행 시간 상한을 폐지했다. [코드/실행 안내](2026-11-02_dec_small_group_confirmation/README.md), [설정](2026-11-02_dec_small_group_confirmation/config.json). EXP-20261102-01은 별도 read-only ledger 제안으로 유지한다.

기본12셀 g2/4/8 × L1/2/4/8,모두 결과와 무관하게 사전고정하고 각 independent fresh fixed2000을 수행한다. 4096² fresh uniform signed INT8 W/x, CS-1 graph-IID proxy p1.7e-6,완성곱/전체reduction PuM,exact T0/별도정정기/no retry/whole raw DUE/원자적DATA+CHECK feedback. M0 natural no-check, M1 correction-off diagnostic, P0 DEC를 분리한다. 작은 g는 compact-prefix4 행렬이며 g64 moment4와 같은 행렬이 아니다. 셀끼리 공유한 fresh W/x를 독립 표본으로 합치지 않고 기존n16/128도 합치지 않는다.

각 셀 quality1/2/3%와 단측95% exact CP/n2000,root/innovation 및 모든 event envelope 감사,사전고정 benchmark0 한 건의 full-node reconstruction,확인표본2000개 전체의 M0/M1/P0group/global MODEL8000records를 저장한다. g2/4/8 shared/pipeline40bit queue16 circuit의 실제 검증/정확hash binding 재사용 또는 합성을 수행한다. generic primitive/MODEL과 native/PDK/물리BER/achieved frequency는 구분한다. 코드/matrix/seed/hash/실행상태/CI가 맞지 않으면 FAIL/PARTIAL이다.

**전체/stage/tool wall-clock 상한 없음, 시간 기반 admission 없음.** 최대16 one-thread workers,논리CPU2개예약,aggregate RAM16GiB,각셀output20GiB/전체240GiB/free disk20GiB를 유지한다. 기존n1 크기상 약40–60GiB 전체 출력 예상이나 보장은 아니다. 소스/build는 공유하며 run마다 복제하지 않는다. 자원/사용자취소/검증실패는 원본과 완료부분을 보존하고 중단하며 자동재시도/재개하지 않는다. 사용자가 `./run`으로 본 실험을 시작한다. 이번 작업은 구현·빌드·경량 검증과 코드 게시이며 본 MC 시작/새 scheduler 변경은 하지 않는다.

## EXP-20261101-01 — CS-1 SEC/DEC/TEC 완전 PuD g/L 확장

**PARTIAL_WITH_PRESERVED_RESULTS — 원래 batch 종료, 독립 사후 감사 PASS (2026-11-02 05:17KST).** 5869회/17607개출력; freshheldout SECg4/L1·DECg64/L1 각2000완료. SEC1/2%·DEC1/2/3%의99%목표pointwise배제,SEC3%미해결;TECheldout미배정. DEC64MODEL8000records,DEC g4/g8 신규4합성+SEC/TEC6해시검증재사용. DEC64/51bit의matchedRTL/area는없다. 원래auditTIME_CAP/95frozen source/raw8150불변을보존하고동일3deep표본을포함한사후감사PASS;newMC/restart/deadlineextension0. [분석](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) · [요약](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) · [후속미실행제안](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md). 아래미실행인계문구는역사적등록이다.

4K² signed INT8 complete-product/full-PUM balanced tree, T0/no retry/whole raw DUE; SEC/DEC/TEC와 g2/4/8/16/32/64, L1..4096의2의 거듭제곱.234셀 중 SEC/작은TEC 재검증117, DEC 구현 gate78, 큰TEC 미지원39.93개 coarse 요청, n16→독립n128→독립fixedn2000. 실행 전 code/precision/stateful feedback/independent audit를 통과해야 하며 모든 셀의 실제 측정/미실행 상태를 보고한다. DEC 구조 사전검사는 MC 또는 통합 decoder 검증을 대신하지 않는다.

최적화는 추가 지연·실제 정정/피드백 횟수·회로 크기, 판정은1/2/3% 상대L2의99% 확률(셀별 단측95% CP 하한). Canonical M0 invariance와 M1/P0 별도 상태 경로를 보존한다. 같은 W/x·중복 baseline을 독립 표본으로 합치지 않는다.

서버 수동 실행1회 최대6h/worker16/RAM16GiB/raw20GiB, stage별 실제 benchmark 기반 admission. bounded streaming timing, 품질 결과 선저장; 제한에서 PARTIAL 보존. 이번 반영으로 새 MC/서버 프로세스/자동 재개/scheduler를 시작하지 않았다. 아래 EXP31-03 및 이전 두-p 계획/결과는 역사적 상태로 보존하며 신규 주 실험은 이 항목이 우선한다.

## EXP-20261031-03 — fully-PUM tree quality, latency, repair frequency and corrector area

**Current status: PARTIAL_WITH_PRESERVED_RESULTS (2026-11-01); saved-evidence audit PASS.** One original6h launch is finished. Completed1,325 discovery attempts/3,975 outputs; heldout n2000 NOT_STARTED after timing-screen MemoryError; Stage0 original IDs3/16. Within the unchanged deadline, raw-only postprocessing completed5,300 MODEL records and6/6 actual generic RTL variants, all independently verified. No new MC/restart/budget extension. [Results](runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md), [summary](runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json), [PROPOSED_NOT_LAUNCHED continuation](runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md). Earlier proposal wording below is historical; no99% quality/native/physical-area certificate. EXP31-02 remains unchanged.

- [Decision question, evidence gap and implemented analytical preflight](2026-10-31_pum_tree_latency_area/README.md)
- [Concrete VSC implementation and bounded execution contract](2026-10-31_pum_tree_latency_area/VSC_TASK.md)
- [Initial SEC/TEC points, resource/quality/timing/RTL configuration](2026-10-31_pum_tree_latency_area/config.json)
- [Analytical result, NOT MC/native/synthesis](2026-10-31_pum_tree_latency_area/preflight_result.json)

**Goal:** all signed products AND all reduction operations in PUM, trusted external T0 verifier/corrector, final relativeL2<=1/2/3% with99% probability. Optimize latency increment and P99, actual repair/feedback operations and total normal+alarm+buffer/control circuit area. g,L alone and capture bytes are not the primary costs.

**Why separate:** EXP31-02's inspected22:07KST frozen selection omitted hierarchy and both TEC nominees due to runtime budget. Its hierarchy SECg8/L4,p2.6e-6 refinement1% rate is48/128, not the external-merge4/4 pilot. Its reporter leaves native cycles, area and finite service OPEN. Inspect current completion/audit before reuse; preserve the active predecessor's exact plan/seeds/budget.

**Plan:** hierarchy-primary expanded g,L search; pilot16/cell up to64 producers; refinement64 up to12; fresh frozen2000 up to8 producers with reserved strength/channel nomination coverage plus distinct2/3% cost points and runtime admission before heldout. Counterfactual M0/M1/P0 states remain distinct; all upper merges/root checked. Fixed normal DAG plus sparse alarms supports finite-queue scheduling; synthesize actual integer normal/solve/protocol/buffer logic with common constraints. Illustrative timing is MODEL; unavailable PDK/native fields are not fabricated.

**Resources/output:** one explicit launch6h,8 default/16 maximum one-thread workers,reserve2 CPUs,20GiB; no automatic concurrent start with predecessor or cap extension. Preserve PARTIAL at limits. Outputs under `30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/<unique-run-id>/`. No scheduler changes and no canonical architecture adoption.


### 2026-11-01 user-requested g,L expansion

**2026-11-01 user-requested search expansion:** retain g4/L2 as a reference, and compare other g,L independently. SEC candidates g2/4/8/16/32/64; supported compact TEC g2/4/8; L1/2/4/8/16/32/64/128/256/512 for both. Larger-gTEC16/32/64 is conditional UNAVAILABLE_DECODER pending exact implementation gates. The new machine-readable search catalogue contains180 supported p-specific candidates and60 unavailable conditional cells;60 coarse pilot requests are selected. Producer caps are now64 pilot/12 refinement/8 heldout, while per-cell n16/64/2000 and the6h/16-worker/20GiB maximum remain unchanged. Actual allocation depends on runtime admission; report unrun cells rather than treating them as failures. This updates the proposed EXP31-03 plan only, not any result or completed EXP31-02 run.

[Full candidate catalogue](2026-10-31_pum_tree_latency_area/search_plan.json) records requested versus adaptive/unavailable cells. All catalogue MC counts are zero until execution. Compare both axes and return per1/2/3% confidence and latency/repair/area frontiers; g1 remains excluded. No automatic run or budget extension follows from this update.


### 2026-11-01 Synthesis refinement — inherited-state audit within EXP-20261031-03

**Status remains PROPOSED; no new EXP ID, launch, sample, or budget extension.** This is ONE Stage0 diagnostic/observability slice of the existing item, following [today's synthesis](../10_workspace/nightly/2026-11-01_04_summary_pum_tree_inheritance_latency_gate.md) and all three nightly passes. The predecessor is now DONE_BOUNDED; the older RUNNING source snapshot remains historical provenance. Do not restart or modify EXP31-02.

**Decision question / priority:** HIGH. Does the actual fully-PUM producer's root residual arise mainly from new upper arithmetic, inherited valid-wrong codewords, or post-DUE decisions that turn CHECK error into DATA error? How much reported CORRECTED work repairs only an already wrong baseline? These observations select local SEC/TEC protection, a DUE-provenance ablation, or a trusted DATA cut; alarm/repair counts alone do not answer quality.

**Dependencies and exact configurations:** immutable EXP31-02 source/build/K/fault-graph/profile/seed records, existing hierarchy refinement case M=N4096, signed INT8 fresh joint fullrange W/x, balanced growing-level-width complete-Wx tree, SEC g8/r2/t1/L4, p2.6e-6, every upper merge/root checked, T0/no retry/original whole-tuple raw DUE. Preserve actual DATA AND CHECK feedback and committed-child readiness. Use source-model `design.py` blob `08ad98c76b95bd4074ac4a0c59956fe71024a81d` only after matching the actual producer's code matrix:
K=[ones8; -4,-3,-2,-1,1,2,3,4], H=[K|-I2].
Do NOT substitute the reports' illustrative positive-node g8 matrix. The existing full campaign's TEC g4/r6/t3/L2,p2.6e-6 remains a separately qualified fallback with the pinned compact K, not a stronger root magically supplied with pristine checks. Per-cell SEC/TEC sample sizes remain pilot16/refinement64/heldout2000; producer-allocation caps follow the user's expanded g,L grid above. This Stage0 diagnostic does not change those allocations or the6h/20GiB limits.

**Precision:** preserve saved execution/capture/publication widths and every growing parent field; exact reference syndromes/support/ranges and offline squared norms use BigInt/Python int or independently proved bounds. With the stated signed28-bit DATA and31/33-bit CHECK interface, the pinned SEC K gives syndrome ranges[-2147483647,2147483640] and[-6979321845,6979321846], requiring32/34 signed bits. This is not a universal solver/feedback-width bound. The report's35-bit example assumes another positive-locator K and is not a production bug. Derive locator/TEC/intermediate and arbitrary CHILD-word additions independently; never silently truncate a host-valid candidate at commit.

**A. Fixed tiny controls, not fault-frequency estimates.** Independent exact SEC reference on K above, tuple order8 DATA then2 CHECK, intended errors zero unless stated:
- Both children DATA-exact: A check errors(1,16), B(16,1), both DUE. Healthy merge gives checks(17,17); baseline corrects DATA at locator+1 (fifth DATA field) by+17 and emits a wrong valid codeword. A sticky-DUE correction bypass returns the raw parent and keeps DATA exact.
- Healing: A DATA errors(1,1,0..), B(3,-1,0..), checks0, each DUE; healthy sum(4,0,..) is corrected exactly. The bypass retains DATA error4, demonstrating harm.
- Valid-wrong inheritance: DATA error1 at locator+1, CHECK errors(1,1), syndrome0; healthy ancestor PASS preserves it. Adding a supported DATA error2 at locator-4 is locally corrected while original error1 remains.
- Clean/supported single DATA and CHECK controls; original raw snapshot survives a failed tentative decoder mutation; no partial patch on DUE. Translate to nonzero intended codewords where numerical scoring is illustrated.
Reference-control injection is at declared tuple coordinates, NOT an assertion of physical MAJ-site reachability or empirical rates. A history flag is proposed metadata, not a certified erasure location. The baseline's policy is unchanged. If an independent fresh-check diagnostic is included, show that an ordinary bounded decoder can absorb it as a check error; do not credit detection alone with improved output quality under raw return.

**B. Bounded actual-path attribution / trial and seed contract.** Freeze the first16 logical trial IDs of the EXISTING named hierarchy SEC refinement profile in original frozen ID order, before reading their outcomes; no choice of16 failures or cheap traces. Preserve all W/x/fault namespace/IDs, original offsets/fragments and exact integer seeds/site identities from saved metadata. Record list and source hashes. Reused/replayed trials add ZERO independent samples; no new RNG or p sweep. If fewer IDs can be reconstructed within the cap, report the exact missing IDs and granularity, not a statistical rate.

Prefer available lossless state. Where deterministic replay is necessary and approved, reproduce those same semantic MAJ draws on each path's ACTUAL operands. One fault flips one active-bitline sense result and consistently writes it to all three TRA operand cells once, persisting until overwrite. All data/check product/add/upper-merge MAJs remain faultable. W/x/control, COPY/MOV/NOT, capture, external verifier/corrector/feedback remain healthy but charged; no selector/control/storage or permanent-lane panel. M1/P0 are separate state paths after feedback; never copy M1/P0 numeric additive errors onto the other's operands or replace inherited children with gold.

Use implicit deterministic DAG and sparse diagnostic ancestry/replay references. For node v score intended subtree tuple c_v, actual committed child tuples, original raw/candidate/committed tuple, status, changed DATA/CHECK, full commit and future-consumed state. Offline epsilon_v=committed_v-c_v; eta_v=raw_v-(committed_left+committed_right); syndrome pair(u,s) with epsilon=(u,Ku-s). Reconcile
epsilon_raw=epsilon_left+epsilon_right+eta and
xi_v=(epsilon_v-epsilon_left-epsilon_right)_DATA,
then root DATA residual=sum_v xi_v.
Follow necessary zero-syndrome PASS ancestors; alarm-only logs miss valid-wrong inheritance. Gold is scoring-only, never a decoder/scheduler/runtime flag.

Record per-level DATA-exact/CHECK-bad DUE, DATA-wrong DUE, valid-wrong PASS, true subtree restoration, local repair around a wrong baseline, and parent-created DATA error from inherited checks. Preserve signed root sums and energy/cross terms. Score exact1/2/3% using10000E<=Q,2500E<=Q,10000E<=9Q; Q0 requires E0. Status or Q>t is not a numerical result. Existing48/128 refinement is not explained merely by the existence of a toy witness.

**C. Link the SAME record to latency/circuit work.** Separate all normal checks, nonzero-syndrome alarms, solver candidates, CORRECTED actions, gold-confirmed repairs, changed fields, DUE, full commits and potentially bypassed ancestors. Supply actual readiness/response/commit identities to the planned finite-service replay. Count ordinary PASS demand through the DAG without dense logs. Queue/control/retained-tuple state and DATA/CHECK feedback are part of area and critical paths. C/(P*f), support counts and checked depth are work scales, not measured added latency or silicon area.

The baseline classification is NOT a guarded/cut-policy success rate. A full DUE-history counterfactual needs its own changed operands and matched semantic draws; a DATA-only trusted cut removes above-cut corrections/healing and changes its M0 graph. Those broader implementations are not auto-added by this slice.

**Resources:** all work is after daytime approval and deducted from the existing6h/20GiB launch budget, never an extra launch. Tiny reference gate<=60s; availability/hash/reconstruction gate<=120s; maximum16 exact diagnostic replays/attribution<=900s, one worker/thread,<=2GiB aggregate RAM,<=128MiB new compact diagnostic output. Complete runtime/record volume UNKNOWN. Reuse verified existing functional binary/cache, no native/gem5/RTL/GPU build in this slice; unavailable instrumentation/state must yield a gap receipt. Stop truthfully at any cap. The later proposed quality/latency/RTL campaign remains unstarted until explicitly launched; its original resource and approval boundaries are preserved.

**Decision criteria:** require all tiny invariants, no-fault/source/profile/count consistency, complete raw-DUE immutability and full-state publication, exact recurrence/telescoping/root norm reconciliation, and event-enabled versus disabled equality on matched controls. Otherwise FAIL/PARTIAL with exact mismatch; no golden repair or silently omitted ancestry. If inherited valid-wrong or harmful post-DUE actions dominate the audited root residual, more same-H ancestor service alone is not a remedy; if fresh upper arithmetic dominates with exact inherited states, upper protection/service may be useful. Pursue a DUE-history policy only after comparing lost healing and unflagged escapes. Retain the measured external DATA endpoint if all-PUM quality/latency/area remains unfavorable. Diagnostic16 is neither a P99 latency estimate nor99% quality certification.

**Required future path:** `30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/<unique-run-id>/audit/inherited_state_v1/`.
Save approved-slice/config, pinned K/source/build/profile/seed list, reference_controls.json, availability_missing_ancestry.json, lossless state/replay hashes, per_level_inheritance_and_local_repairs.csv, telescoping_and_root_quality.json, normal_alarm_commit_service.csv, proposed_policy_screen.md, resources.json and reproduction commands. No billions of dense PASS rows. This updates PROPOSED EXP31-03 only; no proposal is promoted or result fabricated.

## EXP-20261031-02 — SEC-first4K² architecture/g,L frontier

**Status: DONE_BOUNDED at2026-11-01 01:18:01 KST; reporting PASS and independent postrun audit PASS.** The user explicitly authorized execution and push on2026-10-31. All five functional engines were implemented and validated; the selected bounded campaign completed under its original6h/16-worker cap.

- [Research, measured pilot and source distinctions](2026-10-31_architecture_sec_tec_frontier/README.md)
- [Concrete VSC implementation/execution contract](2026-10-31_architecture_sec_tec_frontier/VSC_TASK.md)
- [Search, p provenance and resource configuration](2026-10-31_architecture_sec_tec_frontier/config.json)
- [Code/cost/sufficient-bound model](2026-10-31_architecture_sec_tec_frontier/design.py)
- [Lossless pilot records](2026-10-31_architecture_sec_tec_frontier/pilot/all_trials.jsonl.gz)

**Goal:**4K² signedINT8, SEC preferred and TEC fallback/comparison, find large-g/L low-cost configurations supporting final relativeL2<=1/2/3% with99% probability. M0 failure is measured, not assumed. INT/T0, no retry, DUE whole original tuple, healthy MOV/COPY and external corrector remain explicit assumptions. External aggregation and fully internal reduction are separate architecture arms.

**Historical discovery:**8 noisy profiles×4 attempts=32, plus3p0; all saved output/count audits and4 independent full4K² NumPy gold checks PASS. SEC g8/L4, complete products/PuD block trees/healthy external block merge, gives4/4 at all cuts for p1.7e-6 and2.6e-6 graph-IID proxies; M0 gives0/4 each. No99% confirmation.9.2e-5 remains Base; do not call it CS-1. Preserve all failures and wrong-accepted labels.

**Implementation:** all five long engines passed independent code/primitive/decoder/fault/state-feedback and actual production-CLI gates, plus full4K² p0 controls with an independently regenerated gold fixture. Compact TEC is available at g2/4/8; g16/32/64 TEC remains UNAVAILABLE. No automatic reuse of one policy's future state after correction; no unchecked final PuD merge. Distinguish B fromL and bit(KW) fromKbit(W). MAJ5 Pe cannot be borrowed from MAJ3 without an explicit assumption.

**Bounded execution:** staged32-attempt pilot (cap72producers),128-attempt refinement (cap24), frozen independent2000-attempt confirmation (cap8 producers); benchmark first, default8/cap16 workers subject to affinity/memory,6h wall and20GiB outputs. Stop PARTIAL with preserved records. Multiple policy outputs or replay fragments are not independent samples. Use exact pointwise95% bounds, and predeclare a family for simultaneous claims.

**Completed execution:**13,503 joint attempts /40,509 paired outputs;72 initial+7 neighbor benchmarks,59x32 pilot,12SECx128 refinement,5SECx2000 confirmation. All918 chunks completed;0 execution failures/partials/duplicates. [Korean analysis](runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md) · [audit](runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json). Low-p WxSECg8/L2 supports99% at1/2/3% (1994/1998/2000 of2000); high-p WxSECg16/L4 supports3%, leaves2% unresolved, excludes1%. Both MVSECg32/B128/L512 and high-p prefixSECg16/L16 give0/2000 atall cuts. Every heldout P0 has some residual; numerical quality and exact recovery differ. High-p SEC1% and all TEC99% frontiers remain unconfirmed. TEC is n32 only; plane/population/secondary-p controls n1 only; no hierarchy heldout. Negative outcomes and scope gaps are preserved.

**Output:** `30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/<unique-run-id>/`. Publish implementation/config/validation, raw provenance, actual quality and cost frontiers after reconciliation. Native/physical/model claims stay OPEN. No existing scheduler or other campaign is modified.

## 2026-10-30 latest approved execution — EXP-20261030-03

**DONE_BOUNDED — functional execution complete2026-10-30; full independent postrun audit PASS22:17:46 KST:** [Small-g / large-L DEC–TEC quality frontier](2026-10-30_dec_tec_quality_frontier/README.md) · [Original execution task](2026-10-30_dec_tec_quality_frontier/VSC_TASK.md) · [Configuration](2026-10-30_dec_tec_quality_frontier/config.json) · [actual manifest](runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/manifest.json) · [analysis](runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md).

Executed51,788 unique physical attempts /114,668 policy outputs: safety1,404, pilot3,584, reconciled refinement4,800 (48 protected+27 M0,64 each), heldout42,000 (12 protected+9 shared M0,2,000 each). Four completed duplicate fragment replays were verified and excluded from statistical sample counts. Original cap/partial states and frozen plans remain preserved. Original sampling kernel/backend/decoder/seeds are unchanged; the exact postrun reporter cost-key repair is recorded separately. The full audit receipt is [here](runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json).

Named uniform/fullrange/g1/p9.2e-5 heldout examples: C/256² DEC L2, C/256² TEC L1, B/256² TEC L4 and C/1024² TEC L4 confirm99% final1%-quality pointwise; C/256² TEC L8 confirms95/90%. A/256² DEC and TEC L1 fail the requested90/95/99% targets in these measured conditions. Every heldout M0/M1 row has0/2,000 quality successes. The three larger shapes have64-attempt exploratory evidence only. These results neither certify untested L/g/populations nor native timing, silicon area, physical reliability or real-model accuracy. Remaining broad-grid/native/model cells stay OPEN; no experiment/scheduler scope is expanded.

- **Authorization:** user explicitly asks for DEC/TEC1% final-output success boundaries, preferring small g / large L, and for VSC GPT to run the experiment via a GitHub handoff; follow-up explicitly adds no-correction comparisons.
- **Question:** for each architecture/shape/input population/p, which small g and large L reach99/95/90% probability of final relative L2<=1%, at what compute/data/external-corrector cost?
- **Primary:** complete signed WX products, fresh L-term segments, T0 external DEC(r4)/TEC(r6), no retry, DUE raw passthrough. Separate bitplane and external-product-merge comparisons. g1/2/4 primary, g8 reference; L powers1..256/finalN plus local integer refinement. No assumed quality monotonicity or radius-only pruning.
- **Mandatory baselines:** true no-check M0 and same-trace correction-off M1. Original raw-passthrough policy and optional corrected-candidate range-guard ablation remain separate. Gold is evaluation-only.
- **Evidence prepared:** conditional analytical bitplane bounds/costs and existing signed M4N16g4L4 fixed-F no-correction reanalysis. These do not complete the new large-matrix frontier.
- **Stages:** correctness/primitive/decoder/cost validation; bounded anchor pilot256²; selected1024² and4096²/16384x4096/4096x16384 frontier exploration; frozen held-out confirmation with declared populations/CI. No FP/GPU/native/RTL/C2M prerequisites.
- **Resources:** default4 workers, maximum63 subject to affinity/core_config/memory; bounded stage and total budgets in VSC_TASK/config; stop truthfully at PARTIAL. No scheduler change.
- **Output:** `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/<unique-run-id>/`, actual final residual/quality curves with M0/M1/DEC/TEC, confidence and cost Pareto tables, validation/provenance, negative results and reproducible commands. Publish code/results/analysis to main after reconciliation; do not overwrite prior runs.

This entry supersedes older exact-only/no-new-campaign notices only for this explicitly approved task. All existing results, independent approvals and historical entries remain preserved.

## 2026-10-29 quality-aware follow-up — first retained-case slice completed 2026-10-30; later stages PROPOSED

The user requested saving the latest discussion and experiment/implementation direction. [Full plan](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) records numeric/model-quality and yield evaluation while preserving INT/T=0/external correction/no PIEC retry and SEC–QEC.

**Scoped execution update:** the user approved EXP-20261030-01 on2026-10-30. The existing signed M4 TEC case was replayed for1,001 original trials with unchanged binary/input/sites and4,004 independent checkpoint decoder matches. [Code/results](2026-10-30_residual_callback_accounting/README.md). Returned residuals were zero in this subset, while DUE reduced yield; raw predecode tails were large. Full live-prefix/native service and later model-sensitivity stages remain OPEN/PROPOSED. The original §8-A residual/return task is completed only for this frozen case; no wider architecture or BER campaign is implied.

Later model sensitivity, bit-frontier, LSB/MSB and cost stages are a staged plan, not multiple newly approved jobs. Keep P(return∧quality_pass) distinct from P(quality_pass|return), and preserve exact SDC/miscorrection labels even for numerically tolerable results. Candidate 1% E2/0.5%p accuracy loss are not established thresholds. Original queue entries and completed evidence below retain their status.

## Current research-priority notice — 2026-10-29 user direction

**Primary nightly deliverable: exact T=0 PuD, separate-corrector M,N,t,g,L selection table and rule.** [Focused handoff](../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md). PuD-executed correction is a later/occasional fallback; T>0 is deferred. Include wide checks, completed-term checkpoints and external capture/check/correction/writeback/queue costs. Deliver the analytical/parametric comparison before opening new code/architecture campaigns.

This notice changes research priority, not existing execution status or approval. EXP27-02/03/04 partial/completed subgates, EXP28-02 analytical DONE and all original evidence stay intact. EXP28-01/29-01 stay PROPOSED: use only relevant baseline width/term/restoration material for this question; their optional PuD/cone/Pascal/BIT/CRT packages are not adopted or automatic prerequisites. Existing PIM61+3/C2M work is separate and not a prerequisite to selecting g,L.

No new EXP-ID or heavy run is created by this handoff. Reuse compatible existing evidence; only propose a bounded follow-up if a named missing quantity changes the g,L decision. Any new broader architecture remains secondary pending a separate decision. Scheduler unchanged.

This file is the handoff between research reasoning and heavy Linux-server execution.

## Status values
- `PROPOSED` — generated by nightly/daytime research; not yet approved to run.
- `APPROVED` — user approved; ready for VS Code Codex/Linux execution.
- `RUNNING` — currently executing on the server.
- `DONE` — completed; results are under `30_experiments/YYYY-MM-DD_<campaign>/runs/`.
- `BLOCKED` — cannot run until a dependency/problem is resolved.
- `REJECTED` — reviewed and intentionally not run.

## Rules
1. A queued experiment must answer a concrete research/design question.
2. It must state what outcome would change a design decision; "just sweep everything" is not sufficient.
3. Nightly automation may add `PROPOSED` entries, but must not mark them `APPROVED`.
4. Heavy/long/server-specific work is executed by the user's VS Code Codex on the Linux server unless the workflow is explicitly automated later.
5. Completed experiments must link to a reproducible run directory.
6. Negative results remain valuable evidence.

---

## 2026-10-28 PuDGhost BER analysis and native C2M separation

### EXP-20261028-02 — Output-symbol cadence forecast at screened-MAJ reference BER

- **Status: DONE for analytical calculation and source verification only.** Native functional continuation below is **PROPOSED**, not launched or automatically approved by this publication request.
- User request: PuDGhost9.2e-5, MIMDRAM vs native C2M **without XOR-ECC**, expected SEC/DEC/TEC/QEC partial-output correction; analyze C2M XOR-ECC afterwards and save discussion.
- [Detailed discussion](../10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md) · [Code/results](2026-10-28_pudghost_ber_analysis/README.md) · [VSC specification](2026-10-28_pudghost_ber_analysis/VSC_TASK.md).
- Completed: source condition audit, uniform-all-rowops/MAJ-only exposure calculations, g4/8/16/32 ideal-code cadence/whole-job denominators, C2M host virtualJ1001 prefix validation, uniform XOR counterexample and paper-pattern truth-table sensitivity, independent SciPy/Boolean checks.
- Not completed: physical/native C2M trace and carry mask/flush costs, functional output corruption, actual PIEC/rowECC decoding and SDC, calibrated native throughput. Ideal-code predictions are not experiment success claims.
- Decision impact: if measured output propagation is far below exposure, longer checkpoints may be feasible; if scalar-p forecasts survive, g8 TEC/QEC complete-term checkpoints do not meet whole99.9% at this p. Checksum width/occupancy/correction costs must decide candidate feasibility.
- Preserve EXP27-02's same-MIMDRAM C2M_ECC_adapted comparison and EXP28-01's original status. A new native C2M RAW analysis does not rename old adapter results or authorize a C2M+PIEC campaign.

## 2026-10-27 user-approved execution request — current

The user requested detailed immediate GitHub handoff to VS Code GPT and then explicitly requested implementation, repeated validation and launch on this Linux server, with at most63 CPU workers. [Start here](2026-10-27_pum_throughput_ber_request/README.md) · [Execution/validation record](2026-10-27_pum_throughput_ber_request/EXECUTION.md). **PARTIAL completed:** all17,234 bounded-pilot jobs completed, zero job failures; native/large/precision subgates remain explicit and the whole requests are not DONE. Native build30min plus single10min resume stopped at caps; no compiler left running. Original registration was APPROVED/NOT RUN; that historical statement is not the current execution status. Existing DONE evidence and EXP-20261027-01 PROPOSED status are preserved; scheduler unchanged.

### EXP-20261027-02 — MIMDRAM+PIEC vs MIMDRAM+C2M protection throughput

- **Status:** BLOCKED with completed subgates — functional/C2M parity+replay proofs and94-job proxy pilot DONE; native build timed out at30min+10min, native full timing OPEN. A4.473% mismatch between two proxy cost paths also needs reconciliation before promotion. [Run](runs/EXP-20261027-02_pum_throughput/pilot_20261027T204548_946735+0900/manifest.json).
- **Priority:** HIGH. **Executor:** VS Code GPT/Codex on user Linux server.
- **Decision question:** On the same MIMDRAM GEMV, what compute/movement/verification/recovery overhead and exact-goodput do PIEC and C2M ECC protection impose?
- **Scope:** M0 unprotected normalization, MP_t t1/2/3/4, MC_h C2M-ECC-adapted h1/2/3. Same bit-serial arithmetic, geometry and useful W[M,K] workload. Native Johnson-counter comparison and C2M+PIEC excluded.
- **Config:** INT8 W/x, exact wide checks; tiny M4/8 K16/64, pilot M256K256, selected M1024/4096 K256/4096; banks1/4/16, finite verifier/ECC resources. [Detailed timing/adapter contract](2026-10-27_pum_throughput_ber_request/PUM_THROUGHPUT.md).
- **Dependencies:** functional primitive interpreter+gem5-CIMD/MIMDRAM feature audit, integer width agreement, C2M RCA+ECC parity lifecycle/replay proof. Proxy/native subgates separated. [VSC stages/resources](2026-10-27_pum_throughput_ber_request/VSC_TASK.md).
- **Metrics:** p0 overhead, attempts/completed useful ops/exact-goodput, latency, MAJ/AP/AAP/moves/ECC/encode/gather/reset/replay counts/bytes, finite resource utilization.
- **Success/failure:** exact p0 data, proven adapted ECC semantics, matched functional/timing counts; disclose conservative adaptation and unresolved native features. Do not fabricate performance from old C2M TableI multipliers.
- **Resources:** latest user override max63 shared CPU workers, reserveCPU63; build4 slots means sweep≤59. Pilot1h/main4h configurable; source build initial30min plus one bounded10min cache-resume, immutable attempt receipts. No GPU or scheduler.
- **Outputs:** `30_experiments/runs/EXP-20261027-02_pum_throughput/<timestamp>/`: manifest, configs/hashes, reproduction/proof, timing/operation CSV, figures, RESULT_ANALYSIS, LIMITATIONS.

### EXP-20261027-03 — PuM SEC/DEC/TEC/QEC binomial and BER sweep

- **Status:** APPROVED remaining stages; PARTIAL completed — all strengths independently verified;8,208 pilot jobs DONE (456,000 trials). Primary moment tiny and separately labeled scalable integer-RS profiles; native/large primary decoder/precision limits retained, main scaling not launched. [Run](runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/manifest.json).
- **Priority:** HIGH. **Executor:** VS Code GPT/Codex on user Linux server.
- **Decision question:** How do t1/2/3/4 strength and numeric checkpoint spacing change actual correctable PuM events, whole-GEMV success and exact-goodput under declared MAJ-bit BER?
- **Mandatory:** SEC/DEC/TEC/QEC with minimum r2/4/6/8 candidates, optional extra-reject r3/5/7/9. Verify H=[C|-I] and actual decoder including checksum faults; PIEC no retry. QEC is mandatory even if large-G native timing remains partial.
- **Config:** tinyG4/8K16/64 then pilotG16K64/256 and selectedG32/64K4096; m4/16/64/256/final as feasible; T0 primary, T>0 separate. [BER protocol](2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md).
- **Fault/sampling:** one MAJ active-bitline result opportunity per p, actual F→Qdata/Qcheck→decoder; same p grid across arms based on M0 N_ref. fixed-F f0..10 initial, tail≤1e-4 adaptive or directMC; whole C2M replay/fault-dependent paths directMC; pilot1000 trials/f split across3seeds, expand by weighted CI and budget.
- **Metrics:** whole-GEMV exact accepted, conditional data correction/codeword restoration/checksum-only, masking, DUE/SDC/miscorrection, F→Q, tail/95%CI; conditional correction not equated to exact_accepted.
- **Success/failure:** all t verified tiny; no arithmetic overflow or oracle Q≤t decoder; fixed-N reweight validated against MC; 99% claim requires lowerCI≥.99 with tail accounting, otherwise report measured limit/partial.
- **Resources:** CPU; adaptive bounded stages per VSC task. QEC >64bit and scalable decoder are explicit gates.
- **Outputs:** `30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/<timestamp>/`: code proof, manifests, propagation/strata/reweighted/directMC/CI CSV, figures, analysis/limits.

### EXP-20261027-04 — PIM61+3 simulator-independent binomial and BER

- **Status:** APPROVED remaining stages; PARTIAL completed —61+3 proof/independent full-owner validation passed;8,932 accumulator/storage/permanent-lane pilot jobs DONE (307,460 independently replayed trials). No native PIM selection/timing; main scaling not launched. [Run](runs/EXP-20261027-04_pim_binomial_ber/pilot_20261027T204551_335094+0900/manifest.json).
- **Priority:** HIGH. **Executor:** VS Code GPT/Codex on user Linux server.
- **Decision question:** In the target 61+3 integer GEMV mapping, how do declared accumulator/storage bit errors and a persistent physical lane propagate into group symbols and actual SECDED outcomes?
- **Scope:** functional integer engine only. **PIM simulator selection/installation and native throughput deferred**. Keep 16banks×1PU/bank×4lanes, G61r3; no extra dedicated checksum MAC lanes, no erasure/FP. Concurrent64lane execution is unproven.
- **Config:** K64/256/4096, M61/122/244/4096, actual ownership/limb visits, exact H/widths, data/check faults. PanelA iid MAC accumulator-result bit; PanelB persistent lane0..63 over full GEMV; PanelC stored W/R bit/window persistent until rewrite. Separate units and denominators.
- **Sampling/metrics:** fixed-N binomial+MC crosscheck where valid; persistent lane separate no binomial p. Report q_g, whole exact success, conditional correction, masking, DUE/SDC/miscorrection, CI/tail. [Full protocol](2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md).
- **Success/failure:** p0 exact and data/check symbol tests, actual hard-lane support tracked; no assumption q_g≤1; ideal wide-check and unverified physical mapping explicitly MODEL. No LP6/HBM throughput claim.
- **Resources:** CPU stages per VSC task; no native PIM simulator dependency.
- **Outputs:** `30_experiments/runs/EXP-20261027-04_pim_binomial_ber/<timestamp>/`: manifest/mapping, code proof, BER/strata/CI, hard-lane support, plots, analysis/limits.

---

## 2026-10-26 daytime execution reconciliation

The user authorized constructing/executing the accumulated experiments and then explicitly selected **latest r3 and common validation**. The table below is the current execution ledger for those slices and supersedes historical nightly `PROPOSED` wording for the listed completed slices only. Original proposal bodies and chronology are preserved. Native feasibility and unexecuted parts are not marked DONE.

[Reproducible launcher / exact scope](2026-10-26_backlog_validation/README.md) · [Reviewed results](2026-10-26_backlog_validation/RESULT_ANALYSIS.md) · [Final run with automatic analysis](2026-10-26_backlog_validation/runs/20261026T161351_619472+0900/RESULT_ANALYSIS.md) · [Manifest](2026-10-26_backlog_validation/runs/20261026T161351_619472+0900/manifest.json)

| EXP | Executed slice / status | Evidence boundary or remaining work |
|---|---|---|
| 20261024-01 | **DONE** selected r3 Stage0/Stage1 MODEL; 19,899 logical checks; 5,778 MAC-fault records +27 controls | Native containment/limbs/verifier support/cost OPEN |
| 20261026-01 | **DONE** Stage0/Stage1 MODEL; 1,282,419 pure-erasure checks; 25,272 faulty policy records +45 controls | Physical diagnosis GIVEN, native routing OPEN |
| 20261024-02 | **DONE** common-word/transfer MODEL; 13,936 logical +2,112 transfer records; 46 boundaries | Native acceptance/encode/commit/source retention OPEN; opaque N 186 UNAVAILABLE |
| 20261026-02 | **DONE** declared complete-slot MODEL; 6,174 windows +12 adverse controls | 72 outside-envelope CONTIG wrong accepts retained; actual footprints/cost OPEN |
| 20261019-01 | **DONE** static StageA/R0; 129,600 method records +78 reused/control records | Optional old chronology/recurrence integration not run |
| 20261018-01 | **DONE** audit-MAC StageA; 1,116 records; selected freshness/authority gates | Unsafe U false writes 12; safe write 0; full StageB/C/watch not run |
| 20261013-01 | **DONE** Part B; 24,600 byte-code mutations +5 witnesses; overall native/trace gate **PARTIAL** | Part A native OPEN; Part C NOT EXECUTED, only165/2,055 requested physical traces retained |
| 20261022-01 | **DONE** scalar Boolean arithmetic subgate336; overall schedule gate **PARTIAL** | Complete G4 S/A/V graph, primitive/source-epoch matrices and native commands not executed |
| 20261021-01 | **DONE** analytical56 access geometries + selected shared causal gates | Old r2 query/recurrence matrix excluded from this execution |
| 20261014/17/23 | **EXCLUDED FROM THIS EXECUTION** r2-exclusive large matrices | User selected latest r3/common scope; proposals not falsely marked DONE |
| 20261008-03 | **DEFERRED** unchanged | FP/T calibration and task-quality work not executed |

All 10 selected software stages passed independent replay. [18 unit tests](2026-10-26_backlog_validation/validation/unit_tests.log) and [UBSAN r3 gate/MAC validation](2026-10-26_backlog_validation/runs/20261026T160502_405648+0900/manifest.json) passed. Repeated runs and paired policy/method records are not independent physical fault samples. Source/reference/verifier/control/retention/correction/publication assumptions and missing native interfaces remain explicit.

Historical October26 reports correctly described their then-missing Explore input. At this execution's main HEAD4296b9b the Explore report is present; historical PARTIAL labels are preserved as chronology, not asserted to describe current file availability. No canonical design/FP/T promotion or remote publication follows from this run.

---

## Template

### EXP-YYYYMMDD-NN — Short title

- **Status:** PROPOSED
- **Priority:** HIGH / MEDIUM / LOW
- **Proposed by:** Nightly 07:00 synthesis / Daytime discussion / Other
- **Decision question:** What specific research/design decision does this resolve?
- **Why now:** Why is this the highest-value experiment?
- **Executor:** VS Code Codex @ Linux server
- **Estimated resource/runtime:** Unknown or best estimate
- **Dependencies:** Code, simulator, data, prior experiment, etc.
- **Related files:** Nightly report / active note / design note

#### Configuration
- Architecture:
- Workload/kernel:
- Precision:
- Group/checksum configuration:
- Fault model:
- Fault location:
- Fault persistence:
- Parameter sweep:
- Seeds/trials:

#### Metrics
- Corrected / CE:
- Detected + Retry / DUE:
- SDC:
- Miscorrection:
- Performance / latency / storage / area / energy if relevant:

#### Success / failure criteria
State the quantitative or logical outcome that supports/rejects the candidate design.

#### Expected decision impact
Examples:
- Keep G=32 if ...
- Reject r=2 if ...
- Promote candidate B if ...

#### Required outputs
- Run directory: `30_experiments/YYYY-MM-DD_<campaign>/runs/EXP-YYYYMMDD-NN_<short-name>/`
- Required files: README, config, exact command/script, compact results, analysis, and pointers to large external artifacts if any.

#### Notes
Optional implementation details or unresolved questions.


---

### EXP-20261008-01 — MAC-lane fault to ABFT-symbol propagation

- **Status:** DONE — the specified operation-level campaign and software validation completed; physical mapping/checksum feasibility remains open.
- **Full follow-up (2026-10-08 14:37 KST):** [Parallel full](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md) completed with 15 workers; experiment/merge wall time 2.70 s. Four CSV/JSONL artifacts match the prior serial full byte-for-byte. This is a reproduction of the same seeds/tiles, not additional independent evidence. See [latest full synthesis](2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md).
- **Implementation record (2026-10-08):** User authorized implementation and necessary validation in VS Code. C++ source: `2026-10-08_mac_lane_abft_safety/src/2026-10-08_01_explore_fault_aligned_mac_lane/`. [Retained full run](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md): 1,500 tiles, all five seeds/three input families, 270,000 physical fault cases, G=4/8/16/32 and r=2/3. [Retained UBSAN validation](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/validate_20261008T142920_710360+0900/README.md). The identical-data serial full and duplicate tests were removed at the user's request; metadata and hashes are in [cleanup records](2026-10-08_mac_lane_abft_safety/CLEANUP_2026-10-08.json). See [validation report](2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md).
- **Priority:** HIGH — resolve fault-to-symbol mapping before choosing the code
- **Proposed by:** Partial 07:00 Synthesis, 2026-10-08; recovered to `main` at 11:57 KST. See the related report's recovery/reconciliation addendum.
- **Decision question:** Does a persistent faulty MAC lane corrupt at most one output per protection group, or several? Can physical grouping make single-symbol correction realistic?
- **Why now:** Scalar correction is unsafe if the physical fault creates a multi-symbol or correlated data/checksum event.
- **Executor:** VS Code Codex @ Linux server; user authorized implementation/validation on 2026-10-08.
- **Estimated resource/runtime:** CPU-only operation-level reference; executed 1,500-tile full engine in 35.23 s. Original pilot-to-scale plan is preserved in the configuration below.
- **Dependencies:** Reproducible deterministic GEMV and operation-level MAC injection reference. LPDDR6-PIM scheduler not confirmed; mark both S4/S16 mappings illustrative.
- **Related files:** 10_workspace/nightly/2026-10-08_04_summary_fault_domain_mapping.md

#### Configuration
- Architecture: S4 = four distinct MAC lanes, output j assigned to lane (j mod 4). S16 = hypothetical four PUs × four lanes, output j to distinct lane (j mod 16); do not claim physical feasibility.
- Workload/kernel: GEMV W(64×128) × x(128); deterministic k=0..127 scheduling per output row. Three independent input families: uniform signed random, one-hot x, high same-sign magnitude.
- Precision: signed INT8 W and x in [-127,127]; signed INT32 output accumulator; exact INT64 golden reference.
- Group/checksum configuration: contiguous G in {4,8,16,32}; r in {2,3}, C_j=(1,j) or (1,j,j²), local j=1..G.
- Fault model: persistent multiplier output stuck-at-0, multiplier sign inversion, accumulator output bit stuck-at-0 or stuck-at-1 for bits {0,8,16}; transient single-operation multiplier sign inversion.
- Fault location: **inside** selected physical MAC lane at multiplier-result output or accumulator update, not merely corruption of final GEMV outputs. Log exact lane, output row, k index and whether the injection changed the result.
- Fault persistence: entire tile for persistent faults; exactly one identified MAC operation for transients. Enumerate faulty lane/site/mode across specified maps. Abstract checksum-only and coupled e_z=C e_y injections are *separate synthetic scenarios*.
- Checksum implementation: compute z=(CW)x in exact wide arithmetic as an ideal verification oracle only; do not infer INT8 hardware feasibility or independent physical fault domains.
- Seeds/trials: independent tile master seeds {20261008,20261009,20261010,20261011,20261012}; target 100 tiles per seed and input family; sample 10 explicit transient operations per tile/config. Start 10-tile smoke and document feasibility/resource use before approved scale-up.

#### Metrics
- q_data wrong-output count per group; histogram q=0,1,2,>=3 and conditional probabilities by G, site, map, fault mode, persistence, input family.
- Physical-lane-to-symbol footprint; affected checksum results only for clearly labeled oracle/synthetic cases.
- Syndrome pass, CE (safe correction), DUE/retry, SDC (wrong accepted output), and *wrong accepted correction* separately; exclude injected-but-no-effect cases only with explicit denominator reporting.
- Independent no-fault invariants; seeds/trials/denominators and resource time. r/G is only a checksum-row count proxy, **not** measured area/performance/energy.

#### Success / failure criteria
- If persistent S4 lane faults generate q_data>1 for G>=8, reject unconditional *single-scalar-output* correction for those settings.
- If S16 enforces q_data<=1, this supports only a logical mapping hypothesis pending traffic, physical placement, and checksum execution feasibility.
- Any undetected correlated data/checksum wrong result falsifies unconditional detection claims. Zero observed SDC is not a proof of zero risk.

#### Expected decision impact
Choose detection-first/replay, physically aligned grouping, or vector/stripe recovery based on physical error span. Do not select r and G solely from algebraic code distance until this output is reviewed.

#### Required outputs
- Run directory: 30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/
- README.md (commit, environment, exact invocation and resource use), versioned configuration, scripts, stratified results CSV, analysis.md, and compact plots. Large traces remain outside Git with references.


### EXP-20261008-02 — Full-codeword decoder and checksum fault safety

- **Status:** DONE — million-event-per-class/config/seed full sampling, constructed cases and exhaustive checks completed; physical/FP/retry validation remains outside this software model.
- **Full execution record (2026-10-08 14:37–14:39 KST):** [Completed full run](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/README.md) sampled exactly 1,000,000 events in each of 720 class/config/seed partitions, 720,000,000 events total. Constructed 136 cases and exhaustive 2,362,624 patterns executed once. All 97 jobs, independent Python validation and source hash audits passed. [Full synthesis](2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) records small-modulus raw reconstruction failures and the newly observed 252/12,000,000 wrong field-codeword acceptances in r3/GF257/three-data faults.
- **Earlier implementation/validation record (2026-10-08):** User authorized implementation and necessary validation in VS Code. C++ source: `2026-10-08_mac_lane_abft_safety/src/2026-10-08_02_stress_lane_checksum_common_mode/`. [Retained v2 pilot](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/README.md): 720,000 sampled events across three seeds/all groups/fields/r, 136 constructed cases, and 2,362,624 exhaustive G4/GF257 patterns. [Retained UBSAN validation](2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/validate_20261008T143308_586419+0900/README.md). v2 adds raw checksum/full-codeword recovery metrics. Duplicate and obsolete runs were removed at the user's request, with metadata/hashes preserved in [cleanup records](2026-10-08_mac_lane_abft_safety/CLEANUP_2026-10-08.json). See [validation report](2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md) and [parallel validation](2026-10-08_mac_lane_abft_safety/PARALLEL_VALIDATION.md).
- **Priority:** MEDIUM — math safety baseline; conditional physical interpretation after EXP-20261008-01
- **Proposed by:** Partial 07:00 Synthesis, 2026-10-08; recovered to `main` at 11:57 KST. See the related report's recovery/reconciliation addendum.
- **Decision question:** When do 2- versus 3-checksum organizations safely correct or detect data and checksum output errors, and when do miscorrection, correlated cancellation, and modular aliases occur?
- **Why now:** Algebraic full-codeword guarantees differ from physical MAC fault tolerance and finite-precision correctness.
- **Executor:** VS Code Codex @ Linux server; implementation/validation executed under the user's 2026-10-08 instruction.
- **Measured resource/runtime:** CPU-only exact decoder; full experiment/merge wall time 99.97 s with a 63-worker pool, 106.90 s including build/reference checks/analysis. Historical 720,000-event pilot plus exhaustive checks ran in 3.60 s. Parallel and serial times use different concurrency; no serial million-event runtime was measured.
- **Dependencies:** Independent exact-arithmetic decoder; optional physical fault-pattern feeds from EXP-20261008-01.
- **Related files:** 10_workspace/nightly/2026-10-08_04_summary_fault_domain_mapping.md

#### Configuration
- Architecture: abstract full codeword H=[C|-I_r], explicitly treating checksum results as possible faulty symbols.
- Workload/kernel: grouped GEMV output/checksum symbols, representative valid signed INT32 values.
- Precision: integer-exact reference, GF(257) small exhaustive cases, GF(65521) alias study, GF(2^61-1) wide-field reference. Wide field operations need >64-bit intermediate or arbitrary precision. Do not translate algebraic claims to BF16/FP without separate calibration.
- Group/checksum configuration: G={4,8,16,32}, r=2 with C_j=(1,j), r=3 with C_j=(1,j,j²), local j=1..G.
- Fault model: one/two/three erroneous data symbols, one checksum-only, one data + one checksum, two checksum-only, common-mode e_z=C e_y, and modulus-p alias errors.
- Fault location: inject directly into data and checksum codeword symbols to isolate decoder correctness; **not** a physical MAC-lane experiment. Report that distinction.
- Fault persistence: per-event independent corruption for decoder tests, plus deterministic constructed counterexamples. Keep checksum-corruption and correlated scenarios separate.
- Error deltas: +/-1, +/-2^8, +/-2^15, +/-2^16, +/-2^31 only when before/after are signed32 valid; random valid signed32 differences; delta=65521 for p=65521 alias.
- Decode: syndrome=0 pass; nonzero syndrome correct only a *unique full-codeword one-symbol* candidate and verify the same complete codeword equations; otherwise DUE/retry.
- Seeds/trials: exhaustive up-to-two-symbol fault patterns for G=4 over GF(257) where computationally feasible; three master seeds {20261008,20261009,20261010} and **target** 1,000,000 sampled events per major fault class for other cases, subject to an approved CPU pilot and documented cost adjustments.

#### Metrics
- NE/pass correct, CE, DUE/retry, SDC/pass wrong, accepted-wrong correction; exact denominators and injected-no-visible-change counts, stratified by error positions, multiplicity, r/G, arithmetic field and seed.
- Confidence limits for finite sampling; use the approximate 3/N 95% bound only for appropriate iid zero-event trials. Algebraic assertions must be verified separately.

#### Success / failure criteria
- Construct r=2 errors +1 at output positions 1 and 3, showing false single +2 correction at position 2 can be accepted.
- For r=3, verify detection of every tested <=2-symbol nonzero error **within exact-field assumptions and valid full-codeword distance**; never claim correction of arbitrary two errors.
- Exhibit p=65521 delta 65521 alias and e_z=C e_y cancellation in both codes. If any accepted wrong result occurs, abandon any unconditional safety guarantee for that tested model.

#### Expected decision impact
Retain r=3 as a candidate for *physical cost and fault independence evaluation* only if qualified full-codeword tests pass; prefer detect-only/retry where the physical/error arithmetic assumptions do not hold.

#### Required outputs
- Run directory: 30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/
- README.md, exact script/commands, configs, assertion logs, per-class results.csv, analysis.md with counterexample traces and unresolved hardware costs.


---

### EXP-20261008-03 — Static metadata threshold calibration and end-to-end validation

- **Status:** PROPOSED — task recorded; **scheduling DEFERRED by the user** on 2026-10-08. This is not APPROVED, RUNNING or an execution-ready job.
- **Priority / timing:** Later GPU/large-simulator evaluation, after the necessary configuration and quality criteria are specified. Do not launch from this recording request or a nightly handoff.
- **Recorded by:** Daytime discussion; user explicitly requested GitHub recording.
- **Decision question:** Which tensor/value-range/dtype/layer/operator-specific preselected acceptance thresholds and profile granularity preserve the required end-to-end quality and checksum-correction behavior at useful PIM cost?
- **Why later:** The user expects thresholds to differ by tensor/value range and plans to obtain results through GPU simulation and other large simulators. No numerical threshold or ready simulator setup has been selected.
- **Executor / resources:** To be specified later; GPU and/or large simulator anticipated. Runtime and hardware needs unknown.
- **Dependencies:** selected arithmetic/checksum/mapping, model/workload, simulator/backend, fault campaign, clean/fault quality metrics and explicit execution approval.
- **Related files:** [active discussion](../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md), [context D10–D13](../RESEARCH_CONTEXT.md).

#### Confirmed design boundary

- Keep checksum-based correction; no range representative or zero-reset replacement is selected.
- Precompute T and store it as metadata; do not generate runtime thresholds by recalculating weight/activation mean/variance.
- T is intended to be comfortably above rounding residuals; that separation must later be measured.
- Use one acceptance policy threshold; different fixed checksum scales do not imply mandatory numerical/task dual thresholds.
- Residual below T is accepted; above T attempts checksum correction, with retry for uncertain/uncorrectable cases. Aggregation, correction authorization and retry mechanics remain open.

#### Preliminary future configuration — not yet specified for execution

- Architecture/backend: GPU simulator and/or larger PIM/end-to-end simulator; exact tools TBD.
- Workload: model/tensor/operator coverage, input/value ranges and sequence regimes TBD.
- Precision: input/accumulator/checksum/verifier/output formats and quantization cuts TBD.
- Group/checksum: hold fixed when isolating threshold policy; actual configuration TBD.
- Fault model: proposed coverage includes storage errors, transient MAC faults, persistent lane faults, checksum faults and correlated/multiple errors; final scope/trials/rates TBD.
- Sweep: candidate static dtype/config, operator-class and layer/tensor/range profiles; dynamic/cached-weight V-ABFT are future comparison candidates, not selected implementation changes.
- Seeds/trials, runtime estimates and exact commands: must be specified before approval.

#### Future metrics

- No-fault residual distribution and false recovery.
- Numeric wrong-result acceptance, application-quality impact and rare severe failures.
- Wrong accepted correction separately from intentional tolerance acceptance.
- Correction/retry frequency, retry re-failure, metadata/checksum/normal/recovery cost and total latency/energy.
- Held-out profile transfer across inputs, tensor/value-range/sequence and fault persistence/frequency.

#### Decision criteria to finalize before execution

At the same defined quality/failure constraints, prefer the simplest static profile organization with useful total cost. Reject a configuration if harmful accepted errors or wrong accepted corrections exceed the later-specified budget. No numeric acceptance budget, observed safety or performance result exists now.

#### Required future outputs

Upon later execution approval: a reproducible run directory, exact environment/commit/config/commands, seeds/trial denominators, compact residual/quality/recovery/cost results and analysis. Large simulator artifacts/checkpoints should be externally referenced as required by repository workflow.

#### Follow-up scope extension — weight composition and host baseline (2026-10-08)

The user requested recording this follow-up research. Existing PROPOSED status and user-deferred scheduling remain; this update is not permission to execute the campaign.

- Characterize actual weight tensors together with representative/held-out activations: magnitude, quantization scale, outliers, signed composition/cancellation and row/channel distribution.
- Determine whether same-dtype/same-scale tensors share one T or require tensor/operator-specific profiles. Do not assume a rule based only on mean or weight magnitude.
- Compare host-selected static profiles against host-generated V-ABFT with fixed-weight statistics cached, where activation availability permits it. Also account for PIM-resident intermediate activation/statistics transfer.
- Measure host compute, configuration/data transfer, DRAM comparison/checksum work and recovery costs separately at comparable quality/harmful-acceptance constraints.
- Specify profile validity across model/weight version, scale, accumulator/checksum precision, group/reduction shape and verification cut.
- Future decision: retain shared profiles where sufficient; add finer entries only when measured failures justify them. Exact profiling families, trial counts, numerical budgets and protocol are TBD.

No existing experiment results, final profile allocation, DRAM hardware savings or numerical thresholds are claimed by this extension.


---

### EXP-20261009-01 — Faultable checksum schedules and completed fixed-lane recovery

- **Status:** PROPOSED — not approved, implemented or executed by the nightly pass.
- **Priority:** HIGH — first next-day review item.
- **Proposed by:** 2026-10-09 04 Synthesis/Experiment Planner.
- **Decision question:** Which of dense retained two-pass, partitioned retained two-pass and dense checksum-majority can detect and actually recover one fixed confined lane fault when checks execute on the faultable lane pool, and what routing/width/retention assumptions do they require?
- **Why now:** Completed EXP-20261008-01 used an ideal independent checksum oracle and recorded retry requests, not implemented recovery. Tonight's exact constructions need operation-level software verification.
- **Executor:** VS Code Codex @ Linux server, only after explicit daytime approval.
- **Estimated resource/runtime:** CPU only; implementation effort unknown. Target <2 GiB RAM and <100 MiB compact artifacts. Start the smoke below; campaign runtime is an unmeasured planning estimate of minutes for a compiled reference, potentially longer for an interpreted implementation. Budget at most 10 minutes measured campaign time, at most 8 workers and no more than the existing server concurrency setting; stop and report partial denominators if exceeded, without silently changing trials.
- **Dependencies:** New explicit dispatcher/checksum/recovery reference and independent exact decoder/golden validator; existing 01/02 campaign is evidence, not proof that this extension exists. No selected LPDDR6-PIM dispatcher is available: software routing is hypothetical, and hardware feasibility must be a separate ledger. Gated Stage B follows Stage A correctness, width bounds and trace audit.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md), [Explore](../10_workspace/nightly/2026-10-09_01_explore_shared_lane_checksum_recovery.md), [Stress](../10_workspace/nightly/2026-10-09_02_stress_recovery_trigger_shared_state.md), [Alternatives](../10_workspace/nightly/2026-10-09_03_alternatives_partitioned_checks_provenance.md).

#### Configuration — exact model and schedules

- Architecture: one illustrative four-lane pool L0–L3; one whole data/check dot product belongs to one physical lane. All output buffers, original operands/config and controller/decoder/verifier are trusted for the supported lane campaign. These are test assumptions, not CONFIRMED project-wide exclusions.
- Workload: W(64×128) x(128), 16 contiguous G=4 groups. Within each group use local y1–y4 and direct z0/z1; R=CW is generated from pristine W before fault injection.
- Precision: INT8 W/x in [-127,127], checksum R stored as signed INT16; INT8×INT8 data and INT16×INT8 checksum multiply, signed INT32 accumulator/output, independent arbitrary-precision raw golden. Normal |y|≤2064512, dense |z0|≤8258048 and |z1|≤20645120; pair |z|≤4129024. Normal R bounds are dense 508/1270 and pair 254. Assert all ranges. Implement signed32 bit mutations through defined unsigned two's-complement operations; flag any overflow and do not rely on C++ signed overflow. No saturation or quantization. Wider checksum multiply is explicitly a software model, not a native INT8 hardware claim.
- Groups/checks: G=4, r=2, coordinate order (y1,y2,y3,y4,z0,z1), H=[C|-I2]. Dense C=((1,1,1,1),(1,2,3,4)); pair C=((1,1,0,0),(0,0,1,1)).
- Dense A: L0={y1,z0}, L1={y2,z1}, L2={y3}, L3={y4}. Dense B: L0={y4}, L1={y1}, L2={y2,z0}, L3={y3,z1}.
- Pair A: L0={y1}, L1={y2,z1}, L2={y3}, L3={y4,z0}. Pair B: L0={y2,y3}, L1={y4}, L2={z0,z1}, L3={y1}.
- Dense majority: start dense A. On alarm add z0 evaluations on L1/L2 and z1 evaluations on L2/L3. Include the initial check in each three-copy vote. Require exact majority equality, correct intended R/x and trusted voter; use clean voted dense checks for unique data-singleton correction, else abstain. Recover full canonical checks as well as data.
- Schedule order: for each group, reset a lane's accumulator for each owned output, execute symbols in ascending canonical coordinate order and k=0..127. Restore original operands and reset every accumulator before B or each extra checksum dot. Same physical faulty lane persists across all groups/phases. First-pass results remain provisional and intact until publication.
- Gate: exact residual s=Cy-z, rho=max|s_t|, reference metadata T=0; recover iff rho>0. This is an exact-correctness reference only, not selection or calibration of the user's FP T.
- Joint decoder: retain all six coordinates and lane/pass identities. Enumerate every fixed-lane hypothesis; use observations outside it to construct/check one common u; require Hu=0. Publish only a singleton set of distinct feasible full words. Multiple/empty sets abstain and report. Do not replace this with ratio localization or syndrome-only storage.

#### Stage A — deterministic certificates and decoder controls

- GF257 residue reference: check all 16 lane ranks and 20 A/B intersection ranks for the two schedules. Label recovery as residue-only; do not center-lift it into raw INT32 claims.
- Exact-integer full-word decoder: use valid y=(0,0,0,0), (10,20,30,40), and (-127,126,-125,124), with z=Cy. For each lane and each pass, independently assign every owned coordinate a delta from {-257,-256,-1,0,1,256,257}; enumerate the Cartesian product across A/B. Maximum four corrupted coordinates per two-pass lane hypothesis, so this is bounded enumeration, not all possible raw errors. Count all-zero/no-effect cases. Rank proofs cover arbitrary amplitudes; this finite enumeration checks implementation.
- Majority: for the same three dense words enumerate faulty data/check replica amplitudes from {-1,0,1} on coordinates/copies owned by each of the four lanes. Only one lane is defective, with amplitudes allowed to differ by evaluation.
- Mandatory separate negative controls: dirty-check r2 singleton miscorrection; Explore's r3 ambiguity and syndrome-only ambiguity; changing-lane witness; same-placement replay; pair cross-lane (+1,-1,0,0) cancellation; coherent e_z=C e_y; Stress's shared-input, common dirty R and retained-record witnesses. Unsupported controls may abstain or accept wrong; report exact behavior without including them in the supported guarantee. Never claim universal model-violation detection.

#### Stage B — operation-level faults and trials

- Persistent modes, one fixed lane: multiplier result stuck-at-0; multiplier result sign inversion; accumulator result bit stuck-at-0 or stuck-at-1 for b={0,8,16}. Eight modes total. Apply multiplier faults after each product; accumulator faults after every update and reset. They affect both assigned W and R execution and all recovery evaluations; resets do not heal a persistent hardware defect.
- Transient mode: multiplier sign inversion at exactly one specified initial-pass dot operation. For each of four lanes and k={0,63,127}, choose one owned initial-pass symbol with the seeded RNG: 12 explicit transient cases per tile/candidate. Fault is gone before recovery. Log physical site, symbol, k and unchanged-product cases.
- Fault location is inside multiplier/accumulator operations. Log dispatch, intermediate movement, reset and result write. If any operation touches another lane's result/evidence, expand the footprint and recertify or reject the proposed schedule.
- Input families: (1) each W/x independently uniform integer [-127,127]; (2) W uniform and x one-hot at a uniform k with nonzero uniform value in that range; (3) W/x independent uniform positive integers [64,127].
- Seeds: {20261009,20261010,20261011,20261012,20261013}; specify RNG algorithm/version and seed derivation in config, store compact input fixtures/hashes so reproduction does not depend on an undocumented library generator.
- Smoke: seed 20261009, one tile per family (three tiles), all three candidates, all 32 persistent lane/mode cases and 12 transient cases. Full approved target: 20 tiles/seed/family = 300 unique tiles; matched 44 cases/tile/candidate = 39600 candidate-tile cases and 633600 group decisions, plus 4800 no-fault groups per candidate. Groups and candidates share underlying tiles/faults and are correlated.
- Sweep is only the three candidate code/schedule combinations above, not G/r/FP/profile sweeps. Never use original clean-checksum-oracle outcomes as their actual recovery results.

#### Metrics

- No-fault invariant/false alarms; total injected and effectful cases; q_data/q_check and actual lane footprint per pass/group.
- Wrong first-pass acceptance and alarm count; safe first-pass correction only if actually performed; requested retry versus executed retry; correct raw data and full augmented word; residue-only outcomes separately.
- Wrong accepted correction/recovery, safe abstention, candidate count and conditional P(recovery fails | recovery invoked). Preserve denominators by seed/family/lane/mode/persistence/candidate, including checksum-only and no-effect cases.
- Original-versus-consumed operand identity; supported versus model-violation classification.
- Measured software wall/CPU/RAM time; multiply/reset/check/vote counts, retained bytes, dispatch bytes, wider-R operand storage packed and aligned, and resource occupancy. Hardware area/energy/latency remain unknown. Record each candidate's alarm fraction, not an assumed independent fault rate.

#### Success / failure criteria and expected decision impact

- All no-fault invariants/rank certificates must pass.
- For every supported effectful initial exact fixed-lane case, gate must alarm. After recovery, temporal methods must return the original raw full word; majority must return correct data and canonical checks. Zero wrong publication is mandatory; replacing recovery by universal abstention fails the recovery objective.
- Any accepted wrong word inside the supported contract rejects that implementation; any out-of-footprint trace rejects its advertised certificate until recertified. Sampling cannot prove universal correctness; retain the rank argument.
- Pair's cross-lane cancellation must be reported as an uncovered loss. Dense versus pair remains open if aligned widths/movement are equal; prefer pair only for a real scoped cost/range advantage. Prefer majority if distinct-lane R routing is feasible and its complete measured recovery/movement cost is favorable. If all need unavailable hardware routing/width, retain them as software bounds and investigate a qualified alternate-resource fallback.
- Do not infer FP safety, physical PIM feasibility, novelty or task-quality acceptance from an exact pass. EXP-20261008-03 stays deferred.

#### Required outputs

- Run directory: 30_experiments/2026-10-09_lane_recovery_contract/runs/EXP-20261009-01_faultable_checks_recovery/<unique-run-id>/.
- README.md with main/source commit, environment, exact real commands, elapsed/resource use and incomplete-run status if applicable.
- Versioned config.json, implementation/source snapshot or immutable source hashes, independent validator and seeds/input hashes.
- rank_certificates.json; control_fixtures.jsonl with complete observations/candidates; ownership_restore_trace.jsonl for controls/smoke/failures; stratified results.csv with all denominators; metrics.json; cost_and_feasibility.md separating hypothetical dispatch from native requirements; analysis.md and compact comparative figures.
- Large traces stay external with paths/hashes. Proposed paths are future outputs, not evidence that the job ran.

### EXP-20261009-02 — Intended operand and retained-observation integrity

- **Status:** PROPOSED — not approved, implemented or executed by the nightly pass.
- **Priority:** HIGH after EXP-20261009-01 Stage A; complementary coverage, not a fourth correction design.
- **Proposed by:** 2026-10-09 04 Synthesis/Experiment Planner.
- **Decision question:** Can independent source/identity checks prevent recovering a valid but unintended computation or miscorrecting clean data against dirty R, and what checking/transfer costs and blind intervals remain?
- **Why now:** Stress produced successful unique lane recovery for corrupted shared input, unanimous dirty-check replicas and a wrong retained-record recovery.
- **Executor:** VS Code Codex @ Linux server, after explicit approval. This does not approve deferred FP/GPU work.
- **Estimated resource/runtime:** CPU-only fixtures/protocol model, <1 GiB RAM, <50 MiB compact output target. Implementation/runtime unknown; start deterministic fixtures, planning budget 5 minutes campaign time, at most 4 workers and within existing server concurrency. Report stopped work/actual denominators if the budget is exceeded.
- **Dependencies:** EXP-20261009-01 exact decoder/recovery APIs and validator; pristine producer/source and independent expected descriptor/reference model. No existing PIM integrity engine or protected metadata capacity is assumed.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md), current-night Stress §5–7 and Alternatives §5.

#### Configuration

- Architecture/workload: same dense temporal, pair temporal and dense-majority methods as EXP-20261009-01, G4/r2 and the specified physical schedules. Canonical W=I4, x=(1,2,3,4) fixtures at K4; then W(4×128)/x(128) uniform INT8 matched fixtures. Trusted controller/golden reference and at most one fixed confined lane are unchanged; additional source/record faults are explicitly separate.
- Precision: exact signed integer operation/recovery model, W/x INT8, R INT16, output/record INT32, arbitrary-precision independent golden. No FP conversion or numeric tolerance sweep; T=0 reference only.
- Policies: unguarded; independent expected SHA-256 plus independent expected descriptor; self-generated live-data guard as a negative control. Keep an exact-byte/identity comparator as the coverage oracle so digest implementation mistakes are visible.
- Guard specification: SHA-256, full 32-byte digest, not truncated; use a validated standard library and record version. This is a software baseline, not selection of SHA hardware or a universal collision-free code. [Standard reference](https://csrc.nist.gov/pubs/fips/180-4/upd1/final).
- Canonical descriptor: ASCII-key JSON with keys sorted, separators comma/colon without spaces, integer IDs and strings only. Explicit keys: schema=1, object_kind, model_version, W_version, R_version, tile_id, input_epoch, C_id, precision_id, profile_id, pass_id, mapping_id, shape, payload_length. Numeric profile is exact T0, not a chosen FP profile.
- Canonical payload: row-major W/x bytes as signed INT8 two's-complement; R as little-endian signed16; augmented observations as little-endian signed32 in the six-coordinate order. Hash bytes = unsigned32 little-endian descriptor-byte length || UTF-8 descriptor || payload. Store the complete descriptor and digest atomically with the record.
- Base IDs: model/W/R versions=1, tile_id=fixture index, input_epoch=fixture index+1, precision_id=INT8_INT16_INT32_exact, profile_id=T0, C_id=DENSE2 or PAIR2, pass_id=A/B/vote0/vote1, mapping_id=DENSE_A/DENSE_B/PAIR_A/PAIR_B or the explicit vote lane tuple. Stale version/epoch controls use the preceding value; mutable records receive their own expected source-generated identity and digest before injected record corruption.
- Expected source descriptors/digests are generated from pristine producer data before exposure and retained outside injected storage. Compare expected identities as well as recomputed digest. Guard generation from damaged live W/x/R does not certify original state.
- Check points: W/x/R/config immediately before each consumption phase; pass/mapping before dispatch; retained A before joint decode; retained/voted evidence immediately before final publication. Check original expected versions, not just internal bundle agreement. Log the check-to-use interval.
- On mismatch: publish nothing, invalidate dependent records, reload pristine W/x/R/config/evidence, reset accumulators and retry once with the same persistent lane still faulty. Do not replace the expected guard with a digest of suspect live data. If corruption persists on every load or no intact source can reach consumption, report failure after the single reload/recovery attempt.

#### Fault model, location and persistence

- Deterministic controls exactly from Stress: shared x1=1→11 before A and B with W=I4, both alone and with persistent multiplier-zero L0. For common dirty R, use W first column (10,20,30,40), all other columns zero, x=(1,0,0,0), dense pristine R first column (100,300); increment each R first-column entry by 1 so every checksum replica gives (101,301) against healthy y=(10,20,30,40). Retention is an explicitly constructed exact-word/protocol fixture: true word zero, A=(0,0,0,0,1,0), B=(0,0,0,-1,0,0), then corrupt retained A to (0,2,0,-1,1,0). This fixture tests arbitrary confined output-error plus record corruption and is separate from physical multiplier injection; it does not claim these complete observations arise from the multiplier-zero mode.
- Additional mutations: W[0,0]+=1 and either preserve pristine R or regenerate both R rows from dirty W (separate classes); payload/descriptor epoch stale by one; wrong R_version; swapped mapping_id/pass_id; scale/config ID changed; live digest forged by regenerating it from consumed corrupted payload.
- Bit controls: for W, x, R and retained A separately, bytes at indices {0,floor(length/2),length-1} and bits {0,7}; enumerate six single-bit cases/object/fixture, preserving original expected references. Config mutations change identity, without inventing numerical scale semantics.
- Timing: before source check, after alarm/before record check, and after the last check/before consumption as three separately labeled cuts. Source/record mutations last until reload; run both one-shot corruption and persistent write-on-every-load variants.
- Explicit uncovered controls: coherently change both live payload and independent expected descriptor/digest to the wrong state; after-check mutation; pristine producer semantic error. Guard agreement cannot guarantee intended computation here. Never classify these as covered successes or assert an arbitrary-fault 2^-256 miss probability.
- Lane faults remain at physical product sites as in 01; common source/record mutations are protocol-level controls, not claims about physical incidence.

#### Seeds/trials and metrics

- Run all named deterministic witnesses once with each of the three recovery methods/policies; publish complete observations, expected/consumed identities and outcome.
- Matched random fixtures: seeds {20261009,20261010,20261011,20261012,20261013}, 20 INT8 tiles/seed = 100 fixtures, with the 24 bit cases per fixture above plus named identity/source classes. Apply each at the three timing cuts, both one-shot/persistent variants and all three policies/methods; report the exact executable class matrix/denominators. No random hardware fault rates are inferred.
- Metrics: correct intended raw word versus correct consumed-corrupted word; initial alarms; gate/guard rejection; wrong accepted correction/recovery/publication; clean false rejection; source reload success and repeated failure; count invalidated records; guard/identity oracle disagreement; bytes hashed/compared/transferred, expected-reference/descriptor bytes and software timing split into guard generation, consumption checking, restore and recovery.
- Never count failed protocol guards as successful checksum correction or apply iid confidence formulas to shared fixtures/classes.

#### Success / failure criteria and expected decision impact

- For covered pre-check mutations with independent correct references, zero wrong publication and zero clean false rejection; digest and exact-byte/identity oracle must agree on the tested cases. One-shot mutations with deliverable pristine state must recover the intended word; persistent delivery faults must terminate safely.
- Require reproduction of the unguarded wrong-input-word/dirty-R/retention failures and the negative live-generated/stale-bundle behavior. If a specific method safely abstains for a negative control, report that rather than manufacture SDC.
- Any covered mutation passing publication rejects the proposed check placement/implementation. Uncovered controls may show wrong acceptance and delimit the contract; they do not validate resilience.
- If independent checking requires extra full W/R scans or an unprotected source/checker, report the cost or unresolved dependency. Favor checks at existing transfer/consumption boundaries only when trace/bytes justify them. If shared faults are later excluded from an evaluation, keep that exclusion explicit rather than assuming guards are free.
- Neither numerical FP absorption nor task tolerance is solved; EXP-20261008-03 remains deferred and unapproved.

#### Required outputs

- Run directory: 30_experiments/2026-10-09_lane_recovery_contract/runs/EXP-20261009-02_intended_state_integrity/<unique-run-id>/.
- README.md with source main commit, real commands/environment/resources; versioned config/schema, seed fixtures, source/hash and independent checker validation.
- protocol_trace.jsonl (payload hashes/expected versus consumed descriptors, fault timing and publication decisions), witness_cases.json, stratified results.csv/metrics.json, reference_and_check_cost.md, analysis.md and compact intended-word/consumed-word outcome table.
- Retain every failure/uncovered fixture and partial-run denominator. Future output paths are not completed results.


---

### EXP-20261010-01 — Verified image to actual operand consumption

- **Status:** PROPOSED — not approved, implemented or executed by this nightly pass.
- **Priority:** HIGH — resolve verification-to-consumption before claiming completed reload recovery.
- **Proposed by:** 2026-10-10 04 Synthesis/Experiment Planner.
- **Decision question:** Under explicit reference and observation contracts, which of independent expected projection, actual-consumption byte/coordinate binding, and same-selector signatures can prevent unintended output publication after readback-valid storage reload, and what references/traffic/fallback assumptions do they require?
- **Why now:** Tonight's Stress separates correct stored bytes from shared-selector or controller/PIM mapping failures; Alternatives supplies genuinely different detectors and precise blindness controls.
- **Executor:** VS Code Codex @ Linux server, only after explicit daytime approval.
- **Estimated resource/runtime:** CPU-only exact operation/protocol reference; implementation effort unknown. Planning target <2 GiB RAM, <100 MiB compact retained artifacts, <10 minutes measured campaign time, at most 4 workers and within existing server concurrency. Start deterministic Stage A; stop with actual completed denominators if the budget is exceeded. No Monte Carlo scale-up, GPU, RTL/synthesis, native hardware or long simulator campaign is authorized by this proposal.
- **Dependencies:** An explicit actual-read/operand-latch trace model, independent pristine-reference model, independently implemented exact classifier, bounded transaction/fallback model. No hardware tap/protected capacity is assumed available. Stage A can stand alone; integrating physical lane correction later depends on approved and validated EXP-20261009-01/02 APIs. Those jobs remain PROPOSED, and EXP-20261008-03 remains user-DEFERRED.
- **Related files:** [Synthesis](../10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md), [Explore](../10_workspace/nightly/2026-10-10_01_explore_persistent_weight_repair.md), [Stress](../10_workspace/nightly/2026-10-10_02_stress_verified_storage_consumption.md), [Alternatives](../10_workspace/nightly/2026-10-10_03_alternatives_consumer_path_verification.md).

#### Exact execution and observation contract

- Intended GEMV is original W x. Keep immutable original W, raw R=CW, x, model/W/R version=1, input_epoch=fixture_id+1, tile/group IDs and original physical-image binding outside injected storage. Version 1 must remain the intended model after repair; increment a separate placement/publication epoch on switching physical images.
- Separate three roles in the engine: (i) online protected references used by a candidate, charged in the cost ledger; (ii) explicit runtime fallback executor, charged for every read/MAC; (iii) hidden independent exact classifier used only to label outputs/traces. The classifier may not authorize alarm, storage repair, retry or publication. A full original-state reference used by B/fallback is a strong proposed resource assumption, not a free oracle.
- Normal group: contiguous G=4, r=2, local j=1..4, C rows (1,1,1,1) and (1,2,3,4). Raw W/x signed INT8 in [-127,127], raw R signed INT16 (absolute bound 1270), data/checksum accumulation and outputs signed INT32 (ordinary absolute dot/check bound 20,645,120 for K=128), exact reference/validation INT64 plus independently written arbitrary-precision integer classifier. T=0 for this exact reference only.
- Operation order: group by group, k increasing; at each k consume the four W rows then the two R rows. Illustrative four-lane mapping sends augmented row i=0..5 to lane i mod 4. This is a software dispatcher, not a validated LPDDR6-PIM schedule.
- Persistent selector fault is applied **inside the W/R read-index selection before the operand latch**: at logical k, consume W[:,f(k)] and R[:,f(k)], multiply by original x[k]. Data and checks share f. Define u_j=sum of x[k] over k with f(k)=j minus x[j]; output displacement is W u, ordinary checks use the same faulty selected R.
- Log requested address, resolved physical object/address, actual raw operand bytes, claimed and actual row/column, model version, publication/input epochs, lane, k, pre/post-tap cut and accumulator delta. No injection solely into final y/z may stand in for a selector fault.
- x, expected ordinal generator, reference storage and the checker arithmetic are healthy in the covered primary model. Faults in those resources appear only as explicitly outside-contract controls. Their physical independence is an OPEN implementation dependency.

#### Matched methods and recovery policies

0. **Baseline:** ordinary ABFT using the same-selector numerical R path and output residual C y-z. It must reproduce zero-residual shared-selector wrong results; it is not a valid detector for that class.
1. **A — independent expected projection:** cache original q=CW externally before any exposure. Compute q x and C y on an independent exact path using original x, never the selected live R. Alarm on either ordinary residual or C y-q x. Charge rK signed16 coefficient storage/group, rK expected-check MACs plus rG projection MACs, x input movement if unavailable externally and G returned outputs. No full intended W comparison is available to A's runtime acceptance.
2. **B — final-latch exact binding:** for every consumed W/R operand compare actual canonical payload bytes and physical/logical identity to independently expected row, k, original version, placement binding and input epoch. Comparison occurs **after the final injected selector, at the MAC operand latch**, before arithmetic. Use independently expected original x and ordinal, not an ordinal derived from f(k). Exact-byte comparison is the deterministic software baseline; do not substitute an unqualified digest/CRC collision assumption.
   - Accumulate one K-chunk of 16 terms/group into a quarantined six-coordinate INT64 partial buffer; Stage A K=2 uses one short chunk. Merge a chunk only after all its consumed identities/bytes pass. A mismatch discards its partials; any prior merged chunks remain unpublished and are reset for fallback. Verify final output/publication epoch and exclude old records.
   - Charge all reference bytes fetched/compared and address/version metadata. A coordinate tag associated with requested address does not certify actual payload. A shortened hardware tag/check scheme needs another proof/experiment; no free capacity is presumed.
3. **C — same-selector signature:** h in {1,2}, each row a in GF257^K with coefficients 0..256, stored canonically UINT16. Compute observed b=sum a[f(k)]*x[k] mod 257 through the **same held actual selector state**; expected b0=sum a[k]*x[k] mod 257 is independent and uses original x. Accumulate/reduce in exact INT64; expose canonical residues 0..256 without lossy FP casting. Alarm on ordinary residual or any b-b0 != 0.
   - The bound 257^-h applies only to fixed nonzero u in GF257, coefficients uniformly independent of that u, healthy signatures/expected checks and identical selector state. It does not cover adaptive/static nullspace attacks, field aliases, temporally different paths, corrupt references or FP arithmetic.
   - This auxiliary exact-field path and 9-bit coefficients are hypothetical resources. Count hK coefficient words, observed/expected field multiply-adds, exports and metadata separately. This does not select a new FP checksum precision or numerical threshold.
- No blind single-output checksum correction is authorized for a broad selector alarm. This experiment measures detection, quarantine and completed retry/fallback. CE for a numerical decoder is N/A here; fallback recovery must be labeled separately from checksum correction. Existing checksum correction remains the project direction for supported compute faults.
- Recovery policies on every runtime alarm: (P0) stop and DUE; (P1) reload pristine image, honest controller readback and retry once through the same persistent path; (P2) reset all affected work and execute original W x once through an explicitly qualified different identity-mapped read/compute path. P2 is a new charged software fallback path, not the classification oracle.
- At most one computation retry/fallback per failed tile. No alarm means no recovery even if the hidden classifier sees wrong y. Persistent faults remain active in their original domain during P1 and P2; P2 succeeds only because the modeled qualified path is outside it. If no healthy qualified path exists, terminate DUE. Log physical-domain exclusion assumptions.

#### Stage A — deterministic correctness gate

Execute each named fixture with baseline/A/B/C(h=1,2) and P0/P1/P2 where recovery is triggered. Record no-alarm outcomes as well as recovery. Signature coefficient arrays must be explicit for deterministic fixtures (use a=(0,1) and a=(1,0) for K=2), separate from Stage B random streams.

1. **Shared swap:** K=2, W=[(1,0),(0,1),(0,0),(0,0)], x=(1,0), raw R=[(1,1),(1,2)]. f exchanges 0 and 1 for W/R and signature consumption, persistently through original-path retry. Expected y=(1,0,0,0), faulty y=(0,1,0,0), z=(1,2), ordinary residual zero, independent residual (0,1). Stored/readback bytes are all correct.
2. **Projection kernel:** W columns 0 and e=(1,-2,1,0), x=(1,0), same f. C e=0. A must retain the wrong-passing case. B and deterministic a=(0,1) can observe the selection displacement under their healthy contracts.
3. **Honest readback / different physical consumer:** K=2, intended first column (10,20,30,40), second zero, x=(1,0), intended R first column (100,300). Controller stages/checks correct physical Dprime; PIM logical destination resolves to D containing first-column (11,20,30,40), R=(101,301). Persistence lasts the full initial/P1 executions. Label preexisting coherent wrong image plus mapping disagreement as a compound fault; do not call it a single bit. Also run a clean identical-map control. B must compare actual consumed physical identity/bytes, not controller labels.
4. **Storage decoder negative witnesses, isolated from main runtime policy:** original zero K=1 image. r2 stored W=(4,0,0,0), R=(3,0); naive one-row correction yields wrong W=(4,0,0,-1) with zero stored checks. r3 C=(1,j,j²), stored W=(1,-2,0,0), R=(0,0,2); naive correction yields (1,-2,1,0) with zero stored checks. Intended-state guard must reject these. These are multiple augmented-row faults, not refutations of bounded one-row decoding. Test original -127/stored127 GF257 lifting explicitly; field-only success is not raw byte restoration.
5. **Output-only versus storage:** original K=2 row1=(0,0), inject stored row error d=(1,-1). x=(1,1) is blind, x=(1,0) is not. Independently inject one transient multiplier error giving the same observed output syndrome; an output correction must not change persistent W in either diagnosis-ambiguous case. Compare unchanged-W policy versus deliberately naive output-delta writeback; retain its wrong-model outcome.
6. **Repair transaction and interrupted publication:** original rows (10,20),(30,40),(50,60),(70,80), R=CW, inputs (1,1),(1,0),(0,1),(127,1). Corrupt active W[0,0] by +1. Model SUSPECT -> QUIESCED -> CLASSIFIED -> STAGED -> READBACK_VERIFIED -> ACTIVE(new placement epoch), using the independent original source, not regenerated dirty-R guards.
   - At each transition boundary separately attempt consumption and late publication of an old-epoch partial record. Block new consumption while suspect/quiesced/staging; invalidate/drain old work; forbid partial W/R/mapping/profile publication.
   - Stage destination byte W[0,0] has persistent bit0 stuck at 1: original10 cannot be stored, so fresh **physical cell** readback must fail. Allow at most two distinct placement attempts: faulty D then clean Dprime, or both faulty in a separate case. Reload/retry is not progress if no intact destination/path exists.
   - Wrong source image, staging-write interruption, readback cache-echo, stale R binding and late old-epoch record are individually labeled controls. Correct-reference/truthful-readback contract must reject or prevent them; a deliberately faulty readback verifier is outside that contract. Show bytes restored separately from actual consumer correctness.
7. **Persistent arithmetic control:** W first column (10,20,30,40), other column0, x=(1,0), S4 lane L0 multiplier output stuck0 for every operation (data row0 and checksum row0). Raw y=(0,20,30,40), z=(0,300), ordinary residual (90,-10). Correct storage/readback does not repair the lane. Same-path retry repeats it; qualified different path or DUE is required. B alone is an operand guard, not an arithmetic detector.
8. **Observation/path negative controls:** move B's tap before f; derive expected k from f; attach the requested-address tag to the wrong actual payload; keep correct payload but stale publication epoch; change operand after the last tap; corrupt independent expected reference coherently; signature reads healthy identity map while W/R use f; activate f only during data/check work after a healthy signature pass; mismatch tag and payload. Only explicitly covered final-latch/pre-arithmetic faults are evaluated against B's covered contract; faulty checker/reference/post-tap controls delimit it.
9. **Signature scope controls:** exact abstract K=2 W above, x=(257,0) in INT16 (outside primary INT8 workload), shared swap produces a wrong output and u=(-257,257)=0 in GF257: signatures are blind. Separately set W=(57344,2^-16,-57344), x=(1,1,1), sequential RNE binary32 product/reduction and swap the last two products; output order changes while selector displacement of x is zero. These are named small arithmetic checks only, not FP profile calibration. Record formats/order; do not infer task harm or introduce another runtime numerical tolerance.
10. **Exact probability sanity:** exhaustive 257² pairs for fixed u=(-1,1) must yield 257 misses for h=1. For h=2 derive the Cartesian independent-pair count algebraically; do not enumerate 257^4 cases. Keep this receipt separate from pseudo-random engine observations and hardware fault-frequency claims.

Gate Stage B on clean correctness, reproduced analytical witnesses, truthful trace/readback audit and absence of any wrong publication in B's supported Stage A contract. Expected outside-contract or A-kernel/C-alias misses are preserved, not manufactured into gate failures. If a witness is not reproduced, diagnose implementation/model differences and stop before broadening trials.

#### Stage B — bounded matched operation campaign

- W shape 64x128, contiguous G=4/r=2, all exact precisions/bounds above. Five master seeds {20261010,20261011,20261012,20261013,20261014}; ten tiles per seed per input family = **150 tiles**, not 150 independent hardware fault trials.
- Families: (U) each W/x element uniform integer [-127,127]; (O) same uniform W, x one-hot with index (tile_index+master_seed) mod128 and nonzero value drawn uniformly from [-127,127] excluding0; (H) same uniform W, x all127. Pair each tile/fault with all methods, signature sizes and recovery policies.
- Reproducible fixture stream: Python random.Random seeded by SHA256 UTF-8 string "EXP-20261010-01|tile|master_seed|family|tile_index", interpreted as a big-endian integer; use randrange(-127,128) in row-major W then increasing x order. O nonzero draw repeats only on0. Record Python version and actual fixture hashes to survive library-version differences. Tile index=0..9.
- Signature streams are separate: seed Random with SHA256 of "EXP-20261010-01|signature|master_seed|family|tile_index|draw_index", draw_index=0,1,2. Draw two rows of 128 coefficients using randrange(257); h=1 uses the first row and h=2 the first two. Draw before fault enumeration; neither fault maps nor inputs depend on coefficients. Record all arrays and seeds. This sampled PRNG campaign does not prove ideal statistical independence or estimate physical probabilities.
- Exactly nine persistent maps: swaps (0,1),(63,64),(126,127); duplicate only k=1->0,64->63,127->126 with other indices identity; all-k stuck selection to index0,63,127. Apply one map at a time to all data/check rows and, for the covered C model, the signature path. It persists through the whole tile and P1 retry.
- For each map also run a **one-operation transient** variant at the first W row0 read whose selected index would differ from k; return to identity immediately afterward. This is a different fault class: it does not satisfy a common held-selector signature contract when the signature subsequently runs healthy. Preserve any signature miss as such.
- Include one no-fault tile/config. For each tile, each method/candidate/seeded signature draw and each map/persistence class, retain one exact initial outcome plus the three policies without resampling the tile/fault. If initial acceptance occurs, all policies share that accepted outcome. Report executed matrix counts from config; policies, h and coefficient draws are matched repetitions, not new independent input fixtures.
- Do not scale Stage B into an adaptive fault search, new precision/group sweep or random hardware-rate model. Storage transaction/negative controls remain Stage A only. Three signature draws test implementation repeatability, not rare-event reliability.

#### Metrics and outcome classification

- Initial ordinary/independent/signature residuals, byte/coordinate gate outcome; clean false rejection; selector changed-use count and faulty consumed coordinates; readback-valid/consumer-wrong count.
- Intended raw output versus output for consumed corrupted operands, exact original W/R restored or not, intended version/epoch consistency, stale record publication, wrong accepted output/correction/repair and accepted field-only versus raw result.
- Detection plus DUE, completed original-word fallback/retry recovery, repeated failure, recurrence at the same physical domain, discarded/reset partial count. Do not count an alarm/retry request as recovered output or storage restoration.
- Projection-kernel and signature-zero-u/alias/time-mismatch misses are separate strata; they must not vanish into aggregate success rate. Report inactive faults and zero-effect inputs separately.
- Correct checksum CE is N/A for this main experiment; record isolated negative decoder misrepair explicitly. No golden-oracle-triggered recovery.
- Reference bytes, normal/staging/source/readback/fallback bytes, number of full scans, q/signature words, identity/epoch/tag bits, compared bytes/field MACs/normal/fallback MACs, quarantined buffer capacity, number of publication/drain transitions, software wall time split by checking/staging/recovery. Annotate at least ~3N source-read/destination-write/fresh-readback payload movement for full staging before extra checks, plus N destination capacity and source/reference capacity; actual ledger determines total.
- Do not turn software time, modeled bytes or field arithmetic into native PIM area/energy/latency claims. A trusted independent path and same-fault signature path are different architectural assumptions; document both.
- Every table includes exact fixture/map/persistence/policy/signature-draw denominators. No iid confidence bound across shared fixtures, policies or constructed faults.

#### Success/failure criteria and design decision

- Supported B contract: zero wrong original-word publication, zero clean false rejection, no stale/partial bundle publication and no unverified storage writeback. Any supported failure rejects the implementation or stated tap/reference/publication contract.
- With healthy qualified fallback, alarms must lead to correct original output after at most one attempt; with no intact path/destination, bounded safe DUE is required. Same-path retry under persistent f is expected to repeat its failure. Absence of an alarm cannot be upgraded to successful recovery.
- A must reproduce the basic independent-residual detector and retain its C-kernel miss. A alone cannot satisfy deterministic universal selector protection if that class is in scope; its competitiveness depends on a narrower declared contract and actual reference/transfer cost.
- C must match exact exhaustive fixed-u mathematics and deterministic same-selector witnesses. Sampled misses are measured honestly; outside-contract bypass, transient/timing, field-alias or corrupt-reference blindness rules out a broad claim. Do not require zero sampled misses as an invalid universal bound or infer 257^-h for adaptive/FP faults.
- A readback-valid/consumer-wrong publication rejects standalone verified reload as an execution guarantee; it does not refute storage restoration under the complete contract.
- Favor B as the deterministic boundary reference only if its actual tap/reference assumptions can be defended. If full reference movement is unacceptable, take the quantified cost/coverage trade-off back to daytime review; do not silently relax its oracle or promote a truncated tag scheme.
- If no real post-selector observation or qualified fallback path can be specified, report the unresolved dependency rather than a hardware validation or adoption decision. All candidates remain PROPOSED pending user review; FP threshold calibration remains deferred.

#### Required outputs

- Run directory: 30_experiments/2026-10-10_consumer_path_integrity/runs/EXP-20261010-01_verified_consumption/<unique-run-id>/.
- README.md: exact main source commit, commands, environment/compiler/Python version, resources/runtime, stage/gate status, independently implemented validator and source hashes.
- config.json plus seed_fixtures.json: complete fault/timing/method/policy matrix, RNG schema and actual signature coefficients; no implicit resampling.
- witness_cases.json; protocol_trace.jsonl with original/checked/resolved/consumed identities and actual bytes for deterministic failures; consume_trace_checks.md proving tap placement and selector coupling from trace.
- results.csv and metrics.json stratified by method, h, coefficient draw, fault class/map/persistence and policy; explicit intended-output, byte-restoration and actual-use columns.
- reference_and_check_cost.md: byte/MAC/metadata/quarantine/staging/fallback ledger and physical feasibility assumptions; analysis.md with retained counterexamples, decision table and reproducible compact figure if useful.
- Keep all failure/uncovered fixtures and stopped-run denominators. Retain compact trace witnesses; externally reference large per-operation traces if needed. These future output paths are not completed results.


---

## 2026-10-11 synthesis — current-scope reconciliation

The [October 10 CURRENT disposition](../10_workspace/CURRENT.md#daytime-disposition-of-earlier-nightly-work--2026-10-10) supersedes historical HIGH priorities: EXP-20261009-01 is retained for realistic MAC revision; EXP-20261009-02 is narrowed/deferred; EXP-20261010-01 is STOP IN CURRENT SCOPE. Preserve their original bodies and formal PROPOSED statuses. No selector/identity campaign is made a dependency of the new W/R-cell/MAC jobs. EXP-20261008-01/02 remain DONE within their original models; 08-03 remains user-DEFERRED. Nothing below authorizes execution or selects an FP profile/architecture.

### EXP-20261011-01 — Single-cell local repair, recurrence and audit cadence

- **Status:** DONE — declared exact-integer gate, K64 deterministic and K128 follow-up campaign completed on 2026-10-12.
- **Original nightly status:** PROPOSED — not approved, implemented or executed by the proposing nightly pass.
- **Daytime setup (2026-10-12):** User requested a runnable local implementation and will launch it manually. Source/configuration/launchers are under [the new campaign](2026-10-11_single_cell_mac_recovery/README.md); use `./run.sh pilot --experiment cell`. Setup validation uses gate/smoke only; no deterministic/follow-up campaign has been launched by this setup task. The original nightly status describes the proposing pass and is preserved.
- **Executed results (2026-10-12; published 2026-10-13):** 12/12 jobs including gate completed; all independent validations PASS. Main campaign: 218,880 K64 + 25,600 K128 = 244,480 primary records, zero accepted-wrong outputs and zero misrepair. Recurrence exhausted the bounded recovery in 5,376 primary records, all reported as DUE. Runtime 17.349 seconds excluding build; retained artifacts 51.65 MiB. [Results](2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md); [provenance](2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json). Exact T=0 software evidence only; controls and matched repetitions are not primary physical error-rate samples.
- **Priority:** HIGH — establish actual narrow storage repair and completed retry.
- **Proposed by:** 2026-10-11 04 Synthesis/Experiment Planner.
- **Decision question:** Can independent local W/R reconstruction restore one raw bit without corrupting healthy storage on MAC-only alarms, and when do full audit, odd locator or epoch audits justify their traffic and recovery cost?
- **Why now:** Exact column repair survived tonight's Stress, but output correction, repair entry, storage restoration and recurring-failure progress remain different obligations.
- **Executor:** VS Code Codex @ Linux server, only after explicit daytime approval.
- **Estimated resource/runtime:** CPU-only exact scaffold; implementation/runtime unknown. Planning target <2 GiB RAM, <100 MiB compact artifacts, at most 10 minutes measured campaign time and at most 4 workers within existing server concurrency. Start the deterministic gate; stop/report partial denominators on timeout without silently reducing the declared matrix.
- **Dependencies:** Raw signed-bit storage model; exact independent audit/write/readback model; bounded task/repair/reset/retry engine and independently implemented classifier. No selected physical read/write granularity or existing repair implementation is assumed. Existing campaign evidence may guide invariants; no broad integrity guard, selector job or FP study is a prerequisite.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md), tonight's [Explore](../10_workspace/nightly/2026-10-11_01_explore_single_cell_checksum_repair.md) and [Stress](../10_workspace/nightly/2026-10-11_02_stress_single_cell_repair_boundaries.md), [confirmed cell scope](../10_workspace/active/2026-10-10_fault_model_cell_scope.md).

#### Exact configuration

- One protected group, m=G=4, C rows (1,1,1,1),(1,2,3,4), r=2. A=[W;R], H=[C|-I2]; R=CW generated from intended W before any exposure. Store W as full-range signed INT8 [-128,127] and R as signed INT16; do not clamp corrupted values or regenerate R from damaged W.
- K=64 deterministic gate; K=128 matched follow-up. All task/probe products and accumulators signed INT32; verifier/column syndromes and independent classification INT64/arbitrary precision, with explicit bounds including corrupted R16 sign bits. Raw R absolute value after corruption can reach32768; at K=128,x in[-128,127], even a conservative sum bound is536870912, within INT32. Use widened verification for C*y and subtraction.
- T=0 is the exact numerical reference, not the user's FP threshold. Ordinary task residual s=C*y-z comes from actual consumed damaged W/R and healthy compute in cell-only cases. No ideal R oracle bypasses checksum execution.
- Healthy shared x, metadata, normal addressing, writes and authoritative audit arithmetic; these are the initial boundary with physical implementation OPEN. The storage audit must use an independent healthy path, not a suspected MAC lane.
- Retain pristine intended images only in a separate hidden classifier. Runtime local reconstruction uses code equations and received raw bytes, not classifier equality. No hidden gold may trigger an alarm/scan, select a cell or authorize a write. Any optional original reload would be a separate charged comparator, not silently built into this job.

#### Fault location, polarity and persistence

- Primary: exactly one targeted physical storage bit in W8/R16 after correct encoding. Include every W/R bit, including sign bits; decode the changed raw pattern. This is raw storage before OD-ECC, with no post-ECC fault mixture.
- Run separate fixed direction d=0 (1->0 when charged) and d=1 (0->1 when charged). An exposure sets that selected bit to d; it does nothing if already d. Never XOR on a read, redraw location on retry or describe the direction split as a measured 50:50 LPDDR6 mixture.
- Independent trial starts with intended W/R. Within an episode the same cell/direction and corrupted bytes persist across reads/tasks until a real corrective write. One-time initiation has no renewed exposure.
- Recurrence cases introduce a named renewed exposure at the same cell after a correct rewrite: (RB) before fresh readback; (USE) after verified column/readback before retry operand read; (LATER) after successful recovered task before later reuse. Exposure event is conditional on a write/success actually occurring; log N/A when a method never reaches that stage.
- Separate epoch timing controls inject before pre-audit, during the first task, immediately before the chosen operand's MAC read, after the final epoch MAC before post-audit, and immediately after that word's post-audit read. No repair/re-encode may erase evidence between epoch MACs and post-audit. No calibrated retention duration/rate is inferred.
- Recurrence is not permanent stuck-at storage. No address/control, shared-x mutation, burst, RowHammer or cell+MAC overlap is added.
- A secondary two-cell witness is retained only as a boundary test: intended W=(0,2,2,0),R=(4,10); set W1 bit2 and R0 bit1 to1, giving W=(4,2,2,0),R=(6,10). A one-cell decoder can return wrong W=(4,0,2,0) with valid checks. It is excluded from primary single-bit success denominators and imposes no automatic two-bit guarantee.

#### Matched methods and write authority

- **M0 output-only:** decode the exact runtime augmented singleton direction and correct the corresponding result buffer, recheck H and use/abstain under that stated single-cell compute-healthy model. Never write W/R. If the runtime residual is zero, accept the task without oracle-triggered repair; report latent damaged storage. A correction is not storage restoration.
- **M1 residual-triggered full audit:** on the first nonzero task residual, hold/discard outputs, scan all K columns through the independent audit. Require exactly one nonzero syndrome with a unique H direction, delta=+/-2^b inside the word width, reconstructed value in range and subtraction equal to raw bit reversal. A completely clean audit authorizes no storage write.
- **M2 odd locator plus candidate audit:** on the same ordinary alarm, reset diagnostic accumulators and run p=max(1,ceil(log_64 K)) probes x_j^(q)=2*(floor(j/64^q) mod64)+1. Decode odd factors and binary exponent to suggest t,j,b, retaining one consistent cell across probes. Before writing, independently read all six candidate-column symbols and require agreement with the full raw decoder. Invalid/clean/mismatched diagnosis abstains; do not use the probe result alone as authority. Count every probe dot and movement.
- **M3 pre/post epoch audit:** E={1,4}; retain E original inputs and tentative outputs. Full trusted column-code audit before computation; on a supported fault, validated local repair/readback may precede task execution. After the last epoch MAC, run a complete post-audit before release. If post-audit finds corruption, discard the whole tentative epoch even if repair succeeds; reset and replay. A mutation after a word's post-audit read cannot affect already completed MACs but matters on the next pre-audit/reuse.
- For M1/M2/M3, repair only the uniquely decoded W8 or R16 logical word; fresh raw word readback plus complete candidate-column verification precedes reset/retry. Preserve all unaffected bytes. Model physical read/write units of 1 logical word and aligned16-byte units as two explicit software granularity comparators; for the latter capture/preserve/check the full16-byte unit. The 16-byte choice is illustrative, not an LPDDR6 command.
- Serialize payload as row-major W bytes followed by row-major little-endian R16 bytes; logical word offset determines aligned16-byte unit. Word and unit access traffic is counted exactly; column gather addresses are logged. A rewrite crossing no word boundary still requires full physical-unit handling in the16-byte model.
- At most one corrective word rewrite and one computation retry per failed task/epoch. Reset every affected data/check accumulator and partial, retain original inputs and discard prior tentative outputs. No adding a new GEMV onto old accumulators. Readback failure, second alarm/audit failure or exhausted budget terminates safely as DUE/uncertain. Correct current output with still-damaged storage is a separate M0/latent outcome.
- An episode ending without an alarm/mandatory audit remains unswept; no hidden repair is added. On later reuse keep the same state and budget accounting; a new independent trial is explicitly reset to original, never quietly treated as healing.

#### Trials and deterministic gates

1. Small clean, sign-bit and recurrence receipts: all H pair determinants; original -128 and received sign flips; R16 bit15 corruption; read/read persistence; rewrite without exposure; recurrence at RB/USE/LATER; accumulator-reset controls. Every clean method must return exact outputs and make no writes.
2. K=64 fixed W_ij=((71*i+13*j) mod256)-128 for i=0..3,j=0..63, R=CW. Target bit locations=4*64*8+2*64*16=4096. Enumerate all locations with both fixed directions:8192 exposure cases,4096 manifested mutations for this image across the two separate controlled direction runs.
   - Normal inputs: all1, one-hot column0/value1, all0. Matched M0/M1/M2/M3(E=1) and both write-granularity models. Record the explicit matrix/denominators; different policies/granularities are matched repetitions, not independent physical trials.
   - Initial exposure precedes the first task (or M3 pre-audit). One-time storage remains across three reads and later reuse with the same input; no repeat exposure.
3. Recurrence subset: every bit of all six augmented rows at columns {0,31,63} =192 locations, both directions, task inputs all1 and one-hot column0, all four methods (M3 E=1), RB/USE/LATER and both granularity models. Include inactive exposures and unreachable event labels explicitly.
4. Epoch E=4 controls use the same192 locations/directions and four timing cuts above, task-input sequence [all1,one-hot0,all0,alternating+1/-1], M3 only, both granularities. On post-failure replay the same original sequence within the one-attempt budget.
5. Separate MAC-only clean-storage controls: K=1 W=(2,0,0,0),x=1, invert the row1 product sign at its sole operation, giving delta=-4; and Stress's balanced L0 multiplier-zero W=(3,-1,0,0),R=(2,1). Independent full/candidate audit must remain zero and make no W/R writes. A transient may complete after one reset/retry; a persistent balanced MAC proxy need not recover and cannot inherit the cell guarantee. No simultaneous cell initiation.
6. Follow-up only after gates: five master seeds {20261011,20261012,20261013,20261014,20261015}, two K=128 fixtures per seed =10 fixtures. W and normal x uniformly drawn integers[-128,127]. Choose128 distinct targeted bit coordinates uniformly without replacement from8192 total per fixture; for each run both fixed directions, M0/M1/M2/M3(E=1,4), both granularities and the one-time case. Recurrence is restricted to the deterministic subset, not scaled into random timing.
   - RNG: Python random.Random seeded by SHA256 of interpolated UTF-8 "EXP-20261011-01|fixture|<master_seed>|<fixture_index>", big-endian integer. Generate row-major W then x using randrange(-128,128); separate selection stream uses the same schema with "|locations" suffix and sample(range(8192),128). Record Python version, raw fixtures and hashes; selected coordinate order is W row,j,bit followed by R row,j,bit.
- This is bounded enumeration/small fixture coverage, not a hardware error-rate or heavy Monte Carlo campaign. Stop after a supported implementation error or explicit time budget; preserve failed fixtures and exact partial counts.

#### Metrics and decision criteria

- Per W/R and bit/direction: exposed cell, manifested mutation, output effect/masking, initial numerical alarm, audit trigger, decoded row/column/bit/delta, correct output versus accepted wrong output, wrong accepted correction, damaged storage remaining, exact rewrite/readback/column restoration.
- Retry requested/performed/completed; reset completeness, recurrence/exposure ordering, repeated failure, safe terminal DUE and unreachable events; later-input output/storage status. Do not count a failed repair or alarm as CE, restoration or successful retry.
- Clean false recovery/rejection and MAC-only W/R writes; audit/probe disagreement; bytes read/written by method and physical unit, probe products, audit integer operations, retained E-input/output/checkpoint capacity and measured software time. A full G4 audit is8K payload bytes before physical gather overhead; a candidate column is8 logical bytes; probes still read the group and do6K dot terms each. Charge all R16 execution work.
- Primary pass: zero misrepair for supported stable snapshots, exact decoded/restored raw word whenever authoritative repair is performed, zero MAC-only storage writes, zero clean false recovery, no wrong output publication in the supported cell-only exact policy. The separate MAC controls may expose unqualified compute recovery; their required invariant here is no healthy-storage write. Inactive/zero-activation no-alarm cases remain visible and may leave damaged storage; do not label them repaired or as output SDC.
- Recurrence contract: correct write can restore current bytes; renewed exposure may defeat progress. Require correct bounded recovery or explicit safe exhaustion for the named event sequence. A recurrence after readback is new corruption, not failure of the previous snapshot proof.
- If M2 cannot beat M1 in total constrained-path movement/work at equal supported correctness, drop the locator as the baseline accelerator. If M3 prevents latent/epoch publication at acceptable counted cost, retain cadence for later hardware evaluation; no cadence is selected solely from a zero-error fixture.
- Any supported raw misrepair, stale accumulator replay or healthy-storage MAC write rejects the implementation. Secondary two-cell escapes delimit the bound. No FP8 correction/quality claim or native area/energy/latency follows.

#### Required outputs

- Run directory: 30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/<unique-run-id>/.
- README.md with source main commit, actual commands/runtime/environment/resources and gate/partial-run status; config.json with exact matrix and RNG; seed_fixtures.json and independent validator/source hashes.
- cell_event_trace.jsonl with selected raw bit/state, exposure/write/read/audit/reset/retry/publication events; witness_cases.json including all negative controls.
- results.csv and metrics.json stratified by object/bit/direction/manifestation/input/method/epoch/granularity/event; separate output-correction, storage-restoration and repeated-failure columns.
- audit_and_repair_cost.md with logical/physical bytes, probes, buffering and assumptions; analysis.md with retained failures and decision table. Preserve incomplete denominators and externally reference excessive traces. Future output paths are not executed results.


### EXP-20261011-02 — Spatial MAC containment including widened checksum planes

- **Status:** DONE — October 12 Stage0/K32 refinement completed on 2026-10-12; the older K64 expansion was not executed.
- **Original nightly status:** PROPOSED — not approved, implemented or executed by the proposing nightly pass.
- **Daytime setup (2026-10-12):** User requested a runnable local implementation and will launch it manually. [The new campaign](2026-10-11_single_cell_mac_recovery/README.md) implements the dated Stage0/K32 refinement below; use `./run.sh pilot --experiment mac`. F4 and D2 are comparison candidates, not adopted designs. Setup validation uses gate/smoke only; no K32 pilot or older K64 expansion has been launched by this setup task.
- **Executed results (2026-10-12; published 2026-10-13):** 16/16 jobs including Stage0 completed; all independent validations PASS. Fifteen K32 fixtures produced 10,710 physical execution trials (90 clean, 5,760 persistent and 4,860 transient) and 19,725 paired outcome records. All six supported candidates had zero wrong publication, zero DUE and zero storage writes; expected escapes remain in separately labeled unsafe controls. Runtime 5.166 seconds excluding build; retained artifacts 31.83 MiB. [Results](2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md); [provenance](2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json). F4/D2 remain comparisons; exact integer success does not establish native FP8/physical feasibility.
- **Priority:** HIGH — principal next-day mapping/precision review.
- **Proposed by:** 2026-10-11 04 Synthesis/Experiment Planner.
- **Decision question:** Can G4 remote or G2 local ownership keep one confined faulty MAC lane inside one augmented symbol per codeword when checks execute on faultable lanes, including widened operand decomposition, and what work/traffic does that require?
- **Why now:** Balanced G4 accepts wrong singleton corrections under one MAC fault; spatial Alternatives supplies a conditional one-pass route, but a shared checksum-plane lane can invalidate it.
- **Executor:** VS Code Codex @ Linux server after explicit daytime approval.
- **Estimated resource/runtime:** CPU-only operation model, implementation/runtime unknown; target <2 GiB RAM and <100 MiB compact artifacts, at most10 minutes campaign time, at most4 workers and within existing server concurrency. Deterministic trace/certificate gate before bounded matched fixtures. Stop with explicit partial matrix/counts on timeout or a supported correctness failure.
- **Dependencies:** Exact operation engine with faultable data AND checksum products/accumulators; independent singleton decoder and arbitrary-precision classifier; explicit lane/plane ownership and transfer ledger. Remote dispatch, raw R16/native mixed-width multiply, trustworthy combine/verifier/result repair and physical LPDDR6 commands are not established capabilities. No selector/source-integrity job is required.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md), [Stress](../10_workspace/nightly/2026-10-11_02_stress_single_cell_repair_boundaries.md), [Alternatives](../10_workspace/nightly/2026-10-11_03_alternatives_hybrid_checksums_lane_mapping.md). EXP-20261009-01 remains retained for revision; this focused spatial/width test is an alternative evidence path, not approval of its larger temporal campaign.

#### Arithmetic, groups and precision

- Intended W8(8xK) and x8(K) use full signed INT8 [-128,127]. K=1 deterministic witnesses and K=64 matched campaign. Encode numerical R=CW before injection and retain it signed INT16. No storage bit is injected in this MAC-only job.
- G4 has two groups with C=(1,1,1,1),(1,2,3,4); G2 has four groups with C=(1,1),(1,2). Use local j=1..G, r=2, H=[C|-I2] for each codeword. All H columns must be pairwise nonproportional; compute their determinants independently.
- Raw dot outputs/accumulators signed INT32. Fault-free G4 checksum absolute bound at K=64 is10*128*64*128=10485760. Use signed INT64 for projection/syndrome/repair/combine and independent arbitrary-precision classification; stuck high-bit faults may create full-range INT32 outputs and must not overflow the verifier.
- P8 combined checksum observations and repair buffers are INT64; only plane-dot outputs are INT32. Corrected clean checksum values must return to their stated clean ranges.
- Define all accumulator wraps explicitly as signed decoding of low32 bits after an update. Forced bits apply to raw32 bits before signed decoding. No undefined signed overflow or saturation is introduced. Corrected results must satisfy exact equations/ranges; whole-word original output, not only field residue, is the target. T=0 is the integer reference, not a selected FP threshold.
- Healthy x, original encoding/storage, metadata, normal addressing, combine/checker arithmetic and retained result buffers under the current boundary. A complete hardware ownership ledger must state these assumptions rather than claiming they are implemented/protected.

#### Complete matched placement

Use two illustrative PUs with four lanes each. Do not infer native remote routing from software ownership.

- **B4 balanced control:** each PU computes one G4 data group and its own direct checks. Local L0 owns y1,z0; L1 y2,z1; L2 y3; L3 y4. A lane can damage two same-group coordinates. The naive decoder is deliberately evaluated as a rejection control, without granting it a one-symbol certificate.
- **R4 ring candidate:** PU q's lanes L0..L3 own its group's y1..y4. The same PU L0 owns predecessor group(q-1 mod2)'s z0 and L1 owns that group's z1. No lane owns both data and a check of the same group.
- **L2 local candidate:** each PU handles two G2 groups sequentially. For every group, L0=y1,L1=y2,L2=z0,L3=z1. One persistent lane may affect multiple groups over time but only one coordinate of each.
- Execute data dots in increasing global row order, then direct checksum dots in increasing group/check/plane order. Within each dot use k increasing and reset its own accumulator. Serialize dots assigned to the same physical lane. Record every reset, operand/product, update, combine and result-buffer write with group/coordinate ownership.
- Trace **support** from each physical injection site to every final augmented coordinate, including propagation through a combined widened check. For R4/L2 require worst-case structural support size <=1 per group for every modeled lane, not merely observed wrong-symbol count on a zero-product fixture. B4 is intentionally uncertified. No cosmetic result-label permutation is a valid remap.

#### Widened checksum execution comparators

1. **N16 hypothetical native:** multiply signed R16 by signed x8 directly with widened product and INT32 dot. R dot uses its assigned lane; this is a software mixed-width reference, not a known native FP8-PIM instruction.
2. **P8 signed-byte planes:** for each clean R value compute h=floor((R+128)/256) and l=R-256*h, so l in[-128,127]; G4 clean R in[-1280,1270] gives h in[-5,5]. Store/derive the exact signed8 pair; compute z_l=sum l*x and z_h=sum h*x in separate INT32 dots, then combine z=z_l+256*z_h in trusted INT64. Validate exact clean decomposition for every coefficient.
   - In the **contained** P8 schedule both planes of a checksum stay on its original assigned lane, even across reset phases. Their error can change one check coordinate; it cannot spread to its sibling check. Charge two dots/check and the combine.
   - P8 is only for clean R in this MAC-only job. It does not cover all raw corrupted R16 patterns: e.g.32767 requires h=128, outside signed8. Do not extend this encoding to EXP-20261011-01 cell faults without resolving that boundary.
3. **P8-leak negative control:** R4 placement labels unchanged, but the successor PU's L0 computes both z0 low and z1 low planes of the predecessor; high planes retain their original lanes. One L0 fault can now damage two checks in one codeword. Certificate must reject it even before sampled outcomes.
- Direct ordinary z must come from these faultable products, never from a healthy recomputed oracle. Combine/projection/repair are independent healthy controller operations in the proposed boundary; certify/charge their required path separately.
- For8 data rows, N16 G4 uses12 dots versus L2's16; contained P8 uses16 versus L2's24. The apparent G2 logical-work premium changes from33.3% to50% with this decomposition. These are term/dot counts, not cycles. Storage: G4 R16 is8K checksum bytes beside8K W bytes; G2 R16 is16K beside8K W bytes, before packing/placement. Do not equate these with reusable OD-ECC capacity.

#### MAC fault catalogue, location and persistence

These are explicit operation-level proxies requiring daytime review; no claim that the catalogue is a measured LPDDR6 distribution or covers every full-lane failure.

- Persistent multiplier output stuck0 and product sign inversion: apply to every product performed on the selected physical PU/lane across all its data/check/plane dots, initial execution and same-path retry.
- Persistent accumulator bit stuck0/stuck1 for bits {0,8,30}: force the chosen raw bit after reset and after every update for each dot on that lane. The same bit/mode persists across resets; a reset is not healing. This is a MAC accumulator defect, not permanent DRAM cell initiation.
- Transient product sign inversion: exactly one explicitly enumerated physical product operation, then stop injection. Enumerate k={0,floor(K/2),K-1} in each dot owned by the selected lane, deduplicating k for K=1; each chosen event is a separate trial, never a flip in every dot at once.
- Enumerate all8 lanes,8 persistent modes (2 product plus6 accumulator), both width models and all three placements; additionally P8-leak under the same modes. No overlapping lane faults or simultaneous cell errors.
- Log zero-effect/inactive faults separately. Retain the same intended W/R/x for all matched cases; begin a new independent case from clean accumulators/results. Retry uses the same persistent lane mode or an ended transient.

#### Decoder, audit and completed recovery

- Exact runtime singleton decoder: if s=0, accept the observed codeword; else enumerate six/four H directions and the exact nonzero amplitude. Require exactly one direction, reconstruct the augmented result by subtracting its error, and verify H on the repaired result. Runtime acceptance cannot consult hidden original outputs.
- R4/L2 may authorize this correction only with a valid offline structural footprint certificate and the stated arithmetic/resources. B4/P8-leak execute the same naive rule as explicitly unsafe controls; record their wrong acceptance instead of presenting it as supported CE.
- Runtime checksum correction edits z in the retained result buffer, not stored R. Storage audit is independent and clean in these trials; log any W/R write as an implementation error.
- If decoder abstains, reset every affected data/check/plane accumulator and partial, then retry the entire affected group once from original x on the same placement. Persistent defects remain; failure after that attempt is explicit DUE. No hidden classifier-triggered retry after s=0/accepted miscorrection.
- R4/L2 goal is actual correct result publication, including correctly reconstructed checksum results where they are retained. Universal abstention fails the supported recovery objective even if it prevents SDC. Keep original-data correctness, whole augmented-word correctness and retry completion separate.

#### Deterministic gate and matched trials

- Reproduce Stress B4 multiplier-zero W=(3,-1,0,0),x=1,R=(2,1): y=(0,-1,0,0),z=(0,1),s=(-1,-3), wrong accepted y=(0,-1,1,0).
- Reproduce B4 zero W/x=1 with L0 accumulator bit0 stuck1: y=(1,0,0,0),z=(1,0),s=(0,1); naive checksum correction accepts wrong data. R4/L2 must recover the intended augmented words when properly contained.
- R4 deterministic two-group fixture: W groups(3,-1,0,0) and(2,5,-2,1),x=1, all8 lanes/modes/N16/P8; include clean all-zero and signed-extreme fixtures. Verify trace support, resets and direct-check execution with an independently written decoder/classifier.
- **Required P8-leak witness:** predecessor group W=(1,0,0,0), own/successor group zero,x=1; successor L0 multiplier-zero affects both predecessor low checks. Its y=(1,0,0,0),z=(0,0),s=(1,1) leads to wrong accepted all-zero data. A passing structural certificate for this layout is itself a gate failure.
- Inspect all clean R coefficient decompositions and integer bounds; do not implement a plane width that silently cannot represent its clean values. Validate exact clean equivalence of N16/P8.
- Follow-up gate: all clean outputs exact; certified R4/L2 have zero wrong original data/augmented-word publication and no unnecessary abstention on supported deterministic faults; B4/P8-leak negative witnesses reproduce. Keep scope labels explicit. Stop on a supported implementation/certificate error.
- Matched K=64 campaign: master seeds {20261011,20261012,20261013,20261014,20261015}, two tiles/seed per input family =30 fixtures. Families U: uniform W/x[-128,127]; O: uniform W and x one-hot at(master_seed+tile_index) mod64 with nonzero value uniformly drawn[-128,127]; H: uniform W and x all127.
- RNG Python random.Random seeded from SHA256 big-endian integer of interpolated UTF-8 "EXP-20261011-02|<master_seed>|<family>|<tile_index>". Draw row-major W using randrange(-128,128); U draws x next, O redraws its single value only on0, H consumes no x random draws. Record Python version, raw fixture hashes and all fault events.
- For each fixture/config run all8 lanes/8 persistent modes and the enumerated distinct transient events. Trials are this explicit finite matrix; placement/width repeats are paired fixtures, not independent hardware samples. Include clean run per fixture/config. No Monte Carlo extension or extra catalogue without further review.

#### Metrics, criteria and decisions

- Structural support certificate, observed bad augmented-symbol counts/group and trace-linked changed products/accumulators; ordinary residual, initial alarm/zero-alarm wrong word, decoder location/delta, exact data and full-result CE, wrong accepted correction/SDC, abstention and DUE.
- Requested/completed retry and repeated failure, clean false correction, unchanged stored W/R, zero-effect faults and correct-only-checksum repairs separately. No cell-repair credit for a corrected runtime z.
- Count dots/plane MACs/reset/combines/verifier work, R/x placement/copy/stream bytes, returned z bytes, physical PU/lane phases and retained results. Model remote-R placement and streaming as distinct ledger scenarios; count all bytes instead of inferring bandwidth/overlap. Record software runtime and unresolved native command/width/ownership feasibility.
- Supported R4/L2 pass: every modeled single confined lane structurally affects <=1 augmented coordinate/group, all effectful supported exact cases publish the original data/whole word, zero clean false correction and zero storage writes. Any certified wrong publication, missed dirty check, verifier overflow or unlogged plane sharing rejects the certificate/implementation.
- B4/P8-leak expected escapes reject those unconditional correction claims, not narrower cell theorems. Observed zero bad-symbol count cannot replace a structural worst-case certificate.
- Prefer R4 only if real remote placement/operand width/traffic can support its certificate; prefer L2 only if simpler local support justifies measured work/capacity premium. If neither is realizable, retain MAC recovery as OPEN and revisit the scoped temporal proposal; do not declare the original hardware target solved.
- Exact software success does not select FP8 precision/group, validate one generous T, quantify task-quality harm, establish complete physical full-lane coverage, or measure native latency/area/energy.

#### Required outputs

- Run directory: 30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/<unique-run-id>/.
- README.md with actual main source commit, commands/environment/resources/runtime and gate/partial-run status; config.json/seed_fixtures.json and exact injections.
- ownership_certificate.json and ownership_trace.md for each lane/plane/reset/combine/result path, with the rejected P8-leak support explicitly retained.
- witness_cases.json; compact fault_trace.jsonl preserving every failure/negative control; results.csv/metrics.json stratified by layout/width/mode/lane/effect and input family.
- routing_width_cost.md with logical/native-operation/byte ledger, required commands/resources and OPEN physical dependencies; analysis.md with decision table and reproducible lane-support/cost figure if useful.
- Independent validator and source/hash records, all failure fixtures and actual stopped-run denominators. Large traces may be externally referenced; future output paths are not completed results.


#### 2026-10-12 refinement — complete reconstruction ownership and native-contract comparators

- **Status:** PROPOSED; this refinement grants no execution approval. The original entry and other EXP statuses remain unchanged.
- **Priority:** HIGH.
- **Decision question:** Can a complete certified checksum execution path return the original augmented word, and are row-factored checks or two actual remaps competitive when wide operands, final reconstruction and every recovery operation are charged?
- **Related evidence:** [October12 synthesis](../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md), [Explore](../10_workspace/nightly/2026-10-12_01_explore_wide_checksum_lane_containment.md), [Stress](../10_workspace/nightly/2026-10-12_02_stress_wide_checksum_reconstruction.md), [Alternatives](../10_workspace/nightly/2026-10-12_03_alternatives_native_redundancy_exact_recovery.md).
- **Executor / dependencies:** VS Code Codex on the Linux server after daytime approval; extend the entry's exact operation engine, independent support/rank checker, decoder and outcome classifier. Require independent pristine operand copies, deterministic row order, complete operation-to-lane trace, healthy controller/result buffers and actual dispatch documentation. Hardware/native capability remains OPEN where documentation is absent.
- **Estimated resources:** bounded CPU-only gate plus pilot; target <=10 minutes campaign runtime, <2 GiB RAM, <100 MiB retained compact artifacts and <=4 workers within server concurrency. Implementation time is unknown; record actual wall time separately. Stop at the bound with explicit partial denominators. No GPU, long simulation, Monte Carlo expansion, RTL/synthesis or platform-specific deployment is authorized by this proposal.
- **Approval slice:** Stage0 below and the K32 pilot are the next reviewable slice. The older K64/30-tile expansion remains a later PROPOSED step, not an automatic follow-on. No native FP8 codec/decoder, empirical FP threshold/quality/correction study, T sweep or statistical tolerance selection is included. EXP-20261008-03 stays user-DEFERRED. No storage fault, joint cell+MAC fault or selector/control-fault campaign is added.

##### Exact operation and arithmetic contract

Retain two illustrative four-lane PUs, W8(8 x K), x8(K), signed INT8 [-128,127], two G4 groups with r=2 and C rows (1,1,1,1),(1,2,3,4). Retain the earlier G2/r2 local comparator. Canonical clean R=CW is signed INT16; stored W/R and all extra copies are healthy in this MAC-only pilot. Raw row/plane accumulators and returned row words are signed INT32, with each update explicitly wrapping its low32 bits and then signed-decoding them. Product faults act before accumulation. Controller combine, syndrome, direct reconstruction and comparisons use healthy exact INT64; an independently written arbitrary-precision oracle classifies and checks bounds. T=0 is this integer reference only. Clean output bound is K*16384; clean weighted G4 check bound is 10*K*16384. All forced raw bit operations are defined without C/C++ signed-overflow undefined behavior.

The next slice compares six candidate executions on the same intended tile:
1. R4 N16, R4 contained P8, L2 N16 and L2 contained P8, exactly as specified above.
2. **F4 factored checksum rows:** primary group q's y_i uses PU q lane i-1. Keep the primary W8 and canonical R16; add two independently generated pristine W8 copies. For each group/check t, compute four independent copy-row dots in the same k order/reset semantics as primary rows. All four dots for z0 use successor PU L0; all four for z1 use successor PU L1. The copies supply raw W8, not R16 or a previously computed primary y. Form z_t=sum_i C_ti*P_ti in healthy exact INT64, retaining each partial before combine. Check dots, including every reset/product/update, are faultable. No primary-y reuse, cross-check partial reuse or shared faultable data/check combine is allowed in the certified candidate.
3. **D2 cycle-remap comparator:** within each PU, A row i uses lane i-1 and B row i uses lane (i mod4), i=1..4. Every product, partial, reset, accumulator update and result of a row must use its specified owner. Complete A then B with identical healthy operands/order and separate retained raw INT32 words. No label-only permutation is allowed. D2 is a different MAC publication policy proposed for comparison, not an adopted replacement for the user's checksum/T policy; its separate approval must explicitly cover that comparison.

Certificates trace the union of all final coordinates affected by each physical lane over the full execution interval, including digit/byte partials, reconstruction, conversion and final-buffer writes. H=[C|-I2] must have independent pairs of columns; under the unrestricted support envelope require rank(H restricted to F_l union F_h)=size of the union for every lane pair, including l=h. R4/L2/F4 require singleton support in each group. The D2 proof uses actual A/B/recovery owners and retained observations, rather than treating temporal observations as six spatial checksum coordinates. Full-lane coverage is still not established beyond the declared catalogue and graph.

##### Exact injection and persistence

For every candidate, enumerate all eight physical PU/lane owners and the original eight persistent modes: multiplier output zero, multiplier product sign inversion, and accumulator raw bit {0,8,30} stuck0/stuck1. Product sign inversion is signed integer negation before the defined INT32 update; legal INT8/R16 product bounds avoid product-negation overflow. Force accumulator bits after every reset and every update. Keep the same faulty physical lane/mode through all primary dots, check/copy dots, A/B passes, retries and selective recovery. Reset never heals a persistent MAC defect.

Separately enumerate transient sign inversion of exactly one product, at k={0,floor(K/2),K-1} in each actual owned dot, deduplicated for K=1. Enumerate event identities from the real candidate instruction trace; an event does not repeat in every dot or pass. Recovery-only transient events must be retained when a preceding online disagreement can reach that operation; do not inject a second initiating fault to force a branch. List unreachable recovery event sites separately from executed trials. Never replace operation injection with a final-output bit mutation. No simultaneous faulty lanes, W/R bit corruption, x corruption or addressing/selector fault is injected.

##### Online recovery, publication and gates

For R4/L2/F4, retain the earlier exact singleton-direction qualification. s=0 accepts only under a valid candidate certificate and declared clean arithmetic. For s!=0 require one exact direction/amplitude explanation:
- In the **subtractive comparator**, use the existing damaged-coordinate minus inferred error.
- In the **direct survivor comparator**, if the unique bad coordinate is data j, replace it with z0 minus the sum of the other intact data coordinates, then independently verify the weighted check and whole H equation. If it is z0 or z1, rebuild that check from the intact data. Check clean ranges and exact revalidation before publication.
- The oracle never chooses the coordinate, creates an alarm or supplies a repair value. INT64 exact success compares implementations here; it does not validate the native FP cancellation claims.
- On online abstention, perform the original single complete-group reset/retry with the same persistent fault and then explicit DUE if necessary. Record original-data and retained augmented-word outcomes separately. All W/R writes must be zero in this MAC-only job.

For D2, determine disagreement rows per PU by raw32 equality; all healthy row arithmetic is deterministic:
- Zero disagreements: publish either matching observation.
- Two disagreement rows: intersect their two-element suspect owner sets S_i={i-1,(i mod4)}. Require exactly one owner. For each row choose its retained observation whose physical owner is outside that owner; matching rows remain valid.
- One disagreement row: its S_i contains two suspects. Select the lowest-numbered lane in that PU outside S_i, reset it and execute only that row once with the original W/x/order. Require a valid clean-range result equal to at least one of the two retained observations. Publish that result. The fault remains at its original owner.
- More than two disagreement rows, invalid intersection, recovery mismatch/range failure or failed dispatch/retention certificate: abstain and explicit DUE. No gold-based choice or repeated search through owners. With one fixed faulty lane among the eight, at most one PU needs the extra row.
- If hardware cannot dispatch a single row, describe the independently certified full third-pass alternative and its 24K product count in the capability ledger; do not silently simulate selective dispatch as native support. D2 retains canonical W/R storage-audit dependencies; repeated arithmetic equality cannot detect coherent stored-cell corruption.

**Stage0 mandatory deterministic gates:**
- Retain all earlier B4 and P8-leak witnesses and R4 two-group fixture W=(3,-1,0,0),(2,5,-2,1), x=1, plus zero and signed-extreme cases.
- Add the coherent shared-recombiner witness W=(1,0,0,0), R=(1,1), x=1: a faulty L0 accumulator reused for y1 and both final checksum combines, LSB stuck0 through resets, returns all-zero observed augmented word with syndrome zero. Complete support {y1,z0,z1} must fail the pair-union certificate. Execute this reuse as a separate deliberately uncertified MAC-arithmetic control, not a new controller fault. Do not report a syndrome-triggered alarm that does not exist.
- Validate F4 healthy z=Cy, check-copy independence, and all lanes/modes. Deliberate primary-y reuse and cross-check partial reuse must be rejected where their complete supports exceed the certificate.
- For D2, enumerate each bad owner with zero/one/two disagreement fixtures, verify the two-set intersection and chosen outside-owner recovery, and retain a same-owner recovery control as uncertified. At least one fixture must expose that accumulator reset does not heal stuck bits.
- Independently verify every pair of H columns and compute complete support/rank failures before running matched cases. Stop the supported candidate on a gate failure; expected uncertified-control escapes remain recorded evidence.

##### Fixed pilot fixtures, trials and stop rules

After the gates, use K=32, seeds {20261012,20261013,20261014,20261015,20261016}, one tile per seed for each of U/O/H: 15 base tiles, identical across all six candidates and recovery comparators. Generate and retain canonical fixture arrays once, with hashes:
- Use a separately initialized SplitMix64 stream for each seed/family: initial state = seed XOR family tag, with U=1,O=2,H=3; each next call adds 0x9E3779B97F4A7C15 modulo2^64, then the standard xor-shift/multiply steps (shift30/multiply0xBF58476D1CE4E5B9, shift27/multiply0x94D049BB133111EB, xor shift31). Draw signed INT8 as (next() AND255)-128. Fill W row-major before x.
- U: full-range random W and x. O: random W, zero x except position seed mod32, whose drawn INT8 value is redrawn if zero. H: W and x all127 (repeated seeds are retained provenance, not five independent random H samples).
- Derive clean R and both F4 copies from the same pristine W before injection; random generator state is never used by fault recovery.
- Run a clean baseline for every tile/candidate, then all eight lane owners x eight persistent modes (64 physical fault trials per candidate/tile, 960 per candidate for the pilot); subtractive/direct decoders share the same observed execution and are paired outcomes, not independent trials. D2 is one policy.
- Transient denominators equal the actual deduplicated reachable product-event list for each candidate/tile. Log primary/check/pass/recovery stage, owner, stream and k. Report candidate-specific counts; do not pretend unequal instruction graphs have identical fault-event denominators.
- Re-run negative controls on Stage0 fixtures rather than expanding their unsafe graphs into a large random campaign. Stop immediately on a supported wrong publication/overflow/certificate violation, preserving the first reproducer and completed counts. Zero observed escapes alone never replaces the structural certificate.

##### Metrics, cost and design-changing criteria

Report clean false alarms/abstentions, exact original-data publication, exact augmented-word publication for checksum policies, correctly repaired checksum-only cases, CE, completed retry/selective recovery, DUE, wrong acceptance/SDC, miscorrection, ineffective/inactive injection, any stored W/R edits, and all actual denominators. Stratify by candidate, recovery method, seed/family, lane, fault mode/site/persistence and affected final support. Record syndrome visibility separately from an alarm/recovery decision.

Charge actual row products, resets, partial/result returns, INT64 combine/verifier/reconstruction operations, copied/consumed W/x/R bytes, owner transfers/dispatches, retained raw buffers and completed recovery. Eight-row G4 counts before recovery are N16=12K, P8=16K, F4=24K, D2=16K; D2 selective worst-case adds K (17K total). Full third pass would be24K. These are software term counts, not native cycles/energy.

For this integer model, base G4 payload W8+R16 is16K bytes; F4 adds16K bytes of W copies (32K total). Retained F4 check objects are two INT64 values per group,16 bytes/group, plus its explicitly charged row partials; D2's two eight-row INT32 buffers are64 bytes plus W/x checkpoint/replay data. Keep the separate analytical FP storage ledger (canonical W8/R32 12bytes/column/group versus factored20, five-word exact check objects) distinct from these integer quantities. Audit/re-encode/copy refresh and bandwidth costs cannot be inferred from MAC counts; leave implementation-specific amortization OPEN.

Success for a certified exact candidate requires zero clean wrong acceptance/false DUE and zero wrong publication under the specified fault matrix, with original-word recovery rather than universal abstention. Supported singleton checksum errors must be repaired including retained z; D2 must publish the correct original rows under its valid deterministic owner contract. Any certified wrong publication, unlogged shared support, arithmetic overflow, golden-assisted trigger/choice or W/R edit rejects the implementation. Expected coherent negative controls reject their graph, not independently healthy reconstruction.

A structurally valid F4 result favors it only if documented native matching arithmetic/copies/traffic can support it at competitive cost; unacceptable copy/return/audit overhead favors the contained wide path or D2. D2 exact success warrants separately reviewing the changed MAC policy and real selective dispatch, not adopting it automatically. Absent wide-R, native replay/remap or healthy-combiner evidence, retain physical feasibility as OPEN. None of these integer outcomes selects FP8 format/group/T, proves real FP healthy-code matching, establishes physical full-lane coverage or measures hardware latency/area/energy.

##### Required refinement outputs

Retain the original job output root and put this slice under:
`30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/<unique-run-id>/2026-10-12_native_contract_pilot/`

Require:
- README.md: actual main source commit, commands/compiler/environment, runtime/resources, approval-slice gate and partial status.
- config.json and seed_fixtures.json: exact PRNG/arrays/hashes, modes/sites, mapping/order/precision and recovery budgets.
- ownership_certificate.json and ownership_trace.md: complete candidate supports, pair-union ranks and rejected shared-recombiner/partial-reuse graphs.
- witness_cases.json and compact fault_trace.jsonl: every failure/control, actual accumulator resets/updates, returns/combine paths and online decisions; preserve relevant raw bits.
- selection_trace.jsonl: D2 disagreement sets, intersected/excluded owners, selective owner/result and any abstention, without gold-assisted logic.
- results.csv, metrics.json and cost_ledger.md: paired comparator outcomes, correct check repairs, exact denominators/partial matrix, counts/bytes/retention/recovery, no invented native timings.
- native_capability_ledger.md: documented operand/product/accumulator formats, command/minimum kernel/row dispatch, wide/digit support, matching native rounding/order, every final reconstruction owner, copy/audit/retention and recovery dependencies. An undocumented item is OPEN, not a successful trial.
- analysis.md and independent-validator records: which contract failed/survived, decision table and reproducible support/cost figure if useful. FP finite-return/threshold obligations remain analytical/deferred; output paths are required future artifacts, not completed results.


---

### EXP-20261013-01 — Native-word P/Q representation and eligibility gate

- **Status:** PROPOSED — no execution approval, implementation or campaign result from this nightly pass.
- **Priority:** HIGH — establish the native target/capture contract before selecting a smaller outer checksum.
- **Proposed by:** 2026-10-13 04 Synthesis / Experiment Planner.
- **Decision question:** Can bytewise P/Q encode the same independently computed row outputs as numerical F4, reconstruct supported single raw32 errors, and retain a practical size advantage without disguising unmatched native kernels, uncontained work or unobserved R storage?
- **Why now:** Tonight's finite numerical theorem survived stress, but native function mismatch can produce a zero-recheck wrong correction. The P/Q alternative saves outer representation while inheriting that eligibility condition.
- **Executor:** VS Code Codex on the Linux server only after daytime approval.
- **Estimated resource/runtime:** CPU-only documentary/pure-byte gate and bounded trace adapter; planning target <=5 minutes execution, <1 GiB RAM, <50 MiB compact outputs, <=2 workers within existing concurrency. Implementation time unknown. Stop on a supported failure or time bound with exact partial denominators. No device, GPU, native FP campaign, long simulation, RTL/synthesis, hardware benchmark or Monte Carlo expansion.
- **Dependencies:** independent GF256 encoder/decoder/validator, documented raw capture and complete ownership, fixed fixture hashes. Part C additionally needs separately approved and completed EXP-20261011-02 October12 Stage0/K32 F4 row traces with each raw copy-row return; a results table or already combined z is insufficient. Do not mark or run that dependency APPROVED automatically. Part A/B can be reviewed/executed independently; absent traces leave C not executed with explicit evidence gap.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md), [Explore](../10_workspace/nightly/2026-10-13_01_explore_native_output_exact_checks.md), [Stress](../10_workspace/nightly/2026-10-13_02_stress_native_output_repair_boundaries.md), [Alternatives](../10_workspace/nightly/2026-10-13_03_alternatives_native_word_parity.md), existing EXP-20261011-01/02.
- **Scope / policy:** preserve FP8, checksum correction and one generous preselected metadata T. This job tests byte coding and an integer operation-trace adapter, not a native FP codec/MAC simulator or empirical FP correction/T/quality validation. EXP-20261008-03 remains user-DEFERRED. Numerical-T translation, raw signed-zero publication and supported nonfinite correction remain proposals for review, not implemented policy changes in this slice.

#### Part A — documentary native eligibility and storage observability

Create a profile for the intended primary and both independent check-row executions. Record evidence pointers for actual commands/kernel/call shape, padding/tile geometry, product/accumulator formats, partial reduction/merge tree, resets, FMA semantics, rounding (and any stochastic state), scales, conversion, epilogue and output capture. Numerical F4 needs the same healthy numerical function; P/Q needs identical healthy raw32 words, including signed zero and capture before FP coercion/NaN canonicalization. A dtype/vendor label or a lucky zero code check is not matching evidence.

Trace each multiplier, reset/update, partial, conversion, return, combine, retained buffer and publication operation to its physical owner. Use the illustrative two-PU/four-lane F4 mapping only as a hypothetical graph until actual dispatch is documented: primary group q row i (i=1..4) on PU q lane i-1; all four copy-0 dots on successor PU L0; all four copy-1 dots on successor L1; healthy controller assembly/verification/reconstruction. Require <=1 affected final coordinate per group for every modeled lane. Copies and x are pristine/healthy in the MAC slice; controller and ordinary metadata/addressing are healthy boundaries, with implementation OPEN.

Do not execute native commands to fill unknowns. A missing match/capture/owner guarantee stays OPEN and blocks a native eligibility claim, independently of Part B success. Preserve Stress's reduction-order mismatch as a documented analytical rejection control, without building an FP simulator.

List separately which runtime/audit path observes primary W, canonical R and each extra W image, and when a real write/readback/reuse would occur. F4/PQ output checks never consume canonical R. Keep the separate EXP-20261011-01 repair/recurrence dependency; no broad hash/selector guard or new repair protocol is required by this gate.

#### Part B — exact raw-word code configuration and trials

- Group G=4; r=2 opaque32 checks P,Q. Each word uses four byte slices b=0..3 with b=0 the least significant byte; serialize UINT32 little-endian. Endian conversion is explicit.
- GF256 uses primitive polynomial0x11d, alpha=(1,2,4,8). P_b=XOR_i A0_i,b and Q_b=XOR_i alpha_i*A1_i,b. Independent copy-row arrays A0/A1 supply the two parities. Never form both from the observed primary data in a MAC-coverage test.
- H over GF256 has columns (1,1),(1,2),(1,4),(1,8),(1,0),(0,1). Addition/subtraction is XOR, not a numerical FP residual. Implement multiply-by2 by left shift, conditional polynomial reduction and low8 mask; repeat for4/8. Independently validate with a general polynomial GF multiplication implementation.
- For each byte, u=XOR data XOR P, v=weighted-XOR data XOR Q. Informative bytes select data j if u!=0 and v=alpha_j*u; P if u!=0,v=0; Q if u=0,v!=0. All informative bytes must select the same word coordinate; zero bytes carry no location. Unsupported/inconsistent locations abstain. Do not independently repair multiple words byte by byte.
- Reconstruct data j as P XOR the other three retained data words, then full four-byte P/Q recheck. Rebuild a bad P/Q from intact primary words. The oracle only labels correctness; it never localizes, supplies a runtime repair or triggers recovery.
- Raw data and parity words are integer/opaque bit strings. A NaN-looking parity is valid; it must never be checked or converted as a floating value. Nonfinite-looking primary fixtures here are raw codec inputs, not a healthy native profile or an approved nonfinite publication extension.
- Fixed clean code-data vectors:
  1. (0x00000000,0x00000000,0x00000000,0x00000000).
  2. (0x3f800000,0x80000000,0x00000001,0x7f7fffff).
  3. (0x7fc00000,0x7f800000,0xff800000,0x7fa12345).
  4. (0x3f800000,0x40400000,0x00000000,0x00000000); P=0x7fc00000 is the mandatory opaque-parity control.
- Generate clean P/Q for each fixture; for each of6 final coordinates,4 byte slices and255 nonzero byte XOR masks inject exactly one final-word codec error:4*6*4*255=24,480 deterministic cases. Persistence is one changed retained codec word through decoding; there is no physical MAC interpretation for this direct mutation.
- Add full-word XOR masks {0xffffffff,0x7fc00000,0x80000000,0x12345678,0x00010001} at each of6 coordinates for each of4 fixtures:120 mixed-word cases. These paired deterministic fixtures are not independent hardware fault samples. No RNG/seeds are needed for this exhaustive finite gate.
- Verify all15 column-pair determinants nonzero, every clean codeword, and full original-word reconstruction in all24,600 supported mutation cases.
- Mandatory controls: observed raw words (2,3,0,0,0,0) with intended zero must expose wrong row3 repair (2,3,1,0,0,0); label two-word out-of-envelope, not supported CE. (1,256,0,0,0,0) must abstain for inconsistent informative-byte locations. Raw primary0x7fc00000 replacing intended0xbf000000 must reconstruct0xbf000000 in the codec, without numerical NaN evaluation or a publication claim.
- Native mismatch control uses externally specified raw target0, copy-row2 target0x3b000000 and primary observation0x40000000: P/Q may repair to the wrong copy target with zero recheck, but the eligibility validator must reject the mismatched profile. Do not use gold at runtime to make the code abstain.
- Shared copy partial across P/Q and shared primary/check recombiner are deliberately uncertified graphs. Their complete support must be rejected before granting one-word coverage, even if sampled syndromes vanish. No arbitrary control fault is introduced.

#### Part C — matched integer operation-trace adapter, conditional on approved dependency

Reuse only EXP-20261011-02's October12 F4 Stage0/K32 pilot observations. Kernel W8(8xK),x8(K) full signed INT8 [-128,127]; raw signed INT32 row accumulators with explicit low32 wrap, signed INT16 canonical R=CW; healthy INT64 numerical assembler and independent arbitrary-precision classifier. K=1 deterministic gates and K=32 pilot, two G4 groups, numerical C=(sum;1,2,3,4). Raw P/Q uses the same returned INT32 bit patterns as opaque UINT32 without any INT32-to-FP32 numerical conversion.

Five existing seeds {20261012,20261013,20261014,20261015,20261016}; one tile/seed/family U/O/H =15 tile records, preserving the dependency's exact SplitMix64 fixtures/hashes. Repeated all127 H tiles are not independent random samples. No new fixtures, distributions or larger K campaign.

For every recorded candidate event, retain primary and both sets of copy-row observations before combine. Feed the very same observations to:
- Numerical F4 INT64 sums/weighted sums and direct survivor decoder with integer T=0.
- Independent P/Q encoder/decoder at byte level with unconditional supported codec reconstruction, kept separate from numerical publication.

The physical catalogue is exactly the dependency's eight owners x eight persistent modes: multiplier output zero/sign inversion, accumulator raw bit{0,8,30} stuck0/stuck1 applied after every reset/update. The same physical faulty owner/mode persists through primary/check dots, retries and selective work; resetting is not healing. Thus the pilot has960 persistent event records for F4 (15 tiles*8owners*8modes), with per-group outcomes; do not multiply these physical counts by the number of outer-code comparators.

Transient product sign inversion is one actual owned product at k={0,floor(K/2),K-1} per actual stream, deduplicated; preserve recorded stage/site/k and ended transient status. Actual reachable trace events define denominators. No final-word proxy substitutes for these physical injections, no new initiating event forces an unreachable recovery branch, and no simultaneous cell/MAC fault is added. If the dependency trace omits copy-row partials, request a later separately reviewed instrumentation amendment rather than fabricate them or rerun an unapproved campaign.

Supported complete singleton graphs must reconstruct original data and augmented checks/parities. Runtime decoding never consults pristine gold. Do not count a tentative word repair as published correction, W/R repair, successful retry or native FP validation. Compare initial alarms/discrepancy visibility, reconstruction and outcome, independently of the unimplemented numerical-T translation.

#### Separate integer R-observability control

This is a small storage-only logical control, not a repair/recurrence campaign or FP cell simulation. For one G4/K1 group use W=(1,0,0,0), pristine copies, R16=(1,1), x=1. After correct encoding set R0 raw bit15 from0 to1:0x0001→0x8001, signed1→−32767. One stored bit persists unchanged through three reads/F4 calculations; there is no MAC fault and no XOR-on-read.

F4 numerical and P/Q outputs/checks must remain unchanged, with latent damaged R explicitly recorded and zero claimed storage writes/repair. A healthy direct column audit H[W;R] must be nonzero. The audit calculation in this control is an observation receipt, not an implemented repair protocol. No recurring exposure is executed here; EXP-20261011-01 remains the proposed exact recurrence/readback/epoch experiment. Logical direction/cell layout is illustrative, not a measured LPDDR6 mixture.

#### Metrics, success/failure and decision impact

- Part A: profile/capture evidence present versus OPEN; matching value/raw target; complete final-coordinate support; shared-work/mismatch rejection; which W/R/copy objects remain unobserved.
- Part B: true coordinate versus decoder coordinate, inconsistent-byte abstention, exact full-word reconstruction/recheck, clean false correction, parity-as-FP misuse, unsupported accepted wrong codeword controls and exact completed/partial counts.
- Part C: actual physical event/site/persistence, per-group support, inactive/zero-effect faults, data/check-only correctness, wrong accepted correction, syndrome/discrepancy, requested versus completed retry and preserved storage. Keep numerical/word codec decisions paired and code reconstruction separate from any later T publication.
- Costs: actual GF shifts/XORs, numerical INT64 combines/verifier/repair work, retained bytes, raw copy returns, owner transfers, W/x/R traffic, copy capacity and software gate runtime. PerG4 retained numerical INT64 checks16B versus P/Q8B; universal numerical80B is an analytical FP comparator, not an implemented codec in this job.
- Eight-row host assembly returns remain96B for all representations (32B primary+64B copy rows). Pre-interface assembled P/Q would be48B versus numerical compact64B/universal192B only if a healthy assembler is documented. Native MAC/copy work stays24K for F4; no measured latency/energy saving is inferred.
- Supported pass requires zero singleton raw-word misrepair, zero clean false correction, rejection of the conflicting-byte control and invalid support/profile certificates. Any valid single-word escape, wrap/endianness error, gold-assisted localization, primary-output-derived check or unlogged sharing rejects implementation.
- Two-word expected escape must remain visible; demanding its universal rejection while retaining all singleton correction would exceed distance3. R-only output success must retain dirty-storage classification.
- Favor P/Q for further review if valid byte coding and matching trace reconstruction provide the retained-object saving without unsupported capture/framing/comparison dependencies. Retain numerical F4 if raw capture or the proposed single-T bridge is infeasible. Reject native eligibility for both if matching row functions/owners cannot be established, independently of CPU test success.
- Passing does not choose FP8 format/group/T, approve nonfinite or signed-zero publication, validate deferred FP correction/quality, repair canonical storage or establish physical full-lane/hardware performance. No canonical promotion follows automatically.

#### Required output path and artifacts

Run root:
`30_experiments/2026-10-13_native_word_checks/runs/EXP-20261013-01_pq_eligibility/<unique-run-id>/`

Require README.md with actual main source commit, commands/environment/runtime/resources/approval slice and partial status; config.json with field/byte layout/fixtures/modes/seeds; independent validator source/hashes; native_profile_capture.md and ownership_certificate.json/trace.md; codec_results.csv/metrics.json and retained witness_cases.json; paired_integer_trace_results.csv plus immutable dependency trace hashes and actual event counts; storage_observability.json; cost_ledger.md separating payload/retention/interfaces from timings; analysis.md stating eligibility and decision limits. Keep all failures and exact partial denominators; externally reference bulky traces. Future output paths are not completed results.


---

### EXP-20261014-01 — Large-group owner/precision/guarantee-cost gate

- **Status:** PROPOSED — not approved, implemented or executed by this nightly pass.
- **Priority:** HIGH — follows the October13 user-requested larger-group guarantee/cost handoff, rather than the historical G4/PQ ranking.
- **Proposed by:** 2026-10-14 04 Synthesis / Experiment Planner.
- **Decision question:** Which larger-G low-r or sparse-code contracts can correct or safely reject a confined physical owner at an honest total cost, and which fail because domain availability, encoded precision, corrupted-word return width or recovery is insufficient?
- **Why now:** The exact rank frontier survived; nominal rounded R32 large-group protection has actual single-bit/codeword collisions. Existing DONE integer campaigns do not validate larger-G execution or select a cheap G4 design.
- **Executor:** VS Code Codex on the Linux server after explicit daytime approval.
- **Estimated resource/runtime:** CPU-only symbolic/deterministic gate plus bounded exact-integer pilot. Implementation/runtime unknown; execution target <=10 minutes, <2 GiB RAM, <100 MiB compact artifacts, <=4 workers within current server concurrency. Start gates, stop/report exact partial denominators on failure/timeout, and do not silently shrink a matrix. No GPU, native FP campaign, Monte Carlo expansion, long simulations, RTL/synthesis or platform deployment.
- **Dependencies:** complete operation/support trace; independently implemented exact rank/decoder/classifier; full signed-byte storage decoding; checked wide hypothetical MAC and BigInt verifier; actual native domain/command/width/return/access documentation where available. Reuse the completed campaign's invariants/provenance practices without rerunning or modifying its immutable runs.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-14_04_summary_large_group_frontier.md), [priority handoff](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md), [Explore](../10_workspace/nightly/2026-10-14_01_explore_large_group_guarantee_cost_frontier.md), [Stress](../10_workspace/nightly/2026-10-14_02_stress_large_group_code_collisions.md), [Alternatives](../10_workspace/nightly/2026-10-14_03_alternatives_large_group_code_tradeoffs.md), completed EXP-20261011-01/02.
- **Scope:** raw sole W/R storage bits and MAC proxies in separate slices; no selector/control, shared-x mutation, RowHammer, burst, permanent stuck storage or simultaneous cell+MAC target. FP8 and one generous preselected metadata T remain; integer T=0 is a reference. Empirical FP/T/quality/correction work remains user-DEFERRED. This job does not select a new datatype, group, probabilistic reliability policy, native decoder or raw-storage sidecar.

#### Stage A — seven-G proof, width and budget gate

Analyze G={4,8,16,32,64,128,256}, r={2,3,4} references plus the derived q/q+1/2q and all-local minima. Keep reject-only, SEC-safe, known-location recovery and unknown-owner correction distinct.

Use exact H=[C|-I] and complete supports through products, reset/update, all coefficient planes, partial/reconstruction/conversion/return and final publication:
- detection/known support: rank(H_F)=|F|;
- unknown owner: rank(H_(F union F'))=|F union F'| for every owner pair;
- SEC-safe: rank(H_(F union {j}))=|F union {j}| for every owner and singleton hypothesis.

No ideal-check oracle or symbol-count-only certificate. For disjoint blocks, record four-primary/helper minima q,q+1,2q; all-local minima ceil(G/3),ceil((G+4)/3),G; r2 singleton domains G+2. Treat them as envelope requirements, not a measured fault distribution. Repeated lane labels across several groups are acceptable only if each individual group's complete support still qualifies.

Verify every r2 mixed/data/check column pair. For sparse candidates use the explicit identity-block/tag proof for all q and independently check small q={1,2,4,8} support-plus-singleton ranks. Check the actual large-G trace supports against the proven structure; do not extrapolate a sampled matrix to a different graph. Do not exhaustively enumerate enormous high-r arbitrary minors or launch an unbounded symbolic search. Include targeted GF257/GF263 mixed-minor failures, projective GF256 G256 limit, and missing residue-lift control. Fields remain analytical comparisons, not selected native numerical encodings.

Recompute INT8 moment widths b_t=8+ceil(log2(sum_i i^t)) for t=0..3. Separately record byte-packed, ordinary INT16/INT32/INT64, conditional finite unit-scale E4M3 fixed-point and sufficient FP standard-format examples. Include clean coefficient width, all actual storage/sign/padding bits, full corrupted-word product/accumulator/return bound and native stream lowering. Native exact R alone does not prove rounded Rx=Cf; retain matching/reduction/epilogue/validity/T obligations as OPEN.

Screen symbolic resource cases D={4,6,16,32,64,128,256,258} and illustrative available-extra-coefficient fractions a={1/32,1/16,1/8}. These are sensitivity points, not confirmed hardware availability/budget. Charge copies, guard banks/preparation, checks/partials, dispatch, retained buffers, full audits/writeback and recovery beyond coefficient payload. Reject a claimed feasible combination if any required domain/width/cost contract is absent; an unknown native parameter stays OPEN, not an invented number. No packet metadata/Link ECC is assumed reusable array redundancy.

#### Stage B — exact integer operation candidates

One group W( G x K ) and shared x(K), signed INT8 full range[-128,127]. R is correctly encoded from pristine W before any storage exposure. Store each signed coefficient row in little-endian whole bytes, using ceil(clean_signed_bits/8) bytes; the full physical word width is8*bytes. Sign-extend from that full width on every read. Do not truncate mutated words to the clean range or regenerate R from damaged W.

Primary data products/accumulators/returns use signed INT32. Check products/accumulators/returns use a hypothetical signed INT64 path with explicit low64 wrap; legal clean and corrupted stored products must first be bounded. These software mixed-width paths are not documented native PIM capabilities. The healthy assembler/verifier/repair and independent classifier use exact arbitrary-precision integers; no wrap, clipping, centered lift, float ratio or unchecked narrowing. All reset and update wraps use raw low bits then signed decoding; avoid C/C++ signed-overflow undefined behavior.

**Candidate D — low-r distinct domains**
- r=2, C=(1;i), i=1..G. Primary row i owns physical domain i-1; check0 owns G, check1 owns G+1. Map illustrative domain d to PU floor(d/4), lane d mod4; do not assume these PUs exist or support joint dispatch.
- All products, check coefficient planes if explicitly lowered, resets, partials, conversions and result writes must remain in their single final-coordinate support. Trusted final assembly is outside the exposed MAC owners.
- R2 clean signed bits are (10,12),(11,14),(12,16),(13,18),(14,20),(15,22),(16,24); byte totals4,4,4,5,5,5,5 per column across the seven G values.
- Exact SEC locates one H direction, requires one integral nonzero amplitude, then reconstructs data j from z0 minus other intact data. Check-only errors rebuild that check from data. Recheck weighted relation/full H, clean corrected ranges and result serialization before publication. Runtime never accesses hidden gold.

**Candidate S — sparse SEC-safe six-domain code**
- q=G/4 stripes; row i=4*j+l+1, j=0..q-1,l=0..3, owns primary domain l.
- Store local P_j coefficients from the sum of that stripe's four W rows, and Q coefficients from sum_(j,l) a_l*W_(j,l), a=(-2,-1,1,2). r=q+1.
- All P_j dots belong to foreign domain4; Q belongs to a different foreign domain5. Primary and each helper use the same faulty physical mode across every dot/reset/recovery. Healthy assembler/result handling is outside all six.
- Local R clean signed width10 bits, byte storage16; Q width11+log2(q), rounded to whole-byte storage. Check payload/column is4,6,10,18,34,66,131 bytes across G. Ideal products are(G+q+1)K; count actual lowering separately.
- Enumerate singleton H directions exactly; a data singleton has one stripe component and its tag, local-check singleton has that stripe/tag0, Q has only final component. Require unique integral amplitude.
- Direct data reconstruction uses its intact P_j minus other three stripe data; local check repair sums that stripe; Q repair uses all intact data/tags. Full H and clean-range recheck. A multi-coordinate one-owner error without a singleton explanation rejects; never solve a falsely unique owner from the oracle. v=(1,-1) gives nonunique owner explanations and must not inherit universal lane correction.

For each observation evaluate paired **reject-only** and **SEC-direct** policies. A nonzero reject-only syndrome is a detection, not CE. A SEC-supported repaired result must equal the original full augmented word; original-data and retained-check correctness are separate. A rejected/unqualified policy gets at most one complete-group reset/retry on the same assigned owners with original x and clean stored operands. An ended transient can recover; a persistent mode remains active and may exhaust as DUE. No gold-triggered retry after s=0 or accepted miscorrection. Candidate S promises detection/SEC-safe rejection, not successful recovery from every persistent multi-output fault. Universal abstention fails Candidate D's supported correction objective.

Record every dot in primary-row order then check-row order, k increasing, with independent reset per dot and actual product/update/result support. No primary-result or faultable shared partial used to generate a reference.

#### Physical MAC injection, seeds and trial matrix

Eight persistent modes: multiplier output0, multiplier sign inversion, and raw accumulator bit{0,8,30} stuck0/stuck1. Apply product modes at every performed product on the selected physical owner; apply forced bits after reset and every update. Data bit positions refer to raw32; check positions to raw64. One owner/mode persists across all its primary/check dots and retry; resetting is not healing. This catalogue is an exact operation-level proxy, not complete physical full-lane coverage.

Transient mode: exactly one sign-inverted product in one actual owned stream, k={0,floor(K/2),K-1}, deduplicated for K=1, then stop. Each event is a separate trial; do not inject once per dot. Recovery-only sites must be identified as reachable under the same single initiating event, not activated by a second fault. Count unreachable sites separately. No final-output mutation substitutes for MAC injection.

After deterministic gates, pilot G={16,64,128,256}, K=32. Seeds={20261014,20261015,20261016}, one fixture/seed for U and O, plus one H per G:7 tiles/G,28 base tiles. Same W/x across candidates and policies.
- SplitMix64 initial state=(seed XOR (G<<32) XOR family_tag) modulo2^64, U tag1/O tag2. Each draw adds0x9E3779B97F4A7C15; xor-shift30/multiply0xBF58476D1CE4E5B9; xor-shift27/multiply0x94D049BB133111EB; xor-shift31, all modulo2^64. INT8 draw=(word AND255)-128.
- Draw W row-major before x. U draws full x; O sets x allzero except position(seed+G) mod32 and draws a nonzero signed INT8, redrawing zero. H uses all W=-128,x=-128; it is one deterministic maximum-clean-magnitude fixture/G with no seed, not repeated independent samples.
- Freeze exact raw fixture arrays/hash, correct R and PRNG state before any injection. New independent trial resets original stored/results state; persistence within its execution/retry is retained.
- Candidate D enumerates G+2 owners; S enumerates6. All8 persistent modes produce26,432 D and1,344 S pilot physical trials=27,776. Clean baselines56. Initial transient events are three k sites per actual dot:9,912 D and12,264 S=22,176. Initial total50,008 physical executions before gated controls/retry; the two policy outcomes are paired, not doubled physical samples. Runtime branches/retries add actual operations, not independent initiating faults. Preserve exact candidate-specific counts and partial denominators.
- Stop the supported candidate on wrong publication, misrepair, overflow/range/certificate failure; preserve first reproducer plus completed records. Zero observed SDC never replaces the analytical code/support proof.

#### Mandatory gates and rejected controls

1. All-G clean range/roundtrip/full physical word decoding; r2 pair determinants; sparse proof/ranks and trace support; healthy allnegative maximum coefficients/products/returns. A hypothetical INT32 wrapping check path must fail eligibility where healthy weighted checks overflow, rather than pretending the BigInt verifier restores them.
2. K1 reused-lane multiplier-zero controls on rows1,5,9,...: r2 W=(1,1) miscorrects row3; r2(1,-2,1) is invisible; r3(-3,-6,1) aliases row3 and(1,-3,3,-1) is invisible; r4(-5,-15,5,-1) aliases row3 and(1,-4,6,-4,1) is invisible. Moment controls use exactly bounded arithmetic and classify visible rejection versus wrong SEC acceptance.
3. Sparse code must expose the(1,-2,1) stripe errors and reject their non-singleton explanation. Retain q>=2 owner-ambiguity v=(1,-1), supported data/check singletons, and two-owner(-2,3) same-stripe alias as a secondary out-of-model boundary, not an added primary fault campaign.
4. Concentrated helper computing all moment checks or sparse P and Q is uncertified: W1=1,x1, helper multiplier-zero gives a wrong row1 repair with zero recheck. Shared plane/partial/recombiner supports must be rejected structurally before sampled outcomes.
5. Retain Stress's rounded E4M3 A/B words and raw distances across seven G as analytical fixture evidence only; do not implement an FP8/native FP decoder or calibration campaign. Require capacity ledger to distinguish the nominal rounded encoding from the exact candidate.
6. Separate R32 sign-bit control at G256,K1,allzero,x=-128: mutated R=-2^31, true product2^38 versus wrapped0. Require full-word audit visibility and reject the wrapped return as an eligible exact implementation.
7. Field controls GF263 mixed moment minor, GF257 integer257→residue0, and G256/GF256 projective limit are proof gates, not a field/native simulator or unsupported integer-lift repair.

#### Separate stable-storage column gate and recurrence receipts

Compute-healthy, K=1, all seven G. Use W_i=((71*(i-1)) mod256)-128, R for Candidate D and separately Candidate S, encoded before exposure in the exact whole-byte formats above. Runtime mandatory trusted column audit observes all W/R independently of x; test x=0 and x=1 as masking controls. Classifier's pristine bytes never trigger or choose a repair.

Enumerate every physical bit of W and R, both fixed target states d=0 and1. Exposure sets that bit to d, is inactive if already d, and stays at that location/polarity. Read the damaged image three times without another exposure/XOR. Each independent case starts with pristine image; W/R widths and object/direction/exposed/manifested denominators are separate.

Audit must locate one exact H coordinate/amplitude, reconstruct a legal clean word, and require agreement with exactly one raw bit reversal before authorizing one write. If a sparse equation admits a competing sole-bit explanation, abstain and record it; never use the SEC-safe MAC theorem as an all-bit storage theorem without the actual column-code/raw-decoder gate. Recheck full raw codeword and fresh readback; preserve all other bytes. No output-only correction is storage repair.

Bound one authorized word rewrite and one recheck/recovery attempt. For both exact column codes, every manifested stable sole bit must qualify and restore the original full bytes; unexplained abstention is a gate failure. Inactive exposure makes no write. Small recurrence subset: W sign bit and first/last physical bit of every R row, both fixed directions, deduplicated; renewed exposure at the same bit after a correct write (a) before fresh readback, (b) after readback before mandatory post-audit. Unreachable exposures are N/A. A second failure exhausts safely as DUE without a second write; the previous correct snapshot is distinct from renewed corruption. This is not permanent stuck storage or a measured retention timing/rate. Do not rerun the completed K64/K128 campaign or imply native physical access/epoch safety.

#### Small guard and storage-sidecar analytical comparisons

No guarded publication policy is adopted/run in the pilot. Enumerate the8 independent sign vectors on fixed error(1,-2,1) and16 on(1,-1,-1,1), T=0 exact reference; report exact single-guard misses and derived independent h={1,4,8} powers, not random fault rates. Preserve cached signs(+,+,-,-) zero escape and independence/adaptive-error qualifications. Charge fresh hGK encoding/transfer and L={1,4,16} bank capacity. Any positive-T/native probability statement remains conditional analysis, not a sweep or empirical study.

Record per-column versus whole-tile raw SECDED parity capacity and audit scope for the actual coefficient byte ledger as an orthogonal storage comparison. It does not cover MAC errors or authorize rounded R. No full sidecar/ECC implementation, new parity fault campaign or OD-ECC adoption is included; a future raw-code experiment needs separate review.

#### Metrics, criteria, expected design impact

Report G/r/code, clean versus full physical coefficient/return/verifier widths, complete supports/domains, proven objective and actual code/trace eligibility. Separate reject-only visibility, SEC-direct CE, wrong acceptance/miscorrection, completed retry, persistent exhaustion/DUE, inactive injection, latent storage, qualified write/readback restoration and renewed recurrence. No gold-assisted alarm, location, remap or write. Unsupported controls retain their escapes without poisoning supported denominators.

Count coefficient bytes/padding/metadata, copies/banks/host preparation, native-stream hypothetical versus documented work, products/resets/partials/returns/combines, group collection/retention/publication delay, traffic by assembly interface, full/candidate audits/write/readback, failed/replayed work and actual CPU runtime. Pre/post scan formula2K(G+B_R)/E for illustrative E={1,4,16} is an amortization ledger, not a safe physical cadence.

Candidate D: zero supported wrong full-word publication, clean false correction or MAC-only storage write; effectful singleton errors must recover, not universally abstain. Candidate S: zero wrong SEC publication for one supported owner; non-singleton ambiguous errors reject and complete transient retry or explicitly exhaust persistent faults as DUE. Reject a claimed native guarantee if the actual owner/precision/matching path is absent, even if CPU cases pass.

Choose further review of low-r large G only when required G+2 complete owners and actual precision/return/cost can meet the documented budget. Favor sparse over dense same-objective checks only if its roughly50% packed integer coefficient payload/sparse work and bounded-recovery contract fit; it is not a low-single-digit-budget solution. If neither fits, report the obstruction and separately review additional observations/probabilistic contract rather than inventing an affordable deterministic guarantee. Guard/sidecar counts supply no unconditional compute claim.

No successful integer gate selects FP8/T/quality, real redundancy, native dispatch, physical lane coverage, safe retention cadence or hardware latency/area/energy. Keep all proposals PROPOSED until daytime approval; existing DONE evidence/statuses remain intact.

#### Required output path and artifacts

Root:
`30_experiments/2026-10-14_large_group_frontier/runs/EXP-20261014-01_owner_precision_cost/<unique-run-id>/`

Require README.md with actual main source commit, dirty state/source/binary hashes, commands/compiler/resources/runtime/approval slice/partial matrix; config.json/seed_fixtures.json and immutable hashes; guarantee_cost_frontier.csv for all seven G; ownership_certificate.json/operation_trace.md including rejected helpers/combines; precision_raw_word_ledger.md; witness_cases.json and compact failed/control event traces; results.csv/metrics.json with physical versus paired counts; storage_event_trace.jsonl with exposure/write/readback/recurrence chronology; guard_sidecar_analysis.md; native_capability_budget.md with evidence pointers/OPEN entries; cost_ledger.md and analysis.md with decision table/figure code. Independent validator receipts and every failure fixture must be retained. Large traces may be external references; required future paths are not completed results.


#### 2026-10-16 PARTIAL handoff — separately reviewable adaptive S gate

- **Status:** PROPOSED. This extends the existing unique EXP-20261014-01 contract for review; it is not APPROVED, implemented or executed. Preserve all original sections/statuses and all DONE results.
- **Priority:** HIGH within this job's sparse recovery question; it does not override the daytime larger-group total-cost priority or select S over low-r Candidate D.
- **Input limitation:** Initial inspection found no October16 predecessors; a concurrent [PARTIAL Stress](../10_workspace/nightly/2026-10-16_02_stress_partial_sparse_checksum_boundaries.md) was subsequently read completely. October16 Explore/Alternatives remain missing; October15 has only [Explore](../10_workspace/nightly/2026-10-15_01_explore_sparse_checks_adaptive_lane_recovery.md). Current Stress audits baseline queued S, not that adaptive proposal. This is a targeted carry-forward amendment, not a completed three-pass verdict. See [PARTIAL synthesis](../10_workspace/nightly/2026-10-16_04_summary_partial_adaptive_recovery.md). Before selecting the protocol, reconcile the missing Explore/Alternatives and obtain targeted adaptive-protocol adversarial review; the baseline PARTIAL Stress is not that review and absence is not approval.
- **Decision question:** Does retained exact sparse syndrome certify a healthy independent replay owner, allowing correct fixed-owner numerical recovery with at most one four-row stripe query, instead of same-owner retry/DUE?
- **Executor / approval:** VS Code Codex on Linux after separate daytime approval of this slice. The original50,008-initial-execution matrix remains PROPOSED; do not silently expand an approval or rerun completed EXP-20261011-01/02.
- **Resources / dependencies:** inherited bounded CPU-only engine/independent BigInt validator, full support trace, legal primary/check/replay formats, pristine captured W/x and healthy retained/controller state. Target <=10 minutes, <2GiB RAM/<100MiB compact output, <=2 workers within existing server concurrency. Implementation/runtime unknown. Stop with failure fixture or exact partial matrix at the bound. No native FP codec/simulator, empirical FP/T/quality work, GPU, RTL or hardware/server benchmark. Native dispatch/matching/physical eligibility remains OPEN.

##### Frozen configuration and fixed-owner inference

Use existing Candidate S exactly: G=4q, a=(-2,-1,1,2), q local P coefficients plus global Q, primary row4*j+l+1 on owner l (0..3), all P dots on owner4 and Q on distinct owner5. Store the same correctly generated whole-byte signed coefficients: each P16, Q rounded to8*ceil((11+log2(q))/8) bits. All physical sign/padding bits are decoded. Primary/replay dot arithmetic uses the same INT8 operands, INT32 reset/update/order/return; initial check dots use the hypothetical exact-bounded INT64 path. Healthy projection/reconstruction uses arbitrary precision with no wrap. These remain software reference paths, not native capability evidence.

Keep one physical faulty owner fixed throughout initial dots, resets, diagnosis and publication. Replay owner5 must support the primary row function, not simply its different initial wide-Q function. Trace products, reset/update, every plane/partial/conversion/return and final assembly for both phases. Owner5 has only initial Q support; it must not secretly supply P, primary data, shared combination or publication. Controller and ordinary metadata/addressing remain healthy assumptions, with implementation unproved.

Define exact retained v_j=sum_l yhat_jl-Phat_j, w=sum_jl a_l*yhat_jl-Qhat, E=sum_j v_j. In the eligible one-owner model: primary l gives(v,equivalent w=a_l E); P helper gives(v,0); Q helper gives(0,w). Require exact clean v=w=0 on every no-fault input before using this inference. A generic positive clean residual invalidates helper exclusion even if the project's generous T would normally accept it.

Integer T=0 is the main reference. No T calibration or extra tolerance is introduced. After a nonzero initial exact alarm:
1. v=0,w!=0: diagnose Q helper, rebuild Q from intact data/P. Never query owner5.
2. v!=0,E!=0: a unique exact relation w=a_l*E diagnoses primary l; w=0 diagnoses P helper. Distinct nonzero tags make these disjoint. Otherwise abstain.
3. v!=0,E=0,w=0: choose lowest-index J with v_J!=0. Exact v excludes Q as the sole initiating owner. Replay ALL FOUR original rows of stripe J, in l increasing order, on owner5 with the original captured W/x and the identical healthy primary function, independent reset per dot.
4. Compare every numerical observed/replayed row exactly. One mismatch qualifies primary l only if yhat_Jl-b_l=v_J and the fresh exact tag difference d_J=sum_l a_l*(yhat_Jl-b_l) equals a_l*v_J. Zero mismatches qualifies P. Multiple/invalid/inconsistent mismatches abstain. Do not choose the owner or stripe from hidden gold.
5. Primary diagnosis: for all stripes replace the entire suspect lane's q data values by Phat_j minus other three data; P diagnosis: rebuild all P; Q diagnosis: rebuild Q. Independently recheck every P and retained Q, clean repaired ranges and serialization. No MAC diagnosis authorizes any W/R write.
6. v!=0,E=0,w!=0 or any unmatched relation is uncertain/DUE under the bounded handler. At most one diagnostic stripe/four row dots per episode; no repeated owner search, hidden extra trial or inference that reset heals persistence.

G4 has q1 and no valid nonzero-v/E0 cancellation branch: require zero queries in supported cases. Above-T native extrapolation additionally needs a separately proved exact/delimited numerical representation and matching target; do not threshold individual v components or replay mismatches into zero after entering diagnosis.

##### Stage0 adversarial and branch gates — before the pilot

- G8,K1,x1,W4=1,W8=-1,other W0: persistent primary lane3 multiplier-zero yields v=(-1,1),E=w=0. First stripe four-row replay on healthy5 must diagnose3 and recover original data/P/Q with exactly4K extra products and no stored write.
- Same fixture, sole P-helper multiplier-zero: observed v=(1,-1),w0; four-row replay has no mismatch and must rebuild P only. Include Q-helper cases with nonzero clean Q so an effectful Q defect is tested; Q-only faults must never execute replay. Inactive Q faults have no effect, not detected-fault credit.
- For each primary l and each earliest differing stripe, use two nonzero row values+1,-1 on that lane, K1,x1; cover all four last-unqueried-row possibilities. A deliberately three-row diagnosis must exhibit a wrong recheck when the fourth row is omitted; classify as an unsafe decoder control. Correct implementation must not use this shortcut.
- Noncancelling primary fixtures with E!=0 must use exact w=a_l E and zero queries; P-helper E!=0 uses w0; Q-only uses v0. Cover all initial branches and clean/pass cases.
- Shared P/replay physical owner control: P-helper multiplier-zero also corrupts query, creating a false primary mismatch and wrong full recheck. Reject its complete owner certificate before granting adaptive coverage. If executed as a negative control, retain the wrong acceptance rather than invent an alarm.
- Keep fixed-owner migration/two-owner examples outside primary denominators. They delimit the theorem; they do not expand the selected fault catalogue.
- Native eligibility control is analytical only: a healthy nonzero P rounding residual plus an actual Q defect cannot certify Q healthy. Record the exact-clean-relation failure; do not build a native FP engine or use gold to force safe diagnosis.
- Storage-only boundary: after correct encoding use W4=1,other0,x1 and clear its stored bit0 to0, retaining stored P/Q. All MACs/replay healthy. A reserved-P-only replay can agree with wrong primary data and blame P; a trusted complete column audit using stored Q is nonzero. This is a sole-cell in-scope counterexample to using MAC-only eligibility as storage protection, not a cell+MAC trial. Keep state unchanged across three reads, with no XOR/rewrite/gold-triggered repair. Existing stable-bit/readback/recurrence gates remain separate; no new whole storage campaign here.
- Preserve the new Stress rounded-tag control analytically: at G64/128/256 first stripe W=(0,0,2^-9,448), others=(-448,-448,448,448), rounded Q drops the tag, while P0 differs by raw bit6. The received rounded codeword has competing sole-bit W/P histories; exact queued coefficients must not be replaced by this R32 layout. No native FP codec/campaign is added.
- Validate unknown/multiple mismatch abstention, invalid arithmetic/serialization handling and independent checker rejection of tampered branch/owner/query/cost records. A zero recheck alone is not authority for an ineligible profile or graph.

##### Bounded matched pilot and exact injection

Use the original Candidate S fixtures/configuration without expanding seeds/K:
G={16,64,128,256},K32; seeds{20261014,20261015,20261016}, U/O per seed plus one H(all W=-128,x=-128) per G;28 intended tiles. Freeze the existing SplitMix64 arrays/coefficients/hashes. The same initial physical observations feed paired original SEC-direct/same-owner retry and adaptive-S policies. Do not turn paired policy records into independent fault samples.

Inherit eight persistent modes: product zero/sign inversion; accumulator raw bit{0,8,30} stuck0/stuck1 after every reset/update. A mode is attached to its physical owner, all its dots and both phases. Use raw32 on primary/replay and raw64 on check accumulation. Exactly6 owners per S fixture:28*6*8=1,344 persistent initial trials;28 clean initial trials.

Transient sign inversion affects exactly one owned product at k={0,16,31} of one initial dot, then ends. S has G+q+1 dots; this gives12,264 initial event trials across28 fixtures, for13,636 initial S executions before gates/recovery. These are the original S submatrix, not an extra additive independent campaign when the baseline job is approved jointly. When run as a separate approved slice, regenerate only this declared submatrix and identify it explicitly.

The query occurs only from online syndrome. Under a sole owner5 initiation, valid initial v is zero so replay-only fault sites are unreachable; list them as such, not as successful covered trials. Never add a second initiating fault or force an alarm merely to reach query. Faults on primary/P owners persist there while the conditionally excluded owner5 replays; no random healing or location change.

Log initial site/persistence and all actually executed query products/resets/returns separately from new initiating trials. Unsupported faults/profile violations may terminate as DUE; supported finite exact fixed-owner cases must complete augmented-word restoration rather than universally abstain. Retain the original bounded uncertain handler when qualification fails; no unbounded retries. Partial/stopped counts and first supported failure are required.

##### Reserved-helper comparison — documentary/scalar only in this slice

Do not replace the S pilot. Describe runtime P-only with owner5 initially unused and ALL stored Q information retained/charged for independent W/R audits. Its runtime q-check code is detection-only; an above-T alarm needs four row replays before diagnosis. A helper with empty initial support cannot initiate that alarm in the stated model, but actual partial/combine paths must prove the empty support.

Record the logical (G+q)K baseline+4K per alarm, versus S(G+q+1)K plus4K only on cancellation. Native row-factored ledgers are2GK+4K versus3GK+4K, conditional on matching exact checks. Include four row reads/x delivery/16B raw returns, retention, reconstruction, and separate storage-Q audit. No permanent-copy or native timing saving is assumed.

Analyze only the proposed fixed-profile norm max(max_j |v_j|/d_Pj,2|sum_j v_j|/d_Q), with raw common-unit sum before normalization, as a bound on S's primary-error norm. It is not independent evidence, a second T, a selected policy or task-quality validation. Preserve the tag2/two errors3T/4 symbolic discriminator; do not implement a positive-T/native policy sweep.

##### Metrics, decision criteria and output

Require exact branch/stripe/owner selected, v/E/w and replay/tag evidence, four row results, retained target profile, number of actual query dots/resets/bytes/returns, corrected primary and check words, full recheck, qualified/invalid outcome, clean false recovery, stored W/R edits, requested/completed retry, bounded DUE and actual runtime. Separate pure numerical restoration from raw signed-zero/nonfinite semantics and from storage restoration.

Pass for supported exact fixed-owner adaptive cases: zero wrong data/augmented-word publication; zero clean false correction; zero MAC-only storage writes; exactly zero Q-owner-triggered query; <=4 row queries/episode; original word recovered for every effectful supported numerical fault. At q1, no valid cancellation query. Any supported wrong publication, gold-assisted branch/repair, unlogged replay sharing, mismatched clean function, query count/cost omission or universal abstention rejects the implementation/claimed eligibility.

Compare completed restoration against baseline SEC-safe rejection/persistent DUE on identical initiating observations. Favor adaptive S only if the helper certificate survives adversarial review and its actual replay/retention/routing cost is worthwhile. Its approximately50% packed integer coefficient overhead remains charged; a4K diagnostic does not make it a low-single-digit-budget winner. Keep low-r many-domain D competitive; no physical FPGA/RTL/PIM/FP8 benefit follows from software success.

Subdirectory under the existing required run root:
`30_experiments/2026-10-14_large_group_frontier/runs/EXP-20261014-01_owner_precision_cost/<unique-run-id>/2026-10-16_adaptive_s_gate/`

Require README.md with source main commit/dirty state/hashes, commands/environment/resources/runtime/approval slice and missing-review status; config.json and inherited fixture hashes; conditional_owner_certificate.json/trace.md; branch_witnesses.json; initial_vs_query_events.jsonl; paired_recovery_results.csv/metrics.json with exact initial/paired/operation counts; storage_boundary_control.json; reserved_helper_analysis.md; cost_ledger.md; analysis.md and independent validator records. Keep all failures/partial denominators and native/FP/physical assumptions OPEN. Future paths are required outputs, not completed results.


---

### EXP-20261017-01 — Large-group remap and selective epoch-repair gate

> **2026-10-18 proposed qualification addendum:** Before this item's cell-selective branch is evaluated, require the authority/coherent-capture and postwrite-operand-freshness gates in EXP-20261018-01 Stage0/A (or an equivalently reviewed certificate). This item remains PROPOSED and retains its FULL final audit. Parity/dual authority and the optional known-cell final watch are separately proposed comparisons, not silent substitutions or an automatic combined launch. Existing MAC-only pilot and completed evidence are unchanged.

- **Status:** PROPOSED — no implementation, execution approval or result from this nightly pass.
- **Priority:** HIGH — test the composition boundary exposed by the complete October17 night; larger-G total cost remains the governing priority.
- **Proposed by:** 2026-10-17 04 Synthesis / Experiment Planner.
- **Decision question:** Can generalized large-group D2 complete fixed-owner recovery, and can an authoritative sole-cell location safely reduce epoch replay to its actual row dependency at an honest audit/dispatch/retention cost?
- **Executor:** VS Code Codex on Linux after explicit daytime approval. This does not adopt D2 or modify the user's checksum/single-T runtime direction.
- **Estimated resources/runtime:** bounded CPU-only exact-integer gates/pilot; implementation/runtime unknown, target <=10 minutes execution, <2GiB RAM, <100MiB compact artifacts, <=4 workers within current server concurrency. Stop on supported failure or resource/time bound with exact partial denominators. No heavy Monte Carlo, native FP codec/simulation, GPU/quality/T calibration, RTL/synthesis, device deployment or hardware/server benchmark.
- **Dependencies:** independent exact owner/decoder/classifier, operation-level multiplier/reset/update engine, trustworthy raw-column audit/write/readback model, retained raw row values and original inputs, explicit dependency/capture/owner certificates. Native remapping, selective matching kernels, cancellation/drain, protected retained state and real access granularity remain OPEN. Reuse completed-campaign invariants/provenance, not its DONE label or immutable run files.
- **Related files:** [synthesis](../10_workspace/nightly/2026-10-17_04_summary_remap_epoch_repair.md), [Explore](../10_workspace/nightly/2026-10-17_01_explore_large_group_remap_one_query.md), [Stress](../10_workspace/nightly/2026-10-17_02_stress_one_query_recovery_boundaries.md), [Alternatives](../10_workspace/nightly/2026-10-17_03_alternatives_selective_epoch_repair.md), [priority handoff](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md), completed EXP-20261011-01/02 and PROPOSED EXP-20261014-01.
- **Scope:** MAC-only and cell-only slices evaluated separately. No simultaneous cell+MAC, selector/control, shared-x corruption, burst, RowHammer or permanent stuck-cell target. Fault family may label outcomes but must not choose runtime alarms, diagnoses, repairs or writes. FP8 remains the intended direction; integer T=0 is a reference, with empirical FP/T/quality/correction validation still user-DEFERRED. EXP-20261013-01/14-01 remain separate unapproved proposals; no automatic combined launch.

#### Common storage, arithmetic and eligibility

Analytical frontier G={4,8,16,32,64,128,256}; deterministic gates across all seven; bounded primary pilot G={16,64,128,256},K32.

W( G x K ) and x(K) full signed INT8[-128,127]. Retain canonical r2 C rows(1,...,1),(1,2,...,G), R=CW generated correctly before exposure. R is separately byte-packed signed little-endian: two INT16 rows through G16; sum INT16 plus weighted signed24 from G32. Total R bytes/column4 through G16,5 thereafter. Decode the full16/24 physical bits including unused clean-range/sign bits before widening; never regenerate R from damaged W. This is an exact integer storage comparison, not selected native FP8 encoding.

Primary/replay dot reset0, k increasing, signed INT32 returned words; each update explicitly low32-wrap then signed decode. Clean K32 row bound32*16384=524288 fits. All numerical comparisons/projection/audit/reconstruction use independent checked INT64 or BigInt; classifier BigInt. Full corrupted stored coefficient products at declared K/input widths are bounded before use. No undefined signed overflow, saturation, modular lift, lossy float ratio or hidden pristine runtime oracle.

Capture/reset/product/update/partial/conversion/return/retention/publication must conform to actual owners. Shared products or faultable partials across A/B/query invalidate the graph. The same healthy native row function is required at every placement/repair kernel, including call shape, padding/reduction/order/FMA/scale/rounding/conversion/epilogue and raw serialization. Integer independent rows instantiate only the reference. Native smaller kernels, buffers, bank routing and raw return capabilities need documentation; a dtype label or more accurate computation is not proof of matching.

Shared x, scales/metadata, ordinary addressing/control and declared audit/controller/retained buffers are healthy/protected boundaries with physical implementation OPEN. The cell branch requires a supported uniquely located storage witness and row-local raw-result dependency; clean audit or MAC diagnosis authorizes no storage write.

#### Stage0 — discriminating proof/chronology gates

1. Verify rowwise distinct complete A/B owners; all four possible bad owners and nonempty incident-edge combinations; singleton/two-endpoint intersection logic including repeated identical edges. Agreement proves a returned word only, never permanent owner health.
2. G16/G256,K1,x1,all W1, owner0 multiplier-zero:8/128 disagreements of two incident edge types, no query. Only i mod4=0 rows nonzero:4/64 identical edges, one outside-owner query for the whole group. Old G4 count-limit implementation must be labeled an ineligible larger-G shortcut.
3. Masked-zero and ended-transient cases; initial empty disagreement; invalid empty intersection/query matching neither word; missing-return/timeout handling. Do not supply nonexistent words to equality or invent successful completion after timeout.
4. Shared faultable partial across A/B gives wrong agreement: reject support before granting coverage. Moving/two owners are explicitly outside primary denominators, not newly covered faults.
5. Preserve Stress's FP32 A128,B=-2^-18,T128 subtraction witness analytically. No FP8 codec or calibration campaign. The exact pair metric's units differ from checksum C residual units; preserve64 unit errors with rho_pair1 versus residual(-64,-8128) as a no-profile-reuse control.
6. Retain every raw unequal alternative. The G256 integer T1 delayed-dispute control with64 early A0/B1 pairs and last A2/B0 must show why discarding alternatives needs extra repair, even if one query diagnoses. This fixed integer policy-mechanics witness is not a T sweep, native adapter or quality selection.
7. Cell-only +1->-1 sign-bit chronology between A/B: a healthy query can select dirty-operand -1 and blame healthy owner0. Repairing W then publishing the old -1 must fail. Qualified patch replaces the dependency and clears cell-induced owner diagnoses; no owner is permanently disabled.
8. Dependency certificate rejects retained cross-row algebraic corrections, shared downstream normalization/unknown dependencies, incomplete outputs or unmatched patch kernels. A three-product/row arithmetic identity is not a native dependency certificate.
9. Pure schedule controls compare complete batch, raw-first paired streaming and bulk-A/partial-B. Record all actually executed/in-flight B rows and drain useful returns. G8 W1,x1, bad owner1: immediate unit schedule12 row dots; discarded useful late returns can cost19; illustrative four-row tiles can cost20. These are expected ledger controls, not violations of a bound whose unit/immediate-stop assumptions do not hold.

#### Slice M — MAC-only complete batch D2 pilot

Use four active physical numerical owners0..3 across one group, fixed throughout the episode. A row i (zero based) owns a_i=i mod4; B owns b_i=(i+1) mod4. Execute complete A then fresh complete B, row increasing, separate reset per row and retained raw32 words. All stored W/R/x are healthy/stable in this slice. D2 does not consume R numerically; independent mandatory pre/post raw audits remain clean, and any MAC-only W/R write is a failure.

Online D={i:A_i raw!=B_i raw}; if empty select A. Otherwise intersect all pairs{a_i,b_i}. Singleton C={f}: select an off-f retained word for every row. Two endpoints: choose lowest-index disputed row J and lowest-numbered owner outside C; execute exactly one matching row there, require its raw word equal exactly one endpoint, infer the bad endpoint and select off-f retained words throughout G. No disagreement-count cap and no assumption of constant error amplitude. Invalid/missing/inconsistent evidence -> bounded uncertain/DUE, never guessed selection. Query budget one row; no repeated probing or reset-as-healing.

Eight persistent modes: multiplier product0, product sign inversion; accumulator raw bit{0,8,30} stuck0/stuck1 after every reset and every update. Apply to every performed dot on the chosen fixed owner across A/B/query; resets do not heal. Transient mode inverts the sign of exactly one actual product in A or B at k={0,16,31}, then ends. Each event is a separate trial; no final-word mutation substitutes for the physical operation. Query-only sites are unreachable for a solitary initiating fault with no earlier disagreement; log N/A, do not inject a second fault to force recovery.

Fixture requirements: seeds{20261017,20261018,20261019}, U/O one each per seed plus deterministic H all W=-128,x=-128 per G;7 tiles/G,28 base tiles. Generate exact arrays once:
- SplitMix64 initial state=(seed XOR (G<<32) XOR family_tag) modulo2^64, U1/O2. Per draw add0x9E3779B97F4A7C15, xor-shift30/multiply0xBF58476D1CE4E5B9, xor-shift27/multiply0x94D049BB133111EB, xor-shift31, all modulo2^64. INT8 draw=(word AND255)-128.
- Draw W row-major before x. U full-range x; O zero x except(seed+G) mod32, draw nonzero INT8 with zero redraw. H has no RNG seed and is not repeated independent evidence. Record arrays/hashes/PRNG contract.
- Clean28; persistent28*4*8=896; transient28 fixtures with6G distinct initial product sites each=19,488. Initial batch pilot total20,412 before Stage0 and conditional query work. Queries are extra operations of the original initiating trial, not independent fault samples.
- No fault amplitude/rate distribution or Monte Carlo expansion. Stop on a supported wrong publication or certificate/overflow failure with exact completed/partial counts.

Streaming and bulk schedules are Stage0/reference ledgers only in this approval slice; a full operation pilot for another schedule changes reachable sites and needs its own separately reviewed denominators. Compare h={1,4,G} replay-granularity payload/work analytically; no native h is assumed. Full-batch primary run uses unit query and records that hypothetical capability explicitly.

#### Slice C — cell-only selective epoch repair

All numerical owners healthy; exactly one raw W/R cell per episode, after correct encoding. Same cell/polarity stays fixed. A one-time exposure sets that physical bit to d=0 or1, inactive if already d; state persists through all reads until a qualified corrective write. No XOR-on-read, redraw or MAC fault. Recurrence is renewed exposure after correct rewrite, not permanent stuck storage.

Use the canonical exact column code above and a mandatory independent raw pre-audit plus post-audit. The audit observes full W/R words and supports uniquely decoded coordinate/amplitude, legal clean reconstructed word and exactly one raw bit reversal. Only that audit authorizes repair; hidden gold labels the outcome afterward. Fresh readback/full column verification and unchanged-other-byte checks are required. Inactive or clean audit grants no write.

Retain E original x and all E tentative raw row values until final release, E={1,4}. They may be per-row selections of raw A/B values, not cross-row corrected values. Freeze numerical dependency trace: W[i,k] affects only row i for each retained input. A positive sole-cell witness in this exclusive slice supplies the healthy-arithmetic premise; there is no simultaneous-MAC guarantee. Runtime branches use the audit witness, not the injected fault label.

Compare five paired policies with the same initial observations:
- F2: full-discard/duplicated-D2 epoch replay after qualified repair,2EG row dots before queries.
- F1: full-discard/single healthy group replay after the SAME positive exclusive cell diagnosis,EG rows. This is the fair simpler compute baseline.
- S1: invalidate row i for ALL E invocations; replace with one complete matching row recomputation per invocation.
- S4: invalidate/recompute the aligned four-row tile covering i; charge all its rows.
- SG: full G-row dependency cover, providing equality with F1's recomputation term.
For sole R faults, D2 never consumed R; zero numerical dependency is qualified only for this declared dataflow. Use R cases for correctness/observation, not a selective-speedup claim: a dependency-aware full baseline can also skip unaffected outputs.

After a dirty post-audit, discard all owner diagnoses obtained from potentially changing operands. Never deconfigure healthy hardware from a cell-induced dispute. Repair one qualified word, preserve physical write-unit neighbors, fresh readback and column verify. Reset the repair kernel and replace every invalidated output; never accumulate onto old output or trust old values because storage is now restored. Perform a further independent read-only FULL raw post-repair-computation audit after all patched/replayed MACs, before release. No intervening rewrite may erase recurrence evidence. Apply original numerical validity/publication rules as well.

At most one corrective write and one bounded replay/patch round per epoch. A pre-audit repair consumes that write allowance; renewed post-audit failure may not obtain a fresh budget. Readback/second audit/model/dependency/validity failure or exhausted budget -> DUE with all tentative outputs withheld. If selective eligibility fails before a patch, F1/F2 is a separately specified fallback only within the same remaining budget. No unbounded fallback loop. Primary comparison uses logical-word writes; an additional G256 Stage0 aligned16-byte-unit receipt must preserve/recheck every neighbor. This is an illustrative software access unit, not a native LPDDR6 command.

Deterministic cell image for each pilot G,K32:
W[i,k]=((71*i+13*k) mod256)-128; encode R before exposure. E1 input all1. E4 sequence[all1,one-hot column0/value1,all0,alternating(+1,-1)]. Execute invocations e=0..E-1 in order, complete A then B/query for each. The between-A/B exposure cut is specifically after e0's complete A and before e0's B; all other one-time post-audit cuts refer to the first full post-epoch audit.
- W target rows{0,G/2,G-1},columns{0,15,31},bits{0,7}:18 locations.
- R target rows{sum,weighted},columns{0,15,31},bits{0,last physical word bit}:12 locations. Total30 locations/G, both fixed directions60 exposure cases/G.
- One-time cuts: before pre-audit; after clean pre-audit before A; after complete A before B; after all numerical epoch work before post-audit; immediately after the targeted word's post-audit read. All numerical epoch work must be complete before post-audit. This gives4G sizes*60*5cuts*2E=2,400 source-exposure episodes,12,000 paired policy records before gate/recurrence. Inactive cases and timing masking are separate, not removed.
- A mutation after its post-audit read cannot alter already completed numerical work. Record current-output correctness and latent storage for later reuse separately; do not invent current SDC or blanket current clean-storage status. No hidden end-state check triggers an extra runtime repair.
- Recurrence subset: W[0,0] bit7 and each R row/column0 highest physical bit, both directions. Initial exposure between A/B. Only after a genuine corrective write, reexpose the SAME cell before readback (RB), after verified readback before recovery work/final audit if no numerical replay (USE), after the first recovery-row MAC before final audit (PATCH), or after its final-audit read (POST). PATCH is N/A for zero-dependency R; unreachable/uncharged events remain explicit. Maximum4G*6locations/directions*4cuts*2E*5policies=960 planned paired event records before N/A classification.
- Add pre-audit-repair then renewed exposure before initial A as a budget-consumption gate. No second write is allowed simply because the dirty event is later.
All counts are matched policy/event records, not independent physical-rate samples or calibrated retention timing.

#### Metrics and quantitative criteria

Capture both output and storage truths: exact original row/full vector; wrong accepted output/miscorrection; stale-row publication after repair; off-row modification; raw audit/locator/amplitude/bit-reversal authority; exact write/readback/column restoration; latent dirty storage; requested/completed query/replay/patch; recurring failure, DUE, no effect/inactive/unreachable events.

For M report every raw-disagreement row/edge, intersection size, selected query owner/row, raw query result, final observation selection and actual0/1-query count. Supported fixed-owner M pass: zero wrong publication, zero clean false correction, zero MAC-only storage writes, and at most one legal unit query for the entire group. Masked faults need not be diagnosed as hardware faults. Missing/invalid returns get the declared uncertain outcome, not fabricated success.

For C require zero supported raw misrepair, zero wrong output publication after release, zero unauthorized/MAC-only writes, unaffected bytes/rows preserved, every stable qualified bit correctly restored and every invalidated dependency recomputed before release. R-only no-output-effect does not imply storage repair. Recurrence before/during recovery must either complete within budget or end DUE; no second write or output release after a failed final audit. Never classify repaired storage plus stale selected output as CE.

Count initial vs recovery products, all completed/in-flight/canceled dots, resets, actual query/repair tile work, W/x/R reads and transfers, physical write/readback/neighbor bytes, audit reads/arithmetic, result/alternative/x buffers, metadata/indexes, dropped epoch work and actual CPU time. Count stages/candidates separately rather than charging one row for a four-row call. No latency/energy claim from row counts.

A full audit reads at least L=(G+B_R)K logical bytes; two original scans and the extra recovery post-audit, column verification and physical gather overhead remain charged. Do not hide a scan inside a4-versus2048-row example. Compare S1/S4/SG against BOTH F1 and F2 at identical authority, validity, audit and budget conditions.

Decision changes:
- Favor selective repair only when the actual native dependency/repair shape and retained raw output certificate are valid and saved replay exceeds added scan/dispatch cost; otherwise keep full discard.
- Favor large-G D2 further only if fresh matching remaps/raw capture and selective dispatch are supported without an uncharged W copy; otherwise retain checksum D/S frontier comparisons.
- Bulk/paired scheduling advantage requires actual cancel/drain or matching row calls. Count in-flight/tile costs; if absent, retain batch behavior.
- Snapshot staging remains a feasibility ledger, not another mandatory feature: GK protected W bytes and capture-audit-use access/copy costs must be justified.
None of these outcomes selects FP8 format, T/profile, numerical quality, native exceptional publication, usable OD-ECC redundancy, physical full-lane coverage, safe recurrence cadence or hardware area/latency/energy. No proposal is promoted automatically.

#### Required run path and artifacts

`30_experiments/2026-10-17_remap_epoch_repair/runs/EXP-20261017-01_remap_selective_patch/<unique-run-id>/`

Require README.md with actual main source commit, dirty state/source/binary hashes, exact commands/compiler/environment/resources/runtime/approval slice and partial matrix; config.json/seed_fixtures.json/raw hashes; complete_owner_and_dependency_certificate.json/trace.md; raw_epoch_event_trace.jsonl with cell/audit/write/readback/compute/patch/re-audit/publication order; macro_operation_trace.jsonl for failed/control MAC episodes; paired_results.csv/metrics.json with initiating/paired/operation denominators; witness_cases.json; cost_ledger.md including F1/F2 and native-granularity/traffic/buffer scenarios; native_capabilities.md with evidence/OPEN items; analysis.md with decision table/figure code and independent validator receipts. Preserve every failure and actual partial counts; externally reference excessive traces. Future artifact paths are not completed results.


---

### EXP-20261018-01 — Repair authority, freshness and known-cell recheck

> **2026-10-19 proposed representation qualification:** This item's exact packed-integer locator remains the reference. Independent odd parity does not establish a unique rounded FP repair; preserve the same-observation and raw-versus-widened-byte controls from EXP-20261019-01 Stage0 before any port. All actual raw bits and nominal decoder uniqueness remain required. Indexed reference/source comparisons are separately PROPOSED, not automatic additions to this execution matrix. Status and FULL final-scan default remain unchanged.

- **Status:** PROPOSED — no implementation, execution approval or results. Stages below are proposed review slices, not autonomous launch permission.
- **Priority:** HIGH — establish repair authority and fresh operands before broader selective-epoch experimentation. The larger affordable-G guarantee/cost question remains governing.
- **Proposed by:** 2026-10-18 04 Synthesis / Experiment Planner.
- **Decision question:** Can independent raw parity or agreement of two complete audit graphs prevent MAC-only storage misrepair, and can a positively known same-cell recurrence be checked with a smaller final read without stale-output publication?
- **Why now:** October18 Stress gives an actual accumulator-update witness for a fabricated P-cell warrant and a healthy stale-operand witness. Adding more same-path scans does not close either. Alternatives supply competing authority mechanisms and an optional narrower final-check schedule.
- **Executor:** user's VS Code Codex on Linux, after explicit daytime approval of named stage(s). No approval of EXP-20261017-01 or automatic combined launch is implied.
- **Resources/runtime:** CPU-only exact reference. Implementation/build/runtime unknown; target <=600s execution including validators, <2GiB aggregate RAM, <100MiB compact outputs, <=4 workers subject to existing server limits. Stop at supported failure/resource bound; preserve failures and exact partial denominators. No heavy Monte Carlo, native FP8 codec, GPU/T/quality study, RTL/synthesis, device/server benchmark or unbounded expansion.
- **Dependencies:** explicit operation-owner model, consistent raw-byte capture, canonical exact locator, independent BigInt classifier, versioned operand/dependency trace and bounded repair/publication controller. Native same-image raw fetch, independent XOR/dual graphs, protected parity/state, actual drain/freshness and matching repair/read granularity remain OPEN. A software label is not physical certification.
- **Related:** [synthesis](../10_workspace/nightly/2026-10-18_04_summary_repair_authority.md), [Explore](../10_workspace/nightly/2026-10-18_01_explore_ordered_audit_selective_repair.md), [Stress](../10_workspace/nightly/2026-10-18_02_stress_audit_authority_selective_repair.md), [Alternatives](../10_workspace/nightly/2026-10-18_03_alternatives_parity_authority_and_targeted_recheck.md), [group priority](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md), PROPOSED EXP-20261017-01, completed EXP-20261011-01/02 at their stated scopes.
- **Scope:** cell-only versus MAC-only episodes, evaluated separately. W/R sole raw single-cell bit after correct encoding; one-time persistence or same-cell/polarity recurrence after genuine repair. No simultaneous cell+MAC, multiple-cell, selector/control, shared-x, burst, RowHammer or permanent stuck-storage target. Fault labels may classify outcomes, never select runtime diagnoses/write authority. FP8/checksum correction/single preselected metadata T remain the direction; empirical FP/T/quality/correction stays user-DEFERRED.

#### Common exact configuration and controller boundary

Analytical/deterministic gates G={4,8,16,32,64,128,256}; pilot G={16,64,256}, K32. W/x signed INT8 including -128. Per-column r2 canonical code P=sum_i W_i, Q=sum_i(i+1)W_i for zero-based rows i. Encode pristine R before any exposure; never regenerate it from dirty W. Store separately little-endian P16/Q16 through G16, P16/Q24 from G32. All physical16/24 bits are decoded before widening, including high/sign bits outside the clean range. Logical checksum bytes B_R=4/5, L=(G+B_R)K.

Define the raw logical image column-major, each column [G W bytes, P bytes, Q bytes], no hidden padding inside it. This is an audit layout; row GEMV accesses gather its logical W entries and must charge the actual accesses. For illustrative aligned16B read/write-unit gates only, zero healthy end padding to ceil(L/16)*16 is allocated and charged; padding is outside the W/R fault target and parity code image. No native access capability is assumed.

Numerical dot: reset0; k increasing; signed32 wrap explicitly after each update. Healthy K32 bound524288 fits. Audit/locator/reconstruction/projection use checked signed64 and independent BigInt, with prechecked worst corrupted-operand ranges; do not use undefined C++ overflow, truncating ratio, small modular lift or tolerant equality. Audit fault model below forces64-bit raw accumulator bits explicitly, then signed-decodes; the healthy declared sums fit. Outside deliberately exposed operations the classifier/capture/comparison/write-enable/retained buffers and ordinary control are healthy/protected boundaries. Record how each is realized or mark native OPEN.

Capture each raw column once into protected temporary bytes; all equations, raw-bit/range checks and candidate validation for that scan use those bytes. All columns must complete and qualify before a write. Normalize records as CLEAN / UNIQUE(bit coordinate, captured raw word, expected raw word, amplitude, code evidence) / UNSUPPORTED; maintain saturated global distinct-candidate count and any-invalid flag. Multiple/inconsistent/unsupported evidence ends DUE without writes. No first-candidate early write.

For one captured column, sP=sum W-P, sQ=sum(i+1)W-Q. W candidate needs exact integer ratio i+1=sQ/sP in1..G; P/Q use nonzero axes. Require legal reconstructed clean range, precisely one raw-bit reversal, unique global coordinate and exact full captured-column validation. No pristine oracle is allowed to grant authority. True intended data may label the completed outcome only.

The baseline numerical composition uses complete batch D2 with A owner i mod4, B owner(i+1) mod4, retained raw returns, disagreement-edge intersection and at most one legal unit query as specified in EXP-20261017-01. All numerical MACs are healthy in cell stages; no new full MAC-D2 campaign is included. Invalid/missing numerical evidence ends bounded DUE. After a positive storage witness, clear cell-induced owner diagnoses; do not disable healthy hardware.

All original E invocations must finish/drain relevant operand captures before unknown-site post-audit. After a qualified write, invalidate dirty output dependencies AND derived resident operands; issue fresh postwrite captures, then complete a matching replacement function and drain before final validation. Raw row-local values only; unknown cross-row correction/normalization expands the closure or makes S1/S4 ineligible. x, profile/scale and output format remain identical. No hidden scrub, rewriting verification read or R regeneration can erase history.

One corrective write and one patch/replay round per epoch maximum. A pre-audit repair consumes that allowance. Fresh readback and full target-column verification follow the write, with physical write-unit neighbors preserved. Failed readback/code/authority/freshness/final check or exhausted budget -> withhold every tentative epoch output and end DUE. No reset-as-healing or automatic second write.

#### Policies — authority alternatives, same captured image

Use five methods with identical code, capture rules, one-write limit and validity gates:

- **TW:** qualified trusted-wide P/Q single auditor, checked64/BigInt outside exposed audit owners; reference baseline.
- **U:** unqualified exposed P/Q evaluator and same-path candidate/postwrite validation, deliberately unsafe negative control. Its writes are isolated to its own copy; never use U as a source for supported candidates. Expected failures here do not count as supported safety passes.
- **PE:** parity-eager authority. At original correct encoding compute/freeze p0=XOR of ALL physical W/P/Q bits in the entire logical group. Allocate1 protected logical bit, charge at least1 allocated byte plus actual protection/transport. From the SAME captured bytes compute trusted independent raw parity and provisional exposed P/Q. d=p0 XOR observed parity. d0 grants NO W/R write; if P/Q is inconsistent use conservative DUE. d1 permits a write only with exactly one fully qualified code witness. Never update p0 to match an invalid image. Hold the suspect captured column until global qualification; a two-column-buffer implementation is allowed and charged.
- **PL:** parity-lazy. Unknown-site scans compute only the independent parity. d0 supplies storage-only historical certification; it does not waive numerical protection. On d1 run a fresh full coherent P/Q localization scan BEFORE any write, without history erasure; charge L extra and its wide work. Since the actual independent evidence identifies the cell branch under exclusivity, its numerical path is healthy in eligible cell episodes. Do not inject a second MAC fault to force that locator path.
- **DA:** two complete normalized audits on the SAME captured bytes, with disjoint complete operation graphs; both CLEAN to certify negative, exact UNIQUE-record agreement plus global single-candidate qualification to authorize a write. Any disagreement/unsupported -> DUE/no write. Replicating only syndrome sums while sharing an exposed decoder/validator is ineligible. Charge twice equations/validation/internal delivery, even when raw array reads are shared.

PE/PL XOR, p0 reference and compare/write-inhibit must be outside the exposed MAC owner graph. Calling an XOR routine independent is insufficient native evidence. Parity is permission/detection, not localization. Odd parity plus CLEAN/unsupported code evidence never authorizes guessed W/R or parity repair. Primary p0 is protected; a p0-only corruption is an explicitly separate boundary control ending DUE/no W/R write.

In the reference audit operation mapping for U and PE, P-sum/candidate-P validation runs on audit owner0; Q-sum/candidate-Q validation on owner1. DA replica0 uses owners0/1, replica1 owners2/3, with otherwise separate complete decoding/candidate graphs. Logical non-MAC decision operations remain healthy in this narrow operation model but must appear in each complete graph. TW uses the trusted path. PL runs no wide audit on pristine parity-clean episodes. Audit owner IDs are local audit-engine resources, distinct from numerical D2 owner labels; document whether actual hardware shares them before any physical claim.

#### Stage0 — required witnesses and eligibility gates first

No random campaign until every supported gate and independent validator pass.

1. G4 and G256,K1: pristine W=(1,0,...),P=Q=1. Force audit owner0 accumulator bit0 stuck0 after reset/every addition. U should report(-1,0), propose P1->0, validate it with the same bad sum, write wrongly and pass same-path rechecks. Independent truth must report the wrong candidate syndrome(1,0). PE must deny the write with d0; DA must deny unequal records; TW stays CLEAN. PL has no reachable wide fault operation on this clean image. Do not force a dummy faulted operation to populate it.
2. Split capture control: P reads W0 then W1 bit0 sets before a separate Q reread. The false Q candidate from mixed(0,1) must fail coherent-view qualification before any supported write.
3. G32,Q24 bit18 control: full signed24 detection versus illegal18-bit masking. All-seven-G exact single-bit signature/range checks include every physical width; this is static gate arithmetic, not rate sampling.
4. Repair W1:1->0, retain old captured0, restore physical1. Reset-only stale patch returns0 despite clean raw DRAM; require freshness rejection or actual postwrite reload returning1. Apply to ALL E retained invocations; no last-output-only patch.
5. Negative raw scan with a numerical product-zero result cannot release without the separate compute gate. Shared exposed raw-conversion/XOR/partial feeding both authority records is an eligibility-negative control, not covered.
6. Preserve no-write-on-clean/MAC diagnosis, no early first-candidate write, odd parity+zero/ambiguous code ->DUE, p0-only flip ->DUE/no W/R write, and full physical write-neighbor checks. G256 aligned16B write-unit receipt is illustrative; stable neighbors must remain bit-identical.
7. Postwrite same-cell recurrence before readback/use/final check exhausts budget/DUE. Pre-audit write then renewed exposure before RUN gets no new budget. A mutation after its final target read may be latent dirty with correct current output; do not invent SDC or a gold-triggered extra repair.
8. Different-site boundary: Wrow=(1,1), x=(1,1), repair first coefficient then damage second before patch. Target-c check may pass on wrong result1 instead of2; full scan detects it. Classify outside same-site recurrence, prohibit a broader claim. No user scope expansion.
9. Matching-kernel boundary remains analytical only: sequential FP32(-448+448+2^-18)=2^-18 versus reassociated0. Preserve the fixed A128/B=-2^-18/T128 comparison witness; do not launch FP codecs, T selection or quality work.
10. Reject S1/S4 when dependency/operand/version/call-shape certificate is missing; preserve native OPEN entries rather than fabricate a successful capability.

#### StageA — audit-MAC authority pilot, independently reviewed first

This stage tests storage-write decisions only; no complete GEMV campaign is needed. Storage is pristine and p0 correct in every main episode. The sole fault lies INSIDE a reachable audit multiplier-result or accumulator reset/update path. Candidate validation and subsequent readback-driven rechecks reuse the chosen physical audit mapping for the entire persistent episode.

Pilot G16/64/256,K32; four fixtures per G (12 total):
- H: all W=0 except W[0,0]=1; R correctly encoded. This preserves the false-warrant witness.
- D: W[i,k]=((71i+13k) mod256)-128.
- U seed20261018 and U seed20261019, full signed8 generated exactly below.
x is irrelevant to audit-only decisions and is not synthesized as a fault detector.

For each reachable audit owner, enumerate eight persistent modes: product0; product sign inversion; accumulator raw bits{0,8,30} stuck0/stuck1 after reset and EVERY update. The product in P is1*W, in Q is(i+1)*W, not a final syndrome substitution. One chosen owner/mode persists across every column, candidate reevaluation and later audit of its method's episode. Resets do not heal it.

U has2 reachable wide owners; PE2; DA4; TW0 exposed audit owners; PL0 on pristine parity-clean images. Thus planned persistent method episodes=12 fixtures*(2+2+4)*8=768, plus60 clean fixture/method outcomes. Unused/conditional paths are N/A; not successful physical fault trials.

Transient: sign-invert exactly ONE actually executed P/Q product in column0, row i in{0,G/2,G-1}, then end. U2 equation paths, PE2, DA4 ->12*8*3=288 method episodes. Distinguish equation path from persistent owner; a transient is not simultaneously injected into both. Subsequent candidate/recheck work is unfaulted except a separately declared persistent episode. Query/repair-only paths that cannot be reached from the sole fault stay N/A. Initial planned total1116 method episodes (60clean+768persistent+288transient), before Stage0. These are methods with different operation graphs, not1116 identical independent physical faults.

Success: no supported method makes ANY W/R write in these pristine MAC-only episodes, regardless of whether its numerical authority record is wrong or the mode is masked. PE/DA may DUE when records conflict; TW/PL may remain storage-clean. Record availability without pretending unreachable PL/TW paths were injected. U must reproduce the named unsafe write and be labeled rejected eligibility. A control that fails to exhibit the intended witness makes the test inadequate, not the unsafe design safe.

#### Exact seed generation

U fixtures use SplitMix64: initial state=(seed XOR (G<<32) XOR1) modulo2^64; per draw add0x9E3779B97F4A7C15, xor-shift30/multiply0xBF58476D1CE4E5B9, xor-shift27/multiply0x94D049BB133111EB, xor-shift31, modulo2^64 throughout. Signed8=(word AND255)-128. Draw W row-major (i then k); R follows correct encoding, not RNG. StageA needs no x draws. Store actual arrays/serialized hashes and exact PRNG receipt. Seeds are reproducibility fixtures, not physical-rate samples or calibrated workload distribution.

#### StageB — real sole-cell authority and full-final-scan composition

Run only after Stage0/A pass and only if this stage is approved. All numerical/audit MACs healthy, no concurrent arithmetic fault. D fixture at each pilot G; E={1,4}. E1 x all1. E4 retained inputs in order [all1, one-hot column0/value1, all0, alternating(+1,-1)]. Each invocation complete A then B/query, e increasing. Retain original x and tentative raw row returns. At release compare against intended healthy row outputs only in the independent outcome classifier.

One raw bit sets to fixed direction d in{0,1}; inactive if already d, otherwise persists across reads until genuine repair. No XOR-on-read, random new location/polarity, stuck-cell forcing after each write or oracle repair.

Targets:
- W rows{0,G/2,G-1}, columns{0,31}, bits{0,7}:12 locations.
- P/Q rows, columns{0,31}, bits{0,last physical word bit}:8 locations.
Total20 locations*2 directions=40 exposure cases/G. Canonical R and p0 are frozen from the correct original image.

Timing cuts: after clean pre-audit before initial A; after e0's complete A before its B; after ALL numerical epoch work before post-audit; immediately AFTER the target raw word's post-audit capture. Event placement must log actual capture order, not just command issue.
3G*40*4cuts*2E=960 source-exposure episodes. Pair the five authority methods with S1 and the existing FULL final scan,4800 method records before gates/recurrence. For PL the fourth cut is relative to its initial parity post-scan; a late uncaptured event cannot trigger hidden locator work. Full captures for each method obey its own actual schedule; never combine one method's scan with another's outcome.

Do not drop inactive/timing-masked events. d1 parity evidence must agree with one eligible exact code witness or DUE/no write. A complete qualified witness can authorize one correct repair; readback/column restoration, fresh all-E replacement and final audit follow. R-only D2 has no numeric dependency, but still needs storage repair/validation. Compare at identical authority; do not claim selective speedup over a dependency-aware baseline that also skips R-only replay.

#### StageC — optional known-cell final check after qualified repair

Run only after StageB and separate approval of this comparison. Do not alter EXP-20261017-01's full-scan default.

Use TW authority to isolate final-validation scope; do NOT automatically cross every authority method here. D image, pilot G16/64/256, E1/E4 as above. Initial manifested-cell exposure between e0 A/B; targets W[0,0]bit7, P[column0] highest physical bit and Q[column0] highest physical bit, both fixed directions:6 planned location/direction cases/G. Inactive cases never obtain a forged write to make recurrence reachable.

Compare three repair covers S1, aligned-four-row S4, F1 full single healthy replay; raw numerical inputs/initial observations/authority/readback/budget identical. R-only has0 numerical repair for all dependency-aware policies.
Compare FULL final scan, WORD fresh target-word read (W1B/P2B/Q2-or3B), UNIT16 aligned fresh16B read including the target. These are9 paired repair/final policies, not measured native granularity. Final checks occur after all fresh repair operands/patch work drain. Save authorized expected raw word and coordinate in protected state; compare exact raw bytes without updating expectation.

For each policy/location/direction/E: one-time initial exposure with NO recurrence plus four renewed-exposure schedules after a genuine qualified restoring write:
RB before fresh readback; USE after successful readback/column verification before first repair operand capture (or before final check when no repair work); PATCH immediately after the first actual repair-row dot before final validation; POST immediately after the target word's final-check capture.
Reexpose the SAME cell to the SAME direction. PATCH is N/A for zero numerical R dependencies; inactive/no-write paths also N/A. All actual recurrence outcomes/faulted operations retain their initiating episode ID. No second write or extra patch round.

Maximum planned records=3G*6directions/locations*2E*5schedules*3covers*3final policies=1620, BEFORE explicit N/A classification. Counts are paired schedule records, not independent exposures or retention timing. Final-check-relative POST cuts have different absolute times across policies; compare their logical historical-output contract and latent storage separately, not identical wall-clock failure probabilities.

FULL and reduced checks must have the same supported current-output/DUE behavior under eligible fixed-site episodes with fresh operands and equal budgets. A late POST event can preserve correct current output while leaving dirty storage; it is not a successful permanent repair or current SDC. Keep the deliberately different-site Stage0 control outside these supported denominators.

#### Metrics and stopping / decision criteria

Report exact counts by stage/method/G/fixture/seed/family/site/bit/direction/cut/persistence/active-or-inactive/reachability. Separate source exposure episodes, method-policy records, initial operations and conditional recovery work. No sampled-zero-to-proof or iid confidence claim for matched fixtures.

Mandatory:
- false storage warrant, denied/attempted/completed/unauthorized W/R write; exact candidate/byte/neighbor restoration; no-write on clean/MAC-only; global witness count and early-write inhibition.
- original and replaced raw row/full-epoch intended outputs; wrong release/SDC, stale replacement, wrong correction, DUE/no effect, all-E invalidation, cleared owner diagnoses, dependency/capture versions and actual write/use/audit ordering.
- raw scan actual data/metadata bytes, PL localization reread, readback/column/neighbor/write bytes, protected parity allocation and transfer, XOR byte folds, wide P/Q contributions/validation, duplicate internal delivery, complete graph owner traces.
- numerical dots/products/resets/in-flight/query/patch work, actual read/write dispatch units, retained outputs/alternatives/x/suspect columns/records, dropped epoch work, CPU/runtime/RAM/artifact use.
- last observed clean/readback state versus latent final storage truth; no hidden end-of-trial gold-triggered runtime action.

Zero supported unauthorized writes/misrepair/wrong output publication and no invalid freshness/budget acceptance are required. Recurrence observed within recovery ends DUE with no second write; stable eligible repair must restore bytes and replace every invalidated value. Inactive/masked cases need correct classification, not mandatory correction. Any supported safety failure stops further pilot execution, preserving the full trace. Resource bounds produce PARTIAL, never silently reduced completed counts.

Decision changes:
- If PE/PL require the same exposed conversion/accumulator to compute raw parity or p0 cannot be trusted, reject that eligibility; retain trusted-wide/DA comparison.
- If two complete disjoint DA graphs are unaffordable or mismatch DUE dominates, do not label repeated scans recovery; retain the separate authority baseline.
- If stale operands cannot be invalidated or matching row/tile kernels cannot be documented, keep full dependency replay with fresh operands; a full scan alone cannot cure stale captures.
- Keep targeted final check only for accepted fixed-site recurrence and actual b<L; if same-site safety fails or native b≈L, retain full final scan. It supplies no general scrub interval.
- Compare savings in consistent units: same-capture eager late FULL3L or WATCH2L+b; lazy odd branch FULL4L or WATCH3L+b, plus common local/metadata costs. PE retains clean wide work; PL saves it but adds odd-branch read. DA doubles equation/internal delivery, not necessarily raw array reads.
- No stage selects FP8 code/T, quality, real error rates/cadence, accessible OD-ECC redundancy or hardware latency/energy/area. No automatic canonical promotion.

#### Required output path

`30_experiments/2026-10-18_repair_authority/runs/EXP-20261018-01_authority_freshness_watch/<unique-run-id>/`

Required: README.md with actual main execution source commit, dirty/untracked state/source/binary hashes, exact commands/compiler/environment/resources/approval stage and partial matrix; config.json; seed_fixtures.json/serialized hashes; complete_authority_owner_graph.json and native_capabilities.md with evidence/OPEN entries; raw_capture_and_operand_versions.jsonl; persistent_update_witness.json; canonical_authority_records.jsonl; paired_results.csv/metrics.json with initiating/policy/operation/N/A denominators; write_and_recurrence_trace.jsonl; dependency_and_freshness_certificate.md; cost_ledger.md separating eager/lazy/dual/full/word/unit16/F1/S1/S4; independent_validator_receipts.json and analysis.md with failures and decision table. Link excessive traces externally. Future output paths are not completed results; preserve previous campaign artifacts.


---

### EXP-20261019-01 — Original-information and raw-bit repair gate

- **Status:** PROPOSED — no implementation, execution approval or results. Each named stage needs daytime approval; no automatic combined run with EXP-20261017-01/18-01.
- **Priority:** HIGH — discriminate actual original-bit information and total protected-path cost before claiming rounded numerical storage correction.
- **Proposed by:** 2026-10-19 04 Synthesis / Experiment Planner.
- **Decision question:** Is a protected indexed raw-bit locator a feasible, correctly composed storage-repair comparator to parity plus qualified exact P/Q, and when would an original raw source be needed instead of a guessed numerical repair?
- **Why now:** October19 Stress gives two legal same-observation/same-parity one-bit histories for a hypothetical rounded FP code and a raw-versus-numeric-view miss. More healthy computation of the same ambiguous state cannot supply original identity.
- **Executor:** user's VS Code Codex on Linux after approval of explicit stage(s).
- **Resources/runtime:** bounded CPU-only byte/exact-integer reference, implementation/build/runtime unknown. Target <=600s execution including independent validators, <2GiB aggregate RAM, <100MiB compact artifacts, <=4 workers subject to existing server limits. Stop at safety failure or bound and preserve exact partial counts. No heavy Monte Carlo, native FP8 codec/simulator, threshold or quality study, GPU, RTL/synthesis, device/server benchmark or automatic scale-up.
- **Dependencies:** independent byte-stream checker, protected reference model, checked integer P/Q baseline, explicit raw layout/index/write/readback and dependency/capture traces, independent BigInt outcome validator. Real PIM-equivalent raw access, binary path/reference protection, physical write unit and fresh matching repair kernel remain OPEN.
- **Related:** [synthesis](../10_workspace/nightly/2026-10-19_04_summary_raw_repair_information.md), [Explore](../10_workspace/nightly/2026-10-19_01_explore_independent_parity_write_authority.md), [Stress](../10_workspace/nightly/2026-10-19_02_stress_parity_locator_ambiguity.md), [Alternatives](../10_workspace/nightly/2026-10-19_03_alternatives_raw_bit_location_and_reference_recovery.md), [group-priority handoff](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md), PROPOSED EXP-20261018-01 and completed EXP-20261011-01/02 at their stated scopes.
- **Scope:** sole raw W/R cell after correct encoding; fixed direction, persists until genuine repair; recurrence at the SAME cell/polarity after correct rewrite. Separate MAC-only authority controls. No simultaneous cell+MAC, metadata+MAC, burst/multiple-cell, selector/control, shared-x, RowHammer or permanent stuck-storage target. Protected metadata/control/retained buffers are assumptions to cost, not established native facilities. FP8/checksum correction/retry and one preselected numerical metadata T remain unchanged; empirical FP/T/quality/correction stays user-DEFERRED.

#### Configuration — two explicit layouts, no implicit format adoption

**I: valid exact integer reference.** Analytical G={4,8,16,32,64,128,256}. StageA K1; optional StageB K32, G16/64/256. W and x signed INT8[-128,127]. Correctly encode per-column r2 P=sum_i W[i,k], Q=sum_i(i+1)W[i,k] before exposure. P16/Q16 through G16, P16/Q24 from G32. Decode full physical16/24-bit little-endian words before widening; high/sign bits outside clean ranges remain targets. Never regenerate R from damaged W. All audit/locator arithmetic checked signed64 and independent BigInt with explicit prechecked bounds; no small-field lifting, rounded ratio or tolerant raw equality. Numerical dots use reset0, k increasing and explicit signed32 wrap after each update; healthy K32 bound524288 fits.

Raw logical image is column-major [G W bytes, P bytes, Q bytes] for each k. L_i=(G+B_R)K, B_R4 through G16 and5 thereafter. No internal padding. StageB illustrative aligned16B access-unit gate pads only the end with healthy zero bytes to ceil(L_i/16)*16; padding is outside W/R/reference coverage and fault targets but actual access bytes are charged. This layout is a software audit/gather model, not a native LPDDR6 command.

**F: opaque static byte witnesses ONLY.** K1, G16/32/64, with W bytes and two little-endian32-bit R words. The report-specified legal original bytes are frozen literals; the runner must NOT implement a general FP8 decoder/encoder, numerical locator, model inference or threshold sweep. These gates test stored-bit identity and supplied original information. They do not validate a native FP code or FP correction/quality policy. K32 two-R32 layout is a capacity ledger only.

Bit label j=8*byte_offset+bit_offset+1, little-endian bit_offset0..7, covering EVERY W/R bit. n=8L; m=ceil(log2(n+1)). The protected original reference is (p0,sigma0), p0=parity(original raw image), sigma0=XOR of labels j whose original bit is1. Pack sigma0 in low m bits, p0 in bit m, zero remaining byte padding; allocate ceil((m+1)/8) bytes. References/padding are outside the main W/R target and explicitly protected. At K32 the reference allocation is2B through G64 and3B at G128/256 for both illustrated layouts. Include its actual physical protection/alignment/access/transport cost. Freeze references from correct original encoding; never update them to make a suspect/repaired image agree.

#### Compared methods and authority

Use identical logical original images, targets/directions, budgets and composition policy:
- **N:** independent original-byte parity plus the qualified exact I P/Q locator, eager same-column capture, as in PE. Only supported for layout I here. Complete globally unique bit/range/code checks before a write. No healthy numerical locator is implemented for F.
- **BE:** eager independent binary parity+indexed scan. Compute d=parity(capture) XOR p0, s=index_XOR(capture) XOR sigma0. d0/s0 clean; d1 with1<=s<=n locates the sole changed bit; everything else DUE/no write. Finish the full scan and freshness/budget qualification before write.
- **BL:** parity-only initial scan. After fresh odd evidence, begin a new full independent indexed scan recomputing BOTH d and s, with no restoring write in between. Persistence gives the same dirty cell. Require its eligible d1/s record before writing. No free column index; charge the entire reread. Clean parity supplies storage-only historical validation, never MAC correctness.

Binary checker, index counter/label mapping, reference, captured verdict, exact compare and unavoidable effective write-inhibit must be outside the exposed MAC footprint. A summation on the same faultable accumulator is not an independent XOR implementation. BE/BL storage localization does not infer a numerical MAC is healthy; separate output protection and current exclusive fault slices remain mandatory. No joint-fault output claim is inferred.

A streaming BE/BL scan may discover its coordinate only at scan end. Use an explicitly charged fresh raw target-word read after location, or retain/prove the actual required captured word/buffer. No free full-W copy. In the supported positive branch the same manifested bit persists until the qualified write. Construct the expected full raw word by reversing ONLY label s, preserve actual physical write-unit neighbors, perform the one qualified write and fresh readback. Charge target reread, full word/write unit and local column/neighbor verification. A subsequent runtime raw audit remains separate from independent outcome classification.

N requires one protected captured column for all equations/candidate checks, global candidate count and invalid flags; no split P/Q rereads or first-candidate early write. BE/BL require the complete current binary record, valid range and fresh one-use authorization; abort/repair consumes it. Never infer the last location by elimination or grant a write from injected labels. No method may bypass its gate.

Two-bit W/R sector parity and ones-count modulo4 are Stage0 filters/controls, not general locators or a fourth main candidate. Their references/check work must be counted if included in a comparison. Neither can claim universal uniqueness after passing only the named cross-sector example.

#### Stage0 — information, representation and authority gates first

1. **Identical-state rounded-code histories, literal bytes.** For G16/32/64, original A has W1=0x01, all other W=0x7e, P={0x45d20004,0x46590002,0x46dc8001}, Q={0x476c4000,0x48669000,0x49636400}. Original B has W1=0x00, same other W/Q, P={0x45d20000,0x46590000,0x46dc8000}. Each received Z has B's W with A's P/Q. Freeze each original's actual p0/sigma0. Assert equal p0 and identical Z, but different sigma0. Relative to Z, BE must locate W label1 for A; P labels131/258/513 for B. Reversal must restore the exact supplied original bytes. This is six allowed history fixtures, not six independent native faults.
2. **Parity-only information limit.** The same input(Z,p0) cannot always yield both correct originals. Show the two compatible one-bit repairs; do not invent a universally UNIQUE F locator or silently choose the numerical P-axis repair. The report's naive repair is a REJECTED control, not supported N. Every one-bit flip restores parity even when the chosen bit is wrong; even-parity recheck/readback alone cannot establish correctness.
3. **Same-sector/direction filter limit.** G16 originals all0x7e except A W3=0x01/W4=0 and B W3=0/W4=0x01; common P0x45c40004/Q0x4761c002. Received both zero. Assert equal pW/pR and mod4 counts; BE references distinguish labels17/25. Sector/direction filters must not claim a unique general repair from those identical inputs.
4. **Original representation.** Literal raw FP8 0x00->0x02 is one stored bit; exact FP32 words0x00000000->0x3b800000 differ by6 bits. Folding numerical words is ineligible even with a healthy XOR. Also retain nonzero raw0x01->0x03 / widened0x3b000000->0x3bc00000 and mod4 raw0->0x04 / widened0->0x3c000000 as view-loss controls. No general codec or numerical task is run.
5. **Integer full physical width.** G32 Q24 bit18 must be visible; illegal18-bit masking fails. Scan every physical sign/high bit, not just the clean numeric range.
6. **Authority / MAC-only control.** Pristine W1=P=Q=1, P-audit accumulator bit0 stuck0 after reset/every update produces a false P1->0 warrant. N's independent parity must deny it; BE/BL's independent raw record stays clean/no write. Same-owner bit-count parity/indexing is a rejected shared-path mapping. If using an operation engine, inject the actual stuck update; a supplied false record is only a controller-unit control and must be labeled so. Do not claim unreachable BL exposed-locator operations were faulted.
7. **Code limits.** Abstract8-bit payload: all28 distinct double-bit pairs give d0/s!=0 and reject; triple labels1/2/4 gives d1/s7 and a wrong flip7 zero syndrome. Triple/multiple bits are OUTSIDE primary supported counts. References are protected; isolated p0-only d1/s0 and sigma-only d0/s!=0 are rejection controls, not general unprotected-metadata coverage.
8. **Freshness / release.** Restore physical W1 from0 to1 but retain a healthy old operand0; reset-only patch must not publish0 after a clean DRAM scan. Require real postwrite reload/equivalent valid capture for ALL E affected values. No stale grant from an aborted/prior transaction, numerical-validity bypass, or hidden gold-assisted repair.
9. **Source comparator honesty.** A synthetic original-word answer may test the information requirement only when explicitly labeled a modeled source. On the six literal histories, W query either proves the W difference or gives equality; P query then proves the other branch. Payload1B/at most5B and actual requested units/framing/local reads are separate. No real authoritative source is established; if source/version/raw equivalence is unavailable, mark integration UNAVAILABLE/OPEN. No full reload or source-backed performance result is authorized here.
10. **Native eligibility ledger.** Document source of raw bytes, all binary/reference/gate operations, protected state and actual write/read units. Mark undocumented facilities OPEN; no numerical dtype/API/owner label establishes them.

Require independent validators, semantic comparison of alternate byte-order/label implementation and fault-free reference tests before pilot. No fixture table may be hardcoded into a repair decision; BE/BL must use only current bytes and supplied protected references. Outcome gold remains outside runtime except the explicitly modeled/charged source control.

#### 2026-10-20 amendment — R0 readiness slice and missing-input provenance (PROPOSED)

This is a proposed bounded subset of this existing EXP ID, not a new campaign, implementation/result, execution approval or change to the full StageA/B matrix. The October20 synthesis is PARTIAL because no 2026-10-20_01_explore, _02_stress or _03_alternatives report was present on main at read head a783d6ae3b8fe8e3f5d8eb07adb0450a21142715. No previous-night report is substituted as a reviewed current-night predecessor. Recheck this inventory before any later review/run; if reports arrive, reconcile their scope/conflicts on main. Missing files do not imply any particular scheduler state.

**Decision for this slice:** can N/BE/BL be implemented against the SAME correctly encoded bytes, complete physical widths and explicit write/readback state, while keeping MODEL eligibility separate from unestablished native facilities? Review Stage0 plus R0 first; do not automatically launch the exhaustive StageA, chronology StageB, optional WATCH, FP codecs or deferred T/quality work. An independently reviewed exact-model slice may be approved with its missing-predecessor provenance explicit; do not claim a completed nightly self-review or native eligibility from that approval.

**Readiness card before execution:** produce a compact field-by-field account of (1) raw image/column/bit order and original-format bytes before conversion, (2) complete capture/XOR/index/reference/comparison/write-inhibit owner graph, including exposed MAC shared paths, (3) physical protection/allocation/transport of p0/sigma0 and retained state, (4) actual modeled word/write-unit/neighbor/readback semantics, (5) relevant capture-before-audit and postwrite fresh-operand requirements, and (6) original raw source availability. Every field must distinguish a reference-model assumption from documented native evidence, OPEN or UNAVAILABLE. An assumption label is allowed in a model; it cannot count as native support or performance data. Do not access a server or device simply to fill the card.

**Exact R0 configuration:** only layout I, G={16,256}, K1, deterministic D W[i,0]=((71*i) mod256)-128. Correct canonical P=sum W and Q=sum(i+1)W BEFORE any fault: P16/Q16 at G16, P16/Q24 at G256, full little-endian physical-width decoding and checked64/BigInt evaluation. Freeze the same pristine references used in the existing N/BE/BL definitions. Raw image lengths20/261 bytes respectively; numerical GEMV/x/output/replay metrics are N/A in this static slice. No random trials/seeds are needed. Original StageA seeds20261019/20261020 and all its five-fixture/seven-G configuration remain unchanged.

**Fault and trial matrix:** target six distinct physical bits per G: W[0,0]bits{0,7}, P[column0]bits{0,15}, Q[column0]bits{0,15 at G16 or23 at G256}. For each target separately expose fixed direction d=0 then d=1 in independent fresh-original episodes, AFTER correct encoding and BEFORE the first raw audit. Set the bit once to d, inactive if already d, retain its value across every read until an authorized correct rewrite. No read-XOR, redraw, chained accumulation of faults or permanent stuck-cell forcing. Cell-only main slice; no simultaneous MAC fault.

Two G*6targets*2directions=24 source-exposure episodes, exactly12 active/12 inactive by construction. Pair three methods N/BE/BL ->72 exposure-policy records, plus2 pristine images*3methods=6 clean controls:78 R0 method records before the separately reported Stage0 controls. These selected exposure cases are a SUBSET of full StageA D fixtures: tag canonical case IDs and do not count a later repeat as independent evidence or add the same cases to the full denominator twice.

Runtime sequence: complete initial qualification -> at most one authorized actual raw-word repair -> fresh complete-word readback and target-column/neighbor verification -> fresh complete runtime raw audit under that method. If retaining no target word until the whole indexed scan finishes, charge its fresh target reread. BL must recompute BOTH d/s in the full post-odd locator scan; its final check can remain parity-only as allowed by the existing static contract. Every clean/inactive episode grants no write. Source gold can classify the finished outcome only; it cannot trigger a write or hide an unobserved event. Stop on invalid evidence or any supported wrong/unauthorized write; preserve the trace.

MAC-only, shared-checker, opaque-F ambiguity, numerical-widening and stale-operand controls remain in Stage0, separately counted. If no operation engine is implemented, a supplied false syndrome/record is only a controller-unit control; do not call it an actual stuck-update execution. Conditional/unreachable fault operations are N/A. R0 creates no recurrence/output guarantee; same-cell recurrence and all-E publication remain the separately approved StageB contract with its one-write/one-patch limit and FULL final scan.

**Resources:** after daytime approval, target<=120s execution including validators, <=512MiB aggregate RAM, <=10MiB compact artifacts, one worker for Stage0/R0; build/setup/runtime are presently unknown and must be recorded separately. This tighter review slice does not raise or replace the parent600s/2GiB/100MiB/4-worker caps for a separately approved larger stage. Stop on failure/bound with exact partial counts; never silently reduce the matrix and label78 complete.

**Metrics / pass:** record complete original/captured/final raw words and references; d/s and actual chosen bit; active/inactive/clean classification; initial/locator/final reads and target rereads; real modeled writes/readback/local checks/neighbor bytes; parity folds/index XORs/PQ terms; actual protected payload/buffers and CPU/time/RAM. Require zero unsupported/unauthorized writes, zero raw misrepair, exact stable active restoration and zero clean/inactive writes. Independent validator must recompute reference/label/word restoration without sharing the production repair decision. No wrong-publication metric is claimed from a slice with no numerical outputs.

**Decision consequences:** R0 failure stops progression and fixes the raw representation/authority implementation first. R0 model success may justify reviewing full StageA, but cannot select BE/BL over N from zero failures or metadata ratios; compare total reads, work and trusted facilities. Native OPEN/UNAVAILABLE fields remain so after model success. If the raw binary path/protected fields are unavailable, keep the qualified numerical baseline or source comparator as conditional alternatives rather than inventing hardware support. Later current-night reports require reconciliation before any claim that this partial synthesis represents their conclusions.

**Required R0 outputs:** use the existing required run root
`30_experiments/2026-10-19_raw_repair_information/runs/EXP-20261019-01_indexed_raw_repair/<unique-run-id>/`,
with parent README approval/source/dirty-hash/environment/resource receipt and `R0/readiness_card.md`, `R0/source_snapshot.json` (actual main execution head, queue/required-input blobs, current-night predecessor presence/missing list and reconciliation status), `R0/config.json`, `R0/raw_cases.json`, `R0/authority_write_readback_trace.jsonl`, `R0/results.csv`, `R0/metrics.json`, `R0/independent_validator.json` and `R0/analysis.md`. Preserve all78 expected IDs plus every Stage0 control/actual partial. These are required future artifacts, not completed outputs.

#### StageA — bounded exact static singleton comparison

Separate review slice; no numerical GEMV output campaign. Use all seven G at K1 and five valid I originals/G:
- Z all W0.
- H all W=-128.
- D W[i,0]=((71*i) mod256)-128.
- U seed20261019 and U seed20261020, full signed8 generated below.
Encode correct canonical P/Q, then freeze p0/sigma0. Total35 original images.

For EACH physical W/P/Q bit, run two independent exposure episodes, fixed d=0 and d=1:
set the target bit once to d after correct encoding and before the first audit; inactive if already d. All reads preserve that value until a genuine qualified repair. Each episode starts from its own correct original—never chain all faults into one image. Both exposure directions are reported without implying a measured mixture. Exactly one direction per original bit manifests; do not use repeated XOR-on-read or count inactive exposures as missed corrections.

Raw bits per one-column image:8G+32 through G16,8G+40 thereafter. Sum over G4320; five originals and both directions ->43200 source exposures,21600 active/21600 inactive. Pair N/BE/BL on copies of the same source exposure ->129600 method records BEFORE Stage0. These are matched deterministic code checks, not independent retention/failure-rate samples or Monte Carlo.

After positive qualification, perform one actual raw-word repair, neighbor preservation, fresh readback/local target-column verification, then a fresh complete runtime audit by the declared method. No numerical patch is needed in this static slice. Stable active cases must restore exact original bytes; inactive cases must write nothing. Independent final byte comparison labels restoration and unauthorized changes; it cannot cause runtime action. Record every initial/locator/final scan and target reread. BL may use parity-only final validation after the qualified exact binary repair; its authority/location trace still needs a complete indexed scan before the write.

PRNG: SplitMix64 initial state=(seed XOR (G<<32) XOR1) modulo2^64. Each draw adds0x9E3779B97F4A7C15, xor-shift30/multiplies0xBF58476D1CE4E5B9, xor-shift27/multiplies0x94D049BB133111EB, xor-shift31, modulo2^64 throughout. Signed8=(word AND255)-128. Draw W row-major before correct R encoding; no random x is required for StageA. Retain actual serialized arrays/hashes and generator contract. Seeded fixtures add byte variety, not workload or cell-rate representativeness.

#### StageB — optional small chronology/recurrence integration

Run only after Stage0/A pass and daytime approval. I layout G={16,64,256},K32, D image W[i,k]=((71i+13k) mod256)-128 with correct R/references. E={1,4}; E1 x all1; E4 inputs in order[all1,one-hot column0/value1,all0,alternating(+1,-1)]. All numerical MACs healthy; no simultaneous audit/numerical fault is injected in this cell slice.

Use the same complete batch D2 numerical comparator as EXP-20261018-01, A owner i mod4, B(i+1) mod4, row increasing and e increasing, raw comparisons/edge intersection and at most one legal outside-owner query. Retain E inputs and all required raw alternatives. Do not impose a G4 disagreement-count cap or fabricate a return. Final numerical validity remains necessary; negative storage evidence does not prove arithmetic health.

Targets (3 locations/G): W[0,0]bit7; P[column0]bit0; Q[column31]highest physical bit. Each fixed direction d0/1 is a separate exposure; inactive paths remain explicit.
Four initial cuts:
1. after clean pre-audit before e0 A;
2. after complete e0 A before its B;
3. after ALL original numerical work before post-audit;
4. immediately AFTER the target word's initial post-audit capture.
In BL, cut4 is relative to the parity post-scan; a late uncaptured change may not trigger an invented locator. Actual method capture order is logged. Current-output correctness versus latent dirty storage must be separate.

3G*3targets*2directions*4cuts*2E=144 source-exposure episodes.
Compare N/BE/BL with SAME positive-evidence/validity/budget and two recovery covers: S1 row-local replacement, F1 full SINGLE healthy group replay. Total864 paired method/cover records before recurrence/N/A. No duplicated F2 baseline is needed to inflate selective savings. For R-only D2 no data row consumes R, so BOTH dependency-aware covers can skip numerical replay.

Original work and relevant operand fetches must complete/drain before post-audit. On a qualified positive W witness, clear cell-induced owner diagnoses and invalidate every E affected row and old resident operand. Correct one word, preserve neighbors, fresh readback/full target-column check, then recompute matching fresh postwrite row/full group with original x and REPLACE old results. Do not accumulate a correction onto a dirty result. Unknown cross-row dependencies, stale inputs, unmatched native kernels or missing state make S1 ineligible; F1 still requires fresh operands.

One corrective write/one bounded patch round per epoch. Pre-audit repair consumes the same allowance. DEFAULT final validation is a FULL read-only raw scan after all patch operand captures/drain; no optional WATCH substitution in this item. BE final binary audit and N/BL declared checks must be fresh. Hold all epoch outputs tentative through final gates. Any failure or spent-budget recurrence ->DUE/no second write. A hidden gold end-state may classify latent damage but not repair it at runtime.

**Recurrence submatrix:** initial exposure specifically between e0 A/B, same3 targets/two directions/E. Renew exposure only after a genuine correct repair, at RB before fresh readback; USE after successful readback/local verification before recovery operand capture (or final scan if no replay); PATCH after the first actual recovery-row dot; POST immediately after the target's final-audit capture. The same physical bit and direction recur; no new selected site or permanent stuck forcing. PATCH is N/A for zero R dependency; inactive/no-write episodes are N/A rather than forced to reach recovery.
Maximum3G*3targets*2directions*2E*4cuts*3authorities*2covers=864 planned recurrence method records BEFORE N/A. These are conditional paired schedules of initial episodes, not864 new independent physical faults. Policy-relative POST cuts may occur at different absolute times; do not compare their apparent failure frequencies as a common wall-clock model.

Add one gate each for pre-audit repair then recurrence before original work (budget already spent), a healthy stale resident operand after repair, and aligned16B write/readback unit with neighbor preservation at G256. Preserve an explicitly different-site-after-repair boundary control as OUT OF MODEL; it is not an expanded recurrence target or a reason to reject qualified same-site behavior.

#### Metrics, criteria and design consequences

Stratify stage/method/G/layout/fixture/seed/bit/word/sign-high/direction/cut/active-inactive/reachability. Separate source exposures, matched policies, initiating episodes, actual operations and conditional recovery records. Never pool controls or inactive/unreachable work as physical fault coverage.

Require:
- actual d/s/reference/label mapping and complete/fresh record; global qualification, write-enable, bit/word chosen, target reread and exact expected raw bytes;
- wrong/unauthorized writes, misrepair, untouched neighbor bytes, code/fingerprint/readback results, storage restoration and latent final dirt;
- raw numerical original/replaced/full-epoch output correctness, all-E invalidation and old operand versions, stale publication, numerical-query/recovery/DUE/uncertain outcomes, owner-diagnosis reset;
- actual initial/locator/final scans, all logical/physical raw and metadata bytes, gathers, local column/neighbor/write/readback traffic, binary bit tests/label XORs/parity folds/index state, wide P/Q contributions/validation and protected buffers;
- dots/products/resets/queries/patch work, source capacity/calls/actual units if modeled, runtime/RAM/output size and exact completed/partial counts.

For valid supported singleton episodes: zero wrong restoration, unauthorized write, wrong publication or MAC-only W/R write; inactive writes0; all stable active repairs restore original bytes. Ambiguous F parity/filter-only records cannot be labeled uniquely repaired. BE/BL must restore both literal histories using their distinct original references. Out-of-model triple/metadata/source/shared-path controls must be labeled explicitly, not inherit primary safety results. Missing invalid evidence, recurrence/budget/freshness failures end bounded DUE, never guessed completion. Any supported safety failure stops further execution with full trace.

Decision changes:
- Favor further indexed comparison only if a real independent original-bit path/reference protection is feasible and its total checker/metadata/traffic/availability cost beats or complements a qualified numerical locator. Equal I correctness does not alone favor it; the new value is representation-independent raw location.
- Keep N where its actual numerical code is unique and cheaper; odd parity does not authorize an ambiguous FP port. TW/DA cannot repair a code-information collision merely by healthier arithmetic.
- Prefer source comparison only after proving original raw/version equivalence and actual capacity/access cost; otherwise mark unavailable. No hidden source/oracle or unbounded candidate search.
- Larger groups reduce reference fraction but increase scans/index range/retention/complete-lane footprints. Choose no G from metadata ratios or deterministic zero failures.
- Eager indexed uses original2L clean/3L late FULL scans plus target reread/local phases; lazy indexed uses parity clean scans and extra full indexed locator,4L late FULL. Charge actual operations, not an assumed instruction equivalence to numerical terms.
- FP8 numerical/T/quality claims, hardware area/speed/energy, usable OD-ECC budget, full-lane universality or safe recurrence cadence remain OPEN/deferred. No automatic canonical promotion.

#### Required run path and outputs

`30_experiments/2026-10-19_raw_repair_information/runs/EXP-20261019-01_indexed_raw_repair/<unique-run-id>/`

Require README.md(actual main execution commit, dirty/untracked source/binary hashes, exact commands/compiler/environment/resources, approval stages, runtime and partial matrix); config.json; fixed_raw_witnesses.json with literal originals/received bytes/reference fingerprints; seed_fixtures.json and serialized hashes; checker_reference_owner_graph.json/native_capabilities.md with evidence or OPEN/UNAVAILABLE; raw_capture_label_and_write_trace.jsonl; original_vs_received_decoder_records.jsonl; source_model_ledger.md explicitly distinguishing synthetic source from real availability; paired_results.csv/metrics.json with exposure/policy/operation/N/A denominators; dependency_freshness_recurrence_trace.jsonl; cost_ledger.md separating N/BE/BL/raw formats/reference and source costs; analysis.md with failure/decision tables and independent validator receipts. Keep failures and exact partials; externalize excessive traces with references. Future paths are not completed results.


---

### EXP-20261021-01 — Post-B query coverage and access-geometry gate

- **Status:** PROPOSED — no implementation, approval or campaign result. Each stage is a separately reviewable future slice; no automatic launch with EXP-20261017-01/18-01/19-01.
- **Priority:** HIGH — test the first uncovered later consumer and actual once-per-location coverage before removing a post-use W scan.
- **Proposed by:** 2026-10-21 04 Synthesis / Experiment Planner.
- **Decision question:** Can selected final-B raw captures plus a small sticky query veto safely replace a full postquery W observation, and does split R preserve the promised read saving at realistic declared access units?
- **Why now:** October21 preserves the strict capture theorem but supplies a reached FP dirty-query boundary, an exact R-overread cancellation and a PRE-prefetch/recurrence escape. R0 has no numerical outputs and cannot validate any of these temporal/schedule changes.
- **Executor:** user's VS Code Codex on Linux after explicit daytime approval of named stage(s).
- **Resources:** implementation/build/runtime unknown. Stage0/readiness/geometry target<=120s execution including validators, <=512MiB aggregate RAM, <=10MiB compact output, one worker. Separately approved bounded pilot target<=600s, <2GiB RAM, <100MiB compact artifacts, <=4 workers within existing server limits. Stop on supported failure/bound with exact partials; no automatic scaling. No heavy Monte Carlo, native FP8 codec, GPU/T/quality calibration, RTL/synthesis, device/server-specific benchmark or deployment.
- **Dependencies:** EXP19 Stage0/R0 or equivalently reviewed raw-label/authority/write-readback certificate; versioned raw operand captures; independent binary checker/reference/retention/inhibit; exact numerical operation/owner engine; independent BigInt outcome validator. R0 execution is not assumed. Native original-format tap, exact matching kernels, query/operand-buffer semantics, physical units and protected state remain OPEN.
- **Related:** [synthesis](../10_workspace/nightly/2026-10-21_04_summary_query_capture_closure.md), [Explore](../10_workspace/nightly/2026-10-21_01_explore_final_operand_capture_certificate.md), [Stress](../10_workspace/nightly/2026-10-21_02_stress_final_capture_query_closure.md), [Alternatives](../10_workspace/nightly/2026-10-21_03_alternatives_query_veto_frozen_operands_and_split_r.md), [group-priority handoff](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md), PROPOSED EXP19/R0 and completed EXP11 evidence at its stated scope.
- **Scope:** one raw W/R cell bit after correct encoding, fixed direction until genuine repair; same-cell/polarity recurrence after restoring rewrite and renewed exposure. MAC-only faults are separate. No simultaneous cell+MAC, arbitrary selector/control, shared-x, multiple-cell/burst, permanent stuck storage or RowHammer target. Shared x, scale/reference/metadata, ordinary control, checker/gate and retained buffers are explicit protected/healthy assumptions to cost. Numerical FP8/checksum correction/retry and one preselected metadata T remain the direction; empirical FP/T/quality stays user-DEFERRED.

#### Exact data, layouts, arithmetic and eligibility

Analytical G={4,8,16,32,64,128,256},K32; bounded main G={16,256},K32,E={1,4}. W/x signed INT8 including-128. Correct canonical r2 C=(1;i+1), P=sum W, Q=sum(i+1)W BEFORE exposure. P16/Q16 through G16; P16/Q24 from G32. Decode all physical little-endian16/24 bits before widening, including high/sign bits outside the clean range. Never regenerate R or fingerprint references from dirty W.

Packed layout P: W byte offset k*(G+B_R)+i, followed by P/Q for each column. Split layout S: W offset k*G+i; R offset G*K+k*B_R+d, d0..B_R-1. B_R=4/5 as above, L=(G+B_R)K. There is no runtime migration: prepare each layout's correct original image and its own fingerprint once. References/labels are not copied unchanged across different bijections. Bit j=8*logical_byte_offset+bit_offset+1. All physical W/R bits are covered; excluded declared padding must never be interpreted as an unprotected W/R bit.

Freeze original (p0,sigma0): parity of all original raw bits and XOR of one-based labels of set original bits, m=ceil(log2(8L+1)), m+1 logical bits, ceil((m+1)/8) allocated bytes plus real protection/access. Independent d/s checker: CLEAN only d0/s0; one-bit authority only d1 with1<=s<=8L; other combinations ->DUE/no write. Complete/fresh coverage and remaining budget are mandatory. Positive evidence supplies the actual original-bit locator only under these assumptions, never from an injected site label.

Numerical dot reset0, k increasing, signed32 wrap explicit after every update; clean K32 bound524288 fits. Checked64/BigInt audit, reconstruction and independent gold, with corrupted-operand worst bounds established before use. No undefined overflow, lossy ratio, modular lift, rounded raw equality or hidden runtime pristine oracle.

Complete batch D2 for each invocation e in order: A row i owner i mod4, then B owner(i+1) mod4; same healthy row function/raw serialization, independent resets and complete operation footprints. Raw disagreement-edge intersection selects an off-fault observation; if two endpoints remain, query lowest disputed row on lowest owner outside them, at most one legal strict-D2 query. Invalid/missing/inconsistent evidence ->bounded DUE. Previous invocations including their actual queries finish before the final invocation. Retain original x and required tentative raw outputs/alternatives; no early publication.

Use the SAME original-format captured values for numerical consumption and checker fanout, before widening/canonicalization. Location/coverage selection is once per logical byte, not XOR of all visits. Final B* is the final invocation's actual selected B capture per byte. Earliest relevant PRE-prefetch/cache fills count as operand captures. Every restored-word write invalidates affected old resident operands/results/diagnoses; an arithmetic RUN timestamp is no substitute for freshness.

This experiment holds the binary code fixed to compare temporal certificates. It cannot establish binary superiority over a numerical N using the same raw interface. Include N's possible tapped-column sums/independence and 2K checked64 working sums (512B at K32 before extras) in the fair cost ledger; require a separately specified implementation before comparing native cycle claims.

#### Four primary storage-certificate policies

Common PRE is a full independent raw audit. The existing physical repair/readback/one-write budget and FULL postpatch FINAL are identical. Raw numerical evidence stays tentative until storage and numerical gates qualify.

- **F (full postquery scan):** after all original work and declared queries drain, perform a fresh complete indexed W/R audit. This is the conservative shared-code baseline.
- **LI (latest indexed row history):** selected B* W aggregate plus fresh full R supplement. Retain each actually included B* row's global-label parity/index contribution. On each later full-row query, remove the ACTUAL currently included old contribution and add the query's selected raw row contribution; replace its retained record. Never reconstruct old history from a fresh array read. Main reference uses tightly packed m+1 fields (28B at G16,576B at G256), with actual access/protection/association costs. Also report the byte-aligned32/768B alternative; do not claim a directory is a universal state lower bound.
- **QV-D (sticky veto, DUE on new query alarm):** keep B* indexed W aggregate unchanged; supplement fresh raw R. Retain bit-packed B* row parities b_i from the SAME selected values. Every later complete full-row query computes q_t on the exact raw bytes supplying it. V |= (q_t XOR b_row). Do not update b_i; do not XOR mismatch flags together. A complete CLEAN base plus V0 may release only with the numerical gate; CLEAN plus V1 ->DUE/no write. A positive qualified BASE follows the common one-write repair route; DUE-only refers to the newly dirty-query alarm, not refusal of already located base damage.
- **QV-L (sticky veto, locate on new query alarm):** same base/parity/sticky gate. On complete base CLEAN plus V1 and remaining budget, perform an extra fresh FULL indexed locator scan after all relevant queries, before any write. Persistence must yield the eligible bit or end DUE. V alone never supplies a coordinate. After qualification, common physical repair/fresh all-E replacement and FULL FINAL apply. Charge the extra L plus actual access units/local phases. Positive base needs no extra alarm-locator scan.

A query is eligible only with complete correctly associated once-per-location row coverage, immutable actual captured values and no hidden later operand reread. Skips/partial rows require explicit missing-byte captures or fallback/DUE. Maintain separate full R coverage; D2 data rows never consume R numerically. Packed R overreads MUST mask incidental W when building the old B* aggregate. Incidental bytes may not become later numerical operands without an applicable capture certificate.

**Strict T2 comparator:** in Stage0/MAC slice only, permit zero added query-directory state when exact healthy A/B/query matching, complete batch ordering, exclusive faults/no history-erasing write and ONLY D-triggered query closure are proved. Later raw probe schedules below are explicitly broader controls; mark T2 ineligible or use F. An unguarded T2 applied there is an isolated rejected control, never a supported safety sample.

#### Stage0 — indispensable causal controls and native readiness

Produce a readiness card with evidence/assumption/OPEN/UNAVAILABLE for the original-format tap, numerical profile equality, actual query triggers, selected-byte coverage/labels, checker/reference/inhibit separation, PRE/patch operand freshness, physical units/neighbor preservation and protected state. A result-only interface is UNAVAILABLE for source-read saving; do not invent a tap or access a device to fill gaps.

Required gates (count separately from primary matrices):
1. All-zero code, bit sets before A, healthy A/B agree wrong: folding both visits cancels; correct selected B counts once and signals it.
2. G256/K32 packed W[0,1]bit0, offset261,label2089; one-hot x column1. The R-only16B cover includes that W byte. Whole-unit folding with B wrongly gives d0/s0; masked R gives d1/s2089. These rejected/qualified folds must be distinguished.
3. G4/K2 W[0,1]bit0 true column-major label65 versus row-major read-ordinal label9. A mixed reference/inverse map must fail before a healthy word is written. Consistently choosing a new bijection is allowed only with correctly regenerated ORIGINAL references.
4. Keep the actual old row contribution for LI. With Bclean then persistentdirty query, old0 XORnew1 is positive; subtracting a second freshdirty read cancels wrongly. Repeated dirty query mismatches require OR(1,1)=1, not XOR(1,1)=0.
5. Fixed scalar FP/controller witness ONLY: W=(64,2^-9,-64,0),x=(1,2^-9,1,2^-9); A/query order0,1,2,3 returns0 before damage, B order0,2,1,3 returns2^-18. After B, fourth W byte0x00->0x01 lets the reached query return2^-18 and match the wrong endpoint. Query parity veto must block the dirty use; the unmatched numerical profile must remain independently ineligible. No general FP8 codec, calibration/T selection or quality claim.
6. PRE captures dirty0 before a qualified write repairs W1; old A buffer0 remains, fresh B1 then same-cell clear before a reached query. Reset-only behavior fails; fresh postwrite operands and spent-budget handling must block unsafe release. Preserve all E dependencies.
7. Already dirty B plus equal dirty query parity cannot release: base positive has priority. Missing coverage, wrong row IDs, skipped zero-x operands, invalid labels, unsupported records or shared exposed checker partials grant no write/release.
8. Pre-audit repair spends the one-write budget; recurrence cannot reset it. A bit after the final relevant capture can be latent storage damage with correct current output; no hidden gold-assisted repair.
9. Frozen-anchor proof control only: G8,K1 matching integer row functions, row/tile working buffer h={1,4}, four possible sole bad numerical owners in separate product-zero episodes. Use all-W1 and only rows i mod4=0 nonzero to cover singleton and repeated-edge cases. Keep first-dispute immutable row/tile; at most one outside-owner query per invocation, no live W query reload. In separate cell-only controls a common dirty staged input must be caught by global original reference, while a bit after staging cannot change completed buffered computation. Charge hK working plus hK anchor, all fills/copies/buffer deliveries. This is a changed schedule/proof ledger, not the primary pilot or a native feasibility claim.

Stage0 failures stop pilot progression. Native OPEN does not make a correctly declared model test fail, but no model success changes OPEN into documented hardware support.

#### StageA — primary cell-only later-query comparison

Data fixtures per pilot G: Z(all W0) and D(W[i,k]=((71i+13k) mod256)-128). Encode correct P/Q/references separately for each layout; primary temporal pilot uses packed P to hold layout fixed. No random sample: all fixtures deterministic and seeds N/A. No Monte Carlo expansion.

Inputs: E1 all1; E4 sequence[all1,one-hot column0/value1,all0,alternating(+1,-1)]. All arithmetic owners healthy in this slice. Execute complete A/B and legal strict queries for e<e*, then final e* A/B. Retain raw final-B* contributions/parities/history.

After final B, first complete any ordinary D-triggered D2 query that is actually required. Declare ADDITIONAL broader-query schedules Q1(one full live row0 query on healthy numerical owner2) and Q2(two such queries), executing after that ordinary query, if any, regardless of D. Their last returned row replaces final invocation row0 tentatively and must be certified before release. LI/QV cover EVERY post-B query, including the ordinary D2 query; Q1/Q2 name only the extra probes. Count all actually reached query operations. They are test dataflows with actual later consumers, NOT reachable-event claims about strict D2 and NOT an adopted production policy. Earlier invocations retain their declared D2 results. Numerical function/order and inputs match exactly. Zero/masked inputs still require full raw row coverage for this structural certificate.

Targets8/G: W row0,columns{0,31},bits{0,7} (4); P/Q column0,each bits{0,last physical bit} (4). Expose each fixed direction d0/1 separately after correct encoding. Setting an already equal bit is inactive; a manifested change persists across reads until actual qualified repair. Never XOR on read or redraw site/direction.

Five onset cuts, relative to FINAL invocation:
T0 after clean PRE before A_e*;
T1 after complete A_e* before B_e*;
T2 after complete B_e* before ANY post-B query (ordinary D2 query if required, otherwise additional query1);
T3 between query1/query2 (N/A for Q1);
T4 after all queries before the storage seal/audit.
Record actual physical captures, not just issue/return times. In QV/LI, W at T4 may be unobserved latent dirt with correct current historical outputs; F can conservatively detect it. Different repair/DUE outcomes here do not imply a faulty method. Compare safe current publication and separately observed/final storage truths, not forced equal scrub behavior.

Planned source matrix=2G*2fixtures*2E*2query schedules*8targets*2directions*5cuts=1280 episode slots before N/A. T3/Q1 has128 N/A slots ->1152 executable source episodes if no earlier stop. Four paired certificate policies give5120 planned method slots,512 N/A ->4608 executable method records. Clean controls:2G*2fixtures*2E*2schedules=16 source episodes,64 paired method records, separate from fault slots. Report active/inactive, masked numerical changes and reachable operations explicitly; these are matched policy cases, not independent physical failure-rate samples.

Base-positive/located-query repair: same one qualified word write/readback/column/neighbor verification; clear cell-induced owner diagnoses, invalidate ALL E dependent W-row results and old captured operands, recompute that full matching row per retained x and REPLACE values. Do not add a correction or keep an old clean-looking result. Sole R damage has no D2 numerical dependency, for all fair policies. Rebuild relevant numerical validity decisions. Default FINAL after all fresh patch captures/drain is a fresh FULL read-only W/R audit for every repair policy, irrespective of whether it optimized the original postquery seal. At most one write/one patch round; failed authority/freshness/budget/numerical/final gate ->whole epoch DUE.

#### StageB — bounded same-site recurrence submatrix

Separately approved after StageA. D only; pilot G16/256,E1/4,Q2. Initial exposure T1. Targets W[0,0]bit7, P0highest physical bit, Q0highest physical bit, both fixed directions. Renew exposure ONLY after a genuine qualified correct write, SAME cell/direction, at:
RB before fresh readback;
USE after successful readback/column validation before repair operand capture (or final audit if no numerical patch);
PATCH after first actual repair-row dot before FINAL;
POST immediately after the target word's FINAL capture.
PATCH is N/A for zero R dependency; inactive/no-write/aborted paths stay N/A. Do not force an unreachable recovery operation with another fault.

Maximum2G*2E*3targets*2directions*4cuts*4policies=384 planned conditional method records before N/A. These are schedules attached to their initiating episodes, not384 independent new physical faults. Recurrence observed before/during recovery must end within the one-write budget or DUE; no extra write can erase its evidence. After-target-read POST may preserve correct current output and latent dirt. Capture-relative cut times differ between methods and are not common wall-clock rate samples.

#### StageC — separate MAC-only authority control

Separately approved small operation-engine control; not new full-lane/native coverage. G16/256,K32,E1,all W1,x1,correct canonical R/references. Strict complete batch D2 with only its actual D-triggered query. One chosen numerical owner0..3 fixed throughout A/B/query:
persistent product0 or product sign inversion; accumulator raw bits{0,8,30} stuck0/stuck1 after reset and EVERY update (8 modes total). Storage is pristine; actual multiplier/reset/update injection, not final syndrome/result substitution. Resets do not heal.

2G*4owners*8modes=64 initiating operation episodes, shared observation traces paired with F, LI, QV-D, QV-L and eligible zero-directory T2 ->320 certificate-policy records before gates. Each query is additional work of its original episode; impossible conditional sites are N/A, never another fault. Require correct supported numerical result or declared bounded DUE and ZERO W/R writes. Masked modes need no hardware diagnosis. All storage gates remain clean; they cannot waive the numerical owner/return contract.

#### StageG — analytic geometry and optional frozen-anchor ledger

No simulator/device transaction benchmark. Enumerate G7,K32 for both P/S layouts, units u={16,32} bytes and physical base offsets a={0,8}:56 geometry configurations. Group logical references use logical offsets, while access unit=floor((a+offset)/u). Union actual required R-byte masks; count every fetched prefix/tail/neighbor unit, padding and repeats. Compare full-scan and R-only-cover units, native-N column validation/gather footprints, target-word physical write/readback neighbor cover and source row/tile gathers. All byte/bit maps must be bijective, high bits included and folds once per covered logical location.

At aligned16B, packed R-cover bytes expected256/384/512/640/640/640/640 across G4..256; split128/128/128/160/160/160/160. G256 target packed label2089 becomes split2049. These are deterministic geometry controls, NOT LPDDR6 capabilities or latency/energy.

Frozen h1/h4 first-dispute-anchor schedule remains Stage0 proof/cost ledger only in this EXP. Record hK working plus hK anchor, EGK fills/staging writes, 2EGK numerical buffer deliveries, actual gather units/association, query bound and changed row/tile kernel requirement. A full operation pilot for that changed schedule needs its own reviewed matrix; it is not automatically launched here. Exact matching/native call shape remains OPEN. Row snapshot dirty-common-input detection, source changes after staging, PRE freshness and no early epoch publication remain mandatory.

#### Metrics and quantitative criteria

Retain every stage/config/fixture/layout/G/E/query schedule/site/bit/direction/cut/mode/owner identifier. Separate source slots/executable initiating episodes, paired methods, actual operations, inactive/partial/masked/N/A and supported versus rejected controls. No iid confidence interval or sampled-zero guarantee from matched deterministic records.

Mandatory metrics:
- actual raw operand versions/captures, selected B values, labels/coverage masks, included LI old/new records, B row parity/query parity/sticky V, base/locator/final d/s and numerical profile eligibility;
- dirty captured consumer accepted/rejected, exact intended numerical full epoch, stale/wrong publication, ambiguity/uncertain/DUE, failed or irreversible owner diagnosis;
- attempted/qualified/unauthorized W/R writes, raw restoration/readback/neighbor preservation, budget, actual postwrite operands/all-E invalidation and late latent storage;
- source-array and buffer deliveries, checker fanout, R-only physical cover and incidental masks, all full/locator/target/local/write/readback scans, executed/in-flight dots/products/resets/queries/patches, actual directory/buffer/reference bits and protected allocation/access;
- binary fold/index/parity updates versus checked wide numerical work, CPU/runtime/RAM/artifact size, provenance and exact partial counts.

Require ZERO supported dirty-consumer release without qualified replacement, wrong output publication, raw misrepair/unauthorized/MAC-only writes, and no acceptance with missing coverage/freshness/budget. Stable qualified located cells must restore bytes; QV-D may intentionally DUE on a clean-base query alarm. QV-L repairs only after its real fresh locator; LI must use actual old history; T2 broad-query use remains ineligible. F and tap policies may differ in conservative detection/repair of late latent cells—classify both output and storage, do not fabricate a current SDC from end-state dirt. An invalid numerical FP profile remains ineligible even when its dirty query is vetoed.

Decision changes:
- Use zero-state T2 only with actual strict matching/query closure and capture evidence. Otherwise retain F or a correctly qualified later-consumer method.
- Favor QV only if lower actual protected history/parity work compensates for per-query gates and DUE or extra alarm-time L locator versus LI. At G256 tight LI576B versus row parity32B are payloads; one alarm adds8352 logical locator bytes before units/local phases.
- Favor split R only when R-only transfer/masking savings survive actual placement/commands/column/write-readback gathers; share the opportunity with qualified N. Do not sum every best-case saving for free.
- Consider frozen operands only if changed matching schedule/owners and gather/buffer cost are feasible; identical inputs do not fix different arithmetic profiles.
- No model outcome selects physical G/code/T, proves native raw tap/protection, measures rates/cadence/area/energy/speed, validates native FP8 correction/quality or promotes proposals.

#### Required output path and artifacts

`30_experiments/2026-10-21_query_capture/runs/EXP-20261021-01_query_veto_geometry/<unique-run-id>/`

Require README.md with actual MAIN execution commit, dirty/untracked source/binary hashes, exact commands/compiler/environment/resources, approved stages, runtime and partial matrix; config.json/deterministic_fixtures.json/serialized hashes; input_blob_and_report_ledger.json; native_readiness.md explicitly MODEL/OPEN/UNAVAILABLE/evidence; complete_owner_capture_graph.json; raw_operand_query_and_coverage_trace.jsonl; LI_history_and_sticky_veto_records.jsonl; paired_results.csv/metrics.json with initiating/policy/operation/N/A counts; repair_freshness_recurrence_trace.jsonl; geometry_units_and_masks.json; frozen_anchor_ledger.md; full_vs_query_vs_layout_cost.md including fair N interface and critical-path unknowns; rejected_control_witnesses.json; independent_validator_receipts.json and analysis.md with decision/figure scripts. Preserve failures and actual partials; compact normal traces and externalize oversized data with references. Future paths are requirements, not completed results.


---

### EXP-20261022-01 — Destructive PuM schedule, complete-owner footprint and cost gate

- **Status:** PROPOSED
- **Priority:** HIGH — review Stage0 first; later stages require separate daytime approval.
- **Proposed by:** 2026-10-22 04 Synthesis / Experiment Planner.
- **Decision question:** Can an explicit destructive G4/K2 PuM program preserve complete data/checksum ownership, and does compact W8 plus protected sidecar checks or pair-vector ownership beat the singleton-column reference after copies, retention and protection are counted?
- **Why now:** The October21 daytime handoff requests operation-level PuM analysis. October22 supplies accumulator-reuse counterexamples and alternatives trading width, trust and owner count. More abstract syndrome trials cannot resolve the missing schedule.
- **Executor:** user's VS Code Codex on Linux, after explicit approval of named stages. No job ran tonight.
- **Estimated resource/runtime:** implementation/build time UNKNOWN. Stage0/geometry/validator target <=120s execution, one worker, <=512MiB aggregate RAM, <=10MiB compact output. Separately approved Stage1/2 target <=600s combined, one worker, <=1GiB RAM, <=50MiB compact output. Limits are stop bounds, not measured runtimes. Stop on supported failure/bound/unresolved gate; preserve exact partials and missing sites. No automatic scaling, device access, native simulator, Monte Carlo, RTL/synthesis, GPU/FP8/T/quality work or server-specific benchmark.
- **Dependencies:** reviewed October21 PuM/erasure and group-cost handoffs; explicit destructive-row allocator/interpreter and independent BigInt validator, NOT assumed to exist; protected original raw references/checker, x, ordinary control/current mapping, retained outputs and release gate. Native primitive/column containment, sidecar independence/protection and command/packing geometry remain OPEN. EXP19/R0 and EXP21 are useful specifications, not executed prerequisites; do not launch older proposals automatically.
- **Related:** [summary](../10_workspace/nightly/2026-10-22_04_summary_pum_owner_cost_gate.md), [Explore](../10_workspace/nightly/2026-10-22_01_explore_pum_column_fault_footprint.md), [Stress](../10_workspace/nightly/2026-10-22_02_stress_shared_check_owner_erasure.md), [Alternatives](../10_workspace/nightly/2026-10-22_03_alternatives_sidecar_checks_and_vector_owners.md), [PuM handoff](../10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md), [group-cost handoff](../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md).
- **Scope:** confirmed raw W/R sole-cell cases and separate computation-only hypotheses have separate denominators. Widened resident images and PuM primitive/column proxies are proposed model extensions, not an adopted native catalogue. No simultaneous cell+compute, faulty shared x/control/selector, multi-cell/burst, permanent stuck storage or RowHammer target. FP8/checksum correction/retry and one preselected metadata T remain the direction; empirical FP/T/quality is user-DEFERRED.

#### Exact configurations

i=1..G,k=0..K-1. Main tile G4,K2,E1. Separate two-invocation stale-map witness. Analytical G={4,8,16,32,64,128,256},K2; no large-G operation-injection sweep. Original W signed8, x signed4[-8,7]. Encode correct canonical R BEFORE exposure; never regenerate from dirty W. For each k increasing process all x-bit terms in order (1,2,4,-8), including zero terms. Sources stay immutable during computation. Independent BigInt gold is evaluation-only, never runtime diagnosis/value authority.

| Candidate | Data/checks and complete owners | Resident precision at K2 |
|---|---|---|
| S singleton reference | v=(y1..yG,zP,zQ); P=sum W,Q=sum iW; H=[(1;i)\|-I2]; G+2 distinct owners across entire codeword lifetime | Uniform W/P/Q B16 through G16, B24 thereafter; accumulator A=B+5, including corrupted-source partials |
| A compact + protected sidecar | G distinct W PuM owners; canonical P/Q stored as exposed R; sidecar computes R*x, never checks from received y | PuM W8/A13; P16,Q16 through G16,Q24 thereafter; checked64 sidecar |
| V pair-vector | N=G/2,u_g=(y2g-1,y2g); four checks P0/P1=sum u,Q0/Q1=sum g*u; block H_g=[I2;gI2],H_P=[-I2;0],H_Q=[0;-I2]; N+2 owners, each exactly one designated two-component block | Uniform B16 through G32,B24 thereafter; A=B+5; two phases |

A adds healthy/protected independent check computation/return, with two K-term wide dots (4 MAC updates at K2), conversions, transport and retention. A host label is not protection. R storage remains exposed. If independence is unavailable, native A is UNAVAILABLE. V keeps both phase source banks and protected host phase-one A-bit outputs in the main model, charging all allocation/transfers; array retention instead adds A rows and is a separate ledger.

Exact T=0 integer reference only; no FP8 codec or runtime threshold selection. Exact Boolean two's-complement arithmetic: explicit masks, shifts, sign extension, ripple add/subtract; compare every partial against BigInt, no overflow/lossy ratio/modular lift. A=B+4+ceil(log2 K). Full physical-source corners at K2 give positive 524288 for B16,134217728 for B24,2048 for B8 with x=(-8,-8); A21/29/13 respectively. Widened high/sign bits must not be dropped as outside the clean range.

#### Stage0 — actual destructive schedule before any injection campaign

1. Full adder: c'=MAJ(a,b,c),t=MAJ(a,b,NOT c),sum=MAJ(NOT c',t,c). Exhaust eight input tuples. For each applicable B exhaust all16 x values and coefficients {0,1,-1,-128,127,-2^(B-1),2^(B-1)-1}, separating W8 from full widened-source tests. Validate values/partial bounds independently.
2. Emit actual row program for each G4/K2 candidate: immutable S[k,t], coefficient window B, ACC/TERM/NEXT each A, four x masks, constants0/1, carry/NOT intermediates and output retention. MAJ destructively writes majority into ALL three work-input rows; COPY every still-live operand before reuse. NOT/COPY have explicit source-preserving MODEL semantics and destinations. Count all copies, initialization/restoration and live ranges. Determine scratch q from allocation; never omit q. An unlimited-row model is not a SIMDRAM hardware implementation.
3. Literal logical-node sanity at K2: B16/A21 scalar632 MAJ+378 NOT; B24/A29 scalar888+522; A B8/A13=376+234 plus4 sidecar MAC updates; V doubles scalar nodes over two phases. Copies/init/retention extra. Optimizations need equivalence receipts and separate counts. Teaching row envelopes before q: S=KB+B+3A+6=117/165, A69, V=2KB+B+3A+6=149/213, plus optional array phase retention. Report additional needed banks rather than forcing envelopes.
4. Build complete lifetime owner DAG through staging/constants/carry/arithmetic/retention/check delivery/readout/recovery. F_d is the union of every final coordinate affected by one owner d. S/A exposed compute owners require singleton data/augmented footprints; V requires one designated block. Include shared returns and protected/unprotected sidecar boundaries. Compute exact rational ranks H_F and every two-owner union, not only known-mask invertibility. Declare shared row-wide control/init healthy assumptions.
5. Readiness card SOURCE-BACKED/MODEL/OPEN/UNAVAILABLE: primitive semantics, compute/scratch rows, native command mapping, movement/packing, return/sidecar independence and protection. Actual AP/AAP or other commands/counts only with a documented mapping; otherwise native latency/energy/area UNKNOWN. Clean schedule/rank failure stops later stages. Native OPEN can coexist with a valid declared model but cannot pass as hardware containment.

Eight deterministic primary fixtures: F0 W0,x=(1,1); F1 all W1,x=(1,1); F2 W_ik=-128 for even(i+k),127 otherwise,x=(-8,7); F3 W1=(1,0),others0,x=(1,0); F4 W2=(1,1),others0,x=(1,1); F5 W1=W3=(1,0),others0,x=(1,1); F6 all W=-128,x=(-8,-8); F7 W_ik=((71*i+13*k) mod256)-128,x=(0,0). Encode each candidate separately;24 clean candidate/fixture episodes. Seeds N/A; serialize fixtures/hashes.

#### Stage1 — separately approved witnesses, compute hypotheses and diagnosis

Source storage pristine, raw audits clean. Actual primitive/term updates, not final-y/s substitution. Distinct declared proxy modes, not native catalogue adoption.

- Persistent compute proxy: one physical-model accumulator resource forces bit0 low after RESET and EVERY term update, across all its uses, including resets/retries. F3 with shared P then Q gives v=(1,0,0,0;0,0),s=(1,1); unqualified exact T0 SEC deletes healthy y1 and returns wrong valid all-zero. Shared y1/P/Q gives wrong all-zero/s0 even before decoding. One reused resource, not three faults. P/Q-only raw data are correct, so T>=1 need not cause current data SDC there; all-shared case is blind for nonnegative T. These are rejected mappings, not refutations of singleton containment.
- Apply the SAME persistent proxy to every supported S owner, A data owner and V complete two-component owner, separately on F0..F7: G4 owners6/4/4,112 planned owner/fixture episodes before masking. Require exact correction for manifested supported one-owner errors, not blanket DUE; no wrong publication/source writes.
- One-time primitive controls: per candidate/fixture and class MAJ/NOT/COPY, requested bit {0,B-1,A-1},fixed direction {0,1}, choose FIRST operation whose declared destination at that position exists and differs from direction; else N/A. Upper bound3 candidates*8fixtures*3classes*3positions*2directions=432 slots. Apply normal destructive semantics then override exactly the named destination bit at that single operation; no recurring corruption. Record all collateral normal writes and resulting footprint.
- V positive: G4 W1=W2=(1,0),others0,x=(1,0), sole bad P-pair resource; recover checks without deleting data. Negative: W2=0 and sole resource straddling P0/Q0 aliases healthy u1. G8 additional witness u2=u4=(1,0),others0,x=(1,0), one resource straddles their first components; sP=(-2,0),sQ=(-6,0) aliases u3=(2,0). Cross-block mappings are ineligible, not arbitrary-two-symbol promises.
- Stale scalar erasure: SAME physical proxy under old map {y1,y3},F5 gives received y0,P2,Q4,s=(-2,-4); under current map {y2},F4 gives the SAME observation. Stale mask fabricates (1,0,1,0;2,4), wrong valid; current mask restores (0,2,0,0;2,4). Ordinary remap, no address fault/second bad owner/dirty source. Known-current mask is conditional evidence, not first diagnosis.

**First-diagnosis comparator:** fresh independent replay of the WHOLE augmented tuple on a declared healthy protected route from freshly verified sources, same numerical profile. Compare received/replayed coordinates; map disagreements through CURRENT versioned owner graph. Diagnose only if all disagreements identify exactly one allowed complete owner with certified replay/retention independence; none means no new diagnosis, multiple/inconsistent/version-invalid means DUE. Remember physical owner+map version+validity window; on ordinary remap invalidate/rederive its support. Runtime never sees injected IDs/gold. Charge G+r recomputations, delivery, independent route/protection and retained tuple. If no route exists, native first diagnosis stays OPEN. Source-cell cases must not become compute-owner diagnoses. Remembered location alone cannot justify deleting checks.

Optional comparator ONLY: MAJ complementarity truth table (eight healthy duality cases,16 constant0/1 detection cases,eight output-inversion cases that still pass). No C campaign, arbitrary-fault guarantee or ordinary (~W,~x) GEMV shortcut.

#### Stage2 — separately approved raw single-cell repair/recurrence

Only after Stage0/1 supported gates pass. Target original encoded source-image bits, not scratch/ACC/retained outputs. All physical bits at G4/K2: S192 (2*6*16); A128 (eight W8 + four R16 values); V256 (2*8*16). Report matched semantic sites separately from representation-extra bits. Different exposed populations are not pooled.

For every target/fixture evaluate fixed {clear0,set1}, chosen once; setting equal bit is inactive. One onset after encoding, persists across reads until genuine restoring write. Four capture-relative cuts: C0 before PRE; C1 after full PRE before FIRST numerical target capture; C2 after LAST numerical target capture before POST; C3 after POST's target capture before publication. All candidates consume R numerically, including sidecar/prefetch/V phases; track actual capture versions. PRE values are not reused numerically. No XOR/redraw on read. C3 may mean correct current historical output with latent storage dirt. Cuts match causal events, not physical-rate samples.

Independent FULL raw W/R PRE, POST and FINAL after any repair. Original protected fingerprints use fixed k-major, coordinate-major, bit0-first serialization: S W1..WG,P,Q each B; A W1..WG each8 then P16,Q16 at G4; V W1..WG,P0,P1,Q0,Q1 each16. Label=1+bit offset,m=ceil(log2(Nbits+1)); store original XOR parity p and XOR of labels of set bits h BEFORE exposure. Current-original d0/s0 is CLEAN only with full coverage and sole-bit assumptions; d1,1<=s<=Nbits locates an original bit; otherwise DUE/no write. References/checker/association protected and costed. Hidden pristine values never supply runtime authority. This is a model baseline, not native binary-check superiority.

Only qualified positive RAW evidence permits one restoring source-word read/modify/write preserving every neighbor bit, then fresh readback/neighbor/full raw verification. Numerical syndrome/owner diagnosis alone grants ZERO storage writes. At most ONE restoring write and ONE patch round per epoch INCLUDING PRE repair. Invalidate all old dependent operands/results/diagnoses; freshly capture and recompute affected E results/checks, REPLACING values. W repair invalidates dependent y; R repair invalidates dependent z/component, unlike earlier D2 which did not consume R. FULL FINAL after fresh work drains. Uncertain authority/coverage/freshness, observed recurrence or spent budget ->DUE. Reset is not repair; never rebuild R from dirty W.

Primary maximum=8fixtures*2directions*4cuts*(192+128+256)=36,864 initiating source slots before inactive/N/A/stop.24 clean episodes separate. Stage1 witnesses/paired methods/actual operations are separate counts, no iid confidence interval/rate claim. Seeds N/A; preserve exact missing list on limits.

Conditional recurrence subset: F3/F6; targets W1,k0 bits0/sign, each check k0 highest physical bit (4 targets S,4 A,6 V); onset C1,both directions. Only after actual correct rewrite renew SAME cell/polarity at R0 before readback or R1 after readback/recheck before fresh repair operands. Max2fixtures*2directions*2cuts*(4+4+6)=112 conditional slots before inactive/unreachable. No restoring write ->N/A. Stable one-shot vs renewed retention exposure separated; never model permanently stuck storage or reset budget to permit a second write.

#### Metrics and quantitative decision criteria

Retain candidate/G/K/fixture/source format/label/role/bit, mode/persistence/owner/map-version, actual onset/operand versions, active/inactive/masked/N/A/partial, executed operations, full footprint/ranks, observed s/decoded support, first-diagnosis evidence vs evaluation labels, current/stale erasure, full pre/post/repair tuple, audits/write authority/budget, CE vs accepted-clean/retry/DUE, SDC/wrong publication/miscorrection/misrepair/unauthorized writes, readback/neighbor correctness and final latent storage.

Full cost: actual rows/live ranges/q, row width/packing/idle columns/padding, useful source bits versus physical allocated rows, host/V phase retention, reference/checker/x/map protection; all copies/init/restores/Boolean nodes, only documented native commands, sidecar MAC/conversion/delivery/synchronization; PRE/POST/FINAL/replay/patch/read/write/readback; actual CPU runtime/RAM/artifact size. UNKNOWN native latency/energy/area stays UNKNOWN. Equal workload/publication obligations; no free protected sidecar, row shuffling, native OD-ECC redundancy reuse or LinkECC-as-array budget.

G7 analytical example at G256/K2: S1548 useful source bytes,258 owners,165+q rows; A522 compact bytes,256 PuM owners,69+q PuM rows PLUS sidecar/protection; V1560 bytes,130 owners,213+q rows PLUS phase retention. W8 alone512B. These are constructed source envelopes, not physical occupied-byte lower bounds. G32 V B16 vs S B24 is a possible width break; do not extrapolate one group's result.

Require ZERO supported wrong publication/misrepair/unauthorized or compute-only source writes. Healthy destructive schedule must preserve live inputs/equal BigInt; all declared supported owner/rank/decoder claims must hold, and manifested supported one-owner error correct exactly. Mandatory negative witnesses must reproduce the declared unsafe aliases, or stop/reconcile model discrepancy. Native missing containment is OPEN, never passed hardware evidence.

Decision-changing outcomes:
- A advances only with actual protected independent sidecar and full allocation/transport savings; shared exposed P/Q failure rejects its broad interpretation.
- S remains the transparent containment/algebra reference if whole-lifetime singleton graph is feasible; copies/returns merging coordinates make r2 SEC ineligible until protection/remap or conservative rejection.
- V advances only if pair graph is implementable and fewer owners/packing offsets four checks/two phases/deeper source/retention. Within-family ambiguity rejects it; cross-block witness only validates its boundary.
- Erasure recovery requires independent CURRENT diagnosis and its cost; stale masks/injected IDs do not count. No outcome selects native G/T, expands confirmed faults, measures native rates or validates FP8/quality.

#### Required output path and artifacts

Run directory: 30_experiments/2026-10-22_pum_owner_cost/runs/EXP-20261022-01_destructive_schedule/<unique-run-id>/

Require README.md (actual main execution commit, approved stages, exact commands/environment/compiler/source/binary/dirty/untracked hashes, resources/runtime, completed/missing counts); config.json, fixture/serialization hashes, input_blobs.json; native_readiness.md; row_allocation_liveness.csv; destructive_program.jsonl; copy_init_restore_ledger.csv; complete_owner_dependency_graph.json; exact_rank_and_decoder_receipts.json; clean_and_fault_results.csv/metrics.json; operation_and_capture_trace.jsonl; diagnosis_map_versions.jsonl; raw_repair_recurrence_trace.jsonl; mandatory_negative_witnesses.json; all_G_cost.csv/full_cost_unknowns.md; independent_validator_receipts.json; analysis.md and figure scripts. Preserve failed/partial results, compact normal traces, externalize oversized artifacts with checksummed references. Future paths are requirements, not results.


---

### EXP-20261023-01 — Complete-lane versus shifted-check publication and replay gate

- **Status:** PROPOSED
- **Priority:** HIGH — approve/revise the Stage0 feasibility receipt first; no automatic pilot.
- **Proposed by:** 2026-10-23 04 Synthesis / Experiment Planner.
- **Decision question:** Which full-GEMV mapping can actually preserve its single-permanent-lane protection contract through operand preparation, wide checks, retention, replay and final publication, and which retains a full-cost advantage?
- **Why now:** October22 D20 prioritizes ONE fixed physical MAC lane across all PUs and every output/K/check/recovery visit. October23 proves shifted partial correction conditionally, reaches faulty-merge and local-tolerance escapes, and offers r1 alarm-directed replay and complete-output ownership. Their unresolved interfaces, not another ideal decoder sweep, now determine the decision.
- **Executor:** user's VS Code Codex on Linux after explicit daytime approval of named stage(s). No experiment was executed by this nightly synthesis.
- **Estimated resource/runtime:** implementation/build time UNKNOWN. Stage0 static receipt/validator target <=120s CPU execution, one worker, <=512MiB aggregate RAM, <=10MiB compact output. Separately approved Stage1 bounded model target <=600s execution including independent validation, one worker, <=1GiB RAM, <=50MiB compact artifacts. These are stop limits, not measured runtimes. Stop on supported failure/bound, record exact completed/missing matrix; no automatic scaling. No Monte Carlo, native simulator/device/server benchmark, GPU/FP8/T/quality calibration, RTL/synthesis or deployment.
- **Dependencies:** CURRENT v0.8; October22 global-lane and intermediate-stage handoffs; all October23 reports; explicit operation/capture/owner interpreter and independent BigInt validator, neither presumed implemented. Source-authority, x/config/mapping, retained state, verifier and post-verification transfer boundaries must be declared/protected/costed. Native packing, wider arithmetic/limb reconstruction, replay selection and retained-partial interfaces remain OPEN. Older EXP19/21/22 supply specifications, not execution approval or completed dependencies.
- **Related:** [summary](../10_workspace/nightly/2026-10-23_04_summary_complete_lane_and_replay_gate.md), [Explore](../10_workspace/nightly/2026-10-23_01_explore_lane_shifted_partial_checks.md), [Stress](../10_workspace/nightly/2026-10-23_02_stress_partial_merge_and_tolerance.md), [Alternatives](../10_workspace/nightly/2026-10-23_03_alternatives_alarm_replay_and_complete_outputs.md), [global lane handoff](../10_workspace/active/2026-10-22_single_lane_gemv_reuse.md), [intermediate handoff](../10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md).
- **Scope:** one permanent physical MAC lane among all P=N/2 PUs, same owner/mode over the full GEMV including checks/resets/recovery; whole-PU failure is excluded from this primary target. Exact modes below are MODEL proxies, not an adopted native gate catalogue. Separate raw W/R sole-cell controls; never combine cell+MAC. No faulty shared x/selector/control, burst/multicell, permanent stuck storage or RowHammer target. FP8/checksum correction/retry and one preselected metadata T remain; empirical FP/T/quality is user-DEFERRED.

#### Exact shared parameters and candidate schedules

N16,P8,A16 physical SIMD lanes per PU,128 candidate physical owners d=(p,b),p0..7,b0..15. E1 input vector. Main bounded model M130,K32 so tails and repeated output reuse are unavoidable. Main exact signed W8/X8; full-precision coefficients independently encoded BEFORE exposure from the correct original for EACH grouping. Never re-encode dirty W or reuse a G8 reference as a G126 reference. i is group-local1..G_actual; k/global row indices below are zero-based unless stated.

Three candidate configurations:
- **O2, complete output:** G126,r2, C rows1/i, 2 groups (126+4 data rows); each of G+2 augmented values has one complete physical owner for ALL K terms. Coordinate slot j0..125 is data owner(p=floor(j/16),b=j mod16), P slot126=(7,14),Q slot127=(7,15). Tail keeps P/Q slots126/127, masks unused data slots and charges all physical padding. P signed16,Q signed24 physical sources. No horizontal partial merge. Spills/limbs/last transfer must keep complete ownership.
- **S2, shifted r2 reference:** G8,r2,17 groups (16 full+2-data tail). Data i has owner(i-1,a) for semantic residue a=k mod16. P/Q owners(g mod8,pi(a)) and ((g+1) mod8,pi(a)),pi(a)=(a+1) mod16. P/Q physical sources signed16. BOTH original R and matching x must be packed together under pi; restore semantic association on returns. Correct every complete plane BEFORE healthy/protected wide combination.
- **S1, shifted r1 alarm/replay:** G8,r1 sum check; same data owners, check owner(g mod8,pi(a)). P physical source signed16. s[a]=sum U[:,a]-Q[a]. Exact nonzero s[a] implies bad SIMD index b in {a,a+1}, independent of PU, ONLY after the complete source/owner premise qualifies. Recompute ALL actual G data partials of that plane with fresh original sources on c=(a+2) mod16 across the PUs; replace old data, never r1-guess a row. Main replay implements one full-vector rotated data pass per alarmed group/chunk, packing BOTH W and x by rho(a)=a+2; select only certified alarmed planes and discard other returned lanes. Retire the OLD check for replayed planes; do not demand zero H against a possibly bad check. A temporary verifier sum from proved-healthy replay adds no independent authority. Charge full issued SIMD work, not just selected useful values.

S2/S1 use three disjoint K partitions: B1=[0,32); B2=[0,16),[16,32); B3=[0,7),[7,19),[19,32). Residue is GLOBAL k mod16 at nonaligned boundaries. Explicitly reset/execute every active coordinate's declared residue block, including empty/zero-product cases; retain reset-induced errors. Unused output-tail slots are not code coordinates but their actual issued lanes/padding are charged. Data partials survive check-phase resets before correction/selection. No cumulative prefixes summed as disjoint contributions.

Primary modeled accumulator is signed64 two's complement, reset0 and wrap modulo2^64 after each actual MAC update; all clean/corrupted-source mathematical bounds are separately checked. This explicitly labeled arithmetic proxy is NOT a claim of native INT64 or FP hardware. Independent verifier, syndrome/correction and final aggregate use arbitrary-precision integers, not overflowing64 or floating-point ratios. Source W8/X8, check16/24 formats are decoded from ALL physical bits before widening. Core model computes each whole coefficient dot on its assigned owner; native limb implementation requires its own complete DAG receipt below. Native FP8/FP16/one-T conversion is not implemented by this job.

#### Stage0 — construction, native readiness and full cost

Produce the smallest concrete receipt for O2's complete-output path, S2's joint R/x shift/retention/combine, and S1's alarm-to-safe-index route. Each node identifies source format/address/capture/version, operands, physical arithmetic owner, semantic group/chunk/residue/coordinate, destination and retention lifetime. Trace every reset, load/staging ADD/broadcast, product/accumulator update, spill/reload, wide limb/carry/reconstruction, returned value, checker use and final transfer. Shared staging must not spread a bad lane's value into supposedly healthy owners.

Annotate native steps SOURCE-BACKED/MODEL/OPEN/UNAVAILABLE. A layout/command/width/healthy boundary unsupported by sources is not an invented instruction or a passed hardware test. Check the source's lockstep, broadcast, no-widening/compare/reduction constraints explicitly. Either show documented legal limb/native sequencing and complete owners or mark native widening OPEN/UNAVAILABLE while keeping the exact model separate. No device/simulator execution fills the gap.

Compute complete lifetime physical-domain footprints and exact rational H restricted ranks, including two competing owner histories. O2 needs <=1 augmented coordinate per group; S2 needs <=1 per semantic plane, all limbs included. S1 needs <=1 per plane plus actual alarm index set {a,a+1} containing the sole bad index and replay c outside it through EVERY affected route step. A last-MAC lane label alone is insufficient. Retained tuples/checker/final combine are healthy/protected boundaries to justify/cost; if in-PIM faultable combine is required, STOP that candidate at OPEN pending a separately complete coded merge proof, not an unqualified final SEC patch.

Source gate is identical across candidates: independent original-bit information, full raw PRE and POST after ALL relevant source consumers including replay have drained, FULL FINAL after any repair, no scan removal. S1 adds a full current raw source audit when an alarm would authorize replay. The alarm/warrant and all numerical results stay provisional until later source gates pass; any observed raw error invalidates the MAC-routing inference. Alternate repacked resident source images need original-reference coverage of their actual bits/captures OR an explicitly protected preparation/retention boundary with cost. Auditing only original W does not certify a new dirty copy.

Native receipt includes actual memory/register allocation, burst/address/packing, x image lifetimes and reloads, check-phase input rotation, full-vector replay versus ideal selected-lane operations, actual valid-return masks, tail padding, and independence/final publication. No timing/energy/area claim from Boolean/scalar counts or assumed overlapping PUs. Stop model pilot on healthy-operation, supported-rank or missing essential model-contract failure; native OPEN does not invalidate a correctly labeled model but blocks native benefit claims.

Analytical cost grid, no large execution: M={64,256,1024,4096,16384}, K={1024,4096,16384}; G={4,8,16,32,64,128,256} plus G6/30/126 endpoints. Preserve LP6 complete-output D32 G<=30 reference, conventional HBM final/partial D8 G<=6, shifted S1/S2 G<=8, O2 D128 G<=126, all conditional. Larger G ineligible under r2/r1 construction unless explicit additional information/equations are supplied. Distinguish r_per-group from r_total and R coefficient count r_total*K; K does not multiply final support when owner is unchanged.

#### Stage1 — separately approved bounded deterministic model

All128 fixed physical lanes, eight modes: product0, product sign inversion, accumulator bits{0,31,63} forced0/1. Product modes affect every selected-lane multiplication; bit modes affect RESET and EVERY MAC update, including zero products and replay. Fault location/mode fixed across all groups/chunks/data/checks/resets/recovery; no redraw, healing or second fault. Outputs/syndromes are never directly overwritten. Mode models of other shared hardware remain OPEN, not silently covered by a MAC proxy.

Three deterministic fixtures, h=global data row0..129,k0..31:
Z: W0,x0;
D: W[h,k]=((17*h+13*k+3*h*k) mod256)-128, x[k]=((5*k+3) mod17)-8;
S: W[h,k]=((h+k) mod5==0 ? ((h+2*k) mod7)-3 : 0), x[k]=(k mod3==1 ? 1 : 0).
Seeds N/A; serialize fixtures/grouping/layout and hashes. No iid physical-rate interpretation.

S2:128*8modes*3fixtures*3partitions=9,216 initiating model episodes.
S1:same9,216; EACH includes its actual conditional replay/retired check/extra audit and fixed defect.
O2:128*8*3=3,072 complete-output episodes, no artificial repetitions by partial partition.
Total21,504 planned candidate episodes; these are paired deterministic model comparisons, not independent physical samples. Clean controls:3fixtures*(3 S2 partitions+3 S1 partitions+1 O2)=21 episodes. Count actual groups/plane alarms/replays/selected and discarded returns separately. Full-vector replay is at most one pass per alarmed group/chunk, not one new fault trial per plane.

Runtime decoder uses received tuples and qualified current graph only. S2/O2 exact r2 rules: zero s means unchanged inside support family; P/Q axes repair that check with correct sign; otherwise exact legal integer i=s1/s0 in1..G_actual repairs data_i by subtracting s0; invalid/incomplete evidence ->DUE. Post-H recheck cannot establish the physical premise. S1 makes no exact PU diagnosis: source-qualified alarm supplies only suspect SIMD indices; no alarm means no new diagnosis. Hidden injected owner/mode/pristine numerical gold serve evaluation only.

Required tiny Stage0/1 controls, separate from21,504 primary episodes:
1. Explore product-zero reduce-before-decode witness (G8,A16,d=(0,1),x0=x1=1,W1,1=-2,W2,1=2,W2,0=-1): qualified partial correction gives(-2,1,...;-1,0); reduce-first s=(1,2) wrongly deletes healthy row2.
2. Stress all-zero sources,K16,d=(0,0),bit0-force1: partials correct; returning final y1 AND P through d yields(1,...;1,0),s=(0,1); naive final SEC produces wrong-valid(1,...;1,1). Supported healthy combine returns0.
3. Local tau1/B={1,2,4,16} control ONLY: K16B, W1,16t+1=x16t+1=1,d=(0,1),bit0-force0 gives each s=(-1,-1). Local accept unchanged produces final y1=0 vsB and residual(-B,-B). Exact T0 corrections restoreB. This is a fixed policy counterexample, not FP calibration or a new T selection.
4. S1 check-only alarms, masked defects and A2/no-safe-index; unshifted checks; R-only rotation with unrotated x; overwritten data across check reset; wide Q limb sharing a data owner; replay using an earlier faulty staging value or accepting uncertified lane returns. Declare rejected mappings and EXPECT their witness/eligibility failure; do not fold them into supported success.
5. O2 shared data1/Q-limb all-zero bit0-force1 witness gives(1;0,1),s=(1,0), wrong-valid repair after naive SEC; the complete-owner detector must reject that mapping. Check nonaligned residue and tail masks on healthy inputs first.

Storage-only routing controls: no MAC fault, G8,K32,basis W1,1=1,x1=1; clear bit0 of W1,1, RP,1 or RQ,1 AFTER clean PRE before numerical capture; fourth control W bit with all x0. Run all4 on S2/O2 (O2 uses G8 diagnostic fixture with distinct owners), S1 omits nonexistent Q control:11 candidate/control slots. Fixed clear1->0 persists until actual qualified restoring write. Numerical MAC-routing warrant must be withheld/revoked by raw evidence even if exact correction or zero-x masking hides source damage. No runtime gold locator: original serialization row-major W then P then Q, k increasing, little-endian physical bits, 1-based fixed labels; original XOR parity and XOR set-bit-labels locate under sole-bit/full-coverage assumptions. d1/valid label permits toggling that bit in the source word with neighbor preservation, one write/readback and one fresh patch round total including PRE; else DUE/no write. W repair invalidates dependent data; R repair invalidates consumed checks; freshly capture/recompute replacements and FULL FINAL. Optional recurrence fixture repeats SAME cleared bit only after genuine restoring rewrite before readback: observed recurrence ->bounded DUE, no second write. No recurrence is another independently redrawn cell or permanently stuck storage. Storage controls do not validate full cell-space coverage.

#### Metrics and success/failure criteria

Required: exact intended/published full y, complete received/corrected tuple, per-plane/final s, ranks/footprints/owner versions, error masking vs manifestation, alarms and qualified/invalidated replay warrants, true bad index versus runtime suspect set for evaluation, source/capture versions, retired checks and selected/discarded replay returns, correction/CE/retry/DUE, wrong publication/SDC/miscorrection, actual or unauthorized W/R writes/readback/neighbor/freshness/budget, exact partial/N/A/missing counts.

Require healthy model=independent BigInt; ZERO supported wrong publication, raw misrepair, numerical-only writes or wrong source-induced MAC diagnosis. Manifested supported r2 errors must correct exactly, not blanket DUE. S1 must replace every alarmed plane using the actually certified path, with complete route/warrant evidence; missing native route may be UNAVAILABLE/DUE, not modeled into existence. Mandatory unsafe controls reproduce their aliases or stop/reconcile discrepancy. No gold-assisted recovery, replay count as physical independent trial, sampled-zero universal guarantee or physical failure-rate confidence interval.

Full equal-obligation cost: useful coefficients and issued/padded SIMD slots, RESET/update/readout/check phases; coefficient widths/limbs/carry/reconstruction; packed source bytes vs actual allocated physical granules/tails; all alternate W/x images, scratch, protected retained/candidate/check state and map metadata; copy/transpose/broadcast/phase/barrier/source-audit/read/write/readback/replay/final-return bytes; actual supported native commands ONLY, otherwise symbolic/UNKNOWN latency/area/energy. Capture alternate-image raw protection and final combine/transfer costs; no free OD-ECC/LinkECC capacity or quarantine feature.

At M=K4096: S2 has1024 R rows/8MiB packed R16,81,920 initial partial scalars; S1 512/4MiB,73,728. With full-vector data replay in every group, S1 clean18,874,368 plus16,777,216 replay lane-term slots =35,651,584,1.7 times S2's20,971,520 logical coefficient terms before further overhead. This is a deliberately declared issue model, not native timing. A duplicated W8 image costs16MiB, exceeding the4MiB R saving. O2 has66 rows with packed P16/Q24=675,840B,4,162 active final coordinates but4,224 padded128-slot outputs; widened output size and native mapping remain extra. Compare useful vs issued work separately, not favorable columns from incompatible models.

Decision changes:
- Advance O2 only if real full-K output/limb/staging/return ownership and native precision/layout/broadcast costs preserve its much smaller check/observation demand. It is conditional, not selected.
- Keep S2 as the partial-layout reference if joint R/x rotation, retention, serial limbs and protected final combine are implementable at justified total cost; otherwise reject native interpretation or revise mapping.
- Advance S1 only if actual safe-route packing/source qualification/full-vector work and protected state retain the R advantage without wrong alarms/returns. Persistent faults are not rare independent retries.
- If faultable final in-PIM reduction is mandatory, require a separate complete coordinate-owned coded merge proof after EXACT qualified partial correction. Its additional transfer/width/verification ledger is a gated extension, not an automatically launched fourth candidate. Tolerance-passed codewords are not exact checkpoints.
- No result selects physical code/G/T, expands fault scope, establishes exact FP8/FP16 correction/quality or grants native speed/area claims. Existing proposals/statuses stay unchanged.

#### Required output path

30_experiments/2026-10-23_complete_lane_replay/runs/EXP-20261023-01_publication_gate/<unique-run-id>/

Require README.md with approved stages, actual main execution commit, exact commands/compiler/environment/source/binary/dirty/untracked hashes, runtime/resources/completed/missing counts; config.json and fixture/layout hashes; input_blobs.json; native_feasibility_receipt.md; full_operation_capture_owner_graph.json; limb_reconstruction_and_retention.csv; exact_rank_receipts.json; alarm_suspect_route_and_source_warrants.jsonl; selected_discarded_returns.jsonl; corrected_and_published_results.csv/metrics.json; raw_source_repair_trace.jsonl; required_negative_witnesses.json; all_G_M_K_cost.csv plus issued_vs_useful_and_unknowns.md; independent_validator_receipts.json; analysis.md and reproducible figure scripts. Preserve failures/partials; compact normal traces and externalize oversized data with checksummed references. These are future required artifacts, not completed results.


---

### EXP-20261024-01 — r3 coefficient-width, checked-verifier and complete-owner gate

- **Status:** PROPOSED
- **Priority:** HIGH — Stage0 receipt first; Stage1 requires separate daytime approval.

- **2026-10-26 synthesis checkpoint — PARTIAL input coverage:** 2026-10-26 Explore remains absent at reconciled main head36548501684e722d6a512bfac1e92608b67aeeb1. Both current-night Stress and Alternatives reports were read in full. The newly available [PARTIAL Stress report](../10_workspace/nightly/2026-10-26_02_stress_missing_explore_checker_boundary.md) was read in full: its five exact shared-checker controls corroborate the existing outside-q_g<=1 miscorrection/zero-syndrome negative gate, not an inside-premise code failure. The [Alternatives report](../10_workspace/nightly/2026-10-26_03_alternatives_erasure_placement_and_interleaving.md) motivates conditional EXP-20261026-01/02 below; no complete staged comparison is possible without Explore. See [partial summary](../10_workspace/nightly/2026-10-26_04_summary_missing_predecessors_r3_gate.md). This item stays PROPOSED/HIGH; retain Stage0-first review and separate Stage1 approval. No current-night self-review completion, new campaign result, job launch is implied. New EXP-20261026-01/02 are separately PROPOSED, not approvals of this item.
- **Stage0 verifier-route clarification, 2026-10-26 — analytically checked; implementation still PROPOSED:** for the EXISTING G29/G32 P/M/C profiles with every received augmented word decoded as signed64, define B=2^63 and B_s,a=(sum_i |C_ai|+1)*B. Using first nonzero pivot p of each augmented h_j, bound each constant-times-syndrome direction/projection test by |h_jp|*B_s,k+|h_jk|*B_s,p; bound the corrected candidate by B+B_s,p/|h_jp|. Across these six profiles the conservative required signed widths are at most78 for syndromes/corrected candidates and80 for generic cross-products. Checked signed128 therefore has range for THIS operation route, provided operands widen BEFORE multiply/add/subtract and all checks really use that route. This is not a proof of native128 support, code rank, diagnosis, ownership, nonfinite handling or an arbitrary new G/profile. Tail subsets cannot increase the full-group L1 bounds. A conservative full post-correction H recheck using the updated <=2^77 word envelope needs at most92 signed bits across these profiles, still within128; preserve checked casts for that pass too.
- **Do not replace that route with a syndrome-quadratic identity in checked128 without a new bound:** for M's identity s0*s2=2*s1²+s0*s1+s0², conservative expression bounds need145/146 signed bits at G29/G32. Even the supported G32 one-error value delta=-2^63 at t16 gives positive s0*s2=529*2^126, requiring137 signed bits. Use the specified constant-times-syndrome tests, or explicitly widen/check an alternative. Add verifier_range_receipt.json to Stage0 receipts, documenting L1 sums, input envelope, every actual intermediate, widening-before-operation and overflow rejection; unimplemented/native paths remain OPEN. These six small range calculations are not an operation/fault campaign or FP/T validation.
- **Proposed by:** 2026-10-24 04 Synthesis / Experiment Planner.
- **Decision question:** Does the conic profile's lower peak exact R width retain SECDED/erasure+DED with faultable checks in an implementable complete-owner path, and does it beat positive/modified-centered profiles after packing, weighted verification, limbs and publication costs?
- **Why now:** D23/D24 select r3 and 13–17+ bit study, superseding older r2 rankings. Tonight establishes a G29 16/16/17 comparison and reaches wrapping/shared-checker escapes. The next information is a declared representation and whole-codeword owner/format receipt, not another ideal r2 simulation.
- **Executor:** user's VS Code Codex on Linux after explicit approval of named stages; unexecuted tonight.
- **Estimated resources/runtime:** build/implementation UNKNOWN. Stage0 static graph/range/decoder validation target <=120s CPU, one worker, <=512MiB aggregate RAM, <=10MiB compact output. Separately approved Stage1 target <=600s including independent validation, one worker, <=1GiB RAM, <=50MiB output. Stop at failure/cap with actual partials/missing cases; no scaling. Limits are not measured runtime estimates.
- **Dependencies:** context v0.12, current r3 objectives, October24 reports; explicit source-format/operation/limb/owner interpreter and independent arbitrary-precision validator, not assumed available. Protected x/config/reference, ordinary control, retained tuple, verifier and final release are explicit boundaries. Native packing/limbs/OR access, diagnosis and hardware additions OPEN. Prior EXP22/23 are specifications, not executed dependencies or authority to launch them.
- **Related:** [synthesis](../10_workspace/nightly/2026-10-24_04_summary_r3_conic_and_migration_gate.md), [Explore](../10_workspace/nightly/2026-10-24_01_explore_r3_faultable_checks_precision.md), [Stress](../10_workspace/nightly/2026-10-24_02_stress_r3_wrapping_and_checker_reuse.md), [Alternatives](../10_workspace/nightly/2026-10-24_03_alternatives_conic_width_and_migration_codes.md), [D23/D24 handoff](../10_workspace/active/2026-10-23_checksum_precision_partial_verification.md).
- **Scope:** one permanent physical MAC lane among all participating PUs, fixed across full GEMV/data/check/limb/reset/recovery visits; whole-PU failure not primary. Operation proxies are MODEL modes, not a native gate catalogue. Raw W/R sole-cell controls and logical multi-symbol policy tests remain separate. No compound cell+MAC, faulty shared x/selector/control, burst/RowHammer expansion. No native simulator/device/server benchmark, Monte Carlo, RTL/synthesis, GPU or deferred FP/T/quality execution. Initial FP8/checksum correction/retry and ONE preselected metadata T remain; exact T0 here is a reference, not a replacement policy.

#### Fixed codes, formats and layouts

r3, H=[C|-I3], s=C*y_hat-z_hat. Encode R=CW from healthy ORIGINAL W for each profile/group before exposure; no re-encoding dirty W or decoder-only reuse across codes.
- P: h_i=(1,i,i²),i1..G_actual.
- M: h(t)=(1,t,2t²+t+1); sorted t=-m..-1,1..m for G=2m; for odd G add -(m+1).
- C: h(u,v)=(u(u-v),v(u-v),uv). G29 uses coprime positive u,v<=7,u!=v, excluding exactly(1,7),(7,1),(2,7),(7,2),(3,7). G32 excludes only(6,7),(7,6). Sort explicit profiles lexicographically(u,v) for the output map. For tails use the FIRST G_actual columns of the parent full-group profile, retaining the parent storage allocation; do not silently reassign tail locators or widths. For other analytical G use the smallest B supplying G coprime pairs, order by sum|h| then(u+v,u,v), take G and serialize exact mapping.

At G29, P/M/C exact signed-W8 minimum widths are13/17/22,13/16/21,16/16/17. At G32 they are13/18/22,13/17/21,17/17/17. Check endpoints per actual profile, not by copying these numbers to arbitrary tensors or formats.

Sweep common b_R={13,14,15,16,17,18,21,22,24,32}, plus each named mixed minimum profile. A full-W8 exact profile that cannot encode all endpoints is INELIGIBLE, not silently truncated/saturated. Quantization/FP evaluation is deferred. Analytical G={4,8,16,29,30,32,64,128,256}, M={64,4096,16384}, K={2,4096}; ranges/ledgers only, no large execution.

Report three storage interfaces separately: tight bit-packed b bits; independent byte widths8ceil(b/8); and16/32-bit coefficient words. Main operational model uses BYTE-sign-extended coefficient words: ALL physical16/24/32 source bits, including clean sign-extension bits, are numeric targets decoded at that physical width before widening. Masked padding would be a different explicitly specified interface with its own audit. Do not use logical17-bit bounds for an exposed24/32-bit numeric word.

Main M65,K4,W8/X8,E1, three mappings:
R29: G29 on existing32 owners, data slots0..28, check slots29..31; groups29+29+7.
A32: G32 on35 owners, data0..31, check32..34; groups32+32+1; added hardware only a proposal.
Pool32: G32 on40 owners, data0..31, check a on32+((3*g+a) mod8),a0..2; unused checkers are masked for that group but remain fault candidates across the full job. Three groups, same tails as A32.
Tail uses only actual data coordinates plus three checks; charge unused slots/padding. One owner performs all K terms and any limbs of its assigned augmented coordinate. Distinct complete producer sets, not instantaneous issue slots, determine q_g.

Three deterministic fixtures, h=global row0..64,k0..3:
Z W=0,x=(1,1,1,1);
D W[h,k]=((71*h+13*k+3*h*k) mod256)-128,x=(1,-2,3,-4);
X W=-128 for even(h+k),127 otherwise,x=(-128,127,-128,127).
Seeds N/A; fixture/group/profile/serialized-source hashes required.

#### Stage0 — representation, decoder policy and ownership before pilot

Prove/check all augmented triples for selected profiles (including check axes), every exact coefficient endpoint and healthy partial/check range. Explicitly reject naive centered(1,t,t²) with opposite locators. Conic algebra does not prove modular/FP/ordinary wrapping safety.

Runtime reference uses signed64 two's-complement MAC state, explicit wrap after each MAC update; clean/full-source bounds must be checked. This is a MODEL, not native INT64. Independent BigInt arithmetic evaluates intended outputs and decodes without injected IDs/gold authority. Specify a checked signed128 verifier candidate for weighted sums, projections and generic column-direction products; derive its complete input/prefix/intermediate bounds from signed64 received words and actual C. If any required bound exceeds128, widen explicitly or reject; never wrap. Use nonunit pivot exact divisibility and all-three-equation checks, not lossy locator division. Avoid assuming clean MAC bounds cover faulted syndromes.

Before diagnosis: full s=(0,0,0) means unchanged only within supported family; for nonzero s find unique augmented j/nonzero delta with s=h_j*delta, subtract at j and fully recheck; else DUE. Correct1 and reject2, not universal3-error rejection. After GIVEN independently trustworthy f: fill ONLY if s is exactly in span(h_f), else reject; do not run projected SEC. Check-coordinate erasures are included. For conic use a nonzero pivot p and all constraints h_f[p]*s[k]-h_f[k]*s[p]=0, with exact divisible amplitude. Logical known-f tests do not implement or certify physical first diagnosis.

Conditional policy matrix: G8 for EACH code family, every f among11 augmented coordinates, erased amplitude{-2,0,2}; zero outside errors, every single outside site with±1, every outside pair with each±1. 6,633 logical checks/profile,19,899 total. f is GIVEN mathematical input here, never an executed diagnosis inferred from fault injection. Keep this denominator separate from physical-owner episodes. Primary operation pilot stays prediagnosis until a separately supplied independent catalogue/coverage/current-map certificate exists; absent that, native diagnosis stays OPEN.

Emit actual source/capture/operation/limb/carry/reconstruction/reset/OR/return/retention/check/final-publication graph. For each sole physical lane compute all data+check coordinates it may corrupt per group, across every visit. Require q_g<=1 for primary correction; an e1 certificate must map to exactly one current coordinate, including checksum or no-visit case. Native reference attachment, 29+3/added32+3/pool triads, bank/register access, general Cy constants and bit-serial sign/copy/scratch costs must be SOURCE-BACKED/MODEL/OPEN/UNAVAILABLE. No native word size/command/cycle is invented.

Mandatory negative gates:
- Stress w16/w32 sign-bit-force1 resource reused for t=-4/-2 in M,G8,K2,zero sources: exact s=(-2^w,3*2^w,-18*2^w), wrapping all0. Safe verifier rejects; unsafe port's lost trigger is recorded.
- Same conic control h(1,2)+h(1,4)=(-4,-14,6): rational full-spark does not prevent ring alias.
- One product-zero checker executes all three logical rows, basis data at t=-4: three bad checks alias healthy data; including data on the same owner makes wrong all-zero/s0. Reject this primary map, not claim r3 failed inside q1.
- Pure-erasure versus projected SEC negative from Stress: M,G8,f=z2,outside+1 at t=-3/-1, s=(2,-4,18); pure fill rejects, projected SEC plus z2 fill creates wrong-valid tuple.
- Stale f with <=2 actual errors outside f must reject, not be advertised as an automatic silent-corruption witness; unsupported outside-support overflow remains separate.
- Fixed bit-encoding/predicate test only: FP32 bytes0x3fa00000->0x7fa00000, any(abs(s)>T) may not trigger. Explicit invalid/overflow states must not be published. No FP MAC/calibration/T selection or new runtime threshold is run.

Native OPEN may coexist with a valid labeled arithmetic model but blocks native benefit claims. Healthy-model, required rank/representability or supported-verifier failure stops progression. Do not run the bounded pilot merely because a PDF exposes a register.

#### Stage1 — separately approved actual-operation model

Every fixed owner in each mapping, six persistent modes: product0, product sign inversion, accumulator bit0 forced0/1, accumulator bit63 forced0/1. Force the SAME bit after RESET and EVERY scalar MAC update (including zero products), hold owner/mode over ALL65 outputs, all checks, groups and any recovery. No redraw/healing on reset, no direct final-output/syndrome injection. Runtime correction occurs in independent protected buffer; no source write is authorized by a numerical alarm.

Three codes*three fixtures*six modes*(32+35+40 owners)=5,778 initiating candidate episodes, each whole GEMV. Clean controls3codes*3fixtures*3maps=27. Masked/no-visit episodes are not diagnoses or dropped trials. All source/MAC, paired-profile and logical-policy counts remain separate, with exact partial/N/A/missing list on cap.

Require exact healthy equality; manifested supported q1 error correctly repaired, ZERO supported wrong publication/miscorrection/raw misrepair or numerical-only W/R writes. DUE is allowed for unimplemented/invalid native interfaces, not as a blanket substitute for supported exact correction.

Separate source-only authority controls: per code,G29,K2,basis W0,0=1,x=(1,0), no MAC fault. Change one W bit0 or one of the THREE encoded R coefficients' bit0 after clean PRE/before numerical capture; fixed direction is chosen to toggle the original bit once, then persists until genuine repair. Fifth control W damage with x0 is latent. Fifteen source-control episodes, not full cell-space coverage. Full independent raw PRE/POST and FULL post-repair FINAL; numerical correction does not restore storage. Runtime locator must use declared protected original-bit information, not gold: fixed row-major source words then R rows, k increasing, little-endian bits, original XOR parity/index of1-based set-bit labels under sole-bit/full-coverage assumptions. Qualified valid single-bit evidence allows one neighbor-preserving restoring word write/readback and one fresh replacement patch, INCLUDING PRE budget. R repair invalidates consumed checks; old operands/results/diagnoses are invalidated. Same-cell/polarity recurrence only after a genuine correct rewrite, optional before readback, must terminate within spent budget/DUE, never a second write or XOR-on-read.

#### Metrics, decisions and outputs

Record source formats/physical widths, candidate/G/K/map/fixture/owner/mode, complete q_g and actual manifested coordinates, every product/reset/update/limb/capture/version, received/corrected full tuple/s/projections/divisibility/overflow, given-f versus independently qualified diagnosis, correction/rejection/wrong accept/miscorrection, source repair/readback/neighbor/freshness/budget, group AND whole-event outcome. MAC-only accepted output can be correct while hardware remains defective.

Full cost: useful R bits vs actual packed/allocated words and idle slots; common-path bit planes versus mixed widths; loss of all-ones Cy row, signed constant shift/add or general multiplication work, generic decoder pivot/division; MAC passes/limbs/carry/scratch/copied/retained/checkpoint state, raw audits/protected metadata/x, OR/movement/reconstruction/command/barrier/recovery and final transfer. Native timing/area/energy UNKNOWN unless supported, lane-count ratio is not die area, no free OD-ECC/LinkECC capacity.

At M=K4096,G29 C vs M: peak17 vs21 bits, ideal R3,562,496 vs3,635,200B; independent byte BOTH4,071,424B and16/32-word BOTH4,653,056B. At G32 ideal totals tie51bits but C byte4,718,592B vs M4,194,304B; word6,291,456B vs5,242,880B. Smaller peak is not an unconditional storage winner. Advance C only when actual common-width/limb/bit-plane savings exceed new weighted verification/format costs. Retain M/P as transparent exact controls. A shared-checker qualification protocol is a separate added-observation/policy comparison, not authorized here as primary SECDED/e1+DED2.

Run path: 30_experiments/2026-10-24_r3_format_owner/runs/EXP-20261024-01_checked_profile_gate/<unique-run-id>/

Require README.md (approved stages, actual main execution commit, exact commands/compiler/environment/source/binary/dirty hashes, time/RAM/output/partials); config/fixture/profile/serialized-source hashes; input_blobs.json; rank_and_endpoint_receipts.json; native_format_owner_receipt.md; full_operation_capture_limb_graph.json; given_erasure_policy_results.csv; persistent_lane_results.csv/metrics.json; overflow_nonfinite_and_shared_checker_witnesses.json; source_repair_freshness_trace.jsonl; physical_packing_and_weighted_work.csv; independent_validator_receipts.json; analysis.md/figure scripts. Preserve failed/partial results, compact traces, externalize oversized data with checksummed references. Future artifacts, not produced results.


---

### EXP-20261024-02 — Accepted-checkpoint migration, whole-word SECDED and event coverage

- **Status:** PROPOSED
- **Priority:** MEDIUM, CONDITIONAL — first determine whether native/rounded accepted-byte preservation is required. If an exact numerical checkpoint checked after migration already supplies the same word guarantee, record redundancy and do not automatically run an extra-code pilot.
- **Proposed by:** 2026-10-24 04 Synthesis / Experiment Planner.
- **Decision question:** For the SAME frozen accepted checkpoint, does extra raw-word r3 coding improve safe migration-event recovery or permit source release enough to pay for runtime parity, packing, GF work and protected encode/commit/rollback?
- **Executor:** user's VS Code Codex on Linux after explicit daytime approval; no run tonight.
- **Resources:** build time UNKNOWN. Gate/static decoder target <=120s CPU, one worker, <=512MiB aggregate RAM, <=10MiB compact output; separately approved transfer-model matrix <=300s including validator, same worker/RAM, <=25MiB. Caps are not measured estimates; stop/preserve exact partials/missing cases. No native simulator/device/server benchmark, long Monte Carlo, FP8/T/quality or RTL work.
- **Dependencies/related:** [October24 synthesis](../10_workspace/nightly/2026-10-24_04_summary_r3_conic_and_migration_gate.md), [Alternatives §5](../10_workspace/nightly/2026-10-24_03_alternatives_conic_width_and_migration_codes.md), D24 migration objective; a specified freeze/encode/commit/transfer/publish graph, independent source/encoder/association/decoder and authoritative rollback source if used. These native interfaces are OPEN, not assumed implemented.
- **Scope:** newly proposed migration catalogue, independent of MAC and raw W/R source-cell episodes. It preserves an ALREADY accepted byte object, not correctness of that prior numerical acceptance or native FP linearity. Numerical groups keep user-selected r3; the THREE additional OUTER parity words per migration block are EXTRA redundancy/work, not free R rows or OD-ECC/link bits. No arbitrary selector/control/burst catalogue or compound fault is adopted.

#### Fixed object, code and comparators

Freeze 32 result words (e.g. G29 data+three numerical checks), exact source bytes/identity/version immutable through independently qualified encode/commit. Compare migration payload block sizes B={8,16,32} on this SAME32-word object, rather than comparing unrelated numerical groups. B8 gives4 blocks/12 outer parity words; B16 gives2/6; B32 gives1/3. Each block n=B+3; field-coordinate sets x={0,1,2}, y={3,...,B+2}; GF256 polynomial0x11d; C_raw[a,i]=inverse(x_a XOR y_i), H_raw=[C_raw|I3]. Coordinates are the B payload words followed by three parity words. Verify every augmented triple over the FIELD, not integer arithmetic.

w={4,8} uniform bytes/word, little-endian declared. Main finite fixtures:
I (exact integer checkpoint): G29 numerical conic profile, K2, W[i,k]=((13*i+7*k) mod17)-8, x=(1,-2); compute/accept with exact numerical r3, serialize signed values ONLY if representable at chosen w, then freeze.
O (opaque accepted-byte preservation): word i byte b=(17*i+19*b+7) mod256; word0 first4bytes=[0,0,160,63], remaining bytes per formula. O is a protocol fixture GIVEN as accepted, not output of an alleged FP8 acceptance implementation. It allows a raw bit-pattern change to NaN without any FP calibration. Seeds N/A; hash original32-word object and each code layout.

Compare:
N: original numerical r3 verification at DESTINATION, no outer parity, meaningful as exact-code word protection for I. For O, numerical validity/FP profile is UNAVAILABLE unless independently supplied, not invented.
R: protected retained-source exact byte comparison and, on mismatch, ONE fresh full-object reload through a declared healthy/independent route; charge retained source/delivery/verification. If source or route unavailable ->DUE.
W: appended outer code, select ONE COMMON word coordinate across ALL byte planes: for each byte syndrome s_b require s_b=h_j*delta_b for the same j; zero delta allowed in unaffected byte planes. Correct/XOR that vector and recheck the FULL block. No independent per-byte location guesses. Known-f pure fill accepts only when every byte syndrome lies in span(h_f); reject nonzero projection, not projected SEC. f is GIVEN policy-test input, not an executed hardware diagnosis.

W can independently correct one word per block. For an original-object/global SECDED comparator, ALSO retain a global gate allowing at most ONE corrected word across all blocks; all other blocks must be zero-syndrome. Report per-block and global policies separately. Two corrected blocks may return correct bytes but expand the original-object rejection policy; this is not silently counted as the same SECDED guarantee. For given-f global erasure, only its block fills f, every other block must have zero syndrome. Extra parity must be encoded before transfer, never regenerated from suspect destination bytes.

#### Exact finite mutation and transfer models

Logical word-code tests, distinct from physical event catalogue:
For each B/w/fixture, every coordinate of every block gets four error-vector patterns, padded to w: (1,0,...), (0,2,0,...), (3,4,0,...), (255,0,1,128,0,...). XOR once AFTER that word arrives, before any destination verification; changed word persists until actual correction/reload. For every within-block unordered word pair, use two patterns: disjoint-byte vectors (1 at byte0,2 at byte1) and dense vector pair (3,4,0,...)/(255,0,1,128,0,...). One/two-word rejection tests include numerical checks AND outer parity. The specified full logical matrix has1,872 singleton records,9,256 pair-rejection records and2,808 given-erasure policy records across B/w/fixtures (13,936 total); confirm these from the block ledger before execution, including all parity words. These are deterministic symbol tests, not two independent physical-fault rates.

For mathematical known-f tests, each block f every word coordinate, erased vector zero or(1,0,...); outside cases: no extra, one extra at the smallest coordinate !=f with vector(0,2,...), two extras at the two smallest distinct outside coordinates with vectors(0,2,...)/(3,4,...). No-support/dormant f cases included. Given-f alone must fill; one/two outside words reject. No runtime golden source is used by W.

Proposed single initiating transfer-fault catalogue for event coverage:
Emit destination stream in block order, payload then parity, word0..n-1, writing bytes0..w-1. For EVERY start word s and duration L={1,2,3} with s+L<=total transmitted words, one transfer-channel bit0-force1 defect is active at the bit0 write of those L consecutive destination words only, then ceases. The SAME channel fault/direction acts throughout the event; no per-word XOR, redraw or second fault. Source bytes/parity/reference stay correct. Include every start, including boundaries between outer blocks; already-one bits are masked. Record actual q_g after each completed stream, not duration as symbol-error count. This is an explicitly proposed transfer-window proxy, not a measured bus fault or universal migration catalogue.

Counts: transmitted words per object B8=44,B16=38,B32=35; sum of windows L1/2/3 is3*T_words-3 =>129/111/102 respectively. Two w *two fixtures gives1,368 encoded-stream initiating event descriptors for W if all complete. N has no parity transfer, so use separately declared data-only32-word stream (93windows/config), and match common payload mutations as well as reporting actual-path windows. Different stream lengths/blocks create different exposures: do NOT call unequal native schedules iid/common probability samples. R normally shares N's32-payload-word stream:372 initiating windows per N or R path across w/fixtures, separate from W's1,368. Match payload-target logical mutations as paired controls; parity targets and different capture times remain explicit exposure strata, not common physical samples.

Positive mutation tests require exact frozen bytes restored for one changed word/block. q_g=2 must be rejected by common-word SECDED; q_g>=3 has NO universal safe-rejection guarantee and may miscorrect, so record all wrong accepts without promoting them into supported coverage. One event spanning several groups counts corrected only if EVERY affected group and final object are correct and publication gates pass. A DUE in any group means event not corrected. Report active/masked exposure, per-group correction, whole-event recovery, DUE, wrong acceptance and policy expansions separately; no distribution-weighted physical reliability or confidence interval.

Mandatory boundary controls, separate strata: mutation BEFORE encode (parity can encode already-wrong object); parity regenerated from destination; coherent data/parity mutation by adding a valid nonzero codeword (zero syndrome); unprotected encoder/shared preparation; corruption AFTER the last check; two words in disjoint byte planes; cross-block two corrections under independent versus global policy; word0 bit30 mutation making [0,0,160,127] for w4 subformat. Raw code preserves source bytes without numeric NaN comparison; it cannot validate earlier acceptance, bad encoding or an uncovered later transfer. If object/source association or protection is missing, terminate OPEN/UNAVAILABLE/DUE rather than claim detection of an unadopted control-fault catalogue.

ONE destination correction or ONE full-object reload round maximum, followed by fresh FULL verification before publish. A persistent transfer defect on a retried route may recur; R may not assume retry independence/healing. W's trusted destination correction path is explicit/costed; if itself exposed, a new owner proof is required. No W/R canonical coefficient rewrite or numerical source repair is authorized by a migration alarm.

#### Metrics, decision and required artifacts

Record full byte layout/version/encode commit, source/transfer/destination/check/correction captures, site/start/duration/polarity, active and manifested word sets per block, all byte syndromes/common coordinate, mathematical f vs physical authority, per-block and global correction/rejection, publication identity, raw misrepair/reload failure, touched transfers/bytes and exact counts/N/A/partials.

Cost: SAME accepted32-word payload; parity=12/6/3 words for B8/16/32, w4/8 distinct; total actual allocation/physical packing/padding, encoder/syndrome/GF multiplications and XORs, coefficient tables, decoder/recheck, freeze/commit and retained source/version/protection, transfers/reload/rollback and final coverage. Compare N/R/W at equivalent object/publication obligations. A retained source already needed for rollback weakens copy-elimination savings; exact destination numerical r3 may make outer code redundant. No chip area/timing/energy benefit or accessible redundancy is presumed.

Advance W only if actual rounded/opaque byte preservation or source release supplies additional useful coverage at justified full cost. Prefer N when existing exact numerical protection suffices; prefer R when source retention/reload already required and cheaper. Native unavailable accepted-object/encode/commit interfaces mean unresolved feasibility, not failed coding algebra or fabricated native success.

Run path: 30_experiments/2026-10-24_migration_checkpoint/runs/EXP-20261024-02_common_word_gate/<unique-run-id>/

Require README/config/approved-stage and actual main commit/commands/environment/source+binary hashes/resources/partial counts; frozen_objects_and_layouts.json; field_rank_and_common_word_receipts.json; freeze_encode_transfer_owner_graph.json; mutation_and_transfer_catalogue.csv; common_word_results.csv; group_vs_event_metrics.json; global_policy_controls.json; source_retention_reload_and_rollback_ledger.csv; native_interface_unknowns.md; independent_byte_validator_receipts.json; analysis/figure scripts. Preserve failed/partial artifacts and checksummed references for oversized traces. Future required paths, not completed results.

---

### EXP-20261026-01 — Postdiagnosis cost-directed checksum erasure and role routing

- **Status:** PROPOSED
- **Priority:** HIGH, CONDITIONAL — after EXP-20261024-01 Stage0; obtain a real owner/routing cost receipt before approving any operation matrix.
- **Proposed by:** 2026-10-26 04 Synthesis / Experiment Planner, PARTIAL because current-night Explore is absent.
- **Decision question:** After independently qualified permanent-lane diagnosis, does moving its known erasure to the costliest check beat same-map skip-and-fill or healthy-spare replacement at equal exact e1+DED2 publication obligations?
- **Why now:** today's Alternatives gives a conditional rejection proof and ideal traffic savings, but routing/packing/transition can erase them; arithmetic coefficient rankings can reverse after diagnosis.
- **Executor:** user's VS Code Codex @ Linux, after explicit approval of named stages. Nothing executed by this proposal.
- **Estimated resource/runtime:** implementation/runtime UNKNOWN. Stage0 static receipts <=120s CPU, one worker, <=512MiB aggregate RAM, <=10MiB output; separately approved Stage1 <=600s including validator, one worker, <=1GiB RAM, <=50MiB. Stop/preserve failures and exact partial counts at caps. No automatic launch of dependencies, long/native simulation, device benchmark, RTL or FP/T calibration.
- **Dependencies:** EXP24-01's exact P/M/C profiles, representable physical formats and complete-owner trace; independent BigInt validator. Physical diagnosis, current mapping/version, protected transition/reset/retention/x/config/reference/verifier and source routing are OPEN until independently supplied. GIVEN fault IDs are mathematical test inputs, never evidence of runtime diagnosis. Missing October26 Explore requires later reconciliation before a full-night verdict.
- **Related:** [summary](../10_workspace/nightly/2026-10-26_04_summary_missing_predecessors_r3_gate.md), [Alternatives §3](../10_workspace/nightly/2026-10-26_03_alternatives_erasure_placement_and_interleaving.md), [Stress](../10_workspace/nightly/2026-10-26_02_stress_missing_explore_checker_boundary.md).

#### Exact configuration and stages

Stage0 first, with no native execution: import the approved/current EXP24-01 graph and coefficient/format receipt, not its approval state. Use G29 existing32, G32 added35 and G32 pool40; data/check/limb/merge/return owners must be complete. All physical widths and coefficient maps are exactly EXP24-01, including first-subset tails and original correctly encoded R; no re-encoding. Explicitly mark native source relocation, bank/OR/scale/merge/delivery unavailable rather than invent it. Keep prediagnosis three-check SECDED unchanged.

Compare five fixed policy arms at a fresh group boundary:
1. SAME: omit the diagnosed owner's original augmented coordinate and pure-erasure-fill it; if owner idle, ordinary healthy processing. This is the fair skip-bad-data/check baseline, not eager execution of a known bad result.
2–4. CHECK0/1/2: assign the retired owner to z_a and omit that execution. Swap its former data/check role to the healthy former z_a owner; no swap when already z_a. If retired owner was idle in this group, leave mapping unchanged and do not invent a saving. Enumerate a=0,1,2; a later chosen a must come from a declared cost model frozen before fault outcomes, not best-case per-injection selection.
5. SPARE: pool40 only, replace the retired active owner with the lowest-index healthy unassigned complete owner for that group; include source delivery/reset and confirm a usable physical path. Other layouts report N/A, not a fictitious spare.

For check erasure, compute only the two live residuals, require them exactly zero, then optionally fill z_a=(C*y)_a. This fill is tautological and adds no independent residual. No projected unknown-error correction. For SAME use generic span(h_f) pure erasure. No stale partial/retained return from the old map may enter the new group's publication. Consume only current sources. No numerical W/R write.

Stage0 logical tests: for each G29/G32 P/M/C profile and every erased augmented coordinate f, test erased offsets -2/0/+2 (ignored/omitted), healthy outside values, every outside singleton and every outside unordered pair with nonzero amplitudes ±1. Construct valid exact y/z from fixture Z below; require rejection for every outside singleton/pair and healthy reconstruction otherwise. Separately enumerate every retired physical owner, policy arm and group/tail to check live q_g<=1, distinct complete owners, exclusion of retired results and exact source/return association. Count exact enumerated/completed/missing cases; no claim of reproducing the Alternatives report's different 9,012-case sample.

Separately approved Stage1 uses the SAME M65,K4,W8/X8 Z/D/X fixtures, physical source formats and three layouts as EXP24-01:
Z W=0,x=(1,1,1,1);
D W[h,k]=((71h+13k+3hk) mod256)-128,x=(1,-2,3,-4);
X W[h,k]=-128 if h+k even, else127,x=(-128,127,-128,127).
Groups are 29+29+7 or32+32+1. r3 P/M/C parameters/width eligibility are inherited exactly, no rounding. Data/check outputs signed64 wrap MODEL; healthy verifier/reference use BigInt or the checked generic route with its actual range receipt. No syndrome-quadratic signed128 shortcut.

One diagnosed bad physical owner among all32/35/40 remains fixed across the FULL GEMV, all checks/limbs/merges/resets/transition/fallback. Six separate modes are product-zero, product-sign inversion, accumulator bit0/63 force0/1 after reset and EVERY MAC update including zero products. Retirement must exclude every affected visit; resets do not heal the defect. No final-output/syndrome injection. Use all owners x all6 modes x all3 fixtures x all3 code profiles x the four nonspare arms: 23,112 paired whole-GEMV records; add 2,160 pool40 SPARE records, total25,272. Include 36 clean nonspare and9 clean spare controls (one per code/fixture/policy, canonical retired ID0 but no injected defect). Reuse matching validated EXP24-01 immutable base captures where possible and record provenance; do not count reused episodes as independent new evidence. If runtime cap precludes completion, stop with exact missing cells.

Raw W/R cell corruption, FP8/tolerance, source repair, arbitrary control/selector/diagnosis faults, whole-PU failure and mixed faults are excluded. A stale-map control is a separate out-of-contract boundary test; no new control-fault protection is claimed.

#### Metrics and decisions

Record actual retired ID versus GIVEN f, map epochs, group/tail/policy, all complete owners/captures, manifested q_g, y/z/s/live residuals, candidate/final tuple, wrong publication, correction/CE/DUE and all raw writes (must be zero). Every supported tuple must equal independent exact reference; one wrong accepted supported result, any retired return consumed, invalid overflow acceptance or unapproved canonical write fails the policy implementation.

At M=K4096 also report analytical costs using actual full/tail counts J and J_d: SAME useful rows M-J_d+3J versus check-erasure M+2J; savings [J*b_R,a-J_d*b_W]*K bits only in the bad-data case. A prior check-owner swap saves J*(b_R,a-b_R,b)*K. Resident R capacity stays three rows. Cost actual command/limb counts, general weighted verification, projection/fill, source reads/copies, routing/reset/setup, protected diagnosis/mapping/transition, retention/fallback and final verification. Do not translate command counts into chip area/energy/timing. Expose unavailable trace-derived totals and break-even bounds.

Advance cost-directed check erasure only if exact e1+DED2 tests and real owner/transition receipt pass AND full charged cost is below the cheaper applicable SAME/SPARE comparator at a declared future-GEMV reuse count. Otherwise retain SAME/SPARE or leave native feasibility OPEN. A byte/word tie or transition cost above saved wide-check work changes the ranking even if ideal bits improve. FP/T adoption remains deferred.

#### Required outputs

Run directory: 30_experiments/2026-10-26_erasure_routing/runs/EXP-20261026-01_cost_directed_erasure/<unique-run-id>/

Require README.md, config.json, exact commands/environment/main/source+binary hashes and approved-stage record; profile_and_verifier_range_receipt.json; original_and_transition_owner_graph.json; role_tail_and_erasure_tests.csv; operation_results.csv if approved/executed; independent_validator_receipts.json; group_vs_event_metrics.json; fair_skip_spare_cost_and_break_even.csv; native_interface_unknowns.md; resources_and_partial_counts.json; analysis/figure script. Paths are future output requirements, not completed results.

---

### EXP-20261026-02 — Qualified migration footprints versus codeword interleaving

- **Status:** PROPOSED
- **Priority:** MEDIUM, CONDITIONAL — obtain the actual complete-symbol transfer catalogue and accepted-object contract before the operation pilot.
- **Proposed by:** 2026-10-26 04 Synthesis / Experiment Planner; PARTIAL predecessor coverage.
- **Decision question:** Can ordering the SAME r3 codewords make every group of a qualified migration event recoverable at lower total movement/retention/rollback cost than contiguous placement or extra checkpoint protection?
- **Why now:** Alternatives enumerates a favorable short contiguous support envelope and an adverse strided example; physical locality, widths and complete-event recovery remain unvalidated.
- **Executor:** user's VS Code Codex @ Linux, explicit named-stage approval required; not executed tonight.
- **Estimated resource/runtime:** build/runtime UNKNOWN. Stage0 catalogue/packing/proof receipt <=120s CPU, one worker, <=512MiB RAM, <=10MiB output; separately approved Stage1 exact bounded pilot <=300s including independent validator, same worker/RAM, <=25MiB. Stop with partial/missing cases. No heavy simulation, native device/server run, RTL or FP/T calibration.
- **Dependencies:** actual source/transfer/destination/verification/publication graph and permitted event supports; protected accepted source/association/verifier/retained rollback path. EXP24-01 complete-word/range receipt where applicable. EXP24-02 accepted-byte object gate is a specification dependency, not approval or assumed executed evidence. Missing current-night Explore still needs reconciliation.
- **Related:** [summary](../10_workspace/nightly/2026-10-26_04_summary_missing_predecessors_r3_gate.md), [Alternatives §4](../10_workspace/nightly/2026-10-26_03_alternatives_erasure_placement_and_interleaving.md).

#### Exact configuration and fault contract

Stage0 must translate authorized migration sites into complete-symbol event sets including all data/check limbs, partial capture, reconstruction, tails/padding and post-check transport. R coefficient bits are not result-word bits. Record exact slot byte widths and repeated-resource strides. An unqualified contiguous footprint is only a MODEL assumption; missing actual catalogue means feasibility OPEN, not a measured reliability gain. Interleave all checks as well as data; do not change group membership/C/R or regenerate R from destination.

Two paired layouts for D=2/4/8, G8,n11,r3:
CONTIG slot=11*g+j; INTERLEAVE slot=D*j+g, g=0..D-1,j=0..10 (data j0..7, then z0..2).
Same valid object, fields and publication obligation. Exact integer reference pilot only: M=8D,K4,W8/X8; P columns h_i=(1,i,i²), i=1..8, H=[C|-I3], original R=CW prepared before exposure. W8, stored exact R signed16 per row (minimal per-row bounds11/14/16 also reported), four signed32 output/check bytes little-endian per slot, all coefficient products/healthy sums exact and checked. Use the Z/D/X fixtures from EXP26-01 with global h=0..M-1 and k=0..3. Every healthy signed32 result must be independently range-checked before encoding. BigInt verifier; no FP/T or native rounded-codeword claim.

Main MODEL migration event: one destination capture-path defect forces bit0=1 in each transferred signed32 word for L consecutive complete slots at a fixed start; begins on first capture, persists for exactly L transfers, then ceases. Source, x, C/R, encoder, destination correction path, retained reference and verifier are healthy/protected. It never modifies W/R or MAC arithmetic. Exhaustively enumerate L=1..D+1 and every noncyclic start0..11D-L for each D, same logical fault operator in each layout. 63/210/756 windows respectively, total1,029 per fixture/layout =6,174 paired-layout event records across three fixtures. Masked writes remain in denominators and distinct from manifested q_g. This is a newly proposed migration MODEL, not an adopted hardware catalogue or a permanent-MAC fault chopped into transient errors.

Separate adverse MODEL controls for D8: slots{0,16}; every slot0,8,...,80 on a persistently reused capture resource; and L=9 (already in matrix). Inject the same bit operator at every listed slot; log actual manifestation, not assumed support. Resource defect in the repeated-owner control remains active for the whole batch and any replay; no healing/independent retry. These controls delimit eligibility and are not a new RowHammer/burst/control-fault claim. L<=D mathematical guarantee applies only when the real complete-symbol footprint meets that envelope.

Decode each group with full three-equation exact radius-one SECDED, one correction per group; any q2 group must reject, q>=3 has no universal rejection guarantee. No oracle f given to recovery. Freeze the full batch until ALL affected groups are correct, all final checks pass and object/source association holds. Multiple group corrections in one event are explicitly this group-local D24 policy; do not silently equate it to a one-correction-global raw outer-code policy.

Fallback is at most ONE full-batch reload from protected retained source followed by fresh FULL verification; if an exposed permanent resource remains on that route, model it again and terminate DUE on failure. Report initial event recovery separately from reload recovery and do not count DUE as corrected. Numerical destination protection, retained-source compare/reload and EXP24-02 extra raw parity remain cost comparators; unequal encoded stream lengths and policies have separate denominators. Rounded/opaque accepted objects require their independently selected byte-preservation contract; do not apply this exact numerical guarantee to merely T-accepted FP tuples.

#### Metrics and decision criteria

Record layout/word+beat map, physical site/start/persistence, active versus manifested sets, q_g for every affected group, all syndromes/candidates/overflows, CE/DUE/miscorrection/wrong publication, whole-event initial/final correctness, reload/rollback state, raw writes (zero), actual exposures and partial counts. Retain every q>=3 wrong acceptance as outside-supported coverage, not suppressed failure. Before-encode corruption, coherent wrong codeword, data-only interleaving and after-last-check damage are separate boundary controls; no universal protection inferred.

Logical success: for the exact qualified B<=D complete-slot envelope, all manifested groups have q<=1 and EVERY event returns the exact original batch; zero supported wrong accepts. Required q2 rejection and strided adverse support must appear when manifested (Z makes bit0 changes visible); any violation fails implementation. Occupancy counts alone are not correction outcomes or physical probabilities.

Decision gate: prefer interleaving only when the ACTUAL permitted event catalogue plus complete packing supports improve whole-event recovery and actual charged cost beats the cheaper contiguous/checkpoint/retained-source solution. Count scatter/gather or materialized transpose (full extra read+write), padding/tails, live result buffers (D*11 words here), syndrome state (3D versus3), source/metadata retention, association/protection, encoder/decoder, final commit and rollback. Native unavailable timing/energy stays UNKNOWN. A strided/persistent catalogue that concentrates errors or a copy/retention cost that consumes the benefit rejects the candidate placement. No fault-rate sample, confidence interval, area/speedup or FP claim.

#### Required outputs

Run directory: 30_experiments/2026-10-26_migration_interleaving/runs/EXP-20261026-02_qualified_footprints/<unique-run-id>/

Require README.md, config.json, exact commands/environment/main/source+binary hashes and approved-stage record; qualified_vs_model_catalogue.csv; complete_slot_and_owner_map.json; frozen_objects_and_range_receipt.json; support_windows.csv; mutation_and_decoder_results.csv; group_vs_event_metrics.json; independent_byte_integer_validator_receipts.json; movement_retention_and_rollback_cost.csv; native_interface_unknowns.md; resources_and_partial_counts.json; analysis/figure script. Future required paths only; no run claimed.

---

### EXP-20261027-01 — First-lane diagnosis: sequential, batched and trusted-reference queries

- **Status:** PROPOSED
- **Priority:** HIGH — Stage0 compatibility/source-window gate first; any Stage1 MODEL run requires separate daytime approval.
- **Proposed by:** 2026-10-27 04 Synthesis / Experiment Planner, PARTIAL current-night predecessor coverage.
- **Decision question:** Which of sequential coordinate scan, batched diverse replay and a qualified trusted-reference query obtains correct first physical-owner attribution and complete output recovery under the SAME consumed-source/publication contract, and at what full cost? Can sequential queries overcome a missing second full map, or a qualified reference overcome a sole wide checker?
- **Why now:** October26's selected r3 and erasure/routing MODEL matrices are DONE per the daytime reconciliation above. They do not execute first diagnosis: routing received GIVEN_MODEL_INPUT. Late October26 Explore and current October27 Alternatives propose the distinct diagnosis comparisons below; do not duplicate the completed algebra, GF, routing or interleaving matrices.
- **Executor:** user's VS Code Codex on Linux after explicit approval of named stages. No campaign executes by this proposal.
- **Estimated resources/runtime:** new integration/runtime UNKNOWN. Stage0 static graph/compatibility/source/cost receipt <=120s CPU, one worker, <=512MiB aggregate RAM, <=10MiB output. Separately approved Stage1 bounded MODEL+independent validator <=600s, one worker, <=1GiB aggregate RAM, <=50MiB. Build timeout <=180s separately. Enforce aggregate limits or report actual enforcement/measurement gaps; do not relabel per-child memory caps as aggregate limits. Stop with failed/partial/missing counts, no automatic scaling. No Monte Carlo, long/native simulation, server/device benchmark, RTL/synthesis or deferred FP/T/quality calibration.
- **Dependencies:** unchanged context v0.12/D20–D24; source/rank/format/model receipts from completed EXP24-01; completed EXP26-01 is a GIVEN-location policy comparator only. Existing backlog engine/independent reference may be adapted after approval; no rerun assumed necessary. Physical lane steering, bank/R/x access, complete limb/merge/return paths, protected raw buffers/comparator/metadata/verifier and actually consumed pristine-source authority remain OPEN. Native evidence absent means OPEN/UNAVAILABLE; a reference MODEL may still be separately approved but cannot close that native gate.
- **Related:** [October27 PARTIAL synthesis](../10_workspace/nightly/2026-10-27_04_summary_completed_models_first_diagnosis.md), [late October26 Explore](../10_workspace/nightly/2026-10-26_01_explore_first_lane_diagnosis.md), [October27 Alternatives](../10_workspace/nightly/2026-10-27_03_alternatives_targeted_diagnosis_queries.md), [completed slices and limits](2026-10-26_backlog_validation/RESULT_ANALYSIS.md). Missing current-night Explore must be reconciled before a complete staged verdict; old PARTIAL labels stay historical.

#### Stage0 — architecture eligibility and reproducible map witnesses

For every complete augmented coordinate j (data or check), construct O_j from the actual arithmetic/source/initial-state/command/limb/reconstruction/return/capture graph. A physical owner is eligible only if it implements the SAME intended raw word F_j, with identical operands, K order, formats, casts, resets and scale; a nominal bit-width or different lane ID is insufficient. Capture qualified A/B before any SEC correction patches them. Define the minimum compatible query dispatch, including mandatory neighboring work and every path influencing its observed word.

BATCHED arm B: exhibit injective full-group maps p0,p1 with p0(j)!=p1(j), and for every possibly disputed j a compatible query path outside BOTH complete suspect owners. A useful static MODEL solver assigns degree2 to each coordinate, capacity2 to each owner and capacity1 per compatibility edge; alternate each resulting bipartite path/even cycle to obtain two maps. Require a third compatible owner for the universal masked-one-disagreement query branch and prove actual query dispatch independence. A flow/degree receipt without real complete paths is not native qualification. SEQUENTIAL arm S needs the valid production map plus individually dispatchable alternate/third paths, not a second full group map. TRUSTED arm H needs a genuinely qualified healthy reference reproducing exactly F_j and the actual PIM source window; it must not be implemented as recovery access to the injected owner or validator's gold output. Mark actual native arms individually OPEN/UNAVAILABLE.

Mandatory tiny graph controls: all-coordinate three-way degree is not sufficient. O1=O2=O3={0,1,2}, O4={0,1,3} has six full maps but no diverse full-map pair: B must be ineligible, while sequential coordinate3 on owners0 then1 can be eligible after production evidence is captured. Also reproduce the18 width-only checker matrices in the synthesis: P/M/C x G29/G32 x specialized per-row widths / uniform maximum / uniform17. These are MODEL eligibility controls, not assertions that a17-bit coefficient has a native17-bit interface.

Audit all full groups and tails for R29 existing32 (29+3), A32 added35 (32+3) and Pool32 40 (32+8). Charge same-parent tail allocation. Real profiles must name actual coefficient carrier widths/sign extension (byte16/24/32, tight packing or16/32 words), compatible arithmetic and source delivery. The Stage1 common32 coefficient carrier below does not imply that every proposed physical checker handles it.

Pristine source qualification must cover W, original R, x and all consumed copies/prefetches from first read through the last query. Choose and justify either a protected diagnostic image/reads or independent ordered raw authority over a no-rewrite interval covering every consumed cell/copy. Pointer/version equality, a write lock or a pre-audit alone is insufficient. An authoritative final check can rule out a persistent sole-cell change only under that full coverage and no-repair/rewrite premise. Dirty evidence inhibits MAC attribution, invokes only a separately authorized storage path, then starts a new transaction. Output correction supplies no W/R write authority.

Before MODEL execution, enumerate unavailable native primitives and record whether the actual architecture passes this gate, fails a stated capability constraint, or lacks evidence. Do not replace an unavailable query with computing the check from received y: it must execute the original W_j*x or R_a*x.

#### Exact bounded Stage1 MODEL contract, separately approved

Architecture/workload: M65,K4, r3 H=[C|-I3], E1. R29 G29 groups29+29+7; A32/Pool32 G32 groups32+32+1. Healthy W signed8 and x signed8. Original R encoded exactly from W per code before exposure, stored in signed32 little-endian coefficient words for THIS replay pilot, decoded then sign-extended to signed64. No truncation/quantization. This intentionally isolates the diagnosis transaction from further storage-width sweeps already completed; native source formats remain Stage0 gates.

P columns (1,i,i²),i1..G. M columns (1,t,2t²+t+1), t sorted -m..-1,1..m, with extra -(m+1) for odd G. C columns (u(u-v),v(u-v),uv), coprime positive u,v<=7,u!=v; G29 excludes (1,7),(7,1),(2,7),(7,2),(3,7), G32 excludes (6,7),(7,6); lexicographic(u,v). Tails take first actual-size columns of the parent map. Serialize and compare maps/profile hashes with EXP24-01. Minimal R widths remain P29 13/17/22,M29 13/16/21,C29 16/16/17; P32 13/18/22,M32 13/17/21,C32 17/17/17. The common32 carrier is not a selected production format.

Same three deterministic fixtures, global h0..64,k0..3:
Z W=0,x=(1,1,1,1);
D W[h,k]=((71h+13k+3hk) mod256)-128,x=(1,-2,3,-4);
X W=-128 for even(h+k),127 otherwise,x=(-128,127,-128,127).
Seeds N/A. All consumed sources immutable/qualified in the MAC branch.

Synthetic MODEL maps: data p0(i)=i,p1(i)=(i+1) modG within each G-owner data pool, including tails. R29 checker p0(a)=29+a,p1(a)=29+((a+1) mod3); A32 uses32 instead of29. Pool32 p0(a)=32+((3g+a) mod8), p1(a)=32+((3g+a+1) mod8). All indicated MODEL owners implement the same signed64 function; native compatibility is not inferred. Query the lexicographically first disputed (group,coordinate) on the lowest eligible data/check pool owner outside its two suspects, after saving A/B and resetting only query working state. If a real interface requires a full tile, charge it and prove the observed query is independent.

One physical bad owner among ALL32/35/40 remains FIXED over both entire-GEMV raw passes, the optional query, transition and recovery. Six separate operation modes: product-zero, product-sign inversion, accumulator bit0/63 forced0/1 after RESET and EVERY MAC update including zero products. Explicit signed64 two's-complement wrapping after each MAC; independent BigInt intended reference. No final-y/s injection, no reset healing and no injected ID available to recovery. Trusted H is a separately declared healthy exact-function component, not an injected-ID classifier; charge its source/emulation/trust path. All other data/check owners, x, control/config, source authority, retained evidence and verifier are healthy/protected stated boundaries. Whole-PU, compound cell+MAC, arbitrary selector/control and RowHammer are excluded.

Main matrix:3 codes x3 fixtures x6 modes x(32+35+40)=5,778 diagnostic transactions, plus27 clean controls (one/code/fixture/layout). They REUSE fixture definitions, not completed diagnosis evidence. Retain the arm's original/replay/scan/reference captures, all actual operation observations and query evidence; the initial paragraph defines B's baseline, with S/H adaptations and paired counts below. Count pass/query executions separately, not as independent physical faults.

**BATCHED B:** For every group d_g={j:A_gj!=B_gj}; require |d_g|<=2 and nonempty intersection of every disputed owner pair. If all groups agree, output a qualified current raw vector with NO_POSITIVE_DIAGNOSIS; never certify healthy hardware or permanence. Otherwise use one total disputed-coordinate query Q, infer which suspect disagrees with Q, reject if Q matches neither, and require the inferred f to belong to EVERY disputed pair across the whole job. Recover each coordinate from the retained pass whose complete owner is not f. Protect the conditional certificate/model/source/map scope. The injected f is used ONLY by the independent validator after recovery decisions.

**SEQUENTIAL S:** retain only unpatched production A and a per-coordinate equality/correct-value bitmap. Choose a hinted j, execute original F_j on the lowest compatible complete owner q!=p0(j); equality certifies only that value. A disagreement places f in {p0(j),q}; query the lowest compatible t outside that pair, reject if its raw word matches neither, then identify the disagreeing producer. If q is diagnosed, it may own OTHER original coordinates; a repaired hint is not complete-job recovery. Recompute every original coordinate owned by f that lacks an earlier correct-value certificate, on a now-known-healthy compatible path. Retain/update all value certificates, sources and raw evidence. Never publish after one matching hint.

If no positive witness, scan all remaining job coordinates once in lexicographic(group,j) order. With qualified paths, all matching queries prove A's current values but yield NO_POSITIVE_DIAGNOSIS. The full M65 job has N=65+3*3=74 active coordinates. At most N+1=75 additional coordinate executions suffice for scan plus one resolution and all as-yet-unscanned affected-coordinate repairs; per-group n+1 bounds must NOT be reported as the full-job bound. A useful positive hint needs <=2 queries for ID but may need further repair of up to three affected original groups; charge those explicitly. At most5 extra coordinate queries including collateral repairs is the conservative positive-hint bound for these three-group MODEL jobs. Actual minimum native dispatch may be a whole tile.

**TRUSTED H:** query F_j from a separately declared protected reference with the SAME signed64 step-by-step wrap/order/reset/source semantics. A positive mismatch attributes p0(j) only if its complete producer is singleton and the actual PIM consumption window qualifies. A match certifies that value only. Scan remaining coordinates if no mismatch, or re-evaluate every uncertified original coordinate owned by the identified f. At most N=74 trusted evaluations suffice for all raw values; positive-hint recovery can require up to three in this three-group job. A native host dot of higher precision/different order is ineligible even if numerically close. The MODEL may specify exact signed64 emulation; native FP8/function equivalence stays OPEN and calibration remains deferred.

For S and H use THREE deterministic first-hint orders: DATA starts at(group0,data0); CHECK starts at(group0,z2); SEC starts at the first unique runtime prediagnosis SEC candidate from A (if none, lexicographic first). Continue with all remaining coordinates lexicographically. SEC supplies only a hint, never a physical certificate and never patches retained A. No order reads injected f or gold F. Wrong/matching hints must safely continue or remain unavailable, not create an ID.

The base5,778 configurations are PAIRED across B once and S/H each with three hint orders:5,778*(1+3+3)=40,446 policy records, plus27*(1+3+3)=189 clean controls. Base physical fault configurations remain5,778, not40,446 independent events. Individually unavailable native arms retain explicit cells/status; MODEL success never closes their eligibility. Count actual query/dispatch/repair executions and partial/missing cases separately. Reuse immutable A captures by hash when identical; do not count reuse as independent evidence.


For each positive certificate from each arm/order, execute one fresh group under the second mapping at g_next=(first-disputed-group+1) mod3, applying the SAME permanent physical mode. Translate f through the CURRENT map: zero visits means no erasure, one complete coordinate permits pure-erasure fill only when s lies in span(h_f), multiple coordinates inhibit e1. Do not remember a stale logical j. Independently compare final tuple to the exact reference and fully recheck H. No projected unknown-error correction. Add separate logical outside-error singleton+1 and pair(+1,-1) at the lowest available outside coordinates for each e1 transition, requiring DED rejection; these stress records are not additional primary physical events or compound-fault-rate samples. Counts depend on actual positive certificates and must be emitted exactly.

Verifier/reference: actual checked signed128 generic constant-times-syndrome route with widen-before-operation/full-recheck bounds, or BigInt; no syndrome-quadratic shortcut, silent wrap or invalid publication. Reuse existing rank/width proofs by hash; do not credit their old cases as new trials.

#### Twelve mandatory separate boundary controls

1. SAME_MAP repetition with a fixed product-zero defect and an active unit-output fixture: identical wrong A/B must be ineligible for diverse-replay certification.
2–3. Sole W-cell and sole R-cell separately: pristine0->1 after A, before B/query, x selecting that source term. All MACs healthy; source-window rejection must prevent false owner attribution from (0,1,1).
4. Stable dirty W before both passes with pristine authority: wrong agreement must not qualify.
5. Query's high limb/merge reuses a suspect physical MAC: reject the nominal outside-owner claim from the complete graph.
6. Healthy semantics mismatch: W=x=(-128,-128,-128,-128), exact output65536 versus signed16-wrap0. Mismatched profiles must not become hardware evidence. This is an integer incompatibility control, not FP calibration.
7. The four-coordinate degree control must fail B's diverse-map eligibility despite all degrees3; S must retain its valid individually queried coordinate3 path. Do not reject S merely because B is unavailable.
8. After a valid certificate, a changed map sends f to two complete coordinates: refuse e1, not claim single-symbol recovery.
9. Product-zero on all-zero sources with diverse valid maps: agreement yields NO_POSITIVE_DIAGNOSIS, not a hardware-health certificate.

10. A matching hint while another original coordinate is wrong: W rows0=(2,0,0,0),1=(1,0,0,0),others0,x=(1,0,0,0); owner0 accumulator-bit0-force1, production p0, hint data1, alternate owner0. A_data1=Q=1 agrees but A_data0=3 instead of2. S/H must hold the job and continue; do not publish from one equality.
11. A faulty alternate with collateral original-coordinate damage: same as control10 except W row1=0, so healthy hint A_data1=0, faulty query owner0 returns1, third owner2 returns0 and identifies alternate owner0. Original data0 remains3 instead of2 until repaired; S must repair/certify ALL owner0 original coordinates before release. One physical MAC fault, not a compound fault.
12. A sole compatible wide checker: B/S are unavailable for that coordinate; H can proceed ONLY with its separately qualified exact-reference/source receipt. Absent that receipt, preserve UNAVAILABLE rather than supply a gold oracle.

Use the smallest specified tile/unit fixture for these twelve controls; record exact W/R/x/map/persistence and reached preconditions, not fabricated triggering. Cell controls are separate from MAC-fault episodes; no stored repair or recurrence campaign is launched.

#### Metrics, success/failure and decision impact

Report raw agreements/disagreements by group/whole job; active/masked defects; correct/wrong/no physical attribution; conditional MODEL certificates versus native qualification; query availability/count/minimum dispatch; wrong selected output, correction/CE/DUE/miscorrection/wrong publication; source-window failures, unsupported shared paths/semantics, map epochs and current e0/e1/e>1; raw writes (must be zero). Every positive supported attribution must match held-out injected owner and every selected supported tuple must equal independent reference. ONE supported false attribution/wrong publication, dirty-source certificate or unapproved source write fails the route. No-disagreement and unavailable-path results are useful non-diagnoses, not failed hardware-health tests.

Compare S, B and H against three compatible full raw replays and the existing prediagnosis SECDED/qualified fallback at equal source and publication obligations. Charge the genuinely eligible original pass consistently, all adaptive queries/collateral repairs or full B replay, actual minimum query tile, serial launches, host emulation/roundtrip/trusted source retention, coefficient reads/packing/limbs, raw buffers/protection, comparison/dispatch/reset, source-authority scans/copies, protected mapping/certificate and later erasure transition. Keep R three rows/group and immutable. Cost first diagnosis separately from steady use; no empirical permanence, bounded time-to-diagnosis, physical rate or native latency/area/energy claim follows from masking tests.

Advance S only if individually compatible paths/source authority and full validation exist and dispatch/repair cost beats B or another eligible comparator. Advance B when batched dispatch wins and diverse full maps exist. Advance H only if its exact-function/trust/PIM-consumption receipt is valid and total reference/movement cost is competitive; native missing wide alternatives do not make H free or automatically qualified. If none qualify, leave diagnosis OPEN or compare a separately specified catalogue-specific test; do not silently widen hardware or assume golden health. A conic profile may ease compatibility while still losing byte packing; neither peak width nor zero MODEL failures selects the design.

#### Required outputs

Run directory: 30_experiments/2026-10-27_first_diagnosis/runs/EXP-20261027-01_compatible_replay/<unique-run-id>/

Require README.md; config.json with approved-stage/main commit and exact commands/environment/source+binary/input hashes; compatibility_graph_and_source_basis.json; p0_p1_query_witnesses_or_infeasibility.json; complete_owner_limb_return_graph.json; source_window_authority_receipt.json; profile_and_verifier_ranges.json; raw_A_B_or_scan_reference_and_diagnosis.csv; transition_and_boundary_controls.csv; independent_validator_receipts.json; attribution_vs_publication_metrics.json; first_diagnosis_steady_cost_and_break_even.csv; native_unknowns.md; resource_enforcement_and_partial_counts.json; analysis/figure scripts. Large captures may use checksummed external references. Future paths only, no execution/results claimed.


---

### EXP-20261028-01 — PuM singleton continuation, Pascal/guard and isolated-cone gate

- **Status:** PROPOSED
- **Priority:** HIGH — finite correctness/actual-singleton gate before interpreting BER curves. Cone integration is a separately reviewed conditional slice.
- **Proposed by:** 2026-10-28 04 Synthesis / Experiment Planner; complete current-night predecessor coverage.
- **Decision question:** On the actual INT correction-only primitive graph, do unsafe single-MAJ paths survive correction and continuation; can a closed checkpoint or narrower Pascal code improve full cost, and does an independent guard or three-cone composition change SDC versus DUE versus exact success?
- **Executor:** user's VS Code Codex on Linux after daytime approval of this item/specified slices. No execution is claimed tonight.
- **Relationship to current approvals:** EXP-20261027-02/03/04 keep their existing APPROVED/NOT RUN states. This proposal does not revoke, expand or inherit those approvals. Reuse matching approved baseline traces/decoder receipts by immutable hashes rather than rerun/count them as new evidence; optional Pascal/cone arms and this supplemental gate remain PROPOSED. Prior EXP27-01 diagnosis/erasure is historical, not a dependency.
- **Resources/runtime:** integration and runtime UNKNOWN until a pilot. Stage A <=600s wall, one worker, <=2GiB aggregate RAM, <=50MiB outputs; Stage B <=1800s wall, one worker, <=2GiB aggregate, <=250MiB; conditional Stage C separately reviewed, same wall/worker and <=4GiB/250MiB. Build separately capped180s. Check actual aggregate enforcement/measurement; do not call per-child maxrss an aggregate limit. Stop/preserve partials and exact missing sites at caps, no automatic scaling. These are stop budgets, not predictions. No nightly run, Monte Carlo, device/native simulation, RTL/synthesis or PIM simulator installation.
- **Dependencies:** approved PuM Stage A/B interpreter/width/decoder contracts and the same-MIMDRAM base geometry/source hash; actual active-bitline/TRA state semantics; finite-width executor plus independent arbitrary-int validator; independently encoded pristine R, healthy/protected W/x and declared healthy bank verifier/encoder. Source/scratch/commit/reset/copy routes and future-live-state list must exist. Missing graph/state-access proof means OPEN/UNAVAILABLE, not invented MAJ outcomes.
- **Related:** [synthesis](../10_workspace/nightly/2026-10-28_04_summary_singleton_closure_pascal_gate.md), [Explore](../10_workspace/nightly/2026-10-28_01_explore_pum_single_fault_failure_floor.md), [Stress](../10_workspace/nightly/2026-10-28_02_stress_mixed_checksum_alias.md), [Alternatives](../10_workspace/nightly/2026-10-28_03_alternatives_pascal_guards_and_redundant_cones.md), [current BER protocol](2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md).

#### Fixed code/configuration and Stage A

INT only, T=0 primary, NO PIEC RETRY. Use H=[C|-I_r], s=C*y_hat-z_hat. Power P[j,i]=i^j and Pascal B[j,i]=binomial(i+j-1,j), i1..G,j0..r-1. Encode a NEW correct R=CW for every C/actual group before exposure; never transform old check errors as if sparsity were unchanged, derive guard from received y, or give injected locations/gold tuples to recovery.

All t=1/2/3/4 are mandatory. Operational one-cone configurations: P with r=2t; B with r=2t; B with r=2t+1, total12 code/strength choices. Guard power r=2t+1 is an additional algebraic comparator in Stage A, not mandatory full primitive scaling. Validate augmented H via exact proof/minors including check columns, not rank(C)/float rank. Tiny support-search exact decoder is an independent reference; a power-moment decoder must not consume B syndromes unchanged. No large-G support-enumeration runtime forced by this gate.

Stage A at G4/8: for every support location set of size0..t over DATA+CHECK coordinates, use all+1 and alternating(+1,-1,...) amplitude vectors (deduplicate); for singleton supports add deltas -2^39 and 2^39-1 in a declared signed40 received-word reference when the captured tuple fits. Use exact integer divisibility, unique support<=t candidate, full residual/word-range/support recheck. Include a G_actual1 tail using the first column of parent G4 with parent allocation. Count actual location/amplitude cases; representative amplitudes are not exhaustive all integer errors. Cross-check implementation with independent BigInt/rational reference and rank/distance argument.

Required algebraic boundaries, separate from primitive trials:
1. Minimum-r mixed alias, zero original: data1=+1, first t checks=+1. Competing last t check errors=-1; a mandated radius-t decoder can leave wrong all-ones valid tuple. Label SDC from GOLD DATA, not checksum-only correction.
2. For r=2t+1 independently computed guard, the old k=t candidate leaves rho=1 and must be refused; adding an actual guard+1 yields a t+2 zero-syndrome boundary, not guaranteed rejection.
3. Guard-only faults must correct as one coordinate. Decode old2t rows, apply k<=t candidate, inspect independent guard rho; if rho!=0 add the guard correction ONLY when k+1<=t, then full H/support recheck. Unconditional guard overwrite at k=t is forbidden.
4. Explicit integer sensitivity T_j=1 with accept iff all |s_j|<=T_j lets data1+1 pass for both families. Keep this as an unsafe-threshold boundary, never exact success/99% evidence.
5. Dirty carry/output-only repair, wrong-prefix check, stale scratch alias and pending old writes are boundary controls. A closed actual word/segment that excludes a witness must say why; do not fabricate a native bug.

#### Stage B — exact actual singleton map and continuation

Start small: two groups, G4,M8,K2, m=1 and m=2(final); this additional micro-gate supplements, never substitutes for approved G4/8 K16/64 bringup. Output-per-column functional placement, including independent R checksum columns. Pin the actual MAJ/NOT/AP/AAP/movement program, physical active masks, source/destination rows, consumer graph and numeric frontiers. Tag PuD_PROXY unless the MIMDRAM feature audit qualifies the actual native mapping.

Use fixtures with global h0..7,k0..1:
Z W=0,x=(1,1);
D W[h,k]=((17h+13k+3hk) mod256)-128,x=(1,-2);
X W=-128 when h+k even,127 otherwise,x=(-128,127).
First complete D for all12 code choices x both m policies, then Z/X under the same cap; do not silently omit QEC. Seeds N/A: complete singleton enumeration and deterministic inputs. Serialize all W/R/x/code/trace hashes and coefficient maps.

All W/x signed8. Original R stored exactly at each row's computed minimum signed width, with actual byte/bitplane carrier and sign-extension recorded. For THIS G4/K2 micro-gate use explicit signed40 numeric product/accumulator/capture words (5 bytes) and a genuinely finite bitvector executor; prove healthy full-source intermediates fit BEFORE execution. Faulted arithmetic has its declared two's-complement bitvector semantics, with overflow/wrap events separately logged. Unintended host overflow is an implementation failure, not masking. Syndrome/decoder/reference are arbitrary precision or checked wider with complete faulted-word bounds. The fixed40 model is neither a native word-size assertion nor a width-optimal timing result. Later K16/64/G8 changes must rederive all ranges and receive their actual widths; no inherited40-bit claim.

Check only aligned completed numeric segments/prefixes. Compare:
- COMMIT_RESET: decode the independently computed segment delta, materialize corrected full numeric data/check words, commit it ONCE to the running prefix via the specified actual path, then verify the completed running prefix with matching independent check state before release. All future-read carry/scratch/aliases/in-flight old writes are repaired or dead/reset before the next segment.
- LIVE_REPAIR, only if an actual repair map exists: materialize corrected completed-prefix numeric words and every future-consumed dependent representation. If this is unimplemented, record unavailable instead of treating display-only repair as a valid arm.

Commit/add/reset/check helpers executed as PuM MAJs remain faultable opportunities. p=0 AP/AAP/NOT/copies still affect state and cost. Healthy bank verification/encoding does not silently protect running-sum MAJs or physical writeback. Any added protected-bank accumulator is a separately declared assumption/sensitivity, not closure of the primary graph. No failed arithmetic is replayed; unsuccessful decode/restoration ends DUE. Subsequent faults are disabled ONLY to test the single-event continuation, not to make repair paths free in later BER work.

Normal p=0 execution defines N0 actually executed MAJ active-bitline opportunities for each exact input/code/m/repair graph. F=1 enumerates EVERY one of those sites: invert that ONE sense result once; write the same faulty sense value consistently to all three TRA-overwritten participating cells; continue the real state through all later checkpoints and final attempted-GEMV publication, with no further faults. A command with B active bitlines has B sites. The inverted result persists in state until actual writes overwrite it; no repeat XOR, persistent-device redraw, final-output injection or invented cross-column fanout. MAJ roles include data, checks, scratch/carry/init, voting where present, commit/reset and final release if those operations use MAJ.

For every site record first divergence, actual numeric data/check errors/Q at every frontier, correction candidate/guard/support/overflow, physical writes/live-state dependencies, total executed N_a, and final E exact-data accepted / D DUE / S wrong-data accepted. Report checksum-only/raw-codeword/live-state restoration separately. Masking means the evaluated state is actually correct, not merely zero syndrome. Decoder writes only checks in the mixed alias still score S if data were already wrong.

After decoder acceptance, check actual physical writeback then run all later fault-free interpreter steps. Compare future observable data/check/live state to independent intended continuation, allowing scratch differences only when proven dead. A healthy post-H residual alone is insufficient. Log trace/state repair without gold-assisted repair decisions.

Report h_t,D and h_t,S and total h_t over COMPLETE normal-site enumeration. If any sites/configurations are missing, give unsafe-site lower counts and exact untested counts; do not publish h_t=0 or a complete safety proof. For a fixed full path use the report's h_t*p*(1-p)^(N0-1) bound. If a sole injected event changes path length, use the sum over unsafe normal sites p*(1-p)^(N_a-1) with the ACTUAL completed/terminated path count; normal-N reweighting is not valid for the full adaptive system. For a finite bounded program h_t still describes the low-p first-order coefficient; no p-independent failure floor or inevitability is claimed.

After complete singleton coverage, at most4096 selected two-site controls: if N0<=90, enumerate all normal-site pairs; otherwise take all pairs among the lexicographically first64 normal sites plus first-site representatives of each reached role pair (data/check, carry/data, checks/checks, commit/data, later cone/cone and cone/voter). Stable event IDs sort by group/frontier/macro/bitline; log exact selection and reachability. These selected pairs are NOT uniform F2 strata or a probability estimate. Unreached second sites remain explicit, not redrawn. They cannot establish all pairs safe. Keep approved f0..10/directMC/tail/CI work in EXP27-03.

After the micro-gate, extend only decision-changing candidates to G4 K16/64 or G8 within measured remaining budget and with new ranges/site counts. No whole Cartesian product and no extrapolation from K2 to the approved large workloads.

#### Conditional Stage C — isolated cones with faultable voters

This OPTIONAL slice requires separate daytime review and a complete graph. Attempt it only when baseline unsafe singletons identify a mechanism not resolved more cheaply by valid checkpoint closure/containment, or retain it as a static feasibility/cost receipt. Do not default to triplication if baseline QEC already has a qualified h_t=0.

On the same G4/M8/K2 inputs/frontiers, preplan three complete private data+independent-R check computations, each with private carry/scratch/init and no shared fault-produced prefix. Copying one suspect result three times is a negative control. Vote every signed40 data/check bit using ONE actual MAJ with its real destructive TRA semantics. Feed voted words to an exact outer Pascal SEC r2 decoder, T=0; compare with one-cone SEC and QEC. Same source/verifier boundary, total physical resource and actual serialization/capacity charges. This is an additional PIEC arm, not C2M+PIEC and not a PIM hardware addition.

Each faulty cone must finish a defined40-bit raw word without a fault-induced global abort/hang. Voter scratch/three overwritten cells and all consumers must stay within one numeric coordinate. Decoder must handle the full40-bit sign/high-bit voter errors; do not reject a supported singleton merely for being outside the healthy range. Canonical closure/postdecode operations remain actual graph opportunities; uncovered common prefix/commit/return sites must be listed. Enumerate all normal-path MAJ sites through the final continuation as in B, including all voters/helpers, and label covered versus uncovered sites before scoring.

The conditional theorem only gives h1=0 for a fully covered private-cone/voter/closure graph. An observed uncovered singleton or early-abort pathway defeats that full-graph claim. Two cones can agree on a wrong valid codeword: include the algebraic all-ones double-cone control and selected real cross-cone pairs, distinguishing symbol controls from realized MAJ events. Outer QEC does not imply fifth-order protection against two bad cones.

Cost 3*N_cone + N_vote + actual exposed helpers, with N_vote=40*(G+r) per group frontier only when that is the actual voter implementation. Report private source/scratch/state, initialization, gather/copies, bank-port use, outer verification/writeback/reset and fixed-resource serialization. No generic3x/4x timing multiplier substitutes for actual operations.

#### Metrics, decisions and required outputs

Primary discriminator: actual whole-attempt unsafe singletons and continuation closure, not Pr(F<=t) or an oracle Q<=t decision. Do not equate an intermediate closure violation with final SDC if a later actual check repairs it; retain both intermediate and final labels. Separate E/D/S, actual codeword/checksum-only restoration, masking, repair-induced errors and h_D/h_S. An extra guard converting S to D improves silent-error behavior but leaves E unchanged without retry; quantify that exactly. A narrower code may still add MAJs/decoder work or lose native packing.

Advance Pascal only if exact augmented decoder/range tests pass and actual allocation/MAJ+decoder+closure cost is favorable. Advance an extra row as an explicit SDC-versus-DUE trade, not a fabricated exact-success gain. Advance cones only with the covered-singleton proof/complete trace and better justified total cost/coverage than the cheaper valid baseline. Any supported decoder failure, gold-assisted recovery, clean overflow, omitted checker fault or unsupported accepted publication invalidates the claimed subgate. An actual h_t>0 is a design result to classify, not automatically an engine bug.

Export operation/width/byte/retention/writeback counts into the same-MIMDRAM EXP27-02 comparison; preserve mandatory C2M-ECC-adapted baseline, finite verifier resources and its separately charged bounded replay. Existing approved probability work alone supplies subsequent same-p full-GEMV curves/CI/tail. No99% statement from selected pairs, local checkpoint rates or this singleton map.

Run directory: 30_experiments/2026-10-28_pum_singleton_closure/runs/EXP-20261028-01_pascal_continuation_gate/<unique-run-id>/

Require README/config/approved-slice; exact commands/environment/main+source/binary/input hashes; augmented_code_proof_and_decoder_receipts.json; width_and_physical_packing.csv; actual_primitive_state_and_consumer_graph.json; normal_and_branch_opportunity_catalogue.csv; all_singleton_outcomes.csv; selected_pairs_and_reachability.csv; live_state_commit_reset_receipts.json; mixed_guard_threshold_controls.csv; cone_voter_coverage_and_negative_controls.csv if reviewed; h_D_h_S_and_missing_sites.json; independent_validator_receipts.json; operation_cost_and_native_unknowns.csv; resource_and_partial_counts.json; analysis/figure scripts. Large traces may be externalized with hashes and replay commands. These are future outputs, not executed results.

---

### EXP-20261029-01 — Wide-check return contract: rectangular terms versus bit-contribution frontiers

- **Status:** PROPOSED
- **Priority:** HIGH — normal trace/packing/return/closure gate before a new BER curve.
- **Proposed by:** 2026-10-29 04 Synthesis / Experiment Planner, COMPLETE predecessor coverage.
- **Decision question:** Does the valid input-bit checkpoint formulation improve actual no-retry whole-GEMV exact acceptance enough to pay for eightfold verification and real mat/return/helper costs, against the cheaper full-term rectangular control? Which representation-dependent data/check error law replaces equal-check-exposure forecasts?
- **Executor:** user's VS Code Codex on Linux after daytime approval of named slices. Not run tonight.
- **Relationship to previous work:** reuse matching immutable approved pilot/EXP28-01 trace or decoder receipts by hash; do not count reuse as new evidence. This job adds a distinct unsigned G8, variable-width/return and bit-contribution comparison. Existing EXP27-02/03/04 partial/completed subgates, EXP28-02 analytical DONE and EXP28-01 PROPOSED are preserved. No new approval inherited, no C2M+PIEC, FP, PIM erasure/simulator/native timing or resource expansion.
- **Resources/runtime:** implementation/runtime UNKNOWN. A static/normal gate <=600s wall, one worker, <=2GiB aggregate RAM, <=100MiB compact outputs; B actual single-site/continuation gate <=1800s, one worker, <=2GiB/250MiB. Any probability integration C is separately reviewed, <=1800s/one worker/4GiB/250MiB. D below is static feasibility only within A budget. Build cap180s, no automatic retry of old capped native builds. Enforce/record actual aggregate limits; stop with exact missing configurations/sites/trials, no unbounded product sweep. No heavy/nightly execution or RTL.
- **Dependencies:** actual destructive row interpreter and independent BigInt decoder/reference; width/active-bitline/TRA/capture/consumer graph; preserved pristine W/R/x/constants; declared healthy bank verification/encoding; real MAT capacity and source tiling/return/writeback paths. Missing native features remain PuD_PROXY/OPEN/UNAVAILABLE. Source/control/metadata boundaries are explicit, not a new arbitrary selector/control-fault catalogue.
- **Related:** [summary](../10_workspace/nightly/2026-10-29_04_summary_wide_checks_bit_frontier_gate.md), [Explore](../10_workspace/nightly/2026-10-29_01_explore_wide_checker_exposure.md), [Stress](../10_workspace/nightly/2026-10-29_02_stress_checker_only_miscorrection.md), [Alternatives](../10_workspace/nightly/2026-10-29_03_alternatives_bit_contribution_checkpoints.md), CURRENT-linked [follow-up](2026-10-28_pudghost_ber_analysis/VSC_TASK.md) and [BER protocol](2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md).

#### A. Freeze mathematics, arithmetic and physical return interfaces

UINT8 W/x in0..255; exact T=0, no PIEC retry. G8 primary reference, all t1/2/3/4 with r=2t. Compare power C[j,i]=i^j and Pascal C[j,i]=choose(i+j-1,j), i1..G,j0..r-1. H=[C|-I], s=C*y_hat-z_hat, original R=CW separately pre-encoded for EACH code/group. New Pascal R/syndromes require their own augmented decoder, not a moment decoder or transformed old check-error sparsity. Reuse exact rank proof/minor receipts only for the identical coefficient/arithmetic hash.

Reference target is M256,K64,G8; do not execute that whole matrix automatically. First smoke G4,M8,K2; decisive small comparison G8,M16,K2, both two groups. Parent precision bound is K64 even in the K2 smoke so high allocated planes are exercised. Extend only selected passing configurations to G8,K16/64 and M256 with measured budget/complete capacity gate. Tail control M9/G8 uses first actual-size parent C columns, with actual physical padding/source allocation recorded. Missing large primary decoder stays explicit; do not substitute scalable integer-RS as the same coefficient profile.

Deterministic inputs:
Z all W=0,x=0 (all zero bits still execute);
A all W=x=255;
D W[h,k]=(17h+13k+3hk) mod256, x[k]=(29k+11) mod256, global h/k;
O all0 except W[0,0]=1,x[0]=2.
No-fault fixtures/seeds N/A. Source copies must preserve original W/R/x/constants through every destructive AND. O must produce2 after all eight bits; destructive reuse of canonical W at the first zero bit produces0 and is ineligible. Check independent R too, since coherent source destruction may hide at zero syndrome.

For G8 define S_j=sum_i C[j,i], b_j=bitlength(255*S_j), d_j=bitlength(64*255²*S_j). Data b8,d22. Power b=11/14/16/19/22/24/27/30, d=25/28/30/33/36/38/41/44; Pascal b=11/14/15/17/18/19/20/21, d=25/28/29/31/32/33/34/35. Recompute G4/tails separately; these are unsigned healthy bounds, not arbitrary faulty-return/verifier bounds.

Mandatory arithmetic arms:
1. SQ_TERM: original square b-by-b multiplication with zero-extended x8, full2b product, ACC a=max(2b,d); one completed input term per frontier. Its m(b)=4b²-3b count is a template check, not actual trace evidence.
2. RECT_TERM: actual two-width b-by-8 full(b+8) product, ACC max(b+8,d), complete term frontiers. Candidate multiply count b+4b(8-1)=29b must be checked against the real destructive program with all carries; do not call pruning a native feature without proof.
3. BIT: input bits h0..7 in fixed order, never skip zeros. AND coefficient scratch with x[k]_h using actual MAJ(w_bit,x_h,0), shift into the full d-bit accumulator, and complete/correct/close every numeric (k,h) frontier. First global contribution initializes from the AND; all later contributions perform the actual full accumulation.

BIT invariant at each synchronized frontier:
y(k,h)=sum_{l<k} W[:,l]*x_l + W[:,k]*(x_k mod2^(h+1));
z(k,h)=same using original R, so z=C*y exactly.
All data/check columns must reach the SAME (k,h); an arbitrary MAJ phase or unaligned prefix is not this invariant.

For each arm compare actual MIXED mat-separated precision contexts with COMMON maximum-width program contexts. MIXED is unavailable if real per-mat/active-mask placement cannot support it; no imaginary per-column independent-width SIMD. Charge available mats/program engines/allocated columns, source rows, ACC/product/scratch/constants, tiling, x replication, LC/GB movement and synchronization. EQUAL8 is an analytical reference only, not a representable exact wide-R arm. At K64, b_j*K can exceed1024 rows before scratch; fitting512 columns alone does not pass capacity.

Freeze TWO numeric data-return policies per eligible layout:
- FULL_EXEC_WORD: all physical accumulator bits enter numeric H/decoder and later consumption/publication.
- DATA_LOW22_CANONICAL (G8/parentK64): data is sliced to22 bits at the stated frontier; after acceptance, materialize that value zero-extended into the full executing accumulator, close carry/aliases, and publish only the declared data value. Checks retain their declared full execution return. G4/tail policy derives its own parent data bound. A mere readout slice leaving future high/carry state unspecified is ineligible.

Derive each full faulty data/check word bound BEFORE verifier arithmetic; checked multiprecision or BigInt mandatory unless every intermediate is proved safe. COMMON SQ QEC returning60-bit data/checks needs signed syndrome widths64/67/69/72/75/77/80/83; node8 bit59 alone gives s7=2^80. MIXED's max61-bit table cannot cover it. A DATA_LOW22 policy masks that isolated high data bit only if physical closure prevents later influence. Record predecode/repaired word policies; no accidental truncation, host overflow or amplitude-based refusal of a supported correctable pattern.

BASIC Stage A decoder controls for each t/family: healthy, each data/check singleton at low/sign/high return bits, representative all-location support<=t patterns with amplitudes+1 and alternating signs; independent actual observed-syndrome decode and full H/support/range recheck. Gold and injected IDs score only. Include CHECK_ONLY_OVERLOAD: zero intended tuple, +1 in first t+1 checks; competing -1 at data1 and remaining t-1 checks. Decoder can create wrong all-ones tuple. Expected labels prewrong_data=false, prewrong_codeword=true, wrong_accepted=true; do not classify check-only success. Optional guard r=2t+1 is a separate explicit control, not a silent strength change. T_j=1/all-inclusive acceptance with data1+1 is an unsafe-threshold sensitivity only.

#### B. Actual one-site and full continuation gate

First complete QEC RECT_TERM versus BIT for D, both families and eligible layouts/return policies, then fill SEC/DEC/TEC/Z/A/O within the cap. All strengths must retain their own status; no QEC omission or coefficient substitution. Record planned/completed/missing cells; normalization/performance is on the same useful workload and actual resource footprint.

Fault model is MAJ_ONLY_COMMON_P: one actually active physical-bitline MAJ sense-result is one opportunity; a command over B bitlines has B opportunities. F=1 exhausts every NORMAL-path site of each selected fixed input/arm. Invert that single sense result once and write the same faulty result consistently to all three TRA-overwritten participating cells; continue real state with all later faults disabled for this singleton test. The corrupted state lasts until actual overwrite; do not XOR anew per read or inject final y/z. AP/AAP/NOT/copy with no MAJ have p=0 in this panel but actual propagation/time/bytes remain. MAJ-bearing AAP is not omitted or double counted. Shared command issue does not create one artificial multi-column event.

Include data AND/MUL/ACC, every check row/plane, shifts implemented with MAJ, carry/init, tiling, correction/reset/commit/return MAJs. Split role/bitplane/actual overwritten cells, normal N0 and sole-fault executed path N_a. Healthy bank verifier/encoder is explicit for both candidates, not a free PuM helper path. Preserve constants/source copies, include all real writeback and finite port/buffer counts.

After each accepted correction, actually materialize corrected data/check ACC and every future-consumed limb/carry/alias or prove it dead; drain stale writes. Continue the interpreter through later bits/terms/groups and final publication. No retry; unsupported decode/restoration ends DUE. An intermediate mismatch that a later real check repairs is not automatically final SDC; retain stage labels and actual whole-attempt E exact-data accepted / D DUE / S wrong-data accepted.

F1 exhaustiveness is relative to the no-fault path only: recovery-only MAJs cannot be reached as the first fault on that path. Count those on N_a and test reached recovery sites in selected pairs/direct MC; never infer full recovery-fault coverage from a normal-path F1 pass.

Record complete joint numeric E_data/E_check, amplitudes/bit patterns, Qdata/Qcheck, masking/cancellation/overwrite, checker-only overload, decoder candidate/support, codeword and live-state restoration, final E/D/S. Marginal q_i or Pr(Q_check>t) is neither SDC nor an empirical joint law. Compare full and sliced return results without giving one policy the other's verifier bound.

Require full F1 site coverage for any h_D/h_S=0 or complete singleton claim. Safe snapshot/suffix replay is permitted only with a complete dependency proof and independently matched full-replay controls; otherwise use literal replay. On cap, save exact untested sites and lower unsafe counts, never fabricate h=0. Selected pair tests capped4096 use lexicographic first64 sites plus reached role-pair representatives; log deterministic selection/unreached sites, not a uniform-F2 estimate.

The square/rect/bit schedules' first/ordinary K64 arithmetic-only count references are comparison checks; actual graph counts include all extra helpers. Bit checking adds448 frontiers/group versus terms, so every gather/Cy/decoder/writeback decision, actual capture width, service time, buffer and synchronization must appear. A bit-level radius-model crossing with padding/helpers omitted is not experiment success.

#### C. Conditional probability integration, separately reviewed

Only after A/B, reuse the approved fixed-F/directMC schema with this NEW trace/input/return hash. At fixed complete N, pilot f0..10, total1000 trials/f across seeds20261029/30/31 (334/333/333), uniform subsets without replacement, actual primitive-state injection. Same p grid0,1e-6,1e-5,9.2e-5,1e-4 for all schemes; preserve actual N_i, not matched Np. The anchor is a transferred sensitivity, not calibrated MIMDRAM BER.

Fault-dependent correction/early termination uses p-specific direct MC (initial total1000 attempts/p across the same seed split), not normal-N reweighting. Report insufficient tail, actual samples/partials and one-sided valid simultaneous CI/rare-SDC bounds. Unmeasured mass is not free success; adaptive looks need predeclared allocation or independent validation. Whole-GEMV exact no-retry, conditional correction, checksum-only restoration and DUE/SDC have separate denominators. No 99% statement from F1, selected pairs, surrogate radius mass or merely zero observed SDC.

#### D. Static narrow-interface fallback, no automatic prime campaign

If real width/row capacity remains decisive, produce a feasibility/cost receipt for unsigned base256 byte slicing with complete carry assembly, against RECT_TERM (mandatory cheaper-work control). R=(255,256),x=(255,255) reconstructs130305; OR/masking65281 is invalid. Several digit dots still form ONE check; charge captures, copies, merges/live partials and full faulted-digit return range.

Only then screen the five-prime arm17/19/23/29/31, product6678671>U4161600. C_p[a,i]=(a-r-i)^(-1) modp, i0..7,a0..r-1; pristine R_p=C_p*W modp, x_p=x modp. It is8 data plus5r check scalars, not8+r. Native5x5 is required for its count margin; reduce ordinary raw dot captures in qualified charged bank logic, decode all fields, always CRT-lift ALL data into[0,U], including zero syndromes, enforce global raw-data edits plus changed check residues<=t, full field rechecks and explicit modular continuation state. No independent-prime probability multiplication.

Keep the delta392863=P/17 checker-only alias and separately labeled32-bit raw0→P canonicalization control; the latter is not representable in a strict22-bit word. Five field decoders/CRT/input conversions/new storage/ports are not existing OD-ECC capabilities. This slice remains static unless separately specified/approved; no field-code adoption, raw-word DED guarantee, C2M+PIEC or prime simulator launch.

#### Decision and output contract

Advance BIT only if its real numeric/source/packing/return/closure gates pass AND full exposure, E/D/S and charged cost improve the decision over RECT_TERM at a named workload/p range. Common padding or finite verifier serialization can reverse the ranking; preserve that negative result. Advance RECT/byte arithmetic as a cost/representation choice only after actual products/merges, faulted returns and state tests; fewer counts alone do not prove safer decoding. Prefer Pascal only with a qualified new decoder and measured full benefit. If no tested candidate meets target, report outside-target-in-declared-model/grid, not physical impossibility. No native throughput from proxy counts or unresolved4.473% cost mismatch.

Keep native C2M RAW→XOR-ECC, same-MIMDRAM C2M_ECC_adapted, and MIMDRAM_PIEC arm names distinct. Existing pilot17234 jobs/763932 heterogeneous records remain published evidence, not new cases. Do not restart native builds or change old completed/approval/scheduler states.

Run directory: 30_experiments/2026-10-29_wide_check_frontiers/runs/EXP-20261029-01_rect_vs_bit_return_gate/<unique-run-id>/

Require README/config/approved-slice, main/source/binary/input/code/trace hashes and exact commands/environment; representation_width_return_bounds.json; augmented_decoder_receipts.json; mat_rows_columns_tiling_and_active_masks.csv; normal_trace_and_helpers.csv; source_preservation_and_prefix_receipts.json; all_singleton_and_selected_pair_outcomes.csv; joint_data_check_amplitude_histograms.csv; live_state_and_publication_receipts.json; check_only_overload_and_high_plane_controls.csv; capture_decode_writeback_resource_cost.csv; optional strata/directMC/CI tables only if reviewed; narrow_fallback_feasibility.md; resources_missing_sites_and_limits.json; analysis/figure scripts. Externalize large traces losslessly with hashes/replay commands. Future required outputs only.

---

### EXP-20261030-01 — One retained TEC case: residual/return and external-callback accounting

- **Status:** DONE_SCOPED — user approved2026-10-30;1,001 same-trial replays and4,004 independent checkpoint checks completed. Actual native callback/ACK/commit/queue/timing remain OPEN because those interfaces do not exist in the frozen backend.
- **Execution:** [campaign/code](2026-10-30_residual_callback_accounting/README.md), [analysis](runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/RESULT_ANALYSIS.md), [independent validation](runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/independent_validation.json). Signed M4/N16/g4/t3/r6/L4 fresh-reset semantics and original binary/source/input/fault-site identities preserved; no native build/fresh sampling. f1..3 each100 exact; f4..10 exact98/97/89/82/76/64/55 of100; remaining cases DUE and no observed wrong acceptance. A separate checker-only overload control miscorrects, so this is no zero-SDC guarantee. Remaining paragraphs preserve the original proposal/output contract.
- **Priority:** HIGH — formalizes the existing D28 §8-A / current queue notice as ONE bounded task, not an additional code/architecture campaign.
- **Decision question:** In the compatible existing TEC functional case, what residual magnitudes, wrong-acceptance/yield and reached normal/alarm/repair work actually occur? Which missing normal/error service quantity can reverse the parametric g,L decision? This single-case measurement does not validate large UINT8 live-prefix rows.
- **Source:** [2026-10-30 Synthesis](../10_workspace/nightly/2026-10-30_04_summary_external_corrector_selection.md), today's Explore/Stress/Alternatives, CURRENT's D27/D28 notes. No run tonight. Daytime approval required; no old approval automatically expands to this instrumentation.
- **Executor/resources:** user's Linux VS Code Codex. First inspect/re-analyze retained records; <=300s wall, one worker/native thread, <=2GiB aggregate RAM, <=100MiB compact outputs. If lossless trial replay is possible, <=600s additional wall for at most1001 attempts, same worker/RAM/output cap. Reuse frozen binary/source; no native build, GPU, RTL, main sweep, fresh Monte Carlo or scheduler change. Runtime to recover missing artifacts is UNKNOWN; stop with missing-evidence/replay requirements if cap or compatibility fails.
- **Dependencies:** immutable EXP27-03 run/profile/job hashes, original generated W/x and fault-site/seed identities, actual decoder output/return and checkpoint records; hash-qualified interpreter/binary and exact decoder; no aggregate-count reconstruction of residual vectors. Preserve all completed/approved states and prior outputs.

#### Exact identity and precision — resolve before reanalysis

Reuse ONLY:
`30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/profiles/pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027/profile.json`
(blob `f5098fe6553e3b017d0136f5b0c8cdd8f6e1f777` as read on main).

Profile ID `pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027`: M4,N16,g4,t3,r6,L4, positive moment C[j,i]=i^j (j0..5,i1..4), H=[C|-I6], original R=CW, signed INT8 W/x, dense fixture seed20261027, T0, no retry. Uniform source/mat profile, full signed source construction; source role bits8/8/8/8/10/12/13/15/17/19, uniform executed source width19, product27 and accumulator29 bits as declared in the saved profile. Assert actual executed widths against the frozen template instead of inferring from healthy magnitudes. Arbitrary-precision gold, no healthy wrap/saturation. Binary SHA256 `66d381cfeac309ab6075223c5879c6dd15131d8fda14d5215afdddfe21a41e55`; input SHA256 `d0d68c0c283f1655d7665b5ea90f5960c599b02b63a861c857cf8e8436d4eadf`; verify W/x/source hashes in the profile.

**Important mismatch receipt:** checkpoints are `numeric_prefix_segment_fresh_reset` over terms[0,4),[4,8),[8,12),[12,16), not one cumulative live N-prefix. All segments execute even after DUE; publication is withheld. Keep original segment/host-merge semantics, run all declared segments and count reached work accordingly. Gold segment data sums to[14893,-8637,-4643,-32786]. Do not relabel this as the UINT8 square-padded live-prefix M256/N64 table, two groups/M8, Pascal, or G16 integer-RS. Actual callback continuation/merge unavailable in this backend remains OPEN; no universal restoration proof required before reporting scoped residuals.

Every returned data/check word is signed29 bits. Direct syndrome rows require at least32/33/34/36/38/40 signed bits for arbitrary such returns; locator/intermediate products need independent bounds/BigInt. Keep returned-word sign/packing, exact Cy-z and all decoder range/support checks. Check sums/original C with independent arithmetic; gold/injected support/Q only score outcomes, never drive decode/repair.

#### Fault model, locations, persistence and fixed records

Primary unit: one actual MAJ active-bitline sense-result. Reuse declared MAJ-only IID opportunity space, data AND/MUL/ACC and all check roles; one faulty result consistently overwrites all three active TRA participant cells once, then state propagates until the actual overwrite. No per-read reinjection or final-output XOR. NOT/copy/MOV has p0 in this panel; movement remains charged, no transferred MOV BER or selector/control-fault campaign.

Saved normal trace has135680 opportunities (data54272/check81408), four33920-site segments; M0 N_ref31744. Reconcile these exact totals before replay. Healthy separate verification/capture/repair is the scoped baseline; record any actual faultable repair MAJs separately rather than quietly dropping them. Original fixed schedule is retained, no new early-abort policy.

**Reuse first, no fresh sampling.** Select at most one unique F0 clean trial and the first min(100,available) retained trials for each f1..10 of this exact profile, ordered by frozen job/trial ID, not outcome. At most1001 attempts. Record actual IDs/counts and any absent strata; do not imply the subset is an exhaustive singleton enumeration or new IID campaign. Seed20261027 identifies the original fixture/profile; retain every original derived trial RNG seed/site list, not a newly seeded surrogate. If final vectors were omitted but deterministic original inputs/sites/seeds and frozen code are sufficient, an instrumented **exact replay of these same trials** may be executed after approval within the stated cap; validate unchanged original outcomes/counts on matched controls. Changed source gets a new hash and a documented instrumentation-only diff. If exact replay cannot be specified, output the gap and precise bounded replay needed and STOP; do not invent residuals or broaden input/strength/fault sampling.

For retained fixed-F records, sites must be the original uniform distinct subsets without replacement. No probability statement from a selected F subset. Preserve the saved p grid (lambda/N_ref) and any original direct-MC results separately; 9.2e-5 is a transferred sensitivity, not equal to the stored9.450604838709677e-5 grid point. No new p campaign or pooled reweighting; unobserved f-tail is unresolved, not success. Existing SEC/DEC/QEC evidence remains intact and is not rerun by this entry.

#### Required measurements in the same accounting record

Per segment, trial and final publication:
- F, actual offline Qdata/Qcheck, raw/corrected tuple or lossless reference, actual syndrome/status, corrected positions/magnitudes, checksum-only repair, miscorrection, codeword and continuation/host-merge status.
- Returned/not returned, DUE point, final exact accepted / DUE / wrong accepted (with partition checks). A wrong accepted result remains that exact label even if its numeric error is small.
- Final e vector versus the frozen clean signed reference; ||gold||, absolute L2/RMS/Einf, E2 when norm is nonzero, sign/highest changed bit, concentration/affected outputs. Gold norm0 uses absolute metrics with an explicit zero-norm flag; never redefine the relative denominator.
- Separate per-stratum distributions/median/p95/p99/max and actual sample sizes. Candidate E2 budgets0.1/0.5/1/2/5% are offline columns;1% is not a validated model tolerance. P(return), P(quality|return), P(return and quality) use their actual scoped denominators; no model accuracy/PPL claim or whole99% certification.
- Reached fixed dispatch, full-width normal Cy, alarm decode, capture/transfer, ACK/repair and committed writeback/merge work, bytes, flags and order. Ten29-bit fields mean290 logical bits /40 per-field byte-rounded payload bytes before headers/alignment; metadata H, actual packets/ports and native alignment are explicit parameters/observations. Patch/full-refresh responses are labeled; do not invent free ACK or callback hardware.
- Distinguish measured host functional service time from modeled hardware c0/c1 and width-dependent operation counts. If the backend lacks separate callback events, report that fact and parametric cost hooks/OPEN values. One outstanding snapshot/group, group/prefix/format identity and no dependent progress before matching committed validation/repair; test stale prefix handling only if that interface actually exists, no new control-fault catalogue.

#### Success, failure and what changes the decision

Success is a reproducible residual/return-and-reached-service receipt, not a target BER. Require no-fault equality and segment sums, supported-pattern outcome consistency, unchanged sampled original outcomes, exact count/identity match and honest OPEN fields. A mismatch, unavailable raw output/sites, overflow, oracle-driven correction or missing commit/merge is a negative/gap result, not a passed restoration claim.

Actual large/sign/high-plane accepted residuals prevent using radius-exceedance mass as a small-error quality budget and keep exact/wrong acceptance visible. Small residuals in this one case justify only the next scoped model-tolerance question, not adopting1% or transferring to other M,N/widths. High alarm/repair work or a width-dominated normal path strengthens role-dependent c0/c1 sensitivity; fixed dispatch dominance favors testing bounded batching parametrically. Single-case host time cannot choose large TEC/QEC silicon or calibrate native PuD. Keep the existing analytical M,N,t,g,L selection table usable with MODEL/OPEN entries.

#### Required output

`30_experiments/runs/EXP-20261030-01_residual_callback_accounting/<unique-run-id>/`

manifest/config/approved-slice and immutable source/binary/input/profile/job hashes; selected_trial_ids.csv; artifact_availability_and_semantic_mismatch.md; checkpoint_outcomes.csv; gemv_quality.csv; lossless residual vectors/replay references; callback_service_and_bytes.csv; count_and_segment_merge_receipts.json; cost_selection_parametric.csv; resources_missing_trials_and_limits.json; RESULT_ANALYSIS.md and reproduction/plot scripts. No model_quality.csv results without actual model execution. Publish negative/partial status; preserve originals. This original output contract was fulfilled for the retained-case scope in the linked run; unavailable native fields remain explicitly OPEN.


### EXP-20261030-02 — Large signed INT8 partial-bit and per-bit reliability validation

- **Status:** DONE — scoped software implementation, fault-injection validation and conditional probability/cost analysis; native hardware, real-model accuracy/PPL and finite-service feasibility OPEN.
- **Authorization:** user directly requested designing and verifying reliable partial-bit/per-bit settings on matrices larger than64 on2026-10-30; publication follows the2026-10-28 standing experiment-publication instruction.
- **Campaign:** [report, source, complete compact results and lossless raw archive](2026-10-30_bitwise_reliability_validation/README.md).
- **Scope:** signed INT8 MxN=256²,1024²,4096²,16384x4096,4096x16384; existing positive moment code, T0/no retry, faultable data/check MAJ; healthy source/copy/capture/external corrector and external accumulation explicitly assumed. Fresh L1 input-bit contributions are an architecture change from live PuD accumulation.
- **Executed:** 10,912 model settings,280 numerical inputs,1,136 base-BER actual-gate/actual-decoder trials,24 integrated adaptive attempts(9 clean/15 faulted),32 high-p negative controls. Final base all-QEC arms:1,124/1,124 exact returned; mixed g8 low3TEC/high5QEC:3 exact+1DUE/4. Never pool heterogeneous trials into a single reliability estimate.
- **Verified:**16,651 exact maximal minors,13,308 supported-error cases,576 independent decoder comparisons,7,024 gate-equivalence cases,18 scalar/event profiles,UBSan and integer-width bounds; model-vs-simulator counts agree for every recorded attempt. Raw negative/alias outcomes and preliminary-pilot provenance preserved.
- **Decision:** fixed LSB truncation cannot universally guarantee1% numerical error. Conditional safe starting point is g2/r8/QEC uniform16,one-input-bit/one-term checkpoints,normal external accumulation; P(return AND exact)>=99.953696% on the large rectangles in the specified IID p9.2e-5 model. g4uniform23 and genuinely heterogeneous g8 are explicit cost/reliability alternatives. Adaptive observed-prefix certification can safely omit bits in favorable inputs but gave no omission in the general signed cases tested.
- **Limits:** probability theorem is conditional, physical iid error calibration and model accuracy unverified; external capture/compute/storage overhead is large. No experiment here proves native speed or unconditional0-failure. Full details/CI/hash/commands are in campaign receipts. EXP-20261030-01 and all previous approvals/results remain unchanged; no scheduler change.

---

### EXP-20261031-01 — Read-only C/TEC/L5 residual-tail audit, no new samples

- **Status:** PROPOSED
- **Priority:** HIGH — the single smallest next task agreed by all three2026-10-31 passes.
- **Decision question:** What actually explains the23 final1%-quality failures among the retained2,000 C/256²/TEC/g1/L5 P0 attempts: large weighted high-plane raw/accepted-wrong residuals, coherent same-output accumulation, small clean norms, or a mixture? Does the retained granularity support a plane-priority proposal, or only a final-vector diagnosis? This descriptive audit does not certify a new L or probability.
- **Related:** [nightly synthesis](../10_workspace/nightly/2026-10-31_04_summary_raw_fallback_tail_and_cost.md), CURRENT's completed EXP30-03 [README](2026-10-30_dec_tec_quality_frontier/README.md), [VSC contract](2026-10-30_dec_tec_quality_frontier/VSC_TASK.md). Existing EXP30-01 DONE_SCOPED, EXP30-02 software/model evidence and EXP30-03 DONE_BOUNDED stay unchanged.
- **Executor/approval:** user's Linux VS Code Codex after daytime approval. NO new fault generation, trial replay, build, native/GPU/RTL/model run, broad-grid confirmation or scheduler change. Missing data yields a precise availability result, not permission to simulate replacements.
- **Resources/runtime:** availability/hash check <=120s; streaming selected-record audit <=600s; one worker/native thread, <=2GiB aggregate RSS, <=100MiB new compact output. Original record volume and complete runtime UNKNOWN. Read only selected indexed records, avoid full raw-tree expansion or dense covariance allocation. Enforce caps and report exact missing IDs/fields on stop. Original inputs stay read-only; write outside the old campaign.
- **Dependencies:** verified frozen plans/job identities, lossless final residual/reference-norm data and original integer seeds; per-segment received/candidate/clean/status values ONLY where actually retained. Dense vectors can be server-only; metadata-only restoration cannot reconstruct their distribution. No invented diagnosis from success counts or residual moments.

#### Exact immutable case, sampling and policies

Run root:
`30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/`.

Frozen `confirmation_supplement/combined_plan.json` blob `460990155aeb289f42a114d95bfc982cc2abf57d`: protected job `protected-bae3dcba7e885716`, companion `raw-38161842d6caa64e`. Audit ALL existing trial IDs0..1999 exactly once, honoring saved offsets/fragments and deduplicating physical replays by full identity. Seed namespace `EXP30-03-heldout-v1/confirmation`; preserve every original W/x/data/check seed/hash. Seeds exceed2^53: parse as exact integers/decimal tokens, never round-trip through floating-point JSON numbers. No new RNG, sample selection, stopping on a favorable diagnostic or independent-attempt credit. M1/P0/P1 are paired outputs of the same2,000 protected attempts; M0 is its separate2,000-attempt companion identity, not another policy on the protected trace.

C=`bitplane_segment`, signed INT8 W/x, synthetic_fullrange, M=N256, g1, TEC t3/r6, positive moments C[a,0]=1 (a0..5), original R=CW, T0, p=9.2e-5 per active-bitline MAJ result, `uniform_width`. L5 means FIVE input terms within the SAME input-bit plane. Each output/plane has51 length5 segments plus a length1 tail;8 planes with signed weights1/2/4/8/16/32/64/-128, independent fresh PuD scratch, healthy final external merge. Preserve the frozen executed/stored/captured widths and signed return representation from job/config/kernel receipts byte-for-byte. The clean minimal width11 for L5 and8 for the tail is an analytical payload bound, NOT a replacement for the saved uniform execution/return widths. Use arbitrary-precision integer residuals, squared sums and reference arithmetic; no narrowing/overflow, tolerance T change or re-encoding.

Original fault model, recorded only: IID MAJ data/check arithmetic; one event flips one active-bitline sense result and consistently destructively writes it into all three participating TRA cells, state persisting until actual overwrite/reset. Sources, x/control, COPY/MOV/NOT, capture, external decoder/accumulation/final writes are healthy in this scoped campaign and their costs are nonzero. Do not add storage/common-mode/transfer faults, infer physical calibration, or reinject existing events.

P0 returns corrected data if accepted and the ORIGINAL received data on DUE, captured before any candidate mutation. P1 adds only candidate-range refusal with the same original-raw fallback. M1 returns every matched raw segment. M0 has no checks/natural data widths; do not present M1 as zero-overhead M0. Sum actual signed contributions before final scoring; raw values never seed the next fresh segment. No clipping, zero/gold replacement, dropped segment, retry or live-prefix ACK/writeback fiction.

#### Audit outputs and exact decision criteria

1. Validate source/record/index hashes, profile/policy/seed identities, completeness and duplicate exclusion. Recompute all2,000 P0 decisions with BigInt/Python int:10000*sum(e_i²)<=sum(gold_i²), equality included; zero reference succeeds only when e=0. Reconcile1977 successes/23 failures, P1's published1977 and M1's0 successes, and companion M0 identity/published0/2000 without treating shared policies as new samples. Preserve abort/infrastructure status if any; never fill missing records with a clean vector.
2. Export per-trial reference norm, total squared residual, exact-output flag, DUE/raw status, miscorrection/accepted-wrong labels when observed, E2 or zero-norm flag with absolute L2/RMS/Einf, sign/highest changed bit and output concentration. Give median/p95/p99/max and all failed trial IDs from actual values; do not derive quantiles from binary counts. Reuse2%/3% cuts on the SAME residuals as secondary descriptive fields, no new trials. Retain numerical success even with DUE and retain exact-wrong labels even if E2 passes.
3. Compare P0/M1/P1 per matched ID using actual lossless records; equal success totals do not imply identical vectors or guard inactivity. Separate decoder accepted-wrong from a DUE with healthy data if the record supports it. No inference of a harmful threshold transition that is absent from the paired data.
4. Where per-segment raw/returned/clean/status exists, define r_i,h,s=returned-clean and a_i,h,s=lambda_h*r_i,h,s. Compute E=sum_i(sum_h,s a_i,h,s)², A=sum_i,h,s a_i,h,s² and cross=E-A; separate plane and raw-DUE/accepted-wrong components without adding their norms as if orthogonal. A>0 gives rho=E/A; for this complete case Cauchy implies0<=rho<=416 (8*52 contributions/output). A=0 implies E=0 and rho=NA. Report reference-norm strata using the full cohort and actual large-error/high-plane/cross-term observations descriptively. Do not call one energy split a unique causal attribution.
5. If only final residuals or moment factors are available, perform the valid final-vector/norm audit and mark segment/plane/branch decomposition UNAVAILABLE. The indexed dense originals are server-only; verify their SHA before use. Do not silently launch `run.sh`, kernel replay, new sampling, source-view implementation or mixed-L experiment to complete absent fields. Requesting any later replay is a separate concrete task, not automatically approved by this entry.
6. Reproduce the existing pointwise confidence labels without counting reanalysis as a new validation batch. C/TEC/L5's separate one-sided95% endpoints0.9837463931/0.9921278596 straddle0.99. Optional family12/24 bounds remain separately labeled sensitivity for those fixed lower-bound families; post-hoc failure classification adds no certification or universal monotone-L frontier.

Success means exact denominator/decision reconciliation AND either observed retained tail structure or an explicit, hash-backed granularity limit. Count/hash/identity/width mismatches are FAIL/PARTIAL findings, not discarded cases. Dominant high-plane coherent raw/accepted-wrong residuals motivate a separately reviewed plane-priority comparison; a small-reference-norm mechanism motivates population-specific reporting before transferring the frontier. If evidence is insufficient, retain current C/DEC/L2 and B/TEC/L4 eligible points and OPEN cells. No result from this audit alone certifies untested TEC L2/L3/L4, g2/g4, source sharing, native cost or model accuracy/PPL.

#### Required output path

`30_experiments/runs/EXP-20261031-01_c_tec_l5_tail_audit/<unique-audit-id>/`

Require README/approved-slice and commands; immutable source/plan/job/index hashes; record_availability_and_granularity.json; selected_existing_trial_ids.csv; final_residual_norm_quality.csv; paired_policy_comparison.csv; optional observed_plane_branch_energy.csv and cross_terms.csv only if lossless detail supports them; pointwise_and_fixed_family_scope.json; resources_missing_fields_and_limits.json; RESULT_ANALYSIS.md and reproducible analysis/figure scripts. Keep lossless large-vector references and hashes rather than duplicating all dense raw data. All requested outputs are future artifacts; status remains PROPOSED.


---

### EXP-20261102-01 — Read-only g8/L1 SEC–DEC–TEC comparison ledger

- **Status:** PROPOSED
- **Priority:** HIGH — one smallest post-publication task retained by all2026-11-02 passes; no new MC or campaign restart.
- **Decision question:** Does the actually generated compact DEC g8 anchor occupy a usable measured quality/cost region between SEC and TEC, or are the necessary paired outcomes/timing/compatible RTL still missing? Which existing field changes are real committed harm rather than tentative solver candidates? Preserve the new SEC4/DEC64 negative confirmations; they do not answer this same-g comparison.
- **Source:** [2026-11-02 synthesis](../10_workspace/nightly/2026-11-02_04_summary_dec_tail_and_cost_qualification.md), current EXP-20261101-01 [analysis](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md), [summary](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) and [proposed next experiments](runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md). This does not approve or execute the separate TEC8/L8 fresh2000 or small-DEC fresh128 suggestions.
- **Executor/resources:** user's Linux VS Code Codex after daytime approval. Availability/hash/identity gate<=120s; streaming selected-record ledger<=600s, one worker/native thread,<=2GiB aggregate RAM,<=100MiB new compact outputs. Optional tiny exact reference appendix<=120s in the same task. Runtime/record availability UNKNOWN. Stop with exact missing IDs/fields at caps. No new random draws, producer replay, timing replay, synthesis/build, GPU/native/RTL/model run, budget extension or scheduler change. Original run stays read-only.
- **Dependencies:** immutable frozen source/config/profile/matrix/graph/seed and record hashes, saved final vectors/scalar counters and any existing callback/innovation/commit receipts. Read only selected compact records/vectors, not hundreds of millions of events or the full raw tree. Missing fields remain OPEN; do not synthesize a virtual DEC trajectory from TEC.

#### Exact archived anchor, precision and seed contract

Run root `30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/`, sampling source commit `b5868c0ce1bf67930bf1d90fbade46d63c0ec279`. Its published coverage blob `511ac3b20ffd578a35f0949cbce5f7d3871f7d82` confirms ALL THREE g8/L1 anchors have benchmark1 plus pilot16 only, not refinement/heldout. Planning NOT_RUN fields are historical; actual_stages/actual_n_by_stage give current allocation.

M=N4096, fresh joint fullrange signed INT8 W/x, p1.7e-6 only, `wx_pud_hierarchical_checked_tree/canonical_full_tree_v1`, balanced growing role widths, complete signed products and ALL reductions in PUM. L1 means first check after one complete product, all upper merges/root checked. T0/no retry/no clipping, atomic accepted DATA+CHECK commit; DUE or unmaterializable replacement returns the entire ORIGINAL raw tuple, no partial patches/gold.

Use the actual frozen matrices; expected catalogue hashes (split/report any different variant, never force a match):
- SEC: t1/r2, matrix SHA256 `4173ede8b082cbd22c5b8dd8e1b9c2b1585ab3234d8282778545461bd4e89a9b`, source role bits[8,8,8,8,8,8,8,8,11,13], root role bits[28,28,28,28,28,28,28,28,31,33].
- DEC: t2/r4, matrix SHA256 `840f3fa7798e18ab4cdc7319064cbb22c366c574f93ad0a608c1307629d8e708`, source role bits[8,8,8,8,8,8,8,8,13,13,13,13], root role bits[28,28,28,28,28,28,28,28,33,33,33,33].
- TEC: t3/r6, matrix SHA256 `541f4d95ef5d60cf867f16c0bcf418483a780cb3e6dcb048f7fe35ac2681e0bc`, source role bits[8,8,8,8,8,8,8,8,13,13,13,13,13,13], root role bits[28,28,28,28,28,28,28,28,33,33,33,33,33,33].
All have4193792 structural checks and13 path stages. These are declarations to reconcile with actual code/format receipts, not newly measured timing. SEC is signed-slopes; DEC small-g is compact-prefix4; TEC is the qualified compact6-row code. The six-family positive-moment DEC optimization is NOT applicable automatically to this compact g8 row.

Audit each existing pilot's16 frozen IDs (normally0..15 with original offsets), stage kept separate; benchmark1 is a gate and never adds to the16 denominator. Verify saved seed namespace/field maps against the immutable job/config; expected seed law is SHA256(canonical JSON [namespace,global_trial_id,field]), first8bytes big-endian uint64, fields W/x/data/check. Preserve actual integer seeds as integers/decimal strings, never float-round-trip values over2^53. Do not generate a guessed namespace. Pair only identities with verified common W/x and qualified semantic fault coupling; otherwise report unpaired marginals/explicit missing pair evidence. No old EXP31-03 n64 row, newer n128 or failed n2000 is pooled into these pilots.

Original fault model, not reinjected here: IID per one active-bitline MAJ3 sense result, DATA/CHECK products/adds/all upper merges faultable; flip once and consistently restore all3 destructive operand cells, persisting until overwrite. W/x/control, COPY/MOV/NOT, capture, external verifier/corrector/feedback are healthy but charged. Same logical masks after feedback do not imply same numeric errors: each producer's actual operands/state remain separate.

Keep full received/committed signed fields and original growing-width/matrix identities. Independent reference residual/square/syndrome arithmetic is arbitrary precision or exactly proved, not inferred from source/root storage alone. No new return slicing, source encoding or code variant. Root DATA28/compact CHECK33 fits the declared40bit transport only if the actual binding/spec/hash agrees; solver intermediates still need independent proof. Never bind DEC64/51bit to the40bit reference.

#### Required ledger, measurements and decision criteria

1. **Availability and status:** verify16 complete records/code, no duplicate replay credit, stage/profile/input/seed/graph/policy identities and sample completeness. Preserve missing/infrastructure status without filling clean values. M0 natural no-check, M1 protected computation/correction-off diagnostic and P0 actual correction are distinct; deduplicated M0/shared fixtures are not extra independent samples.
2. **Quality and actual paths:** recompute final root e and10000*sum(e²)<=sum(gold²),2500*sum(e²)<=sum(gold²),10000*sum(e²)<=9*sum(gold²); zero reference requires e0. Keep actual exact/DUE/miscorrection/valid-wrong labels, final error tails and norm, with n16 exploratory scope. Pair SEC–DEC and DEC–TEC outcomes only after identity validation: both pass/only-left/only-right/neither for each epsilon, plus continuous residual differences. No paired table or significance claim reconstructed from marginal counts; no99% certificate even at16/16.
3. **Harm is committed state:** where retained records support it, distinguish mathematical miscorrection/wrong candidate BEFORE physical fit from `published_wrong_tuples`, actual replacement/innovation/commit and final DATA harm. Materialization failure falls back to raw and cannot be counted as a harmful write merely from a rejected candidate. If node-level attribution is absent, mark it unavailable instead of re-running the producer.
4. **Cost at matched scope:** actual MAJ/source/reset/normal terms, alarms/CORRECTED, true repairs where available, changed DATA/CHECK and full-feedback bytes. Show available M0/M1/P0 MODEL makespans and net P0-M1 only for matching profile/clock/queue/transport/resource hashes. The current run timed DEC64/L1 heldout, not these g8 pilots: absent g8 timing is OPEN, never interpolated from DEC64 or historical n64. P0-M1 is an overlap-dependent net critical-path difference, not summed solver service. Keep cold R=KW generation separate from fixed-W cost amortization; do not turn amortization into fixed-W quality measurements.
5. **Circuit binding:** existing generic g8 shared/pipeline SEC92122/96962 and DEC205896/218764; TEC pipeline358513 are source-backed references. Bind only when actual transport40/queue16/matrix/solver/spec/source/netlist/recipe/tool constraints match. No new synthesis; no DEC midpoint estimate. Distinguish fresh4DEC variants from6hash-verified reused SEC/TEC variants, generic unweighted1-bit cells from PDK/native/achievedMHz. Do not infer DEC64 area or total Pareto qualification from a g8 reference.
6. **Small policy/reference appendix only:** use declared positive-moment g16 H=[i^a|-I4],a0..3,i1..16 for the three reported controls: (i) exact DATA + CHECK errors(1,1,1,0): ordinary DEC creates DATA1+1; four-check radius-one returns original exact DATA; (ii) DATA1=DATA2=1,healthy checks: DEC heals both while radius-one refuses and retains DATA error; (iii) DATA1=1,CHECK2=CHECK3=1: DEC aliases, radius-one refuses but still keeps wrong raw DATA. Label them tuple-level, NOT sampled MAJ frequencies or compact-g8 policy results. Show fixed-pivot/check-pair and zero-amplitude support-dedup invariants if receipts exist; use full four-row rechecks and legal replacement tests, not delta-width limits.
7. **Optimization applicability:** identify moment-family profiles separately (g16/32/64), with required exact-divisibility/locator bounds/full-state/status equivalence before any six-family solver claim. Fewer candidate families are not cycles/area. The structured solver preserves original DEC aliases and does not cure DEC64's excluded quality. This task does not implement a new engine/policy, evaluate counterfactual downstream outputs from copied errors, or claim a whole-GEMV policy rate.

Success is an identity-correct comparison ledger plus explicit compatibility/missing-evidence findings. Any source/seed/width/count mismatch blocks paired/area transfer; publish FAIL/PARTIAL rather than invented values. A DEC admission decision still needs its OWN qualified fresh confirmation and compatible cost. If pilots already make a useful region plausible, choose a later fixed experiment from those actual records; if timing or anchor identity is absent, name the exact missing slice. Candidate-response comparisons do not require a new probability-superiority test unless a success-probability advantage is claimed. Neither this audit nor a control corpus qualifies a global best cell among234.

#### Required future path

`30_experiments/runs/EXP-20261102-01_g8_anchor_ledger/<unique-audit-id>/`

manifest/approved-slice and source/profile/matrix/graph/seed identities; artifact_availability_and_binding.json; selected_existing_ids.csv; stage_separate_quality_and_pairs.csv; actual_commit_vs_candidate.csv where observable; cost_and_generic_area_compatibility.csv; local_policy_controls.json; moment_solver_applicability.md; missing_fields_resources.json; RESULT_ANALYSIS.md and reproduction/figure scripts with lossless original references. Status remains PROPOSED; all prior partial/negative results and proposals remain intact.

---

### EXP-20261103-01 — One saved DEC trace: ordered, sharded and node-ready commit

**실제 read-only audit 완료 / PARTIAL_RECONSTRUCTABILITY_GATE — 2026-11-03 23:27KST.** [실행 코드](2026-11-03_node_ready_trace_audit/README.md), [감사 결과](runs/EXP-20261103-01_node_ready_trace_audit/audit_20261103T232733_782496+0900/RESULT_ANALYSIS.md). 원본183296개 sparse event와 V/A/W, DEC support·feedback·저장 root를 검증했다. finite physical payload/destination/handshake 근거가 없어 세 정책 실제 timing 비교는 UNIDENTIFIABLE로 보존한다. 새 MC/producer/RTL0이며 아래 제안은 역사적 범위다.


- **Status:** PROPOSED
- **Priority:** HIGH — one smallest task shared by all2026-11-03 passes, with a2×8 sharded comparator added to the same audit, not a new sweep.
- **Decision question:** At identical hardware resources, how much last-root latency is attributable to avoidable global retirement order, versus alarm work, ports, live-result capacity or the true dependency path? Can all complete internal publications and consumer identities remain equal under changed retirement?
- **Related:** [2026-11-03 synthesis](../10_workspace/nightly/2026-11-03_04_summary_node_ready_commit_and_owned_state.md), CURRENT-linked [technical Markdown](../기타/PIEC_Design_Verification_20261102.md) and [evidence guide](../기타/README.md). The guide's cfc67a1705060da20bbb585d13db487bc9c60e8e is a source-review anchor, not a new sampling commit.
- **Executor/approval:** user's VS Code Codex/Linux after daytime approval, in a new read-only audit output. No new MC, producer launch/replay, active-run polling/control, resource transition, SEC queue change, automatic scheduler, RTL synthesis, native/GPU/model run or engine-count sweep. Never modify live DEC/queued SEC source, locks, frozen samples, scenarios or outputs. This is not authorization to start a competing background job.
- **Host policy:** overall/stage/tool wall-time caps=null, per latest November2 user instruction; runtime estimates are informational, not admission/truncation rules. Use one single-thread worker and reserve a logical CPU; host worker count is not hardware engine count. No fixed RAM/AS cap is introduced; use streaming/implicit DAG and report actual RSS (working-set estimate initially OPEN). Keep output<=1GiB/free disk>=20GiB safeguards and original evidence read-only. Resource/validation/user-cancel failures preserve PARTIAL; no automatic retry/resume. Runtime UNKNOWN until reconstruction benchmark; record actual wall time without dropping approved work because it is slow.

#### Exact one-trace configuration, fault identity and precision

Select the already COMPLETE n1 benchmark DEC g4/L1 in the closed run:
`30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/`.
It is the technical document's record with V8387584 normal requests,A19088 alarms,isolated workW168261cycles. Identify its unique frozen benchmark/job/trial0 and source/record hashes before replay. Original sampling source b5868c0 remains provenance; do not use a new/live binary implicitly. If the documented record cannot be uniquely located/hash-qualified, report NOT_IDENTIFIED and stop; do not choose a convenient or low-alarm replacement.

M=N4096, fresh signed fullrange INT8 W/x, DEC t2/r4,g4,L1, `wx_pud_hierarchical_checked_tree/canonical_full_tree_v1`, complete products and ALL balanced growing-width PUM reductions, all upper/root checks,T0,no retry/clipping/gold substitution, whole ORIGINAL raw DATA+CHECK on DUE/unmaterializable replacement, atomic accepted whole-tuple commit.

Expected compact-prefix4 K:
[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]],
H=[K|-I4],R=KW. Bind to the actual frozen matrix hash and preserve source role bits DATA8/check10,11,11,11; root DATA28/check30,31,31,31. Logical root235bits differs from8fields×40=320bit transport plus metadata. Preserve all actual intermediate/captured/committed widths, legal replacements and signed exact decoder arithmetic; no narrowing, wrap or new threshold. BigInt/Python int reference handles arbitrary received-word and norm tests independently of transport width.

Original fault law: homogeneous IID p1.7e-6 per active-bitline MAJ3 sense result; one flip restores consistently to all3 destructive operand cells and persists until overwrite. All DATA/CHECK product/add/upper-merge MAJs are faultable; W/x/R/control,COPY/MOV/NOT,capture,external corrector/feedback are healthy but costed. Audit reuses EXACT original source/input/code/graph/local-operation/semantic role-bitline fault samples. Preserve saved integer seeds/namespaces/offsets losslessly, but equal seed alone is insufficient. No new fault draws or copied numeric eta. A global scheduler-order RNG cursor needs a verified mapping to original semantic opportunities before paired value equivalence can be claimed.

Only one existing producer trace is used. Three timing policies are NOT three independent quality samples. No existing n16/n128/n2000 is pooled, no P99/population or99% certification from n1.

#### A. Reconstructability, value and progress gate

Require the original implicit DAG, all normal PASS requests, arithmetic node/group/interval/depth/K/width/version IDs, raw/candidate/committed whole tuples or lossless reconstruction, intrinsic searched-candidate m and complete capture/response/commit/ACK conventions. If only V/A/W totals or root vectors exist, report HOL/value equivalence UNIDENTIFIABLE; do not invent arrival order, service times, missing PASS values or perform new producer replay to fill it.

Verify on tiny protocol controls before the large timing audit:
- Compact g4 DATA2 columnh=(-1,2,-2,2): intended E(10)+E(10)=E(20). Deliberately recycling A's live payload asE(11) givesE(21), syndrome0 and5% DATA error. Correct ownership/version binding must prevent that mutation.
- Individually correctable child CHECK residuals(-1,2,0,0) and(0,0,-2,0) must be repaired and fully ACKed before parent release. Premature DATA-only ready makes parent syndrome(1,-2,2,0), then DATA2 error estimate-1/CHECK3-2 yields wrongE(21); proper full ACK yieldsE(20). Test all1/2/3% integer comparisons.
- Preserve original whole raw tuple after tentative failure/fit rejection; no partial CHECK patch leaks. Late/stale responses cannot hit a reused slot generation or a changed epoch.
- Two occupied child-result slots plus a distinct-parent-destination allocation can deadlock even with free descriptor credits; validate a resource-legal destination plan or report the gap. Descriptor ACK is not last-use of a child payload.
- Three independent jobs A(group0),B(group1),C(group0), ready40/2/3,one-cycle commit: global ACK41/42/43,2-shard41/3/42,node-ready41/3/4. All same-shard negative control exposes8/4 usable credits in2×8/4×4; a one-empty-slot8-ring must not be silently counted as8usable.
- Complete seven-node two-alarm/one-alarm DAG controls from the reports: recompute parent readiness; earlier internal ACK need not reduce final root time. These are deterministic MODEL/protocol controls, not injected control-fault classes or observed source defects.

For the actual trace, compare every complete publication and parent consumption keyed by epoch/group/node/interval/code/format/version, plus final roots/exact/1/2/3% norm decisions. A root hash alone cannot excuse compensating internal mismatches. Gold remains offline scoring, never scheduling or decoder input.

#### B. Three fixed-resource timing policies

All use1 normal lane (latency1,II1),1 shared exact alarm core (isolated response m+3,next-accept spacing m+4),16 USABLE request descriptors and the SAME original capture/feedback/ACK/PUM/MAT/port resources and baseline event convention. Include any engine output hold separately. No hypothetical extra bandwidth, dropped requests, hidden retry, unchecked merge, skipped arithmetic or free feedback.

1. **Global ordered baseline:** issue-order retirement/reclaim as the qualified original ring, with declared same-cycle ACK/credit convention.
2. **Two ordered shards:**2×8 usable credits, group-affine route group_id mod2, same shared services, each shard FIFO; commit round-robin among currently completed eligible heads. No within-shard bypass, no future service/status knowledge. Count fragmented/stranded credits.
3. **Tagged node-ready:** pooled16 credits with safe free-list/tag generations; commit oldest-issued CURRENTLY completed resource-eligible request. Do not use future m/PASS labels/gold. Every parent waits for both exact coherent child versions through full feedback ACK.

Regenerate producer offers/admission/normal/alarm starts/commit/ACKs/PARENT readiness for each policy; do not freeze baseline arrival timestamps. Offline engine may use saved m only to determine when a started operation will complete; arbitration cannot see future results. Preserve deterministic tie-breaking, nonpreemptive service and fairness.

Live payload, requests, pending alarms/responses and destinations are DIFFERENT capacities/lifetimes. Use the SAME measured/declared storage budget for all three policies and charge versions/tags/extra state. If original live-result allocation cannot be reconstructed, restrict conclusions to a clearly named conditional model; no fixed-resource performance claim. The proposed depth-first H+2 arena is a separate capacity/reference control, not a fourth implementation or a free replacement for the baseline.

#### C. Metrics, success and decision changes

Report one paired last-root commit/makespan and delta%, per-node progress, blocked-completed/HOL cycles, offered-ready versus admitted rates, descriptor occupancy/release/peak, live-child bytes/lifetimes/peak, stranded shard credits, alarm idle/busy/holds, capture/feedback port stalls, destination waits, final drain and critical path. Keep normal/solve/commit work separate from net latency. One trace provides no stable P99 or population mean; do not multiply generic cell anchors into a new area/clock result.

Pass requires exact trace/node/fault identities and full publication/consumption equality, unchanged final quality, complete resource accounting, exactly-once processing, no stale/partial DUE publication, no loss/deadlock and true usable-credit counts. A mismatch/deadlock/insufficient handshake evidence is FAIL/PARTIAL/UNVERIFIED, not a speedup result. Keep original trace/sample count unchanged.

If sharding/node-ready reduces the LAST ROOT under matched resources, ordering is a concrete later RTL/control candidate; charge new tag/arbiter/storage area before selection. If only internal nodes advance, retain the same last-root conclusion. If core/ports/critical ancestry or live storage dominate, address the observed bottleneck rather than infer more engines from request count. Credit fragmentation may make sharding worse; retain that negative result. Proven same-output scheduling cannot improve a quality-excluded cell or invent new99% evidence. Changed arithmetic/mapping/width/fault law/guard becomes a separate qualified experiment.

#### Required future output path

`30_experiments/runs/EXP-20261103-01_node_ready_trace_audit/<unique-audit-id>/`

approved-slice/config and original source/profile/record/semantic-fault hashes; trace_identity_and_reconstructability.json; protocol_controls.json; complete publication/consumer equality receipt or exact missing granularity; three_policy_timeline_metrics.csv; credit_payload_destination_accounting.csv; critical_path_and_last_root.json; resources_and_missing_fields.json; RESULT_ANALYSIS.md and reproducible scheduler/figure scripts with lossless references. Do not duplicate dense raw source data. All requested artifacts are future outputs; status remains PROPOSED.



---

### EXP-20261104-01 — Emitted L12 arithmetic/feedback contract audit

- **Status:** PROPOSED
- **Priority:** HIGH — the single next task shared by the 2026-11-04 Explore, Stress and Alternatives passes.
- **Decision question:** Does the actual saved MAT16 L12 program implement the same faulted-state integer/projection and full-tuple return semantics as its reliability reference? Should the next qualified design retain a documented finite-word variant, use strict closed widths, or investigate the 96/192 layout to avoid a 33-bit stored result?
- **Related:** [nightly synthesis](../10_workspace/nightly/2026-11-04_04_summary_l12_arithmetic_contract_gate.md); CURRENT-linked [native VSC specification](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [native README](2026-11-03_gem5_cimd_mat16_gemv/README.md), [MAT16 handoff](../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md), [user-selected family](../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval. Read frozen, already saved graph/layout/lowering/reference/return artifacts; perform static joins and small exact controls only. No native run, rebuild, MC, synthesis, live polling, new trace production, automatic retry/resume or scheduler action. Do not modify the active EXP-20261103-02 build, previous EXP-20261103-01 results, DEC/SEC sources/samples/locks/queues or resource policies.
- **Dependencies:** an immutable artifact export from the actual EXP-20261103-02 run identifying source/patch/compiler/config and emitted guest arithmetic graph, field/row layout, ADD and capture/decoder-fit/feedback code. Bind the export to its actual source inventory and graph/layout hashes. The published launch implementation commit4cd4293 and gem5-CIMD pin f430790813eaefdd092335f1a03c632cb6c53a85 are provenance anchors, not proof of the emitted arithmetic. No simulator completion is required merely to inspect saved static artifacts. If the export or contract granularity is absent, preserve PARTIAL / NOT_AVAILABLE with exact missing fields; do not build, rerun, infer behavior from p0 or inspect mutable cache/live state to fill it.

#### Fixed configuration, fault scope and precision

M=N4096, signed INT8 W/x, g4, DEC t2/r4, exact T0, healthy exact host R=KW, complete products and all reduction in PuD, every constructed parent after the first check checked, no retry. DUE or unmaterializable correction returns the whole ORIGINAL raw DATA+CHECK tuple; full coherent physical feedback precedes parent use.

Use the source compact matrix:
K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4].
Match the actual matrix hash (VSC expected SHA256 72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083), symbol order, exact integer decoder and fit policy; no matrix substitution or modular decoder.

Primary target is the actual emitted version of proposed_mat120_tile240_firstL12_online_temporal_v1:
120 terms/MAT,240/tile,17 full tiles+16 tail; each12 leaf is8+4; ten12 leaves/half paired adjacently with odd carry; tile-count temporal carries and final k-order left fold. Tail16 is12+4, both checked, with charged even-to-odd movement and valid masks. Require exact interval/child/role/version IDs. If the emitted graph differs, describe and hash that actual variant before applying any count oracle.

Source role bits=[8,8,8,8,10,11,11,11], full-product bits b0=[16,16,16,16,18,19,19,19]. Nominal stored node width b_nom(q)=b0+ceil(log2(q)). Strict unrestricted merge closure is b_v=1+max(b_left,b_right) per role after sign extension; fit every raw/corrected publication to its assigned format. Decoder arithmetic and norm comparisons use Python int/BigInt or independently proved exact bounds; do not conflate them with 40-bit transport.

Reliability model remains homogeneous IID p1.7e-6 per active-bitline MAJ3 sense result, destructive restore consistently into all3 cells, effect retained until overwrite. DATA/CHECK product/add/upper-merge MAJs are faultable. W/x/R/control,COPY/MOV/NOT,capture,separate corrector and feedback are healthy but costed. This audit draws **zero** MAJ faults and proves no physical p or reachability. Width/padding/graph changes can change opportunities, projection and decoder decisions.

Typed-state controls deliberately replace the received child tuples at the two checked nodes [0,96) and [96,120), BEFORE their DEC decision. Raw-DUE persistence then carries those complete values to the120-term merge and later ancestors; all later arithmetic/control is healthy with no additional injected event. These are algebraic over-radius interface controls, not new empirical fault classes, new seeds or realizations of the IID law.

#### A. Static contract table

For every emitted arithmetic edge/role, join child IDs/intervals and physical values with:
operand sign extension; effective ADD/operator/padded width; intermediate carry/high bits; each truncation/wrap/projection point; stored raw width; capture serialization; decoder input/fit; complete physical feedback width; and the exact values the parent consumes. Distinguish stored field, operator, scratch, transport and fault-active width. A 32-bit ADD or 40-bit packet alone does not identify the publication contract.

Compute exact signed child-range sum extrema and parent representable range. Classify CLOSED, EXPLICIT_WRAP, REACHABLE_RANGE_PROVED or UNKNOWN, with evidence for each. A clean-range/p0 argument is not a faulted returned-state proof. Explicit finite-word behavior is a named variant, not automatically a bug. Undocumented narrowing or implementation-versus-declared mismatch is a failed contract gate.

Use the small shared DAG (4096 products/4095 additions per group), then verify mapping/role/version coverage for all1024 groups/256 output bundles without generating a full simulator trace. Report missing group-specific mapping as UNKNOWN. Include L4/L8 specified 128/256 balanced trees as static controls.

Only for the matching original L12 graph, expected oracles are:
342 checked leaves,683 checked nodes/group,699392/GEMV; height14/root3840+256;37 immediate nominal gaps (34×96+24,12+4,240+16,3840+256);69 recursively widened nodes (67 gain1bit/role,2 gain2). Strict root DATA30×4,CHECK32/33/33/33=251 useful bits, versus nominal235 and fixed8×40=320 transport bits.

Add ONE static counter-layout column, not another implementation/run:
96 terms/MAT,192/tile,21 full tiles+64; full halves eight12 leaves; tail64=48+16,48=four12 leaves,16=12+4. Pair adjacent tile roots by rounds / fold final smaller suffix first. Expected height13/root3072+1024,5 widened joins (spans16/64/256/1024/4096),root DATA29×4,CHECK31/32/32/32=243bits; same342/683 checked counts,127 different checked interval/child keys.22 versus18 tile iterations and75% versus93.75% full-MAT useful columns. Recount source/valid-mask/MOV/frontier/allocation requirements statically; no native latency or area estimate from payload alone.

#### B. Mandatory exact controls and sample contract

No MC, statistical trials or new RNG namespace. Enumerate all target graph edges/roles; run each deterministic control once and preserve exact input/output/decision receipts. Never select a favorable saved producer or count controls/policies as independent quality samples.

1. Explore boundary pair, tuple order4 DATA then4 CHECK:
A=(4194303,0,0,0;1,1,0,0),
B=(1,0,0,0;1,0,1,0).
Both children, strict parent and nominal23-bit wrapped parent are DUE under exact DEC. Check full original raw return and different syndromes/values.
2. Strong Stress control: D=2^22,n=(0,1,1,1),v=K*n=(-3,1,1,-2).
A96=((D-1)*n;-D*v), B24=(n;0).
Both fit nominal child words and have no <=2-symbol exact solution. Strict parent=(D*n;-D*v) is DUE, syndrome2D*v. Explicit independent signed23 DATA projection gives(-D*n;-D*v), syndrome0/PASS. CHECK fields already fit. Verify all one/two-support candidates with exact divisibility and all4 equations; zero syndrome is PASS.
3. Legal nonzero downstream fixture, stored sparsely as a descriptor rather than allocating a dense GEMV: x=-128 everywhere; affected first-group W row0=0,rows1..3=-128 on first64 terms and0 otherwise; rows4..403=-64 throughout; all other W=0; healthy R=KW. Gold c=2^20 on the3 affected outputs and32c on400 background outputs. Later affected-group sibling tuples are valid0. Whole raw continuation yields strict +D*n versus wrapped -D*n. Gold norm2=409603*c^2; errors2=27*c^2 versus75*c^2. Exact test10000*error2<=k^2*goldNorm2 for k=1,2,3: strict passes all, wrap fails1% only. Store root tuples and nonzero norm. This is a contract witness, not a probability or physical-fault trace.
4. Clean signed/cancellation/extrema/unequal-width addition and <=2-symbol DEC correction controls; raw snapshot remains immutable after failed fit; complete DATA+CHECK/high parts, owner/epoch and neighboring CHECK group survive serialization/return. Prove no host candidate is silently narrowed at feedback.
5. Exact low/high reference only, X=rho+2^w*h,0<=rho<2^w,w23: +2^21+2^21 has unsigned carry0/high0 but signed low interpretation is negative; -2^22-1 reconstructs -4194305; adding two extended -2^23 values needs high=-2. A carry/sticky-overflow flag alone is insufficient. Any split high parts are existing symbol information, not healthy extra parity; no new microprogram is built.
6. Negative modular shortcut: at w23, top-bit singleton errors in DATA1 and CHECK0 have equal H syndromes mod2^w. Do not reuse the exact integer DEC proof for ordinary wrapping.

#### Metrics, success/failure and decision criteria

Required metrics: graph/interval coverage and hashes; gap count by edge type; emitted closed/wrapped/proved/unknown boundaries; role-specific operand/operator/raw/candidate/feedback widths; exact control decisions/full publications/root indicators; logical summed traffic versus physical packet fields; static max live rows/high-plane/carry/movement obligations or explicit UNKNOWN; and a compatibility checklist for input,K,DAG,primitive/fault opportunities,local order,decoder/fit/full feedback and scoring.

PASS_STATIC_CONTRACT requires complete mapping/evidence, reproduction of the actual declared arithmetic/return semantics and all controls consistent with that contract. Confirming intentional wrap can pass the audit while fault-reference transfer remains OPEN. Record FAIL_CONTRACT for an implementation/declaration disagreement; PARTIAL/UNKNOWN for unavailable artifacts or unresolved boundaries. Do not rewrite either as native success.

Decision changes:
- If actual wider operators and publication already retain all required high bits, record that result; no width patch merely because the typed wrap counterexample exists.
- If nominal wrap is intentional and mirrored end to end, keep that labeled finite-word variant and require its own qualified reliability graph. p0, count equality and upper checks do not transfer old outcomes.
- If strict integer behavior is intended but lost, propose a separately approved width/full-return correction; neither silently patch the running build nor discard raw DUE.
- If33-bit support is the actual binding interface/row cost,96/192 becomes a conditional layout candidate;22 tiles/movement/barriers may outweigh its narrower root. No latency/quality winner is declared by this audit.
- Exact split carry is a backend option only if actual operation/row/return costs justify it; a changed carry microprogram has a changed fault graph.
- Missing old-to-native fault coupling remains OPEN even after a width PASS. Native p0 work may progress independently with its existing MODEL/PROXY labels.

#### Resources and required output

Static CPU task: one single-thread worker, reserve one logical CPU; no fixed RAM/AS cap, streaming shared DAG. Expected computation for the small reconstructed graphs/BigInt controls is seconds to minutes and modest memory; actual artifact parsing/export cost and peak RSS are UNKNOWN until measured. Estimates are informational. Overall/stage/tool wall-time caps=null. Output<=1GiB and free disk>=20GiB guards; preserve completed evidence on resource/validation/cancel failure, no automatic retry/resume.

Required future directory:
`30_experiments/runs/EXP-20261104-01_l12_arithmetic_contract_audit/<unique-audit-id>/`

Include config/approval slice,source_graph_layout_manifest.json,edge_width_contract.csv,contract_classification.json,typed_controls.json,root_quality_witness.json,counterlayout_96_192.json,return_fit_and_fault_compatibility.json,resource_and_missing_evidence.json,RESULT_ANALYSIS.md,reproduction command and compact exact audit scripts. Reference immutable originals by hash; no build/cache/raw trace duplication. All these are future artifacts. No99% quality, native speedup, hardware area or physical reachability claim is granted by the proposal.


---

### EXP-20261105-01 — Saved decode capture-to-endpoint metric contract audit

- **Status:** PROPOSED
- **Priority:** HIGH — one offline audit shared by all 2026-11-05 passes; no new fault campaign.
- **Decision question:** Which raw-accumulator and actual projection-output metrics can be attached reproducibly to the saved OPT decode bank and the g4/L4,L8,L12 comparison? Do saved scale/bias, conversion order and clean output evidence support an actual endpoint reference, or must endpoint agreement remain OPEN? What would justify a later matched-resource r4/r5/radius1 comparison?
- **Related:** [synthesis](../10_workspace/nightly/2026-11-05_04_summary_decode_endpoint_contract_gate.md), CURRENT-linked [capture contract](real_int8_wx_capture/DECODE_README.md), [results](real_int8_wx_capture/RESULTS_DECODE_20261104.md), [evidence access/restore guide](real_int8_wx_capture/evidence/README.md), [D31 baseline](../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval; model-free CPU/read-only analysis of already saved evidence. No new capture, GPU inference, CUDA endpoint execution, MC, producer/native replay, gem5/build/RTL/synthesis, live-run polling or scheduler. Do not touch the active event-repaired gem5 run, old DEC/SEC sources/samples/locks, EXP-20261104-01 PROPOSED L12 audit or historical results. The endpoint audit does not block valid scoped raw-INT reporting and does not approve any code change.

#### Immutable inputs and exact scope

Target capture: capture_decode_full_20261104T105323_489142Z.
Producer manifest SHA256: 6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae.
Modules, in fixed reporting order:
layer0_q_proj,layer0_out_proj,layer15_q_proj,layer15_out_proj,layer31_q_proj,layer31_out_proj.
Each has W[4096,4096] INT8,X[1000,4096] INT8,Y_ref[1000,4096] little-endian INT64,C-contiguous,W[out,in]. All18 external NPY files total321849600bytes including headers. Bind each original file hash, module key and common sample ID to the immutable manifest and saved quant metadata/buffers. The six modules share1000 decode IDs from32 prompts (31×32+8), not6000 independent prompts or fault trials.

Use the metadata archive and available verified arrays via the documented existing authorized data access; do not overwrite originals or clone a model/cache. Metadata-only access is a valid PARTIAL outcome with exact missing files. Confirm manifest-to-completion/validation links: the immutable producer's CAPTURED_PENDING_VALIDATION is historical; COMPLETE_REAL_W8A8_DECODE and its matching validator are the published completed evidence.

Source/model anchors from the capture records: SmoothQuant c61476d728e42ae0d8a35e7e78494edcac3237b5; torch-int 65266db1eadba5ca78941b789803929e6e6c6856; model revision21daf5a055136f5a86c8a8e03bb28ba9ecb3a953. Recover actual binary/container/GPU-arch/compiled dispatch/CUTLASS association from saved provenance; a source pin or synthetic native control alone does not prove every loaded module's actual epilogue. Read saved source snapshots only as needed for that targeted binding. Do not build, import/execute a CUDA extension, mount a new capture pipeline or rerun inference to fill missing evidence.

#### Baseline, fault model, injection location and persistence

Keep D31: M=N4096,signed INT8,DEC g4,t2/r4,L4/8/12,complete products and every reduction in PuD; DATA/CHECK MAT partition and sequential output bundles; healthy exact host R=KW; first-L plus all upper/root checks; T0,no retry,whole original raw DATA+CHECK on DUE/unmaterializable candidate; atomic full feedback before parent use.

K4=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]],H4=[K4|-I4].
DATA source8/CHECK10,11,11,11; full products DATA16/CHECK18,19. Preserve actual growing intermediate/capture/committed formats; nominal root DATA28/CHECK30,31,31,31 is a clean-width reference, not a proof for all faulted L12 states. Freeze each L's actual graph/width/decoder/fit/feedback IDs for future use; EXP-20261104-01 and old-to-native fault compatibility remain separate OPEN gates. Do not substitute L8/L16 for L12 or narrow widths using observed real-value ranges.

The intended future reliability law remains homogeneous IID p1.7e-6 per active-bitline MAJ3 output in all DATA/CHECK products/adds/upper merges; a flipped result restores consistently to all3 destructive cells and remains until overwrite. W/x/R,control,MOV/COPY/NOT,capture,separate corrector/feedback and offline endpoint are healthy assumptions,with cost charged in performance work. This is a transferred graph proxy,not calibrated physical MIMDRAM BER.

**This audit draws zero MAJ faults.** Typed controls below replace received CHECK coordinates at one declared checkpoint before exact decoding, then preserve the fully published tuple through healthy zero-sibling ancestors. They are over-radius algebraic interface fixtures,not single physical faults,MAJ-site realizations or new rate estimates. No persistent lane,shared-input,scale/control or endpoint fault is introduced.

#### A. Capture and actual endpoint contract

1. Verify18 file hashes/dtypes/shapes/layout,endian and W/module association; verify common sample/prompt/token-step ordering. Reuse recorded full INT64 validation as published evidence,with its receipt/hash. Do not repeat the enormous full XW^T computation or label a hash check a fresh full matmul audit.
2. Load actual saved quant buffers and post-load/forward metadata. Record values,shapes,dtypes,scalar conversion semantics and bias for each module; never invent absent scales. Verify how q attention scaling is already represented so it is not applied twice.
3. Bind raw Y_ref=X_INT64 W_INT64^T before bias/scaling/rounding to the actual endpoint F_m. Source-reported q_proj is INT8-output; out_proj is FP32-output with bias. Verify the actual saved parameters/dispatch rather than replacing them with generic per-channel or ideal ONNX semantics.
4. Implement an offline CPU semantic reference only for operations whose actual order/range/rounding/clamp/conversion are evidenced. Distinguish accumulator→floating conversion,scalar types,multiply/add versus fused operation,bias handling,output conversion and saturation. Do not silently replace it by exact real affine arithmetic plus one final rounding.
5. If stored actual clean endpoint outputs and adequate executed-path evidence exist,compare all available matching outputs exactly (INT8 values/FP32 bit patterns),report mismatch count and examples. A source-only reconstruction is SOURCE_REFERENCE_ONLY; runtime agreement remains OPEN if outputs,binary association or exact semantics are missing. Approximate agreement/tolerance alone is not an exact-endpoint certificate. Do not launch new GPU calls to close this gap.
6. Stream all6000 existing clean vectors/24576000 raw output coordinates through the qualified reference where available. Record module/sample norms,absolute ranges,raw and endpoint vector-norm-zero counts,saturation counts and one-sided boundary margins. Compute ideal-affine or nearest-clamp margins only under that explicitly qualified map; otherwise label them conditional/UNKNOWN. Endpoint agreement is per identified module/path,not a blanket model claim.

#### B. Frozen metric and denominator table

Raw relativeL2 at1/2/3% remains the primary user criterion. Endpoint1/2/3% is secondary diagnostic; no runtime threshold,T>0,clipping repair or accuracy guarantee follows. Keep exact/raw wrong accepted/miscorrection/DUE counters separate even when saturation hides an output error. Raw-DUE can be numerically successful; no censoring or automatic failure solely from DUE.

For future new records, define norm0 relative values as UNDEFINED,report absolute errors separately,and propose exact equality as the conservative zero-gold success rule in a separately labeled stratum; daytime review must freeze it before sampling. Never retrofit older frozen denominators or add a hidden denominator floor.

Reference future bank target: for each module/L,the uniform-over1000-captured-steps mixture conditional on those fixed W/X,with independent sample-ID draws with replacement and fresh fault draws if a later campaign is separately approved. Prompt-uniform weighting is a separately named sensitivity;31 prompts have32steps and the last8,so it is not the same estimand. No fresh seed/namespace or MC sample count is allocated here.

A fixed round-robin/stratified design needs its own uncertainty treatment. Do not pool six modules as independent prompts or multiply their marginal bank rates to infer joint success. A proposed six-module joint endpoint event must associate all six module results by the same trial/sample ID and specify the joint fault law; it is not a faulted-autoregressive trajectory or whole OPT accuracy/PPL result. Keep pointwise versus simultaneous confidence and exploratory versus independent fixed confirmation distinct. No existing fixed2000 job is shortened.

#### C. Fixed exact controls — no bank fault measurements

Run each fixed control once,store full tuples/decisions/raw and endpoint errors,do not count these as statistical successes.

1. H4 alias: clean=(382,0,0,0;382,382,1146,764); received O=(382,0,0,0;383,383,1149,764). Three CHECK errors(+1,+1,+3,0) give s4=(-1,-1,-3,0). Unique radius2 estimate DATA0=-1,CHECK3=-2 publishes E4(383),zero syndrome. All values fit. Healthy zero siblings preserve the wrong codeword.
2. Synthetic binary-exact endpoint,not actual OPT metadata: F(v)=INT8_clamp(RNE(257v/65536)),bias0. F(382)=1,F(383)=2,raw error1/382≈.2617801% passes1/2/3%; endpoint error100%. Gold margin gives strict sufficient raw radius R<130/257; error1 is outside it. Also retain the200/300→127 saturation countercontrol.
3. Identical-observation two-truth control: O above can instead arise from true E4(383) with DATA0−1/CHECK3−2. A veto based only on O,K,F returning raw to avoid the first-world patch loses this valid double-error repair. No runtime endpoint veto is implemented.
4. FP32-order control: y=2^24+1,y_hat=y+1,a1,b=-2^24+1. Exact affine outputs2/3; accumulator-first RN32 then RN32 addition gives1/3. This is legal INT32/raw-root magnitude and an offline arithmetic-order example,not a loaded parameter/binary defect.
5. Approximate-path countercontrol:4096-vector y=(100,101,100,...),y_hat=y+2e0;norm2=40960201,error2=4. Identity-clamp endpoint keeps both below1%,but toy healthy logits selecting coordinates0/1 change argmax1→0. Never present it as an observed OPT token change.
6. Small probability controls: last-prompt-only failure gives step992/1000 vs prompt31/32; six disjoint10-ID failures yield six99% marginals but94%joint; with2000trials and four failures/module,coincident failures give1996joint successes,disjoint1976. These are constructed denominators,not capture outcomes.

Within the same lightweight reference audit,retain the proposed fifth-row controls only as mathematical fixtures:
K5=[K4;(2,3,-1,1)],H5=[K5|-I5].
All126 five-column minors must be nonzero (absolute1..52),distance6; exact radius2 corrects<=2 and rejects exactly3 erroneous coordinates relative to a fitting valid codeword. Verify independent full nine-coordinate support enumeration against the old mathematical core plus fifth-row/support/fit validation; no tentative patch may publish before all gates. No new decoder RTL or producer is implemented.

Gain: O plus healthy fifth764 is DUE and retains correct DATA382.
Four-error limit: same O plus fifth766 still miscorrects to E5(383).
Losing case: true E5(382),received DATA(383,1,0,0),old checks healthy,fifth765: r4 repairs but r5 has three errors and returns wrong raw DATA.
Inherited-DUE limit: zero intended DATA,child raw checks(2,2,3,0,0) and(-1,-1,0,2,0),both DUE; healthy parent checks(1,1,3,2,0) admits DATA0=-1/CHECK4=-2 and publishes valid wrong DATA0=1. Local triple detection is not a whole-GEMV no-SDC theorem. The extra CHECK must be an independent faultable PuD computation in any later implementation; this audit computes no new R5/MAJ graph.

#### Metrics, decision criteria and limits

Required per-module contract table: exact input/metadata/source/binary hashes,sample weights,actual parameter values/types,raw formula,actual F or reference-only definition,agreement scope/missing fields,norm0 policy,clean raw/endpoint norms,ranges,saturation/margins and all typed control receipts. Explicit fault_trials=0; all actual raw/endpoint fault-success rates,alarm mixes,latencies and accuracy/PPL remain OPEN.

PASS_CONTRACT_TABLE requires correct provenance/order/metric definitions and honest agreement labels. FULL_ENDPOINT_AGREEMENT requires actual recorded endpoint evidence and exact-semantic comparison for the stated range. Missing outputs/dispatch/parameters yields PARTIAL/OPEN,not fabricated equality; observed contradiction is FAIL with minimal fixture. A completed partial table can still be useful.

Decision changes:
- Verified actual F enables later residuals to be scored under a named endpoint without changing the raw criterion.
- Bias cancellation or requantization boundaries make raw-only interpretation insufficient for endpoint claims; actual clean margins alone do not supply a small fault-residual bound.
- Missing F/runtime evidence limits any later study to raw-INT or explicitly conditional source-reference endpoints.
- r5 is retained only as a conditional correct2/detect3 option; its new fault exposure,raw-DUE losses and finite-MAT cost need separate matched-resource qualification before adoption. Radius1 is a cheaper detection-biased comparator that sacrifices double repair. Endpoint veto is not selected.
- Nothing here establishes99%,physical fault reachability,old-to-native compatibility,full-model trajectory/accuracy or a native winner. L12 arithmetic audit remains separate; successful endpoint qualification does not close it.

#### Resource estimate and required future output

One CPU worker/thread,reserve one logical CPU; no GPU/model load. Streaming/mmap/chunked analysis over321849600bytes of arrays plus quant metadata and24576000 endpoint scalar evaluations; no full matrix multiplication. Expect modest working memory and I/O/epilogue time in seconds–minutes when the semantic reference is vectorizable; exact-reference/parser/runtime cost and peakRSS are UNKNOWN until measured. Estimates are informational. Overall/stage/tool wall-time caps=null; no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB guards. Preserve PARTIAL on unavailable data,resource/validation/cancel failure; no automatic retry/resume.

Required future directory:
`30_experiments/runs/EXP-20261105-01_decode_endpoint_contract_audit/<unique-audit-id>/`

Save config/approval slice,input_and_quant_manifest.json,endpoint_semantics_by_module.json,metric_contract.csv,clean_norm_zero_saturation_margin.csv,runtime_endpoint_agreement.json,typed_controls.json,r4_r5_controls.json,weighting_and_estimand.json,resources_and_missing_fields.json,RESULT_ANALYSIS.md,reproduction command and compact exact/IEEE reference scripts. Preserve source evidence by immutable references/hashes; do not duplicate original NPY/model/cache. All listed artifacts are future outputs. Status remains PROPOSED.


---

### EXP-20261106-01 — Saved-root L1/L2 paired quality and cost decision audit

- **Status:** PROPOSED

**2026-11-07 refinement — inputs are DONE; audit remains PROPOSED.** The final44000-case publication supersedes the old Nov6 RUNNING readiness snapshot. Published fixture cuts and the planned seed-key recipe have now been inspected;the remaining task is the executed binding/joint-record/repair-inclusive-cost and claim frontier audit below. The mean-quality target is not silently replaced by an all-fixture target. No new EXP ID,MC,dispatch policy or result-audit execution is created by this amendment.

- **Priority:** HIGH — one read-only follow-up shared by all 2026-11-06 passes; no additional fault samples.
- **Decision question:** For the completed ten-fixed-fixture equal-weight target,which mean,per-fixture/fixed-L-minimum and paired-gain claims are supported by the audited sampling law,and does a small whole-GEMV L1/L2 mixture save actual repair-inclusive cost within a covered policy family? Retain the original root-energy decomposition and causal limits.
- **Related:** [synthesis](../10_workspace/nightly/2026-11-06_04_summary_l1_l2_paired_decision_gate.md); directly CURRENT-linked [L1/L2 contract](2026-11-05_dec_g4_L1_L2_random_real/README.md), [published completed/reference results](publication/2026-11-05_execution_update/README.md), [D31 baseline](../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval, using immutable existing results only. No MC/producer rerun, extra seeds, replay to fill missing nodes, native/gem5/build/RTL/synthesis, source/parameter change, live polling loop, automatic retry/resume or scheduler. Preserve active L1/L2/native jobs and all original/failed/completed records.
- **Dependencies:** The L1/L2 campaign is published DONE44000/44000 and5500/5500jobs,completion2026-11-06 08:16:17KST. Use [the final export](publication/2026-11-06_local_L1_L2_and_gem5/README.md),its immutable source/config/seed/input/job/report bindings and existing matched costs. Verify that stable evidence at audit start;missing artifacts produce PARTIAL,not a request to poll/restart the completed campaign. Native P0_FULL remains a separate in-progress snapshot.
- **Publication boundary:** this nightly heartbeat authorizes this plan and summary. Later audit-output publication follows D35 and needs explicit task-specific approval if not included in the daytime request. Preserve all results locally even when publication is pending.

#### Exact scientific configuration and reused sample/seed contract

M=N4096,signed INT8 W/x,DEC t2/r4,g4,T0,healthy exact host R=KW. Complete signed products and ALL balanced/tree reduction remain in PuD. L1 checks immediately after each complete product;L2 after two complete products;all upper merges/root checked. Retain original128/MAT·256/tile graph and growing field formats for this comparison;no bitplane-checkpoint reinterpretation.

K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]],H=[K|-I4].
Bind actual compact profile/matrix SHA256 (expected72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083),binary/source/decoder/fit/graph hashes. DATA source8/CHECK10,11,11,11;products DATA16/CHECK18,19;clean nominal root DATA28/CHECK30,31,31,31. Preserve actual intermediate/raw/candidate/transport/commit formats and wrap rules;arbitrary-precision Python int/BigInt for independent norms,syndromes and cross terms. Do not narrow based on small actual values.

Fault model being audited: homogeneous IID p1.7e-6 per active-bitline logical MAJ3 output in DATA/CHECK products/adds/upper merges;destructive flipped result restored consistently into all3 cells and retained until overwrite. W/x/R storage,control,MOV/COPY/NOT/INIT,capture,separate corrector and feedback are healthy assumptions,with performance cost separately charged. No retry;DUE or unmaterializable candidate returns the entire ORIGINAL raw DATA+CHECK tuple;full atomic feedback precedes parent use. Logical C++ MAJ Monte Carlo is not native AP/AAP timing or calibrated physical MIMDRAM BER.

**New trials=0;new fault draws=0.** Reuse the complete predeclared2000-ID set per fixture/L and its original source/input/seed bindings. Expected campaign coverage:
- Ten fixed real fixtures×L1/2×2000=40000 cases,or20000 intended paired comparisons.
- Separate fresh-random cohort×L1/2×2000=4000 cases,or2000 intended paired comparisons.
- Total44000 cases/132000 M0/M1/P0 outputs;policies and L values are paired observations,not independent extra trials. Gold/control/benchmark/qualification do not enter n.

Real fixtures are EXACTLY the prior L4/8/12 ten selected pairs from the saved input manifest,not the entire1000-step bank and not handpicked failures/successes. Real seed namespace is real_decode_dec_g4_main_20261105_v1;new random namespace is dec_g4_L1_L2_fresh_random_20261105_v1 with W/x/DATA/CHECK fields per frozen recipe. Preserve uint64 seeds as lossless integers/strings and original job/fixture/rep IDs;do not regenerate using another RNG mapping.

Bind L1/L2 pairs by immutable fixture bytes/gold,seed records and logical ID. Same seed is a valid intended statistical coupling after marginal verification;it does NOT certify identical flips at common semantic MAJ sites or a pathwise multiplier cause. Actual prior L4/8/12 comparisons can be paired only after their fixture/rep/seed/source-semantic compatibility is verified. The OLD Nov2 random g4/L1/2/4/8 cohorts have different seeds:keep them unpaired references,not added n or McNemar pairs. Never pool heterogeneous fixed fixtures or fixed actual versus random populations.

M0 is natural DATA-only,M1 protected computation with correction disabled,P0 actual DEC. Verify M0/M1 DATA equality within each case and common M0 between each intended L1/L2 pair from saved vectors;do not assume equality from namespace labels. Different adapter/source versions may have different hashes:verify each frozen inventory and scientific compatibility rather than demand identical source bytes across campaigns.

#### A. Readiness, integrity and full paired table

1. Verify final receipt/status,exact declared IDs,DONE/return-code rules,source/build/end hashes,input/gold/seed bindings,CRC/hash/envelopes and exported-byte recovery. Preserve setup failures and exclude their zero-MC controls from confirmation. Missing/duplicate/truncated/changed records are integrity failures,not silently dropped or resampled trials.
2. Stream existing gold/M0/M1/P0 root vectors and exact E,Q;cross-check report metrics. Do not recompute W*x or rerun MAJ/decoder production. Use integer E=sum(P0-gold)^2,Q=sum(gold)^2 and inclusive cut10000E<=j^2Q for j1,2,3.
3. Preserve the ORIGINAL zero-norm classification. Completed actual L4/8/12 publication defines relative error only for Q>0 and excludes Q0 from cut n;exact counts stay separate. Read and retain the L1/L2 frozen rule rather than importing EXP-20261105-01's proposed future convention. Report total requested/completed/returned/defined/zero/invalid separately,with no hidden denominator floor or return-only censoring.
4. For each of ten real fixtures plus the separate random cohort,L,cut:report n,pass count/rate,exact count and pointwise one-sided95% exact Clopper-Pearson lower/upper. LCB>=.99 supports,UCB<.99 excludes,otherwise unresolved. The displayed two one-sided bounds are not a two-sided95% interval or simultaneous grid certificate.
5. For each valid L1/L2 pair and cut,report n11,n10(L1-only),n01(L2-only),n00,paired rate difference(n10-n01)/n,exact McNemar conditional discordant test and all undefined/unpaired IDs. McNemar tests equality of paired rates;it is not absolute99% certification. No bootstrap or new random seed is required. If a simultaneous/family claim is requested,it needs a predeclared separate adjustment;do not imply one from pointwise panels.
6. Add the already published real L4/8/12 per-fixture counts and new matched actual cross-L discordances only where original per-trial identity is available. Otherwise compare aggregates descriptively. Old random quality/MODEL/generic-cell results remain separately labeled named-population evidence.

#### B. Exact root-energy decomposition and causal limit

For a verified common baseline,
e0=M0-gold,d1=P0_L1-M0,d2=P0_L2-M0.
Check exactly for every paired record:
E_L=||e0||^2+||d_L||^2+2<e0,d_L>,
E1-E2=||d1||^2-||d2||^2+2<e0,d1-d2>.

Store innovations' energy and signed same-vector cross terms;report relativeL2=sqrt(E/Q),NMSE=E/Q,mean relativeL2,mean NMSE and sum(E)/sum(Q) under DIFFERENT names. Signed cross terms inside a single output vector describe real cancellation;averaging signed errors across trials/coordinates is not a success metric.

A common-baseline mismatch is FAIL_PAIRING/UNVERIFIED for that identity,not permission to force equality. Retain separate per-L identities diagnostically,with explicit source/fixture cause unresolved until evidence identifies it. Paired rate comparisons still require correct intended trial association.

CORRECTED/DUE/candidate miscorrected/wrong accepted/committed wrong are distinct counters. Zero DUE or many CORRECTED decisions do not establish true restoration. Final vectors,decoder totals or the cross-term identity do not locate first wrong publication,first product or a physical fault phase.

Only if ALREADY saved full-node controls match the fixture/profile/seed may a tiny additional static join compare committed children,healthy no-new-fault ADD reference,received raw,candidate,fit decision and physical published tuple. No new full-node generation/producer replay. Without those fields,first-escape/multiplier-origin frequencies stay UNIDENTIFIABLE. Even matching final seed is not a semantic-site fault coupling.

#### C. Fixed small controls within the same audit

These are deterministic received-state fixtures,not MAJ samples or new failure frequencies. Inject the stated tuples immediately before child exact DEC;preserve full publication and run healthy parent/zero-sibling continuation,no additional arithmetic fault.

Using E(d)=(d,0,0,0;d,d,3d,2d):
Araw=(1,0,0,0;0,0,3,2),gold E0;
Braw=(20,0,0,0;20,20,60,38),gold E20.
Coarse ADD then DEC has syndrome(1,1,0,2),error estimate DATA0=1/CHECK2=3,and returns E20.
Fine A DEC has syndrome(1,1,0,0),estimate CHECK0=-1/CHECK1=-1,publishes wrong E1;B corrects CHECK3=-2 to E20;parent PASSes E21. DUE count0 throughout,final5% error fails all1/2/3% cuts. Legal nonzero INT8 fixture:x0=x1=1,W(output0,k1)=20,other entries0. This is compound numeric corruption (A3symbols,B1),not a demonstrated native MAJ event or t2-guarantee violation.

Preserve a mixed-strength discriminator only as a static algebra fixture:
K6=[K;(2,3,-1,1);(1,3,1,-2)],H6=[K6|-I6].
All210 six-column minors nonzero (abs1..130),distance7. Append healthy extra checks(0,0) to A,(40,20) to B;exact radius3 first-frontier repair then projection to DATA+old4CHECK makes the upper DEC parent exact20. Losing control:true E6(0),received(1,0,0,0;1,0,0,0;2,1) has4 actual errors and TEC miscorrects to E6(1),while old r4 repairs. No new TEC producer,extra faultable CHECK stream,native mapping or counterfactual trial is synthesized from actual saved roots.

The optional exposure certificate may be recorded ONLY if actual predetermined per-role U_v,i and disjoint independent role footprint evidence already exist:
q_i=1-(1-p)^U_i,T3=P(at least3/8 exposed),
P(root wrong)<=sum_v T3<=p^3 sum_v e3(U_v).
No checkpoint independence is needed;within-node role independence/coverage,exact publication and completion are prerequisites. Count injected roles,not actual symbol-error probability;fault-selected post-event counts are not fixed U. Bound>.01 fails to certify;it is not a failure floor or a prerequisite for valid MC publication. Missing U leaves certificate OPEN,without blocking the paired table. Do not instrument/rerun a producer to fill it.

#### Cost attachment, decision changes and failure criteria

Attach only compatible ALREADY computed finite-service cost/traffic/normal/alarm/repair/feedback/drain evidence,with matched input/profile/matrix/transport/Q/service/area hashes. No new MODEL replay or synthesis. L1/L2 full-tree calls are8387584/4193280 per GEMV;numeric DATA+CHECK products33554432 and ADD33546240 are unchanged. Request-count ratio is not latency ratio. Generic g4 common40/Q16 circuit152334 is not native/PDK/achieved-clock evidence. Missing matched L1/L2 cost remains OPEN.

Decision rule:
- If L1/L2 supports primary1% on the named fixture(s),compare compatible added-GEMV latency,actual repair/feedback and total circuit cost;choose/report the nondominated conditional option,not a universal model default.
- If both qualify,prefer measured cost rather than minimum L by itself. If some fixture remains excluded/unresolved,do not hide it in a ten-fixture pooled mean.
- If neither qualifies for the named goal,retain those results;mixed-strength frontier is a separately approved candidate,not an automatic extension or proof of a physical multiplier failure floor.
- Random g8/L4 is a published population-specific MODEL/cell competitor,not a transferred actual-input guarantee. A relaxed trusted collector changes D31 and is not adopted.
- A root difference without causal node evidence stays a paired quality/energy result. No fabricated multiplier-origin attribution or missing extra-check outcomes.

PASS_AUDIT requires complete original-ID/provenance/root arithmetic/denominator/pairing checks and honest cost/causal labels;it does not require passing99%. Integrity/baseline disagreement is FAIL/UNVERIFIED with affected IDs. Incomplete campaign/absent raw/semantics is PARTIAL/NOT_READY;no observed failed sample is replaced or censored. Passing every panel pointwise is not a simultaneous family claim.

#### Resources and required future output

One CPU worker/thread,reserve one logical CPU,stream roots/chunks,arbitrary-precision sums;no GPU/model load. Four4096-coordinate int64-equivalent vectors per44000cases represent5,767,168,000bytes (~5.37GiB) before compression/metadata;this is an accounting estimate,not actual stored format/size. Read actual manifest sizes first,avoid copying raw vectors/caches or materializing the whole campaign. Existing prior reports/per-trial metrics are read only as needed for cross-L binding.

Runtime is I/O/parser/integer-arithmetic dependent,possibly minutes–hours;benchmark estimates are informational,not truncation/admission. Overall/stage/tool wall-time caps=null,no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB safeguards;record actual RSS/walltime,retain completed audit evidence on resource/validation/cancel failure,no automatic retry/resume.

Required future directory:
`30_experiments/runs/EXP-20261106-01_l1_l2_paired_decision_audit/<unique-audit-id>/`

Include readiness_and_source_input_seed_manifest.json,coverage_and_original_denominators.json,per_fixture_L_cut_decisions.csv,paired_discordances.csv,root_energy_cross_terms.csv,baseline_and_identity_checks.json,published_reference_comparison.csv,matched_cost_or_OPEN.csv,typed_controls.json,causal_evidence_or_UNIDENTIFIABLE.json,resources_and_missing_fields.json,RESULT_ANALYSIS.md,reproduction command and compact exact audit scripts. Preserve original evidence by hashes/lossless references. All requested artifacts are future outputs;status remains PROPOSED.


#### 2026-11-07 claim and whole-invocation frontier refinement — same EXP-20261106-01

**Status remains PROPOSED.** This refines the original one read-only audit,not another run. [Current synthesis](../10_workspace/nightly/2026-11-07_04_summary_real_mean_claim_and_dispatch_frontier.md). Earlier descriptions of the L1/L2 campaign as RUNNING are historical. Scientific configuration,zero new trials,original44000case/132000policy-output denominator,lossless seeds and all resource/no-rerun safeguards above remain.

##### A. Evidence already inspected and what is still needed

Published real P0 counts are L1:19856/19903/19931 and L2:19309/19526/19659 successes out of20000 at1/2/3%. Fresh-random L1/L2 each2000/2000 at all cuts,kept separate. Actual exact roots are19507 at L1,17681 at L2. The349 L1 outputs that pass1% but are nonexact are not automatically wrong-accepted/SDC;join typed outcome evidence before classifying them.

At1%,L1 has4pointwise-supported and6unresolved fixtures,none excluded;L2 has10excluded. L1 supports4/7/10fixtures at1/2/3%,L2 supports0/0/0 (excluded10/8/4,respectively). Fixed L1/3% has minimum marginal lower.9909126475;this fixed conjunction is distinct from the original primary1% metric and from selected-family coverage. These published-table portions need consistency checks/binding,not a new MC.

The hash-bound campaign.py recipe is:
text=namespace+"|"+fixture_key+"|"+decimal_rep+"|"+role,
seed=little_endian_uint64(SHA256(UTF8(text))[0:8]),role DATA/CHECK.
L is intentionally absent for pairing;fixture and rep are included. Real namespace real_decode_dec_g4_main_20261105_v1,random dec_g4_L1_L2_fresh_random_20261105_v1. Main graph_version in saved config is native_mat16_checkpoint_tree_small_L_v2. Current campaign.py SHA2561b46991f9d6d79fc52c4e57b1f17584d3084fb3949d127631bc9a9ef4ea4becd matches the published source inventory. Planned real40,000role keys give40,000distinct64-bit seeds.

Distinct keys/hash equality support byte identity and intended separated replication;they do not prove mathematical PRNG independence. The compressed executed frozen table/raw primitive draws were not reopened by this synthesis. At daytime audit,verify existing executed fixture/rep/role/table-to-job/native bindings against the preserved source/config and audits,without regenerating outputs or relabeling repeated samples as independent.

##### B. Mandatory claim-labelled qualification table

Before interpretation,name the target:
1. Fixed ten-fixture equal-weight mean mu_L=(1/10)sum_i p_i,L.
2. A specified operational weighting mu_L(w),only on the same support.
3. Fixed-L minimum/all-fixture threshold min_i p_i,L.
4. A single joint success event or actual paired L1/L2 comparison.
5. Endpoint/model/native claims are outside these raw-INT results.

Do not impose item3 as a new requirement for an item1 workload target. Preserve original exact integer1/2/3% cuts,T0,whole raw-DUE policy and Q0 definitions. Report means as descriptive unless the stated sampling law supplies inference.

Under independent per-trial replications within each fixed L,heterogeneous fixture probabilities are permitted:
D(x||b)=x log(x/b)+(1-x)log((1-x)/(1-b)),
P(mean_hat>=x)<=exp(-N D(x||mu)).
For N20000,x=.9928 and one-sided delta.05,the L1/1% lower is.9912367364. This is a conditional fixed-support mean bound,not pooled exact common-p Clopper-Pearson.

Under only2000IID repetitions within each fixture with arbitrary cross-fixture dependence,Hölder gives the same KL envelope with exponent2000. Its L1/1% lower is.9871445685;it cannot certify99%. Do not merely substitute an informal effective n:state the equal-quota marginal-binomial derivation. If the actual stream model is unresolved,retain both regimes instead of picking the favorable one. Per-profile intended independent-replication assumptions may be stated positively when bindings support them;no empirical independence test is claimed.

Per-fixture CP bounds retain their own binomial premise. At n2000,at most12failures supports99% at one-sided95%;144total1%-failures already precludes all ten marginal gates passing. For a fixed L and one threshold conjunction,the intersection–union test/min_i LCB needs no cross-fixture independence or Bonferroni penalty:one true-null marginal bounds the false conjunction rejection. Simultaneous vector intervals,post-selection over L/cut/history and future all-call joint success are different targets.

Resolve actual L1/L2 joint n11/n10/n01/n00 by the existing common fixture/rep IDs. Marginals alone allow L1-only547..691,L2-only0..144 and net547/20000=2.735percentage points. Never report regression0,an actual McNemar p-value or pathwise common-site dominance without the corresponding joint/sampling evidence. Keep the original exact root innovation identities if available;missing causal traces stay UNIDENTIFIABLE.

Optional existing-record block analysis is diagnostic unless score/family was frozen or validly selection-adjusted. If audited ten-outcome repetition blocks are IID,with Y_s=mean of their success flags,the fixed null mu<=.99 admits E_test=product_s(Y_s+.01),gate20 at alpha.05. Compute its log from the actual11-bin block failure histogram,not pooled totals. Per-fixture IID or distinct labels alone does not establish IID blocks. Do not re-pair outcomes after seeing them or adopt this score post hoc to rescue a headline. No new fixture sampling or fault run is authorized.

##### C. One conditional dispatch comparator inside the audit

Compare uniform L1 against a WHOLE-GEMV mixture with a=.03 probability of L2,selected independently before an invocation. The chosen profile runs unchanged through root and full drain. No group/tile/syndrome-dependent switching,no retry,no new checksum,no omitted upper check,no code/width change. No selector is implemented or executed by this audit. A future selector needs a separate invocation/epoch/dispatch RNG namespace independent of operand/fault draws and an explicit approved mapping;do not create it now.

For the same equal-weight target:
mu_mix(a)=(1-a)mu1+a mu2.
The plug-in mean is.9928-.02735a;at a=.03 it is.9919795.
A point-only frontier at a=.1023766 is NOT a99% certificate.

For the fixed two-endpoint/primary1% family under intended per-profile independent replications,invert KL at delta.025 each:
b1=.99105293235,b2=.96182713785.
Union bound gives simultaneous coverage>=95% for these endpoint means even though L1/L2 are paired. All a in[0,1] then satisfy the same affine lower envelope;(1-a)b1+a b2>=.99 requires a<=.03602750. At a=.03,the lower is.9901761585. Selecting a inside this covered two-endpoint mixture family incurs no extra a-grid penalty. Broader historical endpoint/class/cut selection is not covered by that construction.

Under the weaker arbitrary cross-fixture dependence regime,the available1% mean bound certifies neither baseline99% nor a positive mixture fraction. Say UNQUALIFIED under that regime,not that the true mixture must fail.

Normal calls C1=8387584,C2=4193280;at a=.03 expected8261754.88,a1.500183%normal-work reduction. At assumed500MHz the normal service saving is.25165824ms,not an added-latency result. Products33554432 and numeric ADD33546240 remain;alarm,feedback,finite queue and drain costs must be joined from the SAME workload/profile.

With actual complete per-invocation expected service/makespan evidence D1,D2,expected cost is(1-a)D1+aD2+Dselector. Benefit requires a(D1-D2)>Dselector. Retain expected,tails,queue/ownership and setup-amortization scopes separately. Missing compatible latency/repair cost stays OPEN;do not launch MODEL/native replay or price a new selector as free. Existing common40/Q16 generic152334core is a reference,not new dispatch area.

Class routing from two layer0 q examples is a post-hoc sensitivity,not a validated policy or another queued job. The point fit .9928-(61/20000)b can suggest a larger saving,but endpoint-family selection,observable deployment class,weights and unseen-input behavior need a separate accounted envelope or independent validation. Do not substitute a fixture hash/gold/norm oracle or install routing based on this audit.

##### D. Deterministic falsification controls and output extension

Reuse existing exact math controls with zero new MC:
- Bin(2000,.01) failure CDF at12=.03830767761 and13=.06517772367 checks the per-fixture gate.
- A null coupling with each fixture IID success.9899 can assign total144failures with probability>=.06:uniformly choose4fixtures with15failures,6with14 on that branch;use nonnegative residual binomial marginals and uniform failure positions. A simpler9K+L common-stream construction gives P(total<=144)=.07193384856. These are mathematical countermodels,not evidence of actual shared seeds/physical shared faults.
- Fixed-root cut totals alone can coexist with zero exact outputs;actual report exact19507 resolves that ambiguity for this dataset. Keep349nonexact quality-pass records typed,not labelled SDC by subtraction.
- For block-score examples with144total failures,144one-failure blocks give logE4.887076,whereas14ten-failure+onefour-failure block gives-45.215272. Actual histogram/ownership must supply any real score.

Append to the original output set:
claim_scope_and_sampling_law.json,executed_vs_planned_stream_binding.json,per_fixture_threshold_and_fixed_L_IUT.csv,mean_bounds_by_dependence_regime.csv,joint_overlap_and_optional_block_histogram.json,two_endpoint_simultaneous_envelope.csv,whole_GEMV_mixture_cost_frontier.csv,selection_family_and_uncovered_claims.json. Record which cut/planned-key checks were already performed tonight and which executed/cost checks are new at daytime audit.

Same required path:
`30_experiments/runs/EXP-20261106-01_l1_l2_paired_decision_audit/<unique-audit-id>/`.
Same one-worker/CPU-reservation,streaming,no-GPU/no-new-MC,no fixedRAM/AS cap,wall/stage/tool caps=null,output<=1GiB/free disk>=20GiB safeguards. Scope metadata/cuts/cost first;stream old raw roots only when the preserved pairing/cross-term task needs them. Missing data/cost yields PARTIAL/OPEN;actual integrity mismatch yields FAIL,not resampling. Publication follows task-specific D35 approval. All these output artifacts remain future requirements;the audit is not marked DONE or APPROVED.


---

### EXP-20261108-01 — Completed L4 command/address/dependency cost projection

- **Status:** PASS_SCOPED_PROJECTION — 2026-11-08 사용자 승인 실행 완료. [결과·독립 검증](2026-11-08_l4_cost_projection/RESULTS_KO.md). 실제 causal timing·physical mapping·가격·speedup은 PARTIAL/UNIDENTIFIABLE. 아래 제안/미실행 표현은 원래 승인 계약이다.
- **Priority:** HIGH — one smallest existing-evidence task shared by the 2026-11-08 passes.
- **Proposed by:** 2026-11-08 nightly Synthesis/Experiment-Planner.
- **Decision question:** What do the completed L4 M0/M1/CHECK mode differences contain, and do preserved command/address/dependency records show legal width-context overlap or immutable capture runs worth a later implementation? Which causal stage times or faulted costs remain UNIDENTIFIABLE?
- **Related:** [synthesis](../10_workspace/nightly/2026-11-08_04_summary_healthy_cost_and_width_context_gate.md), CURRENT-linked [seven-case publication](publication/2026-11-07_gem5_completed_cases/README.md), [native VSC contract](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [native README](2026-11-03_gem5_cimd_mat16_gemv/README.md), [D31 baseline](../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval. Read immutable completed-case evidence and, if needed, its frozen source/configuration to make a small static projection. No new MC, producer/fault replay, native/gem5 run, build, RTL/synthesis, live-case polling, source/patch/resource change, automatic retry/resume or scheduler. Preserve active L8/L12/native work, all completed results and existing PROPOSED audits, including EXP-20261106-01.
- **Dependencies:** the published completed L4 M0_DATA_ONLY, M1_MATCHED_CHECK_COMPUTE_BYPASS, CHECK_ONLY_HEALTHY records, case/fixture/source/ELF/ROI hashes and export manifest. Aggregate ROI/counter extraction is already done tonight;do not repeat it as a new measurement. Use only saved completed records. Missing intervals/addresses/versions yields PARTIAL/UNIDENTIFIABLE, not a request to instrument or rerun the active simulator.
- **Publication:** this heartbeat authorizes this proposal and summary. Later output publication follows D35 unless explicit daytime approval includes it;preserve local artifacts even when publication is pending.

#### Exact reference configuration, inputs and fault scope

Primary reference: M=N4096, DEC t2/r4, g4, L4;synthetic signed INT8 fullrange seed20261103, splitmix64-counter-v1. Use the original W/x/R/gold bytes rather than newly drawing a fixture. Expected fixture_manifest_sha256=f347f083386a61877434f250bb8dc5777f3c8517349e42667327f9b9164c71a1.

K=[[1, -1, -1, -1], [1, 2, -2, 1], [3, -2, 1, 2], [2, 2, -3, -1]], H=[K|-I4], matrix SHA25672d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083. Healthy exact host R=KW, full signed products/all tree reduction inside PuD, first4terms and every upper/root merge checked, T0, no retry, whole original raw DATA+CHECK on DUE/unmaterializable correction, atomic visible full feedback before parent use.

DATA source8/CHECK10, 11, 11, 11;products DATA16/CHECK18, 19;preserve actual growing ADD/raw/candidate/committed widths (clean nominal root DATA28/CHECK30, 31, 31, 31). Common transport8×40=320payload bits plus metadata is distinct from field/operator width. Use lossless integer parsing for uint64 IDs, addresses, hash counters and ticks;Python int/BigInt for exact norms/syndromes/control calculations. Do not silently round uint64 fields through a floating JSON parser.

Active chip0, one subarray, 16MAT×1024rows×512columns. Protected mode: MAT0–7DATA8, MAT8–9CHECK10, MAT10–15CHECK11;output16/bundle, 128terms/MAT, 256/tile, 16tiles. M0 uses the same total16MAT budget for DATA32/bundle. Preserve this resource-legal baseline;do not idle half M0 to inflate overhead or assign all M0 time to only16of its32outputs.

Primary immutable CHECK case identifiers:
- guest SHA2561007c6332db729aee6297aeab7829150faa0955cab44fa0a8dec62eb66050e8e
- native ELF SHA2566c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf
- checkpoint graph SHA256e0a3756be7c49346db6c1c6f7f1b0b27f8fca28ffb68a6251c30bbd9f4e6acbb
- Upstream gem5-CIMD pin f430790813eaefdd092335f1a03c632cb6c53a85, with the case's saved patch/build/source inventory;do not substitute current cache/HEAD.

Run namespace:
runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/.
Publication root:
publication/2026-11-07_gem5_completed_cases/EVIDENCE/.
Use completed native_full/artifacts/gemv_fullrange_L4_{M0_DATA_ONLY, M1_MATCHED_CHECK_COMPUTE_BYPASS, CHECK_ONLY_HEALTHY}/ records only. L8 completed table is a secondary aggregate reference;do not query L8 P0 or unfinished L12/controls.

**Sampling requirement: new trials=0, new fault draws=0.** Every primary full-size reference here is HEALTHY_P0 / injection disabled, including completed L4 P0_FULL. Saved synthetic protocol controls remain separately labelled, not population samples.

The intended fault model for numerical-preservation reasoning remains existing homogeneous IID p1.7e-6 per active-bitline logical MAJ3 output in DATA/CHECK products/adds/upper merges;flipped destructive result is restored consistently into3cells and persists until overwrite. W/x/R storage, control, MOV/COPY/NOT/INIT, capture, external corrector/feedback are healthy and costed. This is the old logical proxy, not a calibrated native channel. Do not inject this p into timing counts or synthesize missing faulted outcomes. Waiting alone adds no faults in this model.

#### A. Completed-mode differential ledger

Bind input/source/ELF/config, per-mode graph/MAT/output-bundle semantics, ROI start/end/timebase and the first explicit post-reset ROI selection. Verify final drain/lifecycle receipts in their actual scope. Do not rerun W@x/K@W or full-array validation.

Known exact ROI ticks:
M0=260218706472000,
M1=627538151792750,
CHECK=694016676526000,
simFreq=10^12 ticks/s.
Their selected ROI JSON SHA256s are:
df3aa5a46c18ffd30b05467e5ae415eaae88f12454ea561d935ab471dc117dcc,
3a5e2e66f2a55fe18d886b89ff25ca3da422467a748575ff855573f81c2a011a,
cfa7049befef67bdf0002d9887afdc9aa1d61c608ddbd9607e91ce29e09adae5.
CHECK result SHA256f5e253e9bfd18ad0277ae37570e6693be22ef1afbdb60efe2133bba6e74e6237.

Keep M1 logical checkpoint locations separate from actual captured offers: 2096128locations but0capture/PASS in M1;CHECK has2096128offers/allPASS, 32512batches, peak wave256, observed ring2, alarm/CORRECTED/DUE/feedback0.

Place staging/packing, MUL/ADD, LC/GB, CPU submission/instruction fetch, capture/check, cohort waits/ACK and final drain on a single unit-labelled table. R preparation/initialization excluded from ROI stays separate. Report count deltas and time differences as accounting, not disjoint component service times. M0→M1 changes DATA parallelism, CHECK arithmetic/width and movement simultaneously.

Known L4 counters M0/M1/CHECK:
simInsts=3870899721/8458400019/9318070804;
instruction-read bytes=37937484424/83471836016/91675833648;
nrMaj3=35401472/232204032/232204032;
nrRowClones=176554624/1157771264/1157771264;
LC commands264064/1584384/1584384;GB16384/32768/32768;
staging bytes33554432/72876032/72876032;
capture bursts0/0/222133248.
Native command counters are not active-bitline MAJ fault-opportunity counts.

Only saved start/finish/resource/dependency intervals may identify overlap/critical paths. Missing stage boundaries, unit definitions or physical versions remain UNKNOWN/UNIDENTIFIABLE. CHECK−M1 divided by offers is not isolated capture setup or normal-II cost;normalII1 at assumed500MHz is not measured whole-program throughput. Two L points do not qualify an L1/L2/L12 latency fit.

#### B. Bounded command/address/dependency projection

First inventory completed static records/source templates and identify whether actual command time/address/version information was preserved. The selected ROI/result schemas have aggregate stats and logical graph keys, not a full per-command ledger. Names in an export manifest do not prove no external debug record exists.

Use an existing preserved window if available. Otherwise a bounded STATIC projection may use the frozen literal CHECK/P0 lowering/configuration, without executing arithmetic/fault simulation: preselect protected output bundle i0..15, first inner-product tile k0..255, including its first L4 frontier and one dependent parent join. It is a capability/template analysis, not a reconstructed measured timeline. Do not expand the full4K²command stream or read raw operands to invent missing addresses. Record exact window coverage and what is not representative of later frontier/tail behavior.

For each projected operation, retain semantic group/node/term interval/role/primitive order, actual signed width, MAT/row/column or symbolic address, read/write/carry/scratch ownership, resource demand and readiness/last-use dependency. Mark addresses/time/versions not derivable from frozen evidence UNKNOWN. M0 logical output overlap does not license discarding its additional16outputs' actual work from the fair whole-job baseline.

Classify:
- role-local DATA8, CHECK10, CHECK11work/dependency waits;
- shared command issuer, C/A, bank/AP/AAP constraints;
- CPU submit/descriptor/interpreter limits;
- shared GB/LC/global-IO/temp rows;
- capture/gather, RMW/feedback, original cohort join and final drain.

A source-only graph cannot price a measured wait. Aggregate count equality cannot identify where idle intervals lie. Keep support/capability feasibility separate from actual cost and from old-MC/native fault equivalence.

#### C. Two conditional alternatives, not implementations

1. **Independent width contexts with the original full-tuple cohort join.**
Retain literal MAT ranges0–7/8–9/10–15 and exact8/10/11kernels;no padding10→11, narrowing, newchecks or global DATA-first pass. Preserve each role's primitive/ACT/PRE order, active-bitline masks, addresses, source/function/materialization and semantic fault identities. Private carry/scratch or explicitly frozen shared-read state is required;shared IO/GB/temp state must be arbitrated/owned.

All three width contexts must complete matching group/interval/epoch before a full raw tuple is advertised. DATA readiness is private, not parent permission. Retain original exact DEC/fit/full ACK, whole-raw-DUE and MAT-wide cohort barrier. A wrong accepted tuple remains wrong under equivalence;the theorem does not improve numerical quality.

Qualify simultaneous execution against actual engine/context count, issue/C/A/bank/IO occupancy and join costs. The current serialized gem5 path is not assumed to implement three contexts. Scheduling alone leaves primitive/move/capture work and may leave CPU interpreter/instruction traffic unchanged. A later bulk sequencer is another explicitly priced implementation;do not credit it for free.

2. **Lossless eligible capture coalescing.**
Only use actual/symbolically proved compatible immutable address/version runs. Preserve every logical checkpoint and decoder work, per-member node/epoch/width/field offsets and independent completion. A b-tuple bundle consumes b logicalQ16credits;320payload bits/tuple means40bytes, 2tuples80bytes, Q16payload640bytes before tags/buffers. Transport completion is not full visible numeric commit.

Count packing/cache/outside-Q buffers and raw/corrected last-consumer lifetime separately from request-slot retirement. A delayed alarm must not force a packet-wide barrier or wait for a seventeenth member/full batch before head feedback/drain. Preserve whole original raw DATA+CHECK on DUE, neighbor CHECK fields and exact once contributions. Missing address/version/time evidence does not mean zero eligibility;it means UNIDENTIFIABLE.

Neither alternative changes current sources, core count, Q16, code, strength, L or trust boundary in this audit. Role-phased full-MAT reuse and arbitrary node-ready parent issue are not selected: they need extra held-state/reload/cohort proof. Do not implement an alternate mode or claim measured speedup.

#### D. Exact controls and fault/state classification

All controls are small deterministic models, not production tests, rate samples or observed bugs.

- **Equal-clean/count fault-law discriminator:**two explicitly executed MAJs on clean0. A computes unused scratch then freshMAJ(0, 0, 0);B computes y=MAJ(0, 0, 0), then MAJ(y, y, 0)using healthy copies. With semantic independent output flipsX1, X2, Afinal=X2, Bfinal=X1 xor X2. Four-state enumeration gives p versus2p(1-p), at p1.7e-6 values1.7e-6/3.39999422e-6. Equalize healthy copies before claiming equal total command cost. This is not actual multiplier/DEC failure evidence.
- **Commutation:**three private two-step MAJ-bit programs, constants/copies healthy. A: MAJ(0, 0, 1) thenMAJ(u, u, 0);B: MAJ(1, 1, 0) thenMAJ(u, 1, 0);C: MAJ(0, 1, 0) thenMAJ(u, 0, 0). Enumerate90within-role-order-preserving interleavings×64six-semantic-output flip masks;full raw role states must match the serial reference. A global-execution-position mask can change a paired path;that alone does not prove different IID marginal distributions. This validates the semantic-ID distinction, not native scheduling.
- **Service discriminator:**three contexts×three ordered ops, one issue slot. Local dependency latency1gives serial/coissue9slots;latency3with only one-slot common issue gives27versus11;three-slot exclusive bank occupancy forbids the overlap and remains27. Dimensionless controls are not scaled gem5 predictions.
- **Q/ACK:**normalized healthyrelease2afteradmission has peak2. Delayed ordered headACK100can leave16admissions/computations completed by17but0safelyreleased;offer17at16stalls. Actual Q=reserved/admitted−ACK-safe releases. This is not an actual arrival envelope.
- **Negative protocol mutations:**17tuplewave/Q16 that waits for all offers before servicing head repair has a circular wait. Premature row reuse before delayed oldE_K(1)patch overwrites newE_K(10)with a zero-syndrome90%wrong result. Reusing a live expected childE10asE11before a parent addsE20gives validE31instead ofE30. These violate the existing healthy-control/lifetime contract;do not add random control faults or allege a current defect. Credit existing small stale-epoch/alarm/RMWcontrols in their scoped evidence.

Independent-node numeric preservation requires the literal CHECK/P0 per-role function/fault graph, actual committed child versions, private/arbitrated mutable state, exact-once complete publication and progress. Waiting adds no faults in this MAJ-only model. The safe-rescheduling theorem is not a proof of liveness or timing benefit, and M0/M1 bypass is not its faulted numerical reference.

#### Metrics, decision criteria and stop conditions

Required metrics: per-mode ROI/count/unit/binding ledger;projected role-local versus shared demands;known/unknown time/address/version coverage;common issue/IO/bank constraints;eligible immutable capture runs or UNIDENTIFIABLE;extra context/join/buffer/tag/setup/packing/wait cost fields;all exact controls;healthy/faulted/MC/native/MODEL scope matrix.

An independently usable role-local wait with a feasible shared-resource schedule can favor later width-context implementation once overhead is priced. Fully occupied shared resources with no overlap opportunity under the stated model reject that schedule;missing intervals give UNKNOWN, not a universal no-speedup proof.

Proved eligible burst runs plus saved/measured compatible setup-cost evidence may favor coalescing if setup saved exceeds packing/copy/padding/wait/resource cost. Zero eligible runs after complete address analysis rejects that bundling case. Missing addresses/setup price leaves eligibility/cost OPEN;do not estimate setup as(CHECK−M1)/C or turn fewer bytes into a latency ratio.

PASS_SCOPED_PROJECTION means evidence/unit/binding/control consistency and honest causal/eligibility labels, not that an alternative wins. Missing necessary granularity is PARTIAL/UNIDENTIFIABLE with an exact requested field list. Hash/ROI/semantic/ownership contradiction is FAIL with a minimal fixture. Do not fabricate durations, deadlock fixes, mapped faults or missing command traces.

The audit does not compose real10pair MC quality with this synthetic F0timing as one joint configuration. Matching quality and MEAN-cost marginals could later compose through a valid semantic/workload/resource bridge;literal paired full faulted-native MC is not universally required. Current missing fault/graph/feedback compatibility remains OPEN;no new deadline goal is added.

#### Resources and required future output

One CPU worker/thread, reserve one logicalCPU;stream existing metadata/window records, arbitrary-precision controls, no GPU/model load. Aggregate JSON/CSV scope is small;bounded one-tile symbolic analysis should be seconds–minutes when metadata is available. Preserved debug I/O/parser cost and actual peakRSS are UNKNOWN until inventoried. Estimates are informational, not time admission.

Overall/stage/tool wall caps=null, no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB guards. Do not duplicate source/build/cache/raw arrays or expand a full native trace. Preserve PARTIAL on unavailable data/resource/cancel failure;no automatic retry/resume. Additional instrumentation/native execution requires separate future authorization, not this audit.

Required future path:
`30_experiments/runs/EXP-20261108-01_l4_cost_projection/<unique-audit-id>/`

Save config/approval slice, source_input_ELF_ROI_bindings.json, mode_roi_counter_ledger.csv, projection_window_and_coverage.json, command_address_dependency_projection.jsonl.gz OR missing_granularity.json, shared_resource_and_join_constraints.json, capture_eligibility_and_cost_or_OPEN.csv, exact_commutation_and_protocol_controls.json, healthy_faulted_scope_bridge.json, decision_and_missing_fields.md, resource_receipt.json, reproduction command and compact scripts. All listed outputs are future artifacts. Status remains PROPOSED.


---

### EXP-20261109-01 — L4 snapshot/writer ledger and bounded capture progress audit

- **Status:** PROPOSED
- **Priority:** HIGH
- **Proposed by:** 2026-11-09 nightly Synthesis/Experiment-Planner.
- **Decision question:** Can immutable two-tuple streaming fanout preserve the original raw snapshots and complete without capture/feedback resource cycles, and is retained reuse worth its additional coherence/residency obligations? Which of the first-two-tuple 83 repeated symbolic reads have a qualified same-version witness?
- **Why now:** EXP-20261108-01 completed PASS_SCOPED_PROJECTION, exposing 202 charged reads/119 unique symbolic bursts while leaving physical identity, versions and timing UNIDENTIFIABLE. This is a new follow-up contract, not reopening that completed audit or repeating its count extraction.
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval. One read-only static evidence annotation and small deterministic protocol model; no production cache/controller implementation.
- **Related:** [Nov9 synthesis](../10_workspace/nightly/2026-11-09_04_summary_immutable_capture_snapshot_gate.md), [completed L4 audit](2026-11-08_l4_cost_projection/RESULTS_KO.md), [execution index](publication/2026-11-08_execution_update/README.md), [VSC baseline](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [D31 baseline](../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).
- **Dependencies:** immutable final audit run `runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/`: its hashes/bindings, bounded command/address projection, capture incidence, coverage and missing-granularity records, plus the source/template bytes pinned by that audit. Follow exact source resolutions to logging-before copies when applicable. Do not substitute current live source/ELF or search all archives for deleted traces.
- **Scope:** preserve completed EXP-20261108-01, all other proposal statuses, active original L12P0/quiet L1-L2/PIM-retry jobs, samples, sources, caches and scheduler. No live polling, instrumentation, simulator/build/MC/producer replay, W@x/K@W, full-array validation, full-command expansion or automatic retry/resume. Missing data yields PARTIAL/UNKNOWN. Later publication follows D35 unless explicitly included in daytime approval.

#### Frozen reference and exact experiment configuration

M=N4096 signed INT8 GEMV; DEC g4, t2/r4, L4; same synthetic fullrange seed20261103/splitmix64-counter-v1 fixture as the completed audit. No new operand draw. K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4]; matrix SHA25672d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083.

Use the completed audit's fixture/guest/native/graph/source/ROI binding inventory, including fixture SHA256f347f083386a61877434f250bb8dc5777f3c8517349e42667327f9b9164c71a1, native ELF SHA2566c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf and upstream f430790813eaefdd092335f1a03c632cb6c53a85. Revalidate bindings from saved files; this proposal does not freshly verify these binary bytes.

Healthy exact host R=KW outside ROI; full products and all reduction in PuD; first L4 frontier and every upper/root merge; exact T0, healthy separate shared corrector, no numerical retry. Candidate fit uses actual signed fields; DUE/unmaterializable retains the entire original raw DATA+CHECK tuple. Atomic actual-state feedback/coherence completion precedes parents and original full-cohort/MAT barrier.

Source DATA8/CHECK10,11,11,11; products DATA16/CHECK18,19,19,19; preserve growing raw/candidate/committed widths, nominal clean root DATA28/CHECK30,31,31,31. Transport eight 40-bit fields=40B/tuple, distinct from operator widths. Use arbitrary-precision integer controls and lossless uint64/address/version parsing.

One chip0/subarray,16MAT×1024rows×512columns; protected MAT0–7 DATA8,8–9 CHECK10,10–15 CHECK11; output16/bundle,128terms/MAT,256/tile,16tiles. M0's fair same-total-MAT baseline has output32/bundle; do not suppress its other16outputs. Q16 remains16 logical tuple credits, not256 descriptor entries.

**Fault model / location / persistence:** reference native records are injection-disabled HEALTHY_P0. Conditional equivalence retains homogeneous IID p1.7e-6 per active-bitline logical MAJ3 output in DATA/CHECK products/adds/upper merges; destructive output is restored consistently to three cells until overwritten. W/x/R storage, MOV/COPY/NOT/INIT, capture/cache metadata/control, external corrector/feedback are healthy and costed. Waiting alone adds no faults. Do not inject p into aggregate native command counts or add persistent-lane/storage/control/time-based faults. Typed raw-checkpoint/protocol mutations below are negative controls, not native MAJ-site reachability or sampled events.

**Trials/seeds:** new Monte Carlo trials=0, new fault draws=0, no new seed namespace. Fixed operand seed20261103 only identifies the existing fixture. Exhaustively enumerate the specified finite protocol controls; report exact state/transition/terminal counts. No probabilistic rate or confidence bound is inferred from scheduler trace counts.

#### A. Annotate the existing bounded evidence, without reconstructing deleted timing

Keep the existing first16output×first256term,787-command/14-template/508-checkpoint/7-wave scope. Use saved first-two-tuple request incidence for the exact202-read window; do not generalize its ratio to all508checkpoints or the whole GEMV.

For each request/destination, record:
consumer node/group/global term interval/epoch; allocation incarnation and content/repair revision; credit/slot/request generation; source object, symbolic burst and qualified physical address or UNKNOWN; exact required source-bit mask and destination offset; signed field width/sign extension; expected write-version class, producer-complete condition and source lifetime; intervening relevant may-writes and their completion/coherence evidence; seal/ACK/last-consumer dependency.

Account conservatively for destructive AP/AAP, products/adds, carry/scratch aliases, staging, row reuse, full feedback and neighboring-group RMW. A static logical output-write check is not complete physical alias or writer coverage. Missing writer/alias/completion evidence must remain UNKNOWN. Classify repeat candidates INVALID, UNKNOWN, or SAFE with an explicit witness and scope. Symbolic-only witnesses are CONDITIONAL_SAFE under named injectivity/version assumptions and never counted as measured physical hits.

Keep consumer identity separate from source identity: sharing a source line does not require the consumer node to be part of its physical cache key, but every consumer must receive its own intended snapshot. Allocation generation alone cannot represent content changes within an allocation.

Under fixed injective identity, version refinement and cold/no-eviction/read-once assumptions, 119<=Uv<=202, ideal source bytes=64Uv and saved bytes=64(202-Uv). Actual finite-cache misses/warm state/remapping/eviction need their own evidence. Do not substitute symbolic labels or workspace virtual addresses for physical tags. Return exact missing fields rather than synthesizing timing.

#### B. Compare two protocol specifications on the same incidence

**A — immutable streaming fanout, first comparator:** ready batch size b=1 or2; atomically reserve b Q16 credits, b×40B destinations, one64B return scratch and independent/pre-owned writer/feedback completion capacity before protection. If two credits are unavailable, permit a ready single tuple; never hold pins while waiting for another member.

Every conflicting writer participates in a fair admission gate, including AP/ADD/staging, row reuse, repair and neighbor RMW. Close new writer admission and drain already-granted writers while holding no capture pins/ports that they need; a gate waiter cannot hold a lock required by the current owner. Revalidate intended generation/revision, then read one qualified burst at a time and scatter only authorized masks to both private payloads. Include all destination masks' source owners. Do not use a pin on one object's bits to authorize unlocked neighboring bits.

Publish SEALED only after all required masks and eight original signed fields are valid with implementation-appropriate payload-before-valid ordering. Release capture-only protection/gate before decoder/feedback/parent waits; retain allocation/version ownership leases through authorized feedback and last consumption. These leases must allow the owning feedback. Feedback uses fresh/current-version neighbor-preserving RMW or qualified atomic masked writes, not the stale capture as a full-line base. Complete full-tuple visibility/coherence before ACK and parents; preserve whole raw-DUE snapshots.

**B — retained versioned reuse with disciplined admission:** preserve original per-role primitive/fault graph and all the same snapshot/feedback obligations. Compare (B1) deduplicated actual-footprint strongest-mode acquisition in one total physical-resource order, no lock upgrades, and (B2) atomic whole-footprint-or-none grant while holding no burst locks. Include FIFO/reservation-backed wide-request fairness and queue/return dependencies. Retained hits may span windows only with identity/version/invalidation/lifetime evidence. Do not assume ordering alone proves full-system progress.

Report storage separately: A's one-outstanding-read data=64+2×40=144B, excluding metadata, descriptors, masks/offsets, tags/leases, port/return/feedback staging, alignment/ECC and double buffering. Full119-line retained union adds7616B data; same payload+scratch gives7760B illustrative total, not minimum cache size. Charge all202 consumer assembly incidences. Smaller retained residency requires an explicit order/live-set ledger.

#### C. Exact bounded model panels and negative controls

These are model specifications, not current implementation tests. Every state/action, resource owner and fairness assumption must be saved.

1. Reproduce the two-actor/two-burst lock panel. C:R(A),R(B); W:X(B),X(A),hold until complete,actor phases0/1/2/3. Opposite orders have13states/14transitions,2complete and2blocked maximal traces. Both actors A-before-B have12/12,2complete/0blocked. Complete transaction gate0→2→3 has8/8,2complete/0blocked. Trace counts are not event probabilities.
2. Extend only this small panel with a one-slot shared request queue, one-slot read-return buffer and one independent/pre-owned feedback-return slot; one outstanding read; b1/b2; one already-granted writer; a pending capture and one later writer. One abstract service completion advances a request; decoder and ACK each use either1or2 abstract completion steps. Enumerate both head-writer and head-capture arrivals, and explicit dependencies of every holder. Compare A/B1/B2 plus negative policies that gate an already-granted writer or reserve its only return capacity. Gate close must let granted writers drain. Report terminal blocked states and fair recurrent components separately; do not turn bounded-service assumptions into measured time.
3. Q16 boundary panels: total pre-admission occupancy0/14/15/16, including any already-granted writer's credit. A b2 enters only with two free credits; occupancy15 permits b1; at16 capture waits with no pin. An already-granted head feedback can drain without waiting for member17 or a complete packet. Background occupied credits are explicit unavailable capacity, not invented actors; report legal external-capacity admission stalls separately from internal cycles. Preserve original all-batch ACK before parents (L1/2 first-wave descriptor1024/512→4/2batches at256 is a compatibility control, not a new Q).
4. Snapshot/publish controls: whole stale valid tuple, mixed DATA/CHECK versions, 2-bit even sequence ABA0→2→0, delayed response to recycled credit, metadata-valid-before-payload, source reuse before last consumer, capture-read pin held through its own feedback, and stale neighbor RMW0x00/neighbor-current0x10/own-low2 producing wrong0x02 instead of0x12. Require correct candidates to reject/prevent the mutation before publication; do not allege actual bugs.
5. Exact signed-integer DEC controls, DATA4 then CHECK4:
z=(1,0,0,0;1,1,3,2); whole stale0 for intendedz gives100% DATA error.
Mixed u=(1,0,0,0;1,1,6,4) for intended2z has Hu=(0,0,-3,-2),unique candidate e6=3/e7=2,returnsz and50% DATA error.
Fresh raw r=(1,0,0,0;3,3,3,6) from XOR2 CHECK0/1 and XOR4 CHECK3 has Hr=(-2,-2,0,-4);unique t2 candidate eDATA0=-2/eCHECK2=-6 yields E(3)=(3,0,0,0;3,3,9,6),zero syndrome and200% DATA error. Enumerate8single+28double supports/all4equations/integer divisibility and70nonzero four-column minors. Correct protocol comparators MUST preserve this baseline wrong correction, rather than silently changing DEC.
For whole-raw-DUE/unmaterializable branch testing, use a labelled forced-outcome decoder stub with arbitrary exact raw input z and supplied DUE/fit-failure status; this is a branch-preservation control, not a claim that z naturally produces DUE. Preserve all eight original fields and neighbor state.

Actual physical mapping/gate implementation, native MAJ reachability, arithmetic propagation rates, all-program liveness, cache upset tolerance and real OPT quality remain outside this bounded model.

#### Metrics, criteria and decision changes

Metrics: binding/coverage; per-repeat classifications with witness/scope and unknown reasons; per-mask writer/version incidence; Uv bounds and conditional traffic; peak ordered live set; complete data+metadata/port/queue inventory; states/transitions/terminal blocked/fair recurrent components by panel; payload/neighbor/full-feedback equivalence; positive and negative controls; unknown gate drain/hold, scatter, setup, shared-resource overlap, cross-window-hit and latency/area fields.

PASS_SCOPED_CONTRACT requires consistent bound inputs, exact reference controls and explicit invariants/counterexamples for the bounded panels. A candidate is excluded under that panel if it publishes wrong snapshots/neighbors, releases ownership early, or deadlocks through an internal capacity/lock cycle. Honest missing physical/version data is PARTIAL/UNKNOWN, not measured zero hits or failure of reuse in general. Integrity contradictions are FAIL with minimal witness.

Favor later A implementation only if all-writer snapshot qualification and the bounded queue/lease closure hold and its charged state/control or priced cost advantage justifies lost overlap/cold-window reads. Favor B only if qualified cross-window reuse or overlap can pay for full coherence/footprint/fairness hardware and buffers. If shared timing/setup/physical coverage is absent, keep both unselected; the audit can finish usefully with no performance winner. No local41.0891%→ROI conversion, no new99% certificate, no new code/L/retry/threshold.

#### Resources and required output

One CPU worker/thread, reserve one logical CPU, BLAS/OMP1, no GPU/model loading. Read the existing sub-MiB audit and pinned bounded templates, avoid source/build/cache/array duplication and full native streams. Exact controls and this small state model are expected seconds–minutes if dependencies exist; state growth/parser I/O and actual RSS are unknown until recorded. Estimates are informational. Overall/stage/tool wall caps=null; no fixed RAM/AS cap; output<=1GiB/free disk>=20GiB guards. Preserve PARTIAL on missing evidence/resource/user cancellation; no automatic retry/resume.

Required future directory:
`30_experiments/runs/EXP-20261109-01_capture_snapshot_progress/<unique-audit-id>/`

Save approval/config/source-resolution bindings; request_mask_writer_version_ledger.csv; repeat_witness_classification.csv; coverage_and_missing_fields.json; A_B_protocol_and_resource_spec.json; bounded_state_graphs_and_counterexamples.json.gz; snapshot_DEC_neighbor_controls.json; traffic_residency_and_metadata.csv; decision_and_scope.md; resource_receipt.json; exact commands and compact scripts. All listed files are future requirements. Status remains PROPOSED.


---

### EXP-20261111-01 — Final root-to-consumer coverage, static saved-evidence audit only

- **Status:** PROPOSED
- **Priority:** HIGH
- **Proposed by:** 2026-11-11 nightly Synthesis/Experiment-Planner.
- **Decision question:** Which exact DATA bits/version does the epilogue consume after the last root decision, and can an owned decision payload be retired directly? If a later eligible copy is unavoidable, what representation and interval would terminal transport protection actually cover?
- **Why now:** the compact mixed EXECUTION contract explicitly puts frontier LC after node correction, including root. Tonight's conditional terminal-copy floor and nonmonotone DEC controls make this boundary decision-relevant, but do not bind the actual returned route.
- **Related:** [Nov11 synthesis](../10_workspace/nightly/2026-11-11_04_summary_root_retirement_and_terminal_coverage.md), [mixed EXECUTION](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md), [cancellation/status header](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [fixed historical config](2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json), [native mapping reference](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).
- **Executor/approval:** user's VS Code Codex on Linux after explicit daytime approval of this new static audit. It is separate from cancelled EXP-20261110-01, whose state remains CANCELLED_BY_USER. This does not authorize its resumption, a replacement campaign or activation of the historical SMALL proposal.
- **Dependencies:** the saved compact-program source/hash inventory and static return/representation definitions associated with the cancelled run, plus already saved closed root/commit metadata if any. Resolve exact frozen source identities rather than current live files. The input manifest is a binding reference only; actual W/x arrays and partial raw vectors are not needed for this task. Missing source/metadata produces OPEN, not a search of unrelated archives.
- **Hard boundary:** read-only static inspection and source-independent analytical receipts. Do not invoke producer, replay, validate/full/report/queue/status launchers, forced-fault gates, MC, native/gem5, build, RTL/synthesis, server process queries, retries/resume, instrumentation or scheduler work. Do not alter source/config/results, cancel receipts, the 4,512 completed evaluations/564 chunks, or 63 unfinished-chunk records. Existing g8 DONE and other PIM/gem5 work remain unchanged.

#### Exact reference configuration and fault interpretation

M=N4096 signed INT8 fixed actual OPT 10-pair input family; compact DEC g4/t2/r4, L1 and L2, K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4]. Healthy exact host R0=KW0 and gold are prepared before W overlay. All products/reduction occur in PuM; first L-term check and every upper/root merge remain. Exact T0, healthy separate corrector/capture/atomic feedback, no numerical retry; DUE/unmaterializable correction retains the original entire raw DATA+CHECK tuple.

Source DATA8/CHECK10,11,11,11; preserve actual growing signed product/raw/candidate/committed representations and fit guards. Nominal clean roots DATA28/CHECK30,31,31,31 and common 40-bit transport are different quantities. Neither proves the final consumed width. Keep MAT16,512columns/MAT,128terms/MAT,256terms/tile, Q16 and original cohort/parent rules. The compact 3-MAJ full adder is not native gem5's 7-MAJ sequence. Compact M0 uses the same DATA layout as M1 without CHECK work; it is not the native optimized M0 throughput baseline.

Historical fault inputs: W_INIT1e-9/stored INT8 bit once per trial, persistent XOR overlay for all reads; MAJ1.7e-6/logical result bit, one destructive result consistently propagated to its recipients; AAP/LC_MOV/GB_MOV each1e-10 per eligible destination-bit write. Use current source then destination XOR; track that state until actual overwrite/repair. Initial x/R storage, capture, feedback and corrector are healthy; runtime operand/preservation copies remain eligible by phase/purpose. No permanent lane, address/control, retention or correlated physical channel is added. These are functional probabilities, not calibrated BERs.

**Trials/seeds:** new statistical trials=0, new fault draws=0, new fixture/RNG namespace=none. Preserve historical 20,000 fixture/rep base draws shared across 40,000 planned fixture-L combinations; do not turn 4,512 partial completions into balanced or independent coverage. Keep the historical legacy/new channel namespaces only as source-binding metadata, not as an instruction to replay them. All numerical controls below are paper/analytical reference receipts, not executable fault gates on repository programs.

#### A. Bind one final root route, not a full dynamic trace

Preselect one full g4 root group, logical DATA indices0..3, for each L1/L2 if the saved source distinguishes the paths. Trace only the frozen statements/templates needed from root capture through the actual return/epilogue consumer. Record applicability across other roots only when a common static template is proved; do not scale one group to all4096outputs without that evidence.

For every stage record:
- source/destination object or address type, group/node/epoch, allocation and value version;
- DATA/CHECK role, actual signed bit planes, semantic-to-transport mapping, masks, sign extension/truncation and packing;
- operation and purpose, eligibility, actual post-check XOR opportunities/multiplicity, overwritten/discarded bits;
- raw checked tuple, selected candidate/fit or whole-raw fallback, actual published decision tuple and ACK scope;
- preserve LC, any later AAP/GB/copy/selection, actual returned source and final consumer acceptance;
- sticky prior DUE/fit history versus current root decision versus transport indication.

Label entries DOCUMENT_ONLY, STATIC_BOUND, OBSERVED_METADATA or OPEN with exact file/hash/location witnesses. A logical workspace address is not physical mapping. If metadata is absent, do not reconstruct deleted traces, invent a dynamic instruction time, infer payload health from an ACK, or read raw arrays to manufacture binding.

Success of this stage means every returned bit in the selected scope is traced to the last numerical observation plus an explicitly healthy closing path, or to a precisely specified eligible post-check transformation. If that cannot be shown, preserve exact missing edges/fields. A correct version can still carry a newly flipped payload.

#### B. Compare only the two conditional return-source specifications

1. **Owned root-decision retirement.** Let z be exactly the tuple selected by the unchanged root DEC/fit policy: original PASS, actual fitted correction, or whole raw DUE/fit fallback. Determine whether z is retained, or can be reconstructed from the still-owned raw tuple plus the actual committed patch once. Do not decode again or substitute gold. After required original feedback ACK, can the epilogue consume DATA(z) from that exact stable version?

Identify source selection, output ports/bursts, export slot/lease, status history and release at actual consumer acceptance. Keep required frontier LC if any other consumer needs it; its eligible writes still count. Omit it only with proof of no remaining use and label the result an explicit new fault graph. An in-memory functional value does not prove a physical corrector-to-epilogue route exists.

Reserve/drain output capacity without holding all Q16 roots until all1024groups arrive; preserve feedback/drain escape capacity under backpressure. Full tuple40B, Q16payload640B, all1024tuple retention40KiB, packed28bit DATA14KiB or int32 DATA16KiB are alternative illustrations, not free existing capacity. Count tags/ports/alignment/status and any extra storage. A qualified closing path is still required. The identity goal is yret=DATA(z), not gold correctness for every z.

2. **Terminal binary SECDED when copying is unavoidable.** Identify where a healthy external encoder could encode actual DATA(z) before every eligible terminal movement and a healthy receiver could decode after the last one, then own the decoded version through consumer acceptance. Charge new parity-bit writes/exposures and encoder/decoder/path cost; do not treat existing numerical CHECKs as a reference for this code. Preserve numerical status history. A separate sticky transport indication and explicit diagnostic/raw-return behavior are proposed comparison semantics, not a silently adopted reject/retry policy.

Only after representation binding, compare standard shortened extended-Hamming word [35,28,4] versus group [120,112,4]; if four full40bit fields are consumed, use the appropriate k160/[169,160,4] accounting instead. No truncation justified solely by clean root bounds. Word blocks localize correction; group blocks reduce parity but detect rather than repair two faults in different words of that group. No production implementation, alternate arithmetic code or RTL is requested.

#### C. Reuse the analytical controls with their exact scope

The nightly synthesis already verifies these independent small mathematical receipts; they are not saved-run observations:
- For fixed independent one-copy U-bit XOR noise p<=1/2, injective common encoding and unconditional consumption, P(return gold|v,y)=p^h(1-p)^(U-h)<=(1-p)^U. Thus exact mismatch>=1-(1-p)^U for arbitrary pre-copy states. With U4096×28,p1e-10, q=1.1468734234138e-5. It is not an additive failure increment or an unconditional 1/2/3%quality floor. The actual audit may apply this number only after all route/encoding/noise premises bind.
- If a copied destination is unused, bits are discarded/reconstructed, noise depends on pre-state, correlations exist, or several XOR opportunities propagate into one consumed bit, the one-copy formula is not the correct model. Record the actual route/multiplicity or leave the numerical endpoint OPEN.
- Moving root DEC after a late DATA1-bit0 flip: gold(100,0,0,0;100,100,300,200), typed pre-root(107,0,5,0;100,100,300,200). Original DEC then LC returns DATA(100,1,0,0),E2=1%. Relocated DEC selects DATA3=-1/CHECK2=-26 and returns(107,1,5,1),E2=sqrt76/100=8.7177978871%. Do not assert primitive-site reachability or average inferiority.
- Appended DEC after late CHECK XOR2/XOR2/XOR4 can change published DATA1→3, whereas without that new decode the DATA is exact. More checks are not a universal monotonic improvement.
- Direct retirement can preserve a wrong z that the old terminal XOR would accidentally heal: gold0,published1,tailXOR1. Its invariant is equality with z, not pathwise gold-quality dominance.
- Zero-word transport-code controls verify35singles/595doubles and120singles/7140doubles. Parity positions1,2,4 cause syndrome7/odd parity and a wrong correction at data position7; payload1can become9. Do not hide the >=3bit boundary.
- For the qualified IID encoded-copy model, block union bounds on discrepancy from z / unflagged wrong DATA are2.43712e-14/2.680832e-23(word35,4096blocks) and7.31136e-14/2.8758016e-22(group120,1024blocks). These are conditional bounds including new parity bits, not system SDC or gold-quality rates.

The static audit need only preserve/reproduce compact source-independent calculations as documentation. No forced terminal flips, new fault sampling, cancelled-program replay, or exhaustive physical/RTL test is permitted by this item.

#### Metrics and decisions

Required metrics: selected-route coverage and witnesses; returned semantic/transport-bit mapping; actual post-check eligibility/multiplicity or OPEN; root/status/ACK versus consumer binding; existence of owned z/export route; output buffering/lease/Q16/drain dependencies; code-unit/data/parity exposure inventory when applicable; known versus unknown capture/output/hold/port/service costs; unchanged prior failure/cancellation states.

PASS_SCOPED_LEDGER means an internally consistent, fully scoped binding or a precise missing-edge result, not that either design wins. Missing frozen evidence is PARTIAL/OPEN. Contradictory identity/width/status/source evidence is FAIL with a minimal witness. Do not fabricate endpoint rate, stage timing, physical address or measured improvement.

A bound unused preservation destination invalidates use of its bits as returned exposure. A bound one-copy route can qualify the matching model; another route requires its own formula. Favor later owned-retirement design work only if a real source/closing path and incremental buffer/port costs are feasible. If not, a fully coverable unavoidable transfer can motivate later terminal-code work. Missing route or cost keeps both unselected. Relocated/appended DEC is not assumed reliability-equivalent. No g/L winner, new99%certificate or parent resumption follows.

#### Resources and required future output

One CPU worker/thread, reserve one logical CPU, BLAS/OMP1, no GPU/model load. A few saved source/metadata files and one static route should be seconds–minutes if available; actual parser/I/O/RSS remain recorded/unknown. Overall/stage/tool wall caps=null,no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB guards. Do not duplicate source/build/cache/arrays or scan all raw chunks; preserve PARTIAL if unavailable. No automatic retry/resume.

Required directory:
`30_experiments/runs/EXP-20261111-01_root_return_coverage/<unique-audit-id>/`

Save approval/config/source-resolution bindings,selected_route_stage_coverage.csv,returned_bit_mapping_and_multiplicity.json,root_status_and_consumer_contract.json,owned_retirement_or_OPEN.json,terminal_code_units_and_cost_or_OPEN.csv,analytical_scope_receipts.json,coverage_and_missing_edges.json,decision.md,resource_receipt.json and exact read-only commands/compact scripts. All are future artifacts. Publication follows D35's explicit task scope. Status remains PROPOSED.

### EXP-20261111-02 — MC-buffer full-group SEC60 RTL

**Status: DONE_FUNCTIONAL_AND_REFERENCE_PPA.** 사용자 직접 승인: MC에 한 그룹이
준비된 경우의 별도 단순 RTL, 기존 SEC60 flow의 새 사본, 검증 후 GitHub 게시.
[소스/계약](../source_code/pim_sec60_mc_buffer_rtl/README.md),
[결과](../source_code/pim_sec60_mc_buffer_rtl/RESULTS.md),
[재현/compact evidence](2026-11-11_pim_sec60_mc_buffer_rtl/README.md).

검증: 독립 RTL 및 실제 UMC mapped graph 각4890 fixture, 정상128그룹/reset12상황,
두 전체 cycle CSV byte parity, 정확 signed32 구간 증명, 두 native 합성 비교와
최종 DDC 재로딩/수동 설치 보존 PASS. UMC28 SSGWC0.9V125C/5ns,
41.2887kGE, setup slack+1.985234ns, 정상3cycle·II4, 빠른 MC 후보 응답에서
단일 DATA 정정9..17cycle. 같은 MC-core에서 산술 enable만 제거해7.7966%절감.
MC 저장소/포트/gather/patch/출력과 post-check 보호·물리 signoff는 포함하지 않는다.
수동 폴더: `/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER`.


---

### EXP-20261112-01 — MC ownership/publication and placement-cost ledger, static only

- **Status:** PROPOSED
- **Priority:** HIGH
- **Proposed by:** 2026-11-12 nightly Synthesis/Experiment-Planner.
- **Decision question:** For one named max-8 SEC60 MC integration route, when is original DATA actually safe to reuse, which ports/links constrain sustained core II, and would patch forwarding or MC-local exact syndrome formation remove a binding resource cost?
- **Why now:** three completed MC-core variants expose status/patch interfaces and measured core PPA, but gather, actual candidate latency, patch application, source leases and final payload transport remain outside them. A further clock/locator or code change is not justified before binding this system boundary.
- **Executor:** user's VS Code Codex on Linux after daytime approval. One static saved-source/contract/metadata audit with symbolic cost arithmetic; no production RTL modification or new run.
- **Related:** [Nov12 synthesis](../10_workspace/nightly/2026-11-12_04_summary_mc_ownership_publication_and_gl_cost.md), [1GHz contract](../source_code/pim_sec60_mc_1ghz_rtl/README.md), [1GHz results](2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md), [500MHz contract](../source_code/pim_sec60_mc_fast_rtl/README.md), [original MC contract](../source_code/pim_sec60_mc_buffer_rtl/README.md), [PuD mapping](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).
- **Dependencies:** the exact selected source/parameter hashes and existing saved MC integration description/closed interface metadata, if one exists. Use max-8 logical coefficients SHA2560d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa. Do not recursively search all archives or infer a physical MC implementation from a compliant testbench. No actual W/x arrays, max-7 CHECK cache, raw fault chunks or proprietary library copies are required.
- **Boundary:** read-only static audit and source-independent analytical receipts. No MC/statistical sampling, producer/replay, forced-fault/SMALL gate, RTL simulation, native/gem5, build/synthesis/STA, server/process polling, performance rerun, instrumentation, automatic retry/resume or scheduler action. Do not invoke verify/synth/gate/full/status launchers.
- **Cancellation/other work:** PuM mixed EXP-20261110-01 remains CANCELLED_BY_USER with4512completed evaluations/564chunks and63unfinished-chunk evidence preserved. This task neither resumes it nor activates prior validation proposals. Preserve g8 DONE, all three completed SEC60 cores, their results and pending original fetch-sweep status. EXP-20261111-01_root_return_coverage is a distinct PuM return-route audit, not a prerequisite or alias for this task.

#### Fixed functional and representation contract

Primary route: selected1GHz native-flat, ADDER_KIND=0,ADDER_BLOCK=6,LEAF_PIPE=0,REDUCE_PIPE=0,MATCH_PIPE=0,EARLY_READ=1; do not instantiate defaults and assume they are the selected profile. The500MHz short38 and original200MHz cores are reference schedules only, with their documented exact parameter/source hashes.

SEC60 uses logical g60,t1,r2,exact integer T0,no numerical retry. A complete presented group is60signed32 DATA plus4signed32 CHECK limbs=2048bits/256B. Logical DATA2k/2k+1 use max-8 anchors(a,+b)/(a,-b) from the fixed profile. CHECK limb order is C0_lo,C0_hi,C1_lo,C1_hi; reconstruct signed(lo)+256*signed(hi),not concatenation. Preserve active padding/order/tail identity; for4096outputs there are69groups/tail16real DATA. Max-7 R/CHECK values cannot be reused.

Acceptance captures weighted sums,not a DATA payload copy. The MC preserves the accepted original tuple through rsp_valid&&rsp_ready and supplies the later requested raw DATA word from that instance. The request bus may change immediately after acceptance. One core operation and one candidate read are outstanding; raw response has no ID and same-edge candidate request/response consumption is unsupported. Existing reset flush and same-edge old-response/new-request association must be represented,not replaced by a newly assumed tag protocol.

States0PASS,1CHECK_CANDIDATE,2CORRECTED,3DUE: patch is valid only for2. Status1does not repair CHECK. Original raw DATA/status fallback and no partial correction/retry remain. Core response is not itself MC patch publication or final consumer completion.

Selected syndrome arithmetic remains signed41; short corrector uses its documented full-width rejection,35bit absolute value,38bit cross-products and signed34patch/signed32fit. Exact max-8 sum|a|=214,sum|b|=220 gives conservative subset/full |s|<=477*2^31<2^40 for the signed32 term representation. Any changed reassociation/representation must keep a valid exact bound.

**Fault model/location/persistence and trials:** no new fault sampling or physical injection. MC storage/read/identity/control,corrector arithmetic and post-check paths are healthy within these source contracts. The source single-symbol model restores DATA or classifies a CHECK candidate; it does not claim CHECK_CANDIDATE repairs CHECK. Typed errors are already present in the accepted DATA/logical CHECK; original raw DATA remains immutable until the declared handshake,then owned through patch/last use or complete handoff. Two pre-acceptance CHECK-word bit flips below are a t1-overload control,not one physical lane fault or an MC fault rate. Wrong-source/reset examples violate the healthy integration precondition and are not new in-scope error channels. Statistical trials=0,new draws=0,new RNG/fixture seed=none. Existing RTL fixture seeds are binding metadata only; do not rerun them or transfer max-7 functional-MC rates into this profile.

#### A. One group-ready-to-safe-release ledger

Preselect one actual integration route for logical group0,segment0,requestID0,max-8 profile and its actual DATA order/tail convention; if that route does not exist, state NOT_IMPLEMENTED/OPEN. A document-level reference route may be described separately,never called observed integration.

Record events: group-ready/slot allocation,gather/presentation,acceptance a,first valid v,candidate request acceptance/raw response,response handshake h,patch or selected-view publication p,every relevant original/selected-state read,complete handoff if any,safe release r. For each record storage resource,tuple instance/version/ID association,coefficient/order/segment/tail identity,read/write/port/link,width,payload/status,owner and evidence/timing class SOURCE_REPORTED/MEASURED_SAVED/ASSUMED/UNKNOWN. Identify every consumer,including repeated/reordered reads. Do not label functional logical addresses physical.

Separate read-only source preservation through h from later instance ownership through p and last use. The core can accept a new request after h while the old MC publication is pending. A complete downstream handoff may release the original slot,but ownership/storage continues downstream. Account actual retained representation by phase:256B full group,240B DATA,patch/status or another layout;256B is not a universal post-handshake minimum.

Use half-open leases [allocation,r) for each named resource,including pre-acceptance waiting storage where applicable. Derive N_live(t),peak slots,byte-time and admission backpressure only from saved/named timings or explicitly labelled model arrivals. Mean B>=lambda*E[H] is necessary,not a burst guarantee. Missing r,port timing or route yields OPEN,not guessed throughput or new RTL work.

#### B. Compare two integration choices on the same lease and consumer set

1. **In-place patch versus patch-on-read forwarding.** Preserve raw DATA and expose selected(i)=patch_value only when status2and i=patch_index; otherwise raw_DATA[i]. Candidate reads before verdict still use accepted raw state. Every relevant post-verdict consumer must use the selected view. Retain base,actual patch and association until last use; preserve PASS/CHECK/DUE/status history. This is value-equivalent to one in-place assignment for every core outcome,including wrong corrections.

Count at most one avoided correction write/group and its dependency,39overlaybits(index6+value32+valid1) per live patch before status/association/alignment,all read muxes/ports/lookup and patch retention. Candidate/gather/output reads and source lease remain. If MC already forwards/selects the patch,record NO_NEW_CHANGE rather than inventing savings. Under declared full-group models only: shared32bit port is126accesses in-place versus125overlay; independent wide gather and8word/drain with exclusive write beat is9versus8write/drain beats. Neither is total GEMV latency.

2. **Full256B central presentation versus MC-local finished syndromes.** Identify where weighted arithmetic physically resides. A local fold must read all64signed32 terms of the same accepted instance exactly once,including active padding and CHECK coefficients -1/-256,then transmit two exact signed41syndromes. It retains the raw candidate read,source lease,locator/range/patch semantics and all existing aliases. Healthy storage/control alone does not qualify a new arithmetic front end.

Compare82payloadbits(11packed bytes or16B in two64bit fields) plus metadata,candidate and patch traffic against current256B presentation. Price local arithmetic+central locator+links+ports/buffers,not only the reduced central block. Local256Breads remain. If the present fold is already local or gather dominates,report that outcome. If partials are proposed,2*41*16bits=164B and32producers=328B before headers; finished-syndrome savings do not apply automatically.

Do not implement either option,assign published66.688kGE/1cycle timing to a new interface,or present a link-byte ratio as system speedup.

#### C. Preserve exact reference controls and model scopes

Source-independent controls were checked tonight; they are analytical receipts,not new implementation tests:
- Healthy captured DATA103,error3,candidate103 implies patch100. Candidate105would produce102only by violating source preservation; wrong-slot/reset-survival examples similarly violate the declared association/flush contract.
- Accepted DATA0=100,others0,CHECK low/high=(96,0,96,0) can arise from100XOR4in each low CHECK limb before acceptance. Syndrome(4,4) has only DATA0/error4 as a single-symbol explanation; immutable candidate100 yields patch96,E2=4%,zero syndrome. This t1-overload must be preserved by forwarding/local-fold equivalence,not hidden as a new RTL defect.
- Single C0damage gives CHECK_CANDIDATE/raw DATA100,not repaired CHECK. K0+K2=K12 yields another two-DATA alias. All1891H2column pairs are independent; no global SECDED claim.
- Normal1GHz model accepts a_i=2i ns,handshakes h_i=a_i+2ns and releases original full slots r_i=a_i+12ns. Peak6leases/1536B sustains modeled500Mgroups/s. Two slots give periodic0,2,12,14,…ns or166.667Mgroups/s;one gives83.333M. These are asymptotic model rates,not measured MC bandwidth. Fewer intervals can still have larger peaks/byte-time.
- Selected normal/DATA-path retirements are2/6cycles only under the stated next-edge raw response/no waits. For normal plus DATA-path fraction alpha (not true-restoration fraction), E[S]=2+4alpha+E[W] cycles. DUE classes require their own schedule.
- Fixed candidate read tau in ns requires q(T)=max(1,ceil(tau/T)),t_valid=(4+q)T,t_h=(5+q)T under synchronous/setup assumptions. tau2/5/8ns gives500MHzvalid/handshake10/12,14/16,16/18ns and1GHz6/7,9/10,12/13ns. Actual tau is UNKNOWN until bound.
- Normal II4ns/2ns with256Bpresentation requires64/128GB/s logical aggregate interface demand,not measured SRAM traffic. A hypothetical64bit1GHzlocal port has32gather beats/group and31.25Mgroups/s ceiling.

The optional independent third unit-sum check is SCREENED/DEFERRED,not another work item. It rejects the specific CHECK-pair syndrome(4,4,0),but H3has1800dependent triples of39711,including h0+h6=2h2,so it is not global SECDED. It adds two INT8 CHECK limbs or a changed g58+6map. Do not create a new K/cache/profile,Monte Carlo,RTL or coefficient-search prerequisite in this audit.

#### D. PuD g,L resource bridge, kept separate from SEC60 timing

Retain PuD DEC g4/t2/r4,original all-upper/root checks and full-tuple DATA+CHECK commit/no-retry/raw-DUE semantics. L4/L8/L12 counts are2096128/1047552/699392,logical40Bcapture sums83845120/41902080/27975680B. L12uses its own120/240DAG; do not use a divisible binary-L formula there.

For applicable mean service tau,n lanes,capture bandwidth beta and analytical resource budget T:
C*tau<=n*T,C*40<=beta*T,plus actual feedback,arrival peaks and lease storage. For divisible balanced L,C=ceil(M/g)*(2N/L-1). A worked sensitivity T2ms,n1,tau2ns,beta20GB/s gives Cmax1e6,L>=8.3800268525on supported balanced schedules; L4/L8fail,L12passes the count bounds. This is a MODEL resource example,not measured DEC service,quality selection,whole-GEMV latency or an experiment time cap. Do not substitute SEC1/5cycle timings or one-word patch semantics for DEC.

#### Metrics, criteria and decision impact

Required: evidence/identity/width/consumer coverage; group-ready/a/v/h/p/r and ownership by stage; candidate ns latency/gather/patch/output ports; peak slots/byte-time or explicit unknowns; actual selected-view policy; local versus central fold placement; access/byte/metadata and full-cost tables; service/DUE class unknowns; comparison's common lease and output contract.

PASS_SCOPED_LEDGER means internally consistent witnesses/derivations with explicit scope. Integration completeness is a separate PASS/PARTIAL/OPEN field; an absent route can finish the static audit usefully without a winner. Contradictory source/identity/width/status/cycle evidence is FAIL with a minimal witness. Missing timing is not a fabricated measured benefit or an instruction to run synthesis.

Favor later forwarding implementation only if an actual avoidable write/barrier is binding and all-reader mux/retention cost is feasible. Favor local finished-syndrome placement only if a real interconnect bottleneck exists and local read/compute plus central interface costs justify it. If a port/lease bottleneck already caps both clocks,or MC already implements the option,record that decision. The third-check reliability trade-off requires separate user review and actual fault-mix/cost justification. No new g/L winner,99%quality certificate,trust expansion or resumed PuM follows.

#### Resources and required future output

One CPU worker/thread,reserve one logical CPU,BLAS/OMP1,no GPU/model load. A few saved source/metadata files and a single static route should take seconds–minutes if available; actual parser/I/O/RSS is recorded rather than assumed. Overall/stage/tool wall caps=null,no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB guards. No source/build/cache/array duplication or raw-chunk scan; preserve PARTIAL on unavailable evidence/resource/user cancellation,no automatic retry/resume.

Required directory:
`30_experiments/runs/EXP-20261112-01_mc_ownership_cost/<unique-audit-id>/`

Save approval/source/profile/parameter bindings; accepted_group_ownership_and_consumer_ledger.csv; slot_lifetimes_and_byte_time.json; port_placement_and_candidate_latency.json; inplace_overlay_equivalence_and_cost.csv; central_local_fold_cost_and_widths.csv; service_gl_model_and_unknowns.json; coverage_and_missing_edges.json; decision.md; resource_receipt.json and exact read-only commands/compact arithmetic scripts. All are future artifacts. Later publication follows D35's explicit task scope. Status remains PROPOSED.


---

### EXP-20261114-01 — SEC60 source parity and verified publication gate

- **Status:** PROPOSED
- **Priority:** HIGH
- **Proposed by:** 2026-11-14 nightly Synthesis/Experiment-Planner.
- **Decision question:** Does one max-8 SEC60 route have a source tap and ownership contract that would let word parity recover the active DATA from two terminal bit flips? If the route can carry just one parity bit or cannot publish two patches atomically, is packet parity with explicit holds viable within the same delivery budget?
- **Why now:** Two terminal flips can produce either a wrong axis return or a zero-syndrome CORRECTED mispatch. Actual pre-fault encode and verified-data publication are the dependencies shared by both parity candidates. An axis hold alone can miss the wrong patch.
- **Executor:** User's VS Code Codex on Linux after daytime approval. One static route audit and deterministic integer model gate using standard-library arbitrary-precision arithmetic. Estimate seconds to a few minutes for the fixed fixtures after source binding, plus time to inspect the existing route. One worker/thread, reserve one logical CPU, no model load/GPU, no fixed RAM/AS or time/stage/tool cap, free disk ≥20 GiB and output ≤1 GiB.
- **Dependencies:** [Max-8 layout, anchors and tentative L64 target](2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md), [MC core contract and selected parameters](../source_code/pim_sec60_mc_1ghz_rtl/README.md), [measured core boundary](2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md), any saved implementation/route evidence for the same max-8 consumer. Pin source/profile and record where the route is only modeled. [Synthesis](../10_workspace/nightly/2026-11-14_04_summary_sec60_terminal_boundary.md) · [Explore](../10_workspace/nightly/2026-11-14_01_explore_sec60_check_candidate_data.md) · [Stress](../10_workspace/nightly/2026-11-14_02_stress_sec60_axis_hold_bypass.md) · [Alternatives](../10_workspace/nightly/2026-11-14_03_alternatives_sec60_terminal_erasures_and_cross_wave_checks.md).
- **Scope:** Existing saved records may establish a route or prove that the fields for a matched return audit exist. A bounded header/schema check is enough for this question. Record OPEN if there is no matching max-8 coverage. Preserve the max-7 data, 1 GHz core, prior PROPOSED ownership ledger and cancelled PuM campaign. The on-die RTL/fetch sweep is a separate pending request. This gate requires no new production RTL, build, synthesis, native/gem5 timing, model sampling, raw-campaign replay, automatic retry/resume or scheduler change. Saving results to GitHub later follows D35's separate publication scope.

#### Fixed configuration and boundary audit

Use (M=N=4096), signed INT8 (W,x), signed16 product, independent reset segments (L=64,512,4096). Group (g=60,t=1,r=2), exact integer (T=0), no retry. Use VSC max-8 anchored coefficient order with profile SHA256 `0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`. Signed32 DATA and ordered signed32 `C0lo,C0hi,C1lo,C1hi`, reconstruct `lo+256*hi` in signed41; baseline patch fits signed32. Tail checks all 60 and publishes only DATA0–15. Regenerate clean (R=KW) and each signed byte limb for the fixture inputs. For whole-attempt controls, all unnamed groups/segments are clean. Exact signed64 merge then low-32-bit signed serialization. Check final real DATA only.

Inspect one documented MC route, group0/segment0/request ID0 and one tail of the same route. Record group-ready and clean-source or pre-existing corruption location; tag/payload identity; candidate reads; verdict/handoff; patch publication; each relevant drain and final release. Bind the selected native-flat profile where applicable (ADDER_KIND=0, ADDER_BLOCK=6, LEAF_PIPE=0, REDUCE_PIPE=0, MATCH_PIPE=0, EARLY_READ=1). Capture and parity must share group, segment, layout, mask and generation. Route audit must locate where protected verification happens relative to the readout and every final consumer. A separately drained copy is a separate transfer unless demonstrably identical and protected through last use. Label source-reported, saved measurement, model and unknown separately. One named legal stall/reset/turnover chronology is sufficient for the cost ledger if bound; retain OPEN if actual ports or events are missing. Expanding the trust or tag/control fault model requires separate review.

#### Policies paired on the same fixtures

Retain baseline raw fallback diagnostics for each status. Show DUE-raw delivery where applicable. For the paired policy comparison use DUE withheld and hold an entire attempt when any group is withheld. Preserve baseline PASS/CHECK_CANDIDATE/CORRECTED/DUE telemetry, raw and patched DATA, and gate action separately. An added axis hold withholds CHECK_CANDIDATE before final delivery using the same DUE rule.

- **Packet parity:** one source even-parity bit over all 2,048 physical bits, protected with the same mask budget (frame length 2,049). If $S\ne0$ and observed parity agrees, hold before patch. If parity disagrees, use the original SEC action. If (S=0), retain original PASS. No tag/tuple reuse across generations.
- **Word parity:** 64 source even-parity bits, each per 32-bit physical word (frame length 2,112). With zero odd frames use ordinary SEC. Collapse two flagged limbs of the same logical CHECK; use one- or two-column solve of $H_E\delta=S$ with both equations, full rank, integrality, optional zero deltas and DATA signed32 fit. Reject >2 odd frames or invalid solves. Signed46 is a conservative width for two-column Cramer numerators; verify it and use exact reference arithmetic. No CHECK-limb write required for DATA-only delivery; distinguish internal logical CHECK hypothesis from repaired storage. Make two DATA selections atomic when needed.
- **Range comparator:** On baseline-selected active DATA, after a modeled patch, flag and hold values outside the inclusive ([-16256L,16384L]) interval, preserving the original value for diagnostics. No clamping or replacement; no flag for masked padding alone. Show the in-range escape.

#### Fault locations, persistence and deterministic trial set

**Primary scope:** clean source, correct tags encoded before terminal XOR, healthy checker/control and downstream publication of that verified generation. Run zero, each singleton and directed pairs on the observed physical packet (and on each variant's sideband). XOR distinct selected sites once after source encoding and before checking; use that same observation for candidate/erasure reads through snapshot retirement. The source stays unchanged. Bit indices 0–31 use signed two's-complement interpretation at bit31. No new RNG seeds, random draws, independence estimate or confidence interval.

For singleton coverage use two fixtures: gold DATA $e_2$ in first full group and in the last group (active 0–15). Use x0=1 and only W at that logical DATA2, term0, equal to 1. Terminal enumeration is L4096. Evaluate 1 + 2,048 masks per fixture for untagged payload, 1 + 2,049 packet-frame masks and 1 + 2,112 word-frame masks. This gives 12,424 deterministic frame/mask rows before directed controls (two fixtures times 6,212 rows), with all policy outcomes attached to those same rows. Pair policies on identical payload masks. For word tags include every tag-only singleton; for packet/word tags bit flips are site-local. Reuse the cited exhaustive two-bit evidence and rank proof, plus directed checks below. An exhaustive repeat or new Monte Carlo is unnecessary.

1. Identical observed packets: first gold (1,1,1) with C0lo bit1 flipped versus second gold $e_2$ with DATA0/1 bit0 flipped, on Explore's same (W) and two (x). Test payload alone and independently encoded parity for each clean world. For gold $e_2$ test DATA0 bit1 + DATA1 bit0 (bypass), tail DATA28/56 bit0 (padding) and DATA0 bits0/31 (two flips in one word). For gold $e_0$ test both low-CHECK bit0 clears. For zero gold test C0lo bit31 plus C0hi bit23 to cancel in one logical CHECK. In both tagged protocols include the DATA0 bit0 + first tag bit0 case (word tag belongs to DATA0) and, in word parity, DATA0 bit0 with DATA1's tag, two distinct tag-only sites (DATA0/DATA1), and both tags for C0lo/C0hi. Zero tag mismatch on the DATA/tag same frame invokes SEC. Retain a third payload flip (the Explore wrong-PASS triple), and the bypass plus packet tag flip or both affected word-tag flips as outside-radius controls.
2. Merge pair at L64 and L512: use only two nonzero input terms (x_0=x_L=1); W gives prefix $e_0+e_1+e_2$ in segment 0, zero in segment 1. In segment 0 flip DATA0/1 bit0. In segment 1 flip DATA0/1 or DATA2/3 bit0. Healthy merge gives SSE 0 or 4 under baseline raw axis delivery. Test exact vs held final disposition for both, then the Stress exact rounding witness at L4096 (same W/x and DATA0/1 bit7). The latter fails 1% by `327680000 > 327679999`.
3. Separate upstream-only and combined-stage controls: gold $e_2$, replace DATA8 ACC32 value 0 by −3 **before tag formation** at segment0/group0, retaining healthy CHECK. With no terminal flip ordinary SEC gives exact DATA and the packet parity rule holds. Then add the bypass XORs on DATA0/1 after tagging. Word parity locates both terminal sites but leaves SSE 54 under its two-column solve. Treat all three changed logical symbols as overload. No temporal rate assigned.
4. Persistent shared-domain control: gold $e_0$ generated by setting (x_{jL}=W_{0,jL}=1) for each reset segment (j) and other terms zero. Hypothesize a reused CHECK low-limb bit0 readout wire forced to 0 on **both** C0/C1 phases after tag generation for the target group in every segment. Hold this mapping and polarity for the entire attempt. Baseline wrong patch recurs; packet hold and word recovery should match their declared frame models when only those payload bits are affected and identities/tags remain healthy. The route may leave physical wire reuse unbound. The guarantee is per frame, with no assumed IID across phases or segments.
5. Downstream bypass control: pristine full gold $e_2$, healthy verified PASS, one flip at final drain DATA2 bit0 after verdict before serialization (not in the checker tuple). Record returned SSE=1 if this route has no subsequent check. Preserve mismatch between checked and delivered truth; no extension to the primary coverage claim.

#### Metrics and exit criteria

Save status × active exactness and by-cut matrices, including underlying operator output, rejected candidate and actually delivered DATA. Per attempt record Q, SSE, signed residual, exact good/bad deliveries and good/bad at 1/2/3%, all per attempted GEMV and conditional on delivery. For Q>0 compare `10000*SSE <= c*c*Q` in exact wide integers. For Q=0 record exactness/SSE and cut fields N/A. Report true restoration, false patch, retained wrong raw DATA, DUE, explicit holds and failed delivery separately. Use neighboring controls on the same attempt IDs and slot generation. Do not count deterministic masks as workload trials.

Produce cost bounds for the same route: original 256 B tuple, one logical tag bit or 64 bits, actual packing/preload/transfer and occupied port beats plus headers and queues. Distinguish folded XOR work, erasure solve, candidate reads, selected patch stores/muxes, atomicity and safe release. Show (69J) logical added bits or (552J) B for each L, round up separately for the actual transfer. Cite the existing L64 on-die model benchmark (normal II≤8 cycles and normal verdict increase ≤4 versus matched LOCAL4 at 8 products/cycle, same clock) **only** if testing a compatible modeled on-die route. For MC compare costs at the same route/clock/arrival and lease schedule. Mark unknown cycles or headroom explicitly; this model gate measures no PPA.

**PASS_SCOPED_MODEL:** all declared clean-entry controls and singleton masks pass their policy guarantees. Word parity delivers exact active DATA on every clean-entry mask of weight ≤2 in this gate and the independent pair/rank argument covers the omitted pairs. Packet parity delivers exact active DATA or holds in the same radius, and delivers every single-flip case. Reproduce baseline ambiguity, wrong CORRECTED, tail, merge, rounding and downstream counterexamples. Outside-boundary escapes are expected controls. FAIL any unexpected value/coverage mismatch, show a minimal witness, and do not advance that policy. Independently score actual route applicability BOUND/PARTIAL/OPEN, including evidence for encode-before-exposure and same verified generation through final use.

**Decision impact:** Advance word parity to engineering review only if a source tap and verified publication are bound, two-word ownership/atomic publication are possible, and the ledger shows service/lease headroom under the same budget. If these two-word costs bind while a one-bit tap plus hold fits, prefer packet parity only when a loss of exact deliveries and upstream-only SEC opportunities is acceptable to the consumer. With unknown physical weights or yield requirements retain that as a conditional trade-off, not a selection. If there is no suitable source tap or an unprotected independent drain, do not transfer the parity result to the delivered path. Record which boundary is missing and keep current SEC plus outcome accounting as reference. Verified upstream failures would motivate a separately reviewed architecture comparison; no automatic cross-wave or bank-striped campaign, g/L choice, or 99% claim follows.

#### Required future output

`30_experiments/runs/EXP-20261114-01_sec60_terminal_boundary/<unique-audit-id>/`

Save README and decision, pinned `config.json`, source/profile/route and approval hashes, independently readable exact commands and compact fixture script, `fixture_results.jsonl.gz` (or equivalent compact table), `attempt_status_disposition_truth.csv`, `source_to_publication_route.csv`, `tag_port_lease_cost.csv`, `saved_record_schema_and_OPEN.json` and `resource_receipt.json`. Preserve partial artifacts and report the reason on missing evidence, cancellation or failure. No automatic retry/resume. This item remains PROPOSED.


---

### EXP-20261115-01 — Block-scale trace and fault-envelope qualification

- **Status:** PROPOSED
- **Priority:** HIGH
- **Proposed by:** 2026-11-15 nightly Synthesis/Experiment-Planner.
- **Decision question:** On one genuine INT8 W / block UINT8 S trace, what is the longest tested no-extra-PIM-pass window with a bound arithmetic contract and the required one-physical-output repair envelope? Does 59 DATA + five CHECK supply a repair envelope that 60 DATA + four CHECK cannot certify on the same active coordinates?
- **Executor:** User's VS Code Codex on Linux after daytime approval. One bounded offline trace, arithmetic and certificate audit. One CPU worker/thread, one logical CPU reserved, BLAS/OMP=1. Estimate seconds to minutes for directed controls, minutes for one supplied trace depending on exact certificate work and I/O. Overall/stage/tool wall caps null and no fixed RAM/AS cap. Free disk ≥20 GiB and output ≤1 GiB. Record actual runtime/RSS. No GPU, dataset download, production RTL or synthesis, native performance run, large Monte Carlo, heuristic sign search sweep, extra PIM pass, replay, retry/resume or scheduler action.
- **Dependencies:** An available, authorized genuine trace with ordered W, x, intended integer S, output/term IDs, group/tail maps, update/block boundaries and stage contract. Record SHA256 hashes and provenance. An existing W/X-only capture with separate floating a/b does not establish the required UINT8 S. Saved matched signs may be verified. If S, a stage binding or a packing assignment is missing, report that evidence gap with **OPEN** or **NO_CERTIFICATE**, as applicable. No sign-search failure constitutes impossibility. [Current handoff](../10_workspace/CURRENT.md) · [Scale source and certificate tools](../source_code/pim_sec60_scale_research/README.md) · [Block-varying comparison](../10_workspace/active/checksum_lane_research/2026-11-15_block_varying_scales_4_5_lanes.md) · [Synthesis](../10_workspace/nightly/2026-11-15_04_summary_sec60_scale_and_ownership.md).
- **Decision scope:** This tests the primary scaled path and costs the actual consumers. Unscaled third-row routing and the earlier parity and MC ownership proposals are distinct. Preserve the max-7 experiment and original max-8 on-die fetch request. PuM g4 mixed remains CANCELLED_BY_USER. Future publication follows D35.

#### Fixed configuration

Use target M=N=4096, signed INT8 W and x, signed16 products, exact B8 subtotal with signed INT8 values, exact UINT8 S[i,block] applied to the B8 subtotal before ACC update, then uint32 modular update with the signed32 interpretation. Record whether the actual scale is constant for each physical B8 block and whether reset/capture can delimit the requested interval. Lossless integer S and unity CHECK scale must be bound for the proved input mappings. Unsigned, floating, rounded, saturated and post-GEMV scale contracts are separate evidence. Retain signed64 exact merge of selected scaled partials followed by signed64 comparison in this model. Record any actual consumer narrowing separately, scoring the actual delivered format only if fully bound. Healthy checks are independently encoded from intended W/S. Active padding stays in the packet and is masked at delivery. No numerical tolerance in the decoder, T=0.

Use one disclosed projection/input with immutable input IDs. For a valid B8-aligned trace use logical outputs 0–59 and terms 0–511. For each L in {8,16,64,448,512}, audit the prefix window [0,L). Use the first 59 of those same DATA coordinates for five CHECK comparisons. Use outputs 0–58 for paired decisions and report the extra g60 coordinate separately. Optional tail interpretation is limited to the fixed fixture below. These prefixes are nested and are one evidence slice. If the native scale or checkpoint contract disallows a window, record UNSUPPORTED_SCHEDULE and still give an explicitly labeled arithmetic MODEL row where the exact input representation permits. Record shortened tail arithmetic separately for L448 (nine full 448-term segments plus final 64 terms in a full target GEMV). No full-GEMV workload qualification is implied by the prefix sample.

- **Four CHECK g60 generic:** exact row of all ones over U=S·W, three balanced signed INT8 digits. One centered residue digit for Rₚ=balₚ(Σᵢ(i+1)Uᵢ) with p239 at all requested L, and p251 at L8/16 to distinguish the boundary. Physical packet order DATA0…59, three exact limbs low-to-high, one modular limb. Reconstruct signed digits with weights 1,256,65536; protect the full observed physical CHECK set using the existing range/GCD hypothesis test and exact DATA consensus. Compare exact-sum merge arithmetic in signed64 or wider with overflow checks. At most L512 clean scaled DATA fits signed32 at B8 boundaries under the full range bound.
- **Four CHECK g60 packed:** exact2+mod63157(2) if a saved sign table for that exact window gives every exact R column in [−32896,32639]. Positions +1,−1,…,+30,−30. Keep each sign fixed for the window and bind signs to actual W/S and group generation. 65521 may be checked only as the named scale-byte boundary control. Use noncentered representatives for 65521 as required by its signed-two-digit interval.
- **Five CHECK g59 packed comparator:** exact2+exact3 with the same signed-sum and position-coefficient families as the block-scale record. Position list +1,−1,…,+29,−29,+30. Exact narrow R range [−32896,32639], wide range [−8421504,8355711], signed-byte order low-to-high on both. Verify each clean physical CHECK ACC32 interval and the exact syndrome before assigning arbitrary single-output SEC to that window. For absent signs or packing failure retain NO_CERTIFICATE. Report generic five-lane exact3+mod63157(2) scope and cost as a documented fallback without launching another campaign.

#### Fault timing, fixed controls and samples

No RNG seeds, Bernoulli trials, probability weighting or new statistical samples. Pair clean p0 and directed fault observations on the same site and source where allowed. Execute only the named saved fixtures and one arithmetic binding slice of any genuine trace. Use one independently coded exact oracle for the declared raw tuple and carry all physical DATA and CHECK hypotheses, including unchanged/exact DATA explanations when CHECK is affected. Record fit and the consensus set. The following faults have zero rate assigned and are separate controls unless explicitly compounded by the original witness.

1. **Final-only versus intermediate ACC:** inject a single nonzero XOR mask with at most two bits on one observed ACC32 lane once, at the last fully updated word or immediately after the specified B8 update (after wrap), before further healthy updates and capture. Retain the altered state until healthy updates or reset. Use p251/L8 healthy and the p251/L16 final-only bits0/25 and first-B8 bits0/25 legal DUE fixtures from the linked certificates. Use the p239/L448 and L456 matched all-rows control (first-update bits20/29) as supplied in the B8 certificate. At L448 truncate the fixture to its first 448 terms. Include one exact CHECK-limb singleton (physical first exact limb, bit0 after final B8) on the same projection fixture. Apply no fresh fault at readback. State exact model, zero-init, and differing input/decoder controls even when masks repeat.
2. **Weight versus executed scale:** use the same group W/S within a named window, perturb only one DATA weight byte before the dot (held corrupt across its uses, normal precompute), or substitute execution scale in only one DATA lane/block immediately before S·u, keeping intended S metadata and CHECK healthy. No scale fault persists across blocks in this class. Apply the documented p63157 composite S1→138 with dot461 and bit S1→0 at dot63157, and the prime 65521 S1→0 at dot65521. For a nonblind comparison on the L8 exact2+mod63157 model use W₀,₀=x₀=S₀,₀=1, all other W/x terms zero, all signs +1 and S=1 for other rows, then replace W₀,₀ with −128. Require exact DATA restoration. Positive and negative arithmetic boundaries can use the certifier's saved same-input controls. Report scale-zero activations separately from masked errors. Use exact reachable-dot membership for scale certification rather than interval membership as if it were reachability.
3. **Fixed-owner boundary:** exactly two L64 reset segments, one active term per segment, W=x=1, scales p and 1 at target DATA0, missing its W bit0 in both segments. All intended precompute is healthy. Use p239 and p251 in the generic four-lane model. Require the fixed-role hypothesis to identify DATA0 from the informative segment and disambiguate the blind one (merged 240 or 252). Score blind-only, same-owner and the competing blind world using DATA1 with a switch to DATA0 in the informative segment. Use the same W with distinct selectable blind unit columns on lanes0/1 for the two worlds. This third fixture is a negative control for inference. The combined rule has no production permission and no claim for changing roles, missing informative observations or independent final consumers. Keep the actual single-segment policy as reference.
4. **Tail and healthy disposition:** in the L8 generic model use one term with W₂,₀=x₀=S₂,₀=1 and zeros elsewhere, tail mask DATA0…15. A CHECK low-limb final bit0 flip must preserve all active DATA. A DATA padding word final bit0 flip must be treated as an accessed physical site, while padding is excluded from delivered quality. With the two-segment fixed-owner fixtures, report raw fallback and the matched any-DUE-hold comparator. Keep the original consumer policy TBD where the route does not define it. The unscaled shared-clear 1→257 and raw SSE 288→304 controls stay linked in the synthesis as distinct evidence and are not tests of the scaled route.

Certificate references: [p251 final](../source_code/pim_sec60_scale_research/modular/p251_l8_range_certificate.md) · [p239 B8 order and exact range](../source_code/pim_sec60_scale_research/modular/acc_update_timing_certificate.md) · [scale byte](../source_code/pim_sec60_scale_research/modular/scale_byte_certificate.md) · [fixed-owner fixture](../10_workspace/nightly/2026-11-15_03_alternatives_sec60_one_wave_and_fixed_owner.md).

#### Metrics, criteria and design decision

Record ordinal snapshot and update IDs, raw field and logical symbol support, initial site and duration, per-physical-word healthy and observed ranges/gcd, wrap and signed error, p-blind nonzero event and surviving hypotheses, status, applied patch, delivered output and final disposition. Report true restoration, CHECK DATA-safe, wrong patch, raw wrong delivery, DUE and holds per named case. Track exactness/Q/SSE on emitted real coordinates after signed64 merge. For Q>0, compute 10000·SSE≤c²Q at c=1/2/3 in arbitrary-precision integers including equality. For Q=0 report SSE and exactness, cuts N/A. Distinguish good/incorrect per attempt and conditional on delivery. Partial prefix results must not be labeled whole-attempt rates or statistical confidence. Report bit-exact healthy parity, rows with certified packing and windows certified per fault model.

For the same target M,N and common coverage compute waves, CHECK bytes G·N·limbs for fixed valid all-window mode, useful capture 256·G·ceil(N/L), tail, reset/feedback count, metadata, merge storage and actual port/lease classes where bound. Separate logical byte counts from transport beats and cycle times. Include extra decoder work for candidate validation and any delayed publication requirement. With synthesis and measurement absent, route/clock/port/cost can stay OPEN.

**PASS_SCOPED_MODEL** requires exact p0 parity, all in-envelope positive controls correct, the documented DUE/blind/changing-owner negatives reproduced, no wrong DATA due to discarding a valid physical CHECK hypothesis, and consistent signed representation. FAIL on an unexpected error with a minimal witness. Score applicability to the trace independently as CERTIFIED / NO_CERTIFICATE / OPEN by window and fault class. A legal NO_CERTIFICATE or a missing source can still finish the audit. Mark actual path PARTIAL when attachments or format binding are missing. Keep rare-event probability and field estimates OPEN.

Advance the longest tested four-lane mode only for sites with verified coverage and acceptable capture/reset cost under the same route. If production tolerates only short windows, compare L8 p251 with longer p239 and their different proven sites before ranking. Advance packed five-lane only when its independent exact certificate materially resolves gaps that matter for the bound workload and the 70-vs-69 grouping and port costs fit. If no genuine UINT8 W/S is available or update ordering is unbound, retain the conditional arithmetic results and list the single missing data/protocol binding. Do not activate fixed-owner recovery from syndromes or use terminal parity to certify upstream execution faults. This gate makes no deployment, optimal L or 99% success claim.

#### Required future artifacts

`30_experiments/runs/EXP-20261115-01_block_scale_qualification/<unique-audit-id>/`

Save README, pinned config.json, source/approval/input manifest, exact scripts and commands, `trace_schema_and_native_bindings.json`, `slot_ranges_and_packing.csv`, `site_specific_certificate_matrix.csv`, `directed_controls_and_residuals.jsonl`, `capture_reset_decoder_cost.csv`, `decision.md`, `resource_receipt.json` and references to permitted original arrays. Preserve partial artifacts on a failed claim, unavailable input or cancellation. This proposal remains PROPOSED pending daytime approval.
