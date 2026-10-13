# Counted software traffic

Each logical access reads one W8 byte or one R16 two-byte word. Unit16 mode charges one aligned 16-byte access per logical gather/MAC operand; no cache/coalescing is assumed. Repair charges a read-modify-write physical unit, a fresh unit readback and six-symbol column verification. Payload serialization is row-major W8 then row-major little-endian R16. All unaffected unit bytes are captured, preserved and checked.

Full audit: 8K logical payload bytes, 6K individual gathers (96K bytes in unit16), 11K integer add/multiply/subtract operations (syndrome arithmetic only; decoder control operations separately excluded). Candidate:8 logical bytes /96 unit bytes. Odd probes: p=ceil(log_64 K), minimum1; each6K products and8K logical payload bytes. Every R product is charged. The original input retention reports E*K bytes, tentative augmented result retention6*E*4 bytes. Counts are software comparators, not LPDDR6 commands, energy or hardware latency.
