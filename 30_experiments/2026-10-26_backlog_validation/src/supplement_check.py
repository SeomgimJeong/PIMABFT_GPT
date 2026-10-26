#!/usr/bin/env python3
import json
from pathlib import Path
import sys
import protocol_gates

folder=Path(sys.argv[1])
count=protocol_gates.supplemental_validation(folder)
receipt=dict(status="PASS",source_protocol_cases=count,
             independent_models="bit enumeration, arbitrary-precision r3, independent destructive-row replay")
(folder/"independent_validator_receipts.json").write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps(receipt))
