"""Build compact running/final summaries without treating tail as success."""
from __future__ import annotations
from collections import Counter,defaultdict
import json
import math
from pathlib import Path
from runtime import csv_save,save,now,fingerprint,sha
from stats import FIELDS,OUTCOMES,CONDITIONAL,weighted_counts,direct_summary,binomial_cdf,validate_counts


def counts_of(result):
    candidates=[result,result.get("counts",{}),result.get("aggregate",{}),result.get("metrics",{})]
    for candidate in candidates:
        if all(k in candidate for k in ("trials",*OUTCOMES)):
            row={k:int(candidate[k]) for k in ("trials",*FIELDS) if k in candidate}
            validate_counts(row)
            return row
    return None


def aggregate(root,make_plots=True):
    root=Path(root);manifest=json.loads((root/"manifest.json").read_text())
    completed=[]
    for path in sorted((root/"jobs").glob("*/result.json")):
        item=json.loads(path.read_text())
        if item.get("status")=="DONE" and "result" in item and "job_sha256" in item:
            job_path=path.parent/"job.json"
            if sha(job_path)!=item["job_sha256"] or json.loads(job_path.read_text())["spec"]!=item["spec"]:
                raise ValueError("Completed job no longer matches frozen input: "+str(path))
            completed.append(item)
    done_ids={item['job_id'] for item in completed}
    expected_fixed=defaultdict(set);expected_direct=defaultdict(set)
    if (root/'plan.json').exists():
        for job in json.loads((root/'plan.json').read_text())['jobs']:
            spec=job['spec'];profile=spec['profile_id']
            if spec.get('family')=='fixed_f':expected_fixed[profile].add(job['job_id'])
            if spec.get('family')=='direct_mc':expected_direct[profile,spec['p']].add(job['job_id'])
    groups=defaultdict(list);profiles={};summary=[];propagation=[];timing=[];direct=[]
    for item in completed:
        spec=item["spec"];result=item["result"];counts=counts_of(result)
        group=spec.get("profile_id",fingerprint({k:v for k,v in spec.items() if k not in ("f","p","seed","trials","chunk","job_id")}))
        if spec.get("family")=="timing":
            timing.append({**result.get("metrics",result),"job_id":item["job_id"],"spec":spec})
        elif counts:
            groups[group].append((item,counts));profiles[group]=spec
            qhist=result.get("q_hist",result.get("Q_histogram",result.get("q_histogram",{})))
            if isinstance(qhist,dict):
                for q,count in qhist.items():
                    propagation.append(dict(profile_id=group,job_id=item["job_id"],family=spec.get("family"),f=spec.get("f"),p=spec.get("p"),Q=q,count=count))
            elif isinstance(qhist,list):
                for entry in qhist:
                    propagation.append({**entry,"profile_id":group,"job_id":item["job_id"],"family":spec.get("family"),"stratum_f":spec.get("f"),"p":spec.get("p")})
            if not qhist:
                path=root/"jobs"/item["job_id"]/"propagation.csv"
                if path.exists():
                    import csv
                    with path.open() as stream:
                        for row in csv.DictReader(stream):
                            propagation.append({**row,"profile_id":group,"job_id":item["job_id"],"family":spec.get("family"),"stratum_f":spec.get("f"),"p":spec.get("p")})
        else:
            timing.append({**result,"job_id":item["job_id"],"spec":spec})
        summary.append(dict(job_id=item["job_id"],backend=spec.get("backend"),family=spec.get("family"),
              profile_id=group,elapsed_seconds=item["elapsed_seconds"],**(counts or {})))
    strata_rows=[];reweighted=[];crosschecks=[];ci=[];permanent=[];goodput=[]
    for group,items in groups.items():
        spec=profiles[group]
        fixed=defaultdict(Counter);n_values=set();checkpoint_cap=1
        fixed_meta={};direct_counts=defaultdict(Counter);direct_N=defaultdict(set)
        direct_time=defaultdict(float);direct_useful=defaultdict(int);direct_opportunities=defaultdict(int)
        latency_contract=None
        if spec.get("backend")=="pum":
            template_path=Path(items[0][0]["result"]["template_path"])/"template.json"
            template=json.loads(template_path.read_text())
            from throughput.experiment import timing_for_template
            latency_contract=timing_for_template(template,dict(spec,arm="MP",banks=1,service_fraction=.05,buffer_groups=2))
            assert latency_contract["N"]==items[0][0]["result"]["N"]
            assert latency_contract["input_sha256"]==items[0][0]["result"]["template_input_sha256"]
            assert sha(template_path.parent/"input.txt")==template["input_sha256"]
            assert sha(Path(template["binary"]))==template["build"]["binary_sha256"]
            from pum.experiment import build_template
            baseline=build_template(dict(spec,scheme="M0",t=0,r=0))
            base_timing=timing_for_template(baseline,dict(spec,arm="M0",banks=1,service_fraction=.05,buffer_groups=2))
            latency_contract["baseline_latency_proxy_seconds"]=base_timing["latency_proxy_seconds"]
            latency_contract["p0_latency_ratio"]=latency_contract["latency_proxy_seconds"]/base_timing["latency_proxy_seconds"]
            receipt=dict(latency_contract);receipt.pop("timeline",None)
            save(root/"profiles"/group/"matching_proxy_timing.json",receipt)
        for item,counts in items:
            task=item["spec"];result=item["result"]
            N=result.get("N",result.get("n_opportunities",result.get("metrics",{}).get("N")))
            if N is not None:
                N=int(N)
            cap=result.get("checkpoint_cap",result.get("checkpoint_count",1))
            if isinstance(cap,int):checkpoint_cap=max(checkpoint_cap,cap)
            family=task.get("family",task.get("task"))
            if family=="fixed_f":
                if N is None:raise ValueError("Fixed-F result missing actual N")
                n_values.add(N);f=int(task["f"])
                fixed[f].update(counts);fixed_meta[f]=task
            elif family=="direct_mc":
                direct_counts[task["p"]].update(counts)
                direct_N[task["p"]].add(N)
                metrics=result.get("metrics",{})
                direct_time[task["p"]]+=metrics.get("total_proxy_seconds",0.)
                direct_useful[task["p"]]+=metrics.get("completed_useful_ops",0)
                direct_opportunities[task["p"]]+=metrics.get("N",0)
            elif family=="permanent_lane":
                permanent.append(dict(profile_id=group,job_id=item["job_id"],lane=task.get("lane"),
                    mode=task.get("mode"),bit=task.get("bit"),mapping=task.get("mapping"),fixture=task.get("fixture"),
                    **counts,uncertainty_unit="deterministic location catalogue; not independent device samples"))
        for p,row in sorted(direct_counts.items()):
            ns=direct_N[p]
            rates=direct_summary(dict(row),checkpoint_cap=checkpoint_cap)
            finished_sample=bool(expected_direct[group,p]) and expected_direct[group,p].issubset(done_ids)
            adaptive=spec.get("backend")=="throughput"
            direct.append({**row,**{key+"_rate" if key in OUTCOMES else key:value for key,value in rates.items()},
                           "profile_id":group,"p":p,"N":None if adaptive else next(iter(ns)) if len(ns)==1 else None,
                           "N_kind":"adaptive_path_not_fixed" if adaptive else "fixed_first_attempt",
                           "total_adaptive_opportunities":direct_opportunities[p] if adaptive else None,
                           "predetermined_sample_complete":finished_sample,
                           "CI_interpretation":"fixed_predeclared_sample" if finished_sample else "EXPLORATORY_PARTIAL_CENSORING_NOT_CERTIFIED"})
            if latency_contract:
                seconds=latency_contract["latency_proxy_seconds"]
                goodput.append(dict(profile_id=group,p=p,method="direct_MC_fixed_schedule",backend="PuD_PROXY",
                     actual_N=latency_contract["N"],matching_input_sha256=latency_contract["input_sha256"],
                     latency_proxy_seconds=seconds,attempted_GEMVs_per_second=1/seconds,
                     p0_latency_ratio=latency_contract["p0_latency_ratio"],
                     exact_goodput_GEMVs_per_second=row["exact_accepted"]/row["trials"]/seconds,
                     valid_for="Same actual primitive schedule; fixed service_fraction sensitivity; no PIEC retry"))
            elif direct_time[p]>0:
                seconds=direct_time[p]
                goodput.append(dict(profile_id=group,p=p,method="direct_MC_adaptive_C2M",backend="PuD_PROXY",
                     actual_total_opportunities=direct_opportunities[p],trials=row["trials"],
                     total_proxy_seconds=seconds,attempted_GEMVs_per_second=row["trials"]/seconds,
                     exact_goodput_GEMVs_per_second=row["exact_accepted"]/seconds,
                     completed_useful_operations_per_second=direct_useful[p]/seconds,
                     fixed_N_reweight="FORBIDDEN on adaptive path"))
        if not fixed:continue
        if len(n_values)!=1:raise ValueError(f"Fixed-N profile has inconsistent N: {group} {n_values}")
        N=n_values.pop()
        for f,row in sorted(fixed.items()):
            strata_rows.append(dict(profile_id=group,N=N,f=f,**row))
        grid=spec.get("p_grid",manifest.get("p_grid",[]))
        for p in grid:
            row=weighted_counts(N,float(p),dict(fixed),checkpoint_cap=checkpoint_cap)
            finished_sample=bool(expected_fixed[group]) and expected_fixed[group].issubset(done_ids)
            row['predetermined_sample_complete']=finished_sample
            row['CI_interpretation']='fixed_predeclared_sample' if finished_sample else 'EXPLORATORY_PARTIAL_CENSORING_NOT_CERTIFIED'
            if not finished_sample:
                row['meets_99pct_success']=False
                row['meets_99pct_conditional_correction']=False
            row.update(profile_id=group,t=spec.get("t",1),G=spec.get("G",61),K=spec.get("K"),m=spec.get("m"),
                       panel=spec.get("panel"),fixture=spec.get("fixture"),mapping=spec.get("mapping"),
                       P_F_le_t_analysis_only=binomial_cdf(N,float(p),int(spec.get("t",1))))
            reweighted.append(row)
            if latency_contract:
                seconds=latency_contract["latency_proxy_seconds"]
                goodput.append(dict(profile_id=group,p=p,method="stratified_fixed_schedule",backend="PuD_PROXY",
                     actual_N=N,matching_input_sha256=latency_contract["input_sha256"],tail_mass=row["tail_mass"],
                     latency_proxy_seconds=seconds,attempted_GEMVs_per_second=1/seconds,
                     p0_latency_ratio=latency_contract["p0_latency_ratio"],
                     exact_goodput_completion_low=row.get("exact_accepted_completion_low",0)/seconds,
                     exact_goodput_completion_high=row.get("exact_accepted_completion_high",1)/seconds,
                     exact_goodput_CI_low=row.get("exact_accepted_CI_low",0)/seconds,
                     exact_goodput_CI_high=row.get("exact_accepted_CI_high",1)/seconds))
            for outcome in OUTCOMES:
                ci.append(dict(profile_id=group,p=p,metric=outcome,estimate_known_mass=row.get(outcome+"_estimate_known_mass"),
                    CI_low=row.get(outcome+"_CI_low"),CI_high=row.get(outcome+"_CI_high"),
                    completion_low=row.get(outcome+"_completion_low"),completion_high=row.get(outcome+"_completion_high"),
                    tail_mass=row["tail_mass"],method="exact per-stratum binomial + Bonferroni + missing mass"))
            matching=[d for d in direct if d["profile_id"]==group and math.isclose(d["p"],float(p),rel_tol=1e-12,abs_tol=0)]
            for d in matching:
                low,high=row.get("exact_accepted_CI_low",0),row.get("exact_accepted_CI_high",1)
                overlap=max(low,d["exact_accepted_CI_low"])<=min(high,d["exact_accepted_CI_high"])
                valid=finished_sample and d['predetermined_sample_complete'] and row['tail_mass']<=1e-4
                crosschecks.append(dict(profile_id=group,p=p,tail_mass=row["tail_mass"],reweight_CI_low=low,
                    reweight_CI_high=high,direct_CI_low=d["exact_accepted_CI_low"],direct_CI_high=d["exact_accepted_CI_high"],
                    CI_overlap=overlap,status=("PASS" if overlap else "REVIEW_STATISTICAL_DISCREPANCY") if valid else "PROVISIONAL_PARTIAL_OR_UNRESOLVED_TAIL"))
    for name,rows in (("summary.csv",summary),("strata.csv",strata_rows),("reweighted.csv",reweighted),
                      ("direct_mc.csv",direct),("confidence_intervals.csv",ci),("propagation.csv",propagation),
                      ("nofault_throughput.csv",timing),("fixed_vs_direct_crosscheck.csv",crosschecks),
                      ("persistent_lane_summary.csv",permanent)):
        csv_save(root/name,rows)
    csv_save(root/"error_dependent_throughput.csv",goodput)
    completed_trials=sum(row.get("trials",0) for row in summary)
    tail_complete=sum(row["tail_mass"]<=1e-4 for row in reweighted)
    achieved=sum(row["meets_99pct_success"] for row in reweighted)
    save(root/"aggregate_status.json",dict(updated_at=now(),completed_jobs=len(completed),completed_trials=completed_trials,
        planned_jobs=manifest.get("planned_jobs"),reweighted_points=len(reweighted),tail_complete_points=tail_complete,
        one_sided_99pct_success_points=achieved,crosschecks=len(crosschecks),
        state=manifest.get("status"),native_status="See separate native source bringup; functional/proxy results do not certify native timing",
        no_pooled_physical_error_rate=True))
    text=f"# {manifest['experiment_id']} execution\n\nStatus: {manifest['status']}. Updated {now()}. "
    text+=f"Completed {len(completed)}/{manifest.get('planned_jobs','?')} planned jobs; {completed_trials:,} actual functional trials.\n\n"
    text+="[Summary](summary.csv) · [Strata](strata.csv) · [Reweighted curves](reweighted.csv) · [Direct MC](direct_mc.csv) · [Confidence bounds](confidence_intervals.csv) · [Crosschecks](fixed_vs_direct_crosscheck.csv)\n\n"
    text+=f"Reweighted points with missing mass <=1e-4: {tail_complete}/{len(reweighted)}. "
    text+="Other points remain unresolved by stratification; use direct MC where available. Missing tail is never assigned success. "
    text+="Analytical P(F<=t) counts primitive events and is not measured decoder coverage. "
    text+="Conditional metrics retain their own numerators/denominators; exact accepted includes masking.\n\n"
    text+="CP intervals are exact binomial intervals with Bonferroni across measured strata/metrics. "
    text+="While predetermined profile samples are incomplete, displayed fixed-n bands are exploratory and are not certified under wall-clock censoring;99% flags remain disabled. "
    text+="Multiple checkpoints in one GEMV use bounded-cluster Hoeffding intervals rather than treating correlated checkpoints as independent. "
    text+="Permanent lane rows enumerate locations, not independent physical devices; no binomial device confidence interval is assigned.\n\n"
    text+="No native PIM throughput, FP, PIM simulator selection, PIEC retry or C2M+PIEC experiment is performed. "
    text+="PuM timing is labeled PuD_PROXY wherever native MAT support/measurement is absent. "
    text+="C2M conservative parity re-encode cost is not claimed optimal. See [LIMITATIONS](LIMITATIONS.md) and [manifest](manifest.json).\n"
    (root/"RESULT_ANALYSIS.md").write_text(text)
    if make_plots and (reweighted or permanent or timing):
        from plots import create
        create(root,reweighted,permanent,timing)
    return dict(completed_jobs=len(completed),completed_trials=completed_trials,tail_complete_points=tail_complete)
