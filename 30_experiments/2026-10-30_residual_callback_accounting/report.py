"""Summarize/plot saved records without executing any fault trials."""
import argparse
import csv
from datetime import datetime
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "runs/EXP-20261030-01_residual_callback_accounting"


def distribution(values):
    values = sorted(values)
    if not values:
        return dict(n=0,median=None,p95=None,p99=None,maximum=None)
    def q(p):
        return values[max(0,math.ceil(p*len(values))-1)]
    return dict(n=len(values),median=q(.5),p95=q(.95),p99=q(.99),maximum=values[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    out = args.output or sorted(ROOT.glob("replay_*"))[-1]
    started=time.monotonic()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with gzip.open(out/"trial_records.jsonl.gz","rt") as stream:
        trials=[json.loads(line) for line in stream]
    summary=json.loads((out/"summary.json").read_text())
    distributions=[]
    for f in range(11):
        rows=[t for t in trials if t["f"]==f]
        for arm in ("raw_metrics","final_metrics"):
            for metric in ("L2","RMS","Einf","E2","highest_error_magnitude_bit","highest_changed_return_bit",
                           "affected_outputs","sign_changes","largest_error_energy_fraction"):
                distributions.append(dict(f=f,stage=arm,metric=metric,
                    **distribution([t[arm][metric] for t in rows if t[arm] is not None and t[arm][metric] is not None])))
        # Host sums of four signed29 words need signed31 representation.
        # Keep the original low29 return-field diagnostic, and expose the
        # complete host-merge bit position separately rather than truncating it.
        gold=json.loads((out/"fixture.json").read_text())["gold"]
        distributions.append(dict(f=f,stage="raw_host_merge_signed31",metric="highest_changed_bit",
            **distribution([max((((a & ((1<<31)-1)) ^ (b & ((1<<31)-1))).bit_length()-1)
                                for a,b in zip(t["raw_whole"],gold)) for t in rows])))
    (out/"residual_distributions.json").write_text(json.dumps(dict(distributions=distributions,
        bit_contract="raw_metrics.highest_changed_return_bit is a low29 return-field diagnostic; raw_host_merge_signed31 gives full host-sum bit positions",
        quantiles="nearest rank; no confidence or population coverage claim"),indent=2)+"\n")
    with (out/"residual_distributions.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(distributions[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(distributions)
    # Fault role/stage classification follows the actual frozen 19+3*29
    # MAJs per input-bit iteration. These are the same sites, not new injections.
    fault_roles=[]
    for t in trials:
        for site in t["fault_sites"]:
            dot,inside=divmod(site,3392)
            cp,role=divmod(dot,10)
            iteration,phase=divmod(inside,106)
            term,bit=divmod(iteration,8)
            fault_roles.append(dict(job_id=t["job_id"],trial_id=t["trial_id"],f=t["f"],site=site,
                checkpoint=cp,role="data" if role<4 else "check",field=role,
                input_term=cp*4+term,input_bit=bit,operation="AND_partial_product" if phase<19 else "ACC_full_adder",
                source_bit=phase if phase<19 else "",accumulator_bit=(phase-19)//3 if phase>=19 else "",
                full_adder_MAJ_phase=(phase-19)%3 if phase>=19 else ""))
    assert len(fault_roles)==5500
    with (out/"retained_fault_site_roles.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(fault_roles[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(fault_roles)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(8,6),layout="constrained")
    strata=summary["strata"]
    exact=[100*r["exact"]/r["n"] for r in strata]
    due=[100*r["DUE"]/r["n"] for r in strata]
    wrong=[100*r["wrong_accepted"]/r["n"] for r in strata]
    x=list(range(11))
    axes[0].bar(x,exact,label="Exact returned",color="white",edgecolor="black")
    axes[0].bar(x,due,bottom=exact,label="DUE / no result",color=".7",edgecolor="black",hatch="///")
    axes[0].bar(x,wrong,bottom=[a+b for a,b in zip(exact,due)],label="Wrong returned",color="black")
    axes[0].set(ylabel="Retained attempts (%)",ylim=(0,122),yticks=list(range(0,101,20)),xticks=x,
                title="One frozen TEC case: 1 clean + 100 attempts per f=1...10")
    axes[0].legend(ncol=3,fontsize=8,loc="upper center",bbox_to_anchor=(.5,1.02))
    axes[1].plot(x,[r["raw_predecode_E2"]["p95"] for r in strata],"ko-",label="Before decoding: p95 E2")
    axes[1].plot(x,[r["returned_E2"]["maximum"] or 0 for r in strata],"ks--",fillstyle="none",label="Returned: max E2")
    axes[1].set(yscale="symlog",xlabel="Injected MAJ sense-result faults f",ylabel="Relative L2 error (ratio)",xticks=x)
    axes[1].legend(fontsize=8)
    fig.savefig(out/"outcomes_and_residuals.svg")
    fig.savefig(out/"outcomes_and_residuals.png",dpi=150)
    plt.close(fig)
    # Normalize serialization whitespace only. SVG geometry and kernel fault
    # token sequences are unchanged; original site identities/hashes stay intact.
    for name in ("outcomes_and_residuals.svg","fault_sites.txt"):
        path=out/name
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    # Idempotent report addition; all outcome labels remain unchanged.
    report=out/"RESULT_ANALYSIS.md"
    marker="\n## Interpretation of the measured retained subset\n"
    text=report.read_text().split(marker)[0]
    text+=marker+"\n"
    text+=("Returned residuals were exactly zero for every returned attempt in each stratum; no wrong accepted result was observed. "
           "At f1/2/3 all100 attempts returned; f4..10 returned98/97/89/82/76/64/55 of100. "
           "Consequently all proposed numeric cuts0.1/0.5/1/2/5% give P(quality|return)=1 in this subset, "
           "but P(return AND quality) equals the declining return fraction. Relaxing an offline quality cut does not recover DUE attempts.\n\n"
           "Before decoding, error magnitudes were often large: f1 p95 E2=1798.139 (ratio), max7192.556; "
           "f10 max8990.706. These are diagnostic raw errors, not residual errors in accepted outputs. "
           "The observations do not support assuming that unsupported corruption is automatically a small numeric perturbation.\n\n"
           "Across the retained rows, the4004 checkpoints contain2704 CORRECTED,1157 PASS and143 DUE outcomes. "
           "Every3861 observed checkpoint with Qdata+Qcheck<=3 restored its entire codeword; no repaired value exceeded signed29. "
           "A separate deterministic checker-only overload control DOES miscorrect healthy data into a different valid codeword. "
           "Thus zero observed wrong acceptance in this subset is not an out-of-radius safety guarantee or a zero-SDC bound.\n\n"
           "Original historical consistency:2 saved individual witnesses match exactly,14 fully selected jobs (696 attempts) match all counts and joint histograms, "
           "and11 partially selected jobs satisfy the original aggregate/histogram containment checks. "
           "Independent Fraction/RREF decoding matched all4004 checkpoints;525 supported amplitude/support controls and3 existing-trial literal row-state replays passed.\n\n"
           "The reference normal service is constant at4 calls/96 Cy terms/160 capture bytes per attempt. "
           "Alarm calls rise from0.98/attempt at f1 to3.78 at f10, and changed fields rise from0.98 to6.72. "
           "Those branch counts help parameterize error service. Native dispatch/ACK/commit/queue costs remain OPEN; "
           "they cannot justify a native throughput ranking or transferring this fresh-reset M4 result to larger live-prefix g,L choices.\n\n"
           "Bit-position contract: raw_metrics.highest_changed_return_bit is the low29 return-field diagnostic. "
           "The sum of four raw signed29 words needs signed31; residual_distributions.json separately reports its complete "
           "raw_host_merge_signed31 highest changed bit. Absolute numeric error-bit positions are retained independently.\n\n"
           "![Retained outcomes and residuals](outcomes_and_residuals.svg)\n")
    report.write_text(text)
    receipt=dict(status="PASS",script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        generated_at=datetime.now().astimezone().isoformat(),wall_seconds=time.monotonic()-started,
        max_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,workers=1,
        new_fault_attempts=0,distributions=len(distributions),fault_site_roles=len(fault_roles),
        plotted_source="summary.json; no resampling, smoothing, pooled reliability estimate or new error budget")
    (out/"report_generation.json").write_text(json.dumps(receipt,indent=2)+"\n")
    resources=json.loads((out/"resources_missing_trials_and_limits.json").read_text())
    resources["postprocess_wall_seconds"]=receipt["wall_seconds"]
    resources["postprocess_max_RSS_KiB"]=receipt["max_RSS_KiB"]
    resources["publication_output_bytes_before_checksum_index"]=sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    assert resources["publication_output_bytes_before_checksum_index"]<100*1024**2
    (out/"resources_missing_trials_and_limits.json").write_text(json.dumps(resources,indent=2)+"\n")
    checksums={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted(out.rglob("*")) if p.is_file() and p.name!="checksums.json"}
    (out/"checksums.json").write_text(json.dumps(checksums,indent=2)+"\n")
    print(json.dumps(dict(output=str(out),report="RESULT_ANALYSIS.md",status="PASS",new_fault_attempts=0)))


if __name__=="__main__":
    main()
