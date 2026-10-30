"""Independent rational decoder, state replay and output/accounting validation."""
from collections import Counter
from datetime import datetime
from fractions import Fraction
from functools import lru_cache
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD = REPO / "30_experiments/2026-10-27_pum_throughput_ber_request"
ROOT = REPO / "30_experiments/runs/EXP-20261030-01_residual_callback_accounting"


def load(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def independent_syndrome(values):
    return tuple(sum(Fraction(i+1)**j * values[i] for i in range(4))-values[4+j] for j in range(6))


@lru_cache(None)
def solvers():
    """RREF each full 6 x k support matrix, carrying a 6 x 6 RHS map.

    Unlike the production cofactor/pivot-minor solver, elimination consumes
    every equation over Fraction; integer maps are derived after elimination.
    """
    h = [[(i+1)**j for i in range(4)]+[-int(j==a) for a in range(6)] for j in range(6)]
    result = []
    for size in range(1,4):
        for support in itertools.combinations(range(10),size):
            rows = [[Fraction(h[j][i]) for i in support]+[Fraction(int(a==j)) for a in range(6)] for j in range(6)]
            for col in range(size):
                pivot = next(k for k in range(col,6) if rows[k][col])
                rows[col],rows[pivot] = rows[pivot],rows[col]
                scale = rows[col][col]
                rows[col] = [v/scale for v in rows[col]]
                for k in range(6):
                    if k!=col and rows[k][col]:
                        factor = rows[k][col]
                        rows[k] = [a-factor*b for a,b in zip(rows[k],rows[col])]
            maps = []
            for row in rows:
                coeff = row[size:]
                denominator = math.lcm(*(v.denominator for v in coeff))
                maps.append((tuple(int(v*denominator) for v in coeff),denominator))
            result.append((support,maps))
    return tuple(result)


@lru_cache(None)
def rational_decode(values):
    s = tuple(map(int,independent_syndrome(values)))
    if not any(s):
        return "PASS",values,()
    for support,maps in solvers():
        errors = []
        valid = True
        for k,(coeff,denominator) in enumerate(maps):
            numerator = sum(a*b for a,b in zip(coeff,s))
            if k>=len(support):
                if numerator:
                    valid = False
                    break
            elif numerator%denominator or numerator==0:
                valid = False
                break
            else:
                errors.append(numerator//denominator)
        if valid:
            restored = list(values)
            for i,e in zip(support,errors):
                restored[i] -= e
            assert not any(independent_syndrome(restored))
            return "CORRECTED",tuple(restored),support
    return "DUE",None,()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",nargs="?",type=Path)
    args = parser.parse_args()
    out = args.run or sorted(ROOT.glob("replay_*"))[-1]
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.monotonic()
    with gzip.open(out/"trial_records.jsonl.gz","rt") as stream:
        trials = [json.loads(line) for line in stream]
    with (out/"selected_trial_ids.csv").open() as stream:
        selection = list(csv.DictReader(stream))
    profile = load(REPO/load(out/"provenance.json")["profile"])["measured"]
    gold = load(out/"fixture.json")["gold"]
    checkpoint_count = 0
    for row,chosen in zip(trials,selection):
        assert row["job_id"]==chosen["job_id"] and row["trial_id"]==int(chosen["trial_id"])
        sites = json.loads(chosen["sites"])
        # Recover the original RNG sites, not merely the newly exported site file.
        seed = (20261027<<40)^row["trial_id"]^0x5049454350554d
        assert sites==sorted(random.Random(seed).sample(range(135680),row["f"]))==row["fault_sites"]
        merged,raw_merged = [0]*4,[0]*4
        due = False
        for cp, original in zip(row["checkpoints"],profile["checkpoints"]):
            received = tuple(cp["received"])
            state,published,locations = rational_decode(received)
            assert state==cp["status"] and list(locations)==cp["changed"]
            assert (list(published) if published is not None else None)==cp["published"]
            assert list(map(int,independent_syndrome(received)))==cp["syndrome"]
            assert cp["F"]==sum(original["site_start"]<=s<original["site_end"] for s in sites)
            assert cp["Q_data"]==sum(a!=b for a,b in zip(received[:4],original["golden"][:4]))
            assert cp["Q_check"]==sum(a!=b for a,b in zip(received[4:],original["golden"][4:]))
            if published is None:
                due = True
            else:
                assert sum(a!=b for a,b in zip(received,published))<=3
                assert not any(independent_syndrome(published))
                for i in range(4):
                    merged[i] += published[i]
            for i in range(4):
                raw_merged[i] += received[i]
            checkpoint_count += 1
        outcome = "DUE" if due else "exact_accepted" if merged==gold else "wrong_accepted"
        assert outcome==row["outcome"] and merged==row["host_partial_merge"]
        assert raw_merged==row["raw_whole"]
        if due:
            assert row["final"] is None and row["final_metrics"] is None
        else:
            e = [a-b for a,b in zip(merged,gold)]
            square = sum(a*a for a in e)
            actual = row["final_metrics"]
            assert actual["error"]==e and actual["Einf"]==max(map(abs,e))
            assert actual["L2"]==math.sqrt(square)
            assert actual["E2"]==math.sqrt(square/sum(a*a for a in gold))
    assert len(trials)==len(selection)==1001 and checkpoint_count==4004
    # All supports <=t with signed/high-plane amplitudes: mathematical controls,
    # not newly sampled fault trials. Also retain the check-only miscorrection.
    supported = 0
    for size in range(1,4):
        for support in itertools.combinations(range(10),size):
            for amplitude in (1,-1,1<<28):
                bad = [0]*10
                for k,i in enumerate(support):
                    bad[i] = amplitude*(1 if k%2==0 else -1)
                state,pub,_ = rational_decode(tuple(bad))
                assert state=="CORRECTED" and pub==(0,)*10
                supported += 1
    alias = (0,0,0,0,1,1,1,1,0,0)
    state,pub,locations = rational_decode(alias)
    assert state=="CORRECTED" and pub[0]==1 and pub[4:]==(1,1,1,1,1,1)
    assert rational_decode(pub)[0]=="PASS"  # wrong valid codeword stays accepted.
    # Independent literal row-state replay of three existing selected attempts.
    # Repeated validation is not an extra unique statistical sample.
    sys.path.insert(0,str(OLD/"src"))
    from pum.primitive_rows import DestructiveRows
    tokens = iter((out/"frozen_input.txt").read_text().split())
    ndots = int(next(tokens)); dots=[]
    for _ in range(ndots):
        bits,role,segment,k = [int(next(tokens)) for _ in range(4)]
        coeff = [int(next(tokens)) for _ in range(k)]
        x = [int(next(tokens)) for _ in range(k)]
        dots.append((bits,coeff,x))
    selected_replays = [trials[0],next(r for r in trials if r["f"]==1),next(r for r in trials if r["f"]==10)]
    literal=[]
    for row in selected_replays:
        machine = DestructiveRows(row["fault_sites"])
        actual = [machine.dot(coeff,x,bits) for bits,coeff,x in dots]
        expected = [value for cp in row["checkpoints"] for value in cp["received"]]
        assert actual==expected
        assert dict(machine.counts)==dict(MAJ=135680,COPY=369920,NOT=78880,INIT=455600)
        literal.append(dict(job_id=row["job_id"],trial_id=row["trial_id"],f=row["f"],status="PASS"))
        del machine
    # Independent signed arbitrary-return bounds; these aren't healthy-only widths.
    widths=[]
    for j in range(6):
        S = sum((i+1)**j for i in range(4))
        lo = -(1<<28)*S-((1<<28)-1)
        hi = ((1<<28)-1)*S+(1<<28)
        widths.append(next(b for b in range(1,128) if -(1<<(b-1))<=lo and hi<(1<<(b-1))))
    assert widths==[32,33,34,36,38,40]
    with (out/"callback_service_and_bytes.csv").open() as stream:
        service = list(csv.DictReader(stream))
    assert len(service)==4004
    assert sum(int(r["logical_capture_bits"]) for r in service)==1001*1160
    assert sum(int(r["field_rounded_capture_bytes"]) for r in service)==1001*160
    assert sum(int(r["normal_Cy_coefficient_terms"]) for r in service)==1001*96
    assert sum(int(r["alarm_decode_calls"]) for r in service)==sum(any(c["syndrome"]) for t in trials for c in t["checkpoints"])
    assert sum(int(r["changed_fields"]) for r in service)==sum(len(c["changed"]) for t in trials for c in t["checkpoints"])
    assert sum(int(r["host_merge_additions"]) for r in service)==4*sum(c["accepted"] for t in trials for c in t["checkpoints"])
    for summary in load(out/"summary.json")["strata"]:
        rows = [t for t in trials if t["f"]==summary["f"]]
        counts = Counter(t["outcome"] for t in rows)
        assert summary["exact"]==counts["exact_accepted"] and summary["DUE"]==counts["DUE"]
        assert summary["wrong_accepted"]==counts["wrong_accepted"]
        nret = sum(t["returned"] for t in rows)
        for eps in (.1,.5,1,2,5):
            nquality = sum(t["returned"] and t["final_metrics"]["E2"]<=eps/100 for t in rows)
            quality = summary[f"quality_{eps:g}pct"]
            assert quality["numerator"]==nquality
            assert quality["return_and_quality"]==nquality/len(rows)
            assert quality["quality_given_return"]==(nquality/nret if nret else None)
    provenance = load(out/"provenance.json")
    for path,digest in provenance["source_hashes"].items():
        assert hashlib.sha256((OLD/path).read_bytes()).hexdigest()==digest
    assert hashlib.sha256(Path(provenance["binary_path"]).read_bytes()).hexdigest()==provenance["binary_sha256"]
    assert time.monotonic()-start<300
    receipt = dict(status="PASS",independent_rational_decodes=checkpoint_count,
        supported_controls=supported,check_only_alias=dict(status=state,received=list(alias),published=list(pub),locations=list(locations),expected="wrong accepted control"),
        literal_primitive_state_replays=literal,full_return_signed_syndrome_bits=widths,
        original_sources_and_binary_unchanged=True,service_and_yield_denominators="PASS",
        validator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        wall_seconds=time.monotonic()-start,max_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        limitations="Independent mathematical/state validation; native callback/commit/timing not implemented")
    save(out/"independent_validation.json",receipt)
    manifest = load(out/"manifest.json")
    manifest.update(status="DONE_SCOPED",independent_validation="PASS",validated_at=datetime.now().astimezone().isoformat(),
                    remaining_native_service="OPEN; not part of the implemented retained-case backend")
    save(out/"manifest.json",manifest)
    print(json.dumps(dict(run=str(out),status="PASS",checkpoints=checkpoint_count,unique_attempts=1001,
                          validation_wall_seconds=receipt["wall_seconds"])))


if __name__=="__main__":
    main()
