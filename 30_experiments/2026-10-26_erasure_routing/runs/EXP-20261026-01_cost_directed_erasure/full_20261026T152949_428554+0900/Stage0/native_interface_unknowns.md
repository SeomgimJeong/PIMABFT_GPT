# Native readiness

The executed software models use frozen W8/X8 and byte-sign-extended exact R, whole-coordinate signed64 arithmetic, protected checked128 verification, raw references, correction buffers and final release.

| Interface | Status |
|---|---|
| Whole-coordinate MAC/byte source interpreter | MODEL |
| Constant-times-syndrome checked128 verifier | IMPLEMENTED SOFTWARE MODEL |
| Native bank/register/OR/command mapping and limbs | OPEN |
| Native routing, spare delivery and added checker lanes | OPEN |
| Independently qualified physical diagnosis/current-map certificate | OPEN; routing uses GIVEN_MODEL_INPUT |
| Accepted source, encoder/association, destination correction and retained-source route | MODEL protected boundaries; native OPEN |
| FP8 arithmetic/one-T calibration/task quality | USER-DEFERRED; NOT EXECUTED |
| Device/RTL/area/native cycles/energy | NOT EXECUTED / UNKNOWN |

No command was sent to a PIM device or native simulator. A software graph does not establish native containment or hardware benefit.
