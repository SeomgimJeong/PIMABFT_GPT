# Scope and remaining work

These are exact integer functional and explicitly labeled timing-proxy experiments. Full native MIMDRAM MAT/LC/GB/timing support is a separate source bringup gate. A gem5 build alone does not validate full native MIMDRAM protection throughput. C2M_ECC_adapted uses actual nonlinear FR checks, observed-payload parity re-encoding and bounded replay; its conservative adapter is not claimed to be the optimal C2M RCA+ECC implementation.

PuM primary moment-code SEC/DEC/TEC/QEC is tested at small G. Large moment DEC/TEC/QEC support enumeration is deliberately blocked. The scalable systematic integer-RS alternative has different C, exact widths and measured MAJ exposure, so its curves/costs remain separate. Native >64-bit arithmetic and decoder timing remain open.

PIM uses61data+3checks mapped to64 existing logical owners. Wide checks are IDEAL_WIDE_CHECK until a real limb/carry schedule is validated. No PIM simulator is selected/installed and no native PIM throughput is reported. Storage XOR BER describes one frozen retention window, not native VRT/ECC reproduction.

Original source/x/control/bank verifier/encoder/correction/publication paths are protected where declared. Data and checksum compute are faultable. PIEC has no retry. Permanent-lane catalogues are not iid device samples. A pilot finishing does not establish99% unless the specified one-sided bounds and tail requirement pass; precision targets remain unmet wherever the reported interval is wider than0.002.


## Native timing / physical sensing qualification

Native build attempts and any small gem5 baseline are separate receipts under the request validation/throughput directory. All current throughput is PuD_PROXY; building gem5 does not establish full MIMDRAM MAT/LC/GB support. Four/sixteen-bank rows are partial sensitivities because a global per-ACT CA calendar is not expanded.

MAJ N counts declared modeled active data/check coordinates. Native MAT512-column sensing/unused masks remain unqualified; C2M includes all137 encoded columns and padding. No native physical reliability or optimal-C2M superiority is inferred from the model comparison. Copy/migration BER sensitivity and full large-K/native cost completion remain separately unexecuted.

Paper-informed C2M sensitivity sets000/111 sensing p_unlikely=0 and NOT/COPY p=0 as a limiting approximation; it is separate from common IID and is not a literal TableI/native residual-rate reproduction.

C2M max_retries=3 is per paired nonlinear/FR macro checkpoint (up to4attempts each), not a global three-replay budget for the entire GEMV. All actual macro retries are charged in directMC opportunities/time, with retained encoded inputs and exactly-once commit.
