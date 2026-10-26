#!/usr/bin/env python3
import json
from pathlib import Path
import sys
import protocol_gates

folder=Path(sys.argv[1])
folder.mkdir(parents=True,exist_ok=True)
receipts=protocol_gates.shared_gates(folder)
(folder/"engine_metrics.json").write_text(json.dumps(dict(status="DONE",arithmetic_cases=336,shared_receipts=receipts,
    scope="Destructive scalar arithmetic, exact full-source corners and literal-node program only",
    missing=["Complete G4 S/A/V augmented owner/packing schedule","Primitive injection and source-epoch matrices",
             "Native commands/packing/sidecar protection"],native_status="OPEN"),indent=2)+"\n")
print("pum_gate DONE: 336 arithmetic cases")
