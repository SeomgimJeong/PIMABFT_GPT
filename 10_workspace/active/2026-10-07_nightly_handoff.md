# Nightly Handoff — 2026-10-07

Today is expected to be mostly paper reading, so the nightly researcher should not wait for a new daytime design proposal. Use the repository's existing confirmed state and open questions to perform independent research.

## Goal for tonight
Advance the PIEC reliability research beyond the current conversation rather than merely summarize it.

The confirmed direction currently includes:
- PIM reliability using ABFT/checksum-style protection.
- OD-ECC is not part of the intended design direction; its redundancy may be repurposed if physically usable.
- Safely correct what can be corrected; use retry for cases that cannot be corrected with sufficient confidence.
- RowHammer and other explicitly out-of-scope faults should not consume research time.
- A full MAC-lane failure is an important target fault.
- LPDDR6-PIM is the current concrete architecture context; final code/group/checksum choices remain open.

Treat the above only as a starting boundary. Do not assume the current proposed checksum/group organization is optimal.

## Independent research questions worth attacking
Choose the most decision-relevant one, or a better one discovered from literature/evidence.

1. What is the smallest fault model that is both realistic for LPDDR6-PIM digital compute and strong enough to justify the mechanism?
2. How should one physical MAC-lane fault map into ABFT symbols when the same hardware is reused for data and checksum computation?
3. What checksum/code structure gives the best "safe correction when confident, otherwise retry" behavior while minimizing silent miscorrection?
4. Is the current row-group formulation actually the right protection domain, or is there a better mapping aligned with PU/lane/bank fault domains?
5. How should checksum corruption itself be handled when OD-ECC is removed?
6. Which FP/BF16 numerical effects fundamentally limit syndrome-based correction or thresholding?
7. What prior PIM reliability / ABFT / accelerator fault-tolerance work most directly threatens the novelty or suggests a substantially better design?
8. Which design uncertainty can be resolved most efficiently by a Linux-server experiment tomorrow?

## Expectations
- Search for alternatives, not only refinements of the current idea.
- Try to falsify the strongest candidate.
- Separate source-backed facts, mathematical implications, architecture assumptions, and new proposals.
- Prefer a small number of high-value design alternatives over many shallow ideas.
- If a heavy experiment is needed, specify it in enough detail for the 07:00 synthesis pass to add it to `30_experiments/QUEUE.md`.
- Do not change canonical decisions overnight.

## Desired morning outcome
By 07:00, provide:
- the strongest surviving candidate direction,
- the most serious unresolved reliability risk or counterexample,
- at least one genuinely competitive alternative if one exists,
- and a short prioritized list of experiments or analyses that would most reduce uncertainty next.
