"""Run the PIM reliability campaigns from one source directory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ORIGINAL_REF = "942008e336c66d515083a970e672bb96685601d4"
DRAW_SHA256 = "691b7509ff990cc8720746ca16c67ea6bc9f3536846791cf8371a7edb854c0da"
REFERENCE = Path("30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE")
DRAWS = REFERENCE / "confirmation/frozen_draws.jsonl.gz"

# The original runners resolve imports and audited file names relative to this layout.
LAYOUT = {
    "baseline": "30_experiments/2026-11-05_pim_h0_h1_peff_mc",
    "config/baseline": "30_experiments/2026-11-05_pim_h0_h1_peff_request",
    "config/coefficients": "30_experiments/2026-11-04_pim_secded_study/study/coefficients",
    "retry": "30_experiments/2026-11-08_pim_secded_retry",
    "retry_policy": "30_experiments/2026-11-09_pim_secded_retry_twice",
    "comparison": "30_experiments/2026-11-09_pim_retry_l2_mc"
}

BASELINE = Path(LAYOUT["baseline"])
RETRY = Path(LAYOUT["retry"])
COMPARISON = Path(LAYOUT["comparison"])


def stage_sources(workspace):
    for current, original in LAYOUT.items():
        shutil.copytree(
            str(ROOT / current),
            str(workspace / original),
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    (workspace / "BASE_COMMIT.json").write_text(json.dumps(ORIGINAL_REF) + "\n")


def stage_reference(workspace, include_audit):
    files = [DRAWS]
    if include_audit:
        files.extend((REFERENCE / "source_hashes.json", REFERENCE / "confirmation/report/summary.csv"))
    for name in files:
        target = workspace / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb") as stream:
            subprocess.run(
                ["git", "-C", str(ROOT), "show", ORIGINAL_REF + ":" + name.as_posix()],
                stdout=stream,
                check=True,
            )
    if hashlib.sha256((workspace / DRAWS).read_bytes()).hexdigest() != DRAW_SHA256:
        raise RuntimeError("frozen draw checksum mismatch")


def run(args, workspace):
    env = os.environ.copy()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[name] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    def python(script, *options):
        entry = workspace / script
        subprocess.run(
            [sys.executable, "-B", str(entry), *map(str, options)],
            cwd=str(entry.parent), env=env, check=True,
        )

    if args.mode == "validate":
        python(RETRY / "smoke.py")
        python(COMPARISON / "validate.py")
        return

    options = ["--data", args.data, "--output", args.output]
    if args.mode != "gate":
        options.extend(("--workers", args.workers))
    if args.mode == "baseline":
        python(BASELINE / "campaign.py", "full", *options)
        return

    stage_reference(workspace, include_audit=args.mode == "retry-once")
    options.extend(("--draws", workspace / DRAWS))
    if args.mode == "retry-once":
        python(RETRY / "controller.py", *options)
    else:
        options.extend(("--one-retry-run", args.one_retry_run))
        script = "gate.py" if args.mode == "gate" else "campaign.py"
        python(COMPARISON / script, *options)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("validate", help="run synthetic checks without OPT data")
    for mode in ("baseline", "retry-once", "gate", "compare"):
        command = modes.add_parser(mode)
        command.add_argument("--data", required=True, type=Path)
        command.add_argument("--output", required=True, type=Path)
        if mode != "gate":
            command.add_argument("--workers", type=int, default=8)
        if mode in ("gate", "compare"):
            command.add_argument("--one-retry-run", required=True, type=Path)
    args = parser.parse_args()
    for name in ("data", "output", "one_retry_run"):
        if hasattr(args, name):
            setattr(args, name, getattr(args, name).resolve())
    with tempfile.TemporaryDirectory(prefix="pim-reliability-") as directory:
        workspace = Path(directory)
        stage_sources(workspace)
        run(args, workspace)


if __name__ == "__main__":
    main()
