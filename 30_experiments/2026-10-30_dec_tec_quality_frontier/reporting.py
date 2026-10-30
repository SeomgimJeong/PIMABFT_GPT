"""Actual EXP30-03 outcomes, pointwise exact intervals and scoped frontiers.

No row in analysis/results is read: those are prior analytical forecasts.
Only saved complete-attempt residuals from this invocation supply measurements.
"""
from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

from scipy.stats import beta

HERE = Path(__file__).resolve().parent
POLICIES = ("M0", "M1", "P0", "P1")
STAGES = ("safety", "pilot", "refinement", "confirmation")
PROFILE_FIELDS = ("architecture", "M", "N", "g", "code", "L", "p", "layout", "input_family")
POLICY_LABELS = {
    "raw_no_checks_companion": "M0", "matched_trace_check_only_no_repair": "M1",
    "bounded_decoder_raw_due": "P0", "bounded_decoder_candidate_range_guard_raw_due": "P1",
}


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def csvwrite(path, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: ("NA" if value is None else json.dumps(value, separators=(",", ":"))
                             if isinstance(value, (list, dict, tuple)) else value)
                         for k, value in row.items()} for row in rows)


@lru_cache(None)
def exact_interval(successes, n, alpha=.05):
    if n == 0:
        return dict(estimate=None, lower95=None, upper95=None, lower_one_sided95=None,
                    upper_one_sided95=None, n=0, successes=0)
    if not 0 <= successes <= n:
        raise ValueError("successes outside sample denominator")
    return dict(estimate=successes/n,
        lower95=0. if successes == 0 else float(beta.ppf(alpha/2, successes, n-successes+1)),
        upper95=1. if successes == n else float(beta.ppf(1-alpha/2, successes+1, n-successes)),
        lower_one_sided95=0. if successes == 0 else float(beta.ppf(alpha, successes, n-successes+1)),
        upper_one_sided95=1. if successes == n else float(beta.ppf(1-alpha, successes+1, n-successes)),
        n=n, successes=successes)


def quantiles(values):
    values = sorted(v for v in values if v is not None and math.isfinite(v))
    if not values:
        return dict(n=0, median=None, p95=None, p99=None, maximum=None)
    def q(p):
        return values[max(0, math.ceil(p*len(values))-1)]
    return dict(n=len(values), median=q(.5), p95=q(.95), p99=q(.99), maximum=values[-1])


def find_number(data, names):
    for key in names:
        if key in data and data[key] is not None:
            return int(data[key])
    return None


def policy_metrics(trial, payload):
    """Recompute integer success when squared norms/residual vectors exist.

    Floating backend E2 is descriptive only; threshold comparisons remain exact.
    Zero-reference success requires zero absolute residual.
    """
    merged = {**trial, **payload}
    norm2 = find_number(merged, ("gold_norm_sq", "norm_sq", "norm2", "gold_norm2", "gold_squared_norm", "squared_norm"))
    err2 = find_number(merged, ("error_norm_sq", "error_sq", "error2", "squared_error", "error_squared_norm"))
    error = merged.get("error", merged.get("residual"))
    gold = merged.get("gold", merged.get("reference"))
    output = merged.get("output", merged.get("returned_y"))
    if error is None and output is not None and gold is not None:
        error = [int(a)-int(b) for a, b in zip(output, gold)]
    if error is not None:
        exact_error2 = sum(int(v)**2 for v in error)
        if err2 is not None and err2 != exact_error2:
            raise ValueError("saved squared error does not match full residual vector")
        err2 = exact_error2
    if gold is not None:
        exact_norm2 = sum(int(v)**2 for v in gold)
        if norm2 is not None and norm2 != exact_norm2:
            raise ValueError("saved squared reference norm does not match reference vector")
        norm2 = exact_norm2
    if err2 is None or norm2 is None:
        raise ValueError("complete numerical record needs exact error and reference squared norms")
    if err2 < 0 or norm2 < 0:
        raise ValueError("negative squared norm")
    good = {str(k): (err2 == 0 if norm2 == 0 else 10000*err2 <= k*k*norm2) for k in (1, 2, 3)}
    for k in (1, 2, 3):
        for key in (f"quality{k}", f"success{k}", f"success_{k}pct", f"quality_{k}pct"):
            if key in payload and bool(payload[key]) != good[str(k)]:
                raise ValueError(f"saved {key} disagrees with integer threshold")
    coord_zero_errors=sum(int(g)==0 and int(e)!=0 for e,g in zip(error,gold)) if error is not None and gold is not None else None
    max_coord_relative=max((abs(int(e))/abs(int(g)) for e,g in zip(error,gold) if int(g)),default=0) if error is not None and gold is not None else None
    return dict(error_sq=err2, norm_sq=norm2, zero_reference=norm2 == 0, exact=err2 == 0,
                E2=math.sqrt(err2/norm2) if norm2 else None, absolute_L2=math.sqrt(err2),
                absolute_Linf=max(map(lambda x: abs(int(x)), error)) if error is not None else payload.get("Einf", payload.get("absolute_Linf")),
                zero_reference_coordinate_errors=coord_zero_errors,max_nonzero_coordinate_relative_error=max_coord_relative,
                infinite_coordinate_relative_error=bool(coord_zero_errors),
                success=good, error=error)


def read_trials(folder, errors=None):
    for name in ("trials.jsonl.gz", "trial_records.jsonl.gz", "trials.jsonl"):
        path = folder/name
        if path.exists():
            opener = gzip.open if path.suffix == ".gz" else open
            try:
                with opener(path, "rt") as stream:
                    for line in stream:
                        if line.strip():
                            yield json.loads(line)
            except (OSError,EOFError,json.JSONDecodeError,UnicodeDecodeError) as exc:
                if errors is None:
                    raise
                errors.append(dict(file=str(path),error=type(exc).__name__+": "+str(exc)))
            return


def flatten_costs(value, prefix=""):
    result = {}
    for key, field in value.items():
        name = prefix+key
        if isinstance(field, dict):
            result.update(flatten_costs(field, name+"."))
        elif isinstance(field, (int, float)) and not isinstance(field, bool):
            if math.isfinite(field):
                result[name] = field
    return result


def _metric_arrays(trials, policy):
    metrics = []
    for trial in trials:
        policies = trial.get("policies", trial.get("results", {}))
        payload = policies.get(policy)
        if payload is None:
            payload = next((v for k, v in policies.items() if POLICY_LABELS.get(k) == policy), None)
        if payload is not None:
            if payload.get("returned") is False:
                raise ValueError("EXP30-03 always-output contract violated: missing returned vector")
            metrics.append(policy_metrics(trial, payload))
    return metrics


def summarize_trials(folder, labels):
    """Stream large matrices; retain scalar metrics and covariance factors only."""
    metrics={policy:[] for policy in labels}
    cost_sums={policy:Counter() for policy in labels}
    cost_ns={policy:Counter() for policy in labels}
    moments={policy:None for policy in labels}
    ids=[]
    counters=Counter();read_errors=[]
    for ordinal,trial in enumerate(read_trials(folder,read_errors)):
        ids.append(trial.get("trial",trial.get("trial_id",ordinal)))
        for key,value in flatten_costs(trial.get("counters",{})).items():
            counters[key]+=value
        for policy in labels:
            payloads=trial.get("policies",trial.get("results",{}))
            payload=payloads.get(policy)
            if payload is None:
                payload=next((v for k,v in payloads.items() if POLICY_LABELS.get(k)==policy),None)
            if payload is None:
                continue
            if payload.get("returned") is False:
                raise ValueError("EXP30-03 always-output contract violated")
            metric=policy_metrics(trial,payload)
            error=metric.pop("error")
            metrics[policy].append(metric)
            if error is not None:
                if moments[policy] is None:
                    moments[policy]=dict(n=0,sum=[0]*len(error),sum_of_squares=[0]*len(error))
                moment=moments[policy]
                if len(moment["sum"])!=len(error):
                    raise ValueError("residual vector dimension changed within one configuration")
                moment["n"]+=1
                for i,value in enumerate(error):
                    value=int(value)
                    moment["sum"][i]+=value
                    moment["sum_of_squares"][i]+=value*value
            costs=trial.get("policy_costs",trial.get("costs",{}))
            if isinstance(costs,dict):
                chosen=costs.get(policy,costs)
                if isinstance(chosen,dict):
                    for key,value in flatten_costs(chosen).items():
                        cost_sums[policy][key]+=value;cost_ns[policy][key]+=1
    if len(ids)!=len(set(ids)):
        raise ValueError(f"duplicate physical attempt IDs in {folder}")
    averaged={policy:{key:value/cost_ns[policy][key] for key,value in cost_sums[policy].items()} for policy in labels}
    return metrics,ids,averaged,moments,counters,read_errors


def _target_label(ci, target, certifiable, complete):
    if not ci["n"]:
        return "UNMEASURED"
    if not complete:
        return "PARTIAL_DESCRIPTIVE"
    if certifiable and ci["lower_one_sided95"] >= target:
        return "CONFIRMED_POINTWISE"
    if ci["upper95"] < target:
        return "FAILED_EVIDENCE_POINTWISE" if certifiable else "DISCOVERY_FAILED_EVIDENCE"
    if ci["estimate"] >= target:
        return "ESTIMATED_PASS_UNRESOLVED" if certifiable else "DISCOVERY_ESTIMATED_PASS"
    return "UNRESOLVED" if certifiable else "DISCOVERY_BELOW_TARGET"


def aggregate(run_dir):
    run_dir = Path(run_dir)
    rows, cost_rows, confidence, statuses, no_correction, residual_moments, norm_strata = [], [], [], [], [], [], []
    roots = []
    for stage in STAGES:
        base = run_dir/stage
        if (base/"plan.json").exists():
            roots.append((stage, base, load(base/"plan.json")))
    if not roots:
        raise ValueError("No executed stage plan found at <run>/<stage>/plan.json")
    for stage, base, plan in roots:
        for job in plan["jobs"]:
            jid = job["job_id"]
            folder = base/"jobs"/jid
            saved = load(folder/"result.json") if (folder/"result.json").exists() else {}
            profile = job["profile"]
            expected = int(job["attempts"])
            requested = saved.get("requested_attempts", expected)
            # Do not count infrastructure failures/omitted policy records as successes.
            status = saved.get("status", "UNMEASURED")
            namespace = job.get("seed_namespace", "")
            certifiable = stage == "confirmation" and "heldout" in namespace and bool(plan.get("frozen_profile_list_sha256"))
            labels = job.get("policy_labels", ["M0"] if job.get("r") == 0 else ["M1", "P0", "P1"])
            summaries,observed_ids,observed_costs,moments,counters,read_errors=summarize_trials(folder,labels)
            if read_errors:
                status="CORRUPT_PARTIAL_RECORDS"
            statuses.append(dict(stage=stage,job_id=jid,status=status,declared_attempts=expected,
                                 complete_physical_records=len(observed_ids),unresolved_attempts=max(0,expected-len(observed_ids)),
                                 record_read_errors=read_errors))
            source_cost = saved.get("policy_costs",saved.get("costs", saved.get("cost", {})))
            for policy in labels:
                metrics = summaries[policy]
                n = len(metrics)
                complete = n == expected and status in ("DONE", "DONE_SCOPED", "COMPLETE", "COMPLETED", "PASS")
                counts = {str(k):sum(m["success"][str(k)] for m in metrics) for k in (1,2,3)}
                ci = exact_interval(counts["1"], n)
                q = quantiles([m["E2"] for m in metrics])
                row = dict(stage=stage,job_id=jid,**{k:profile.get(k) for k in PROFILE_FIELDS},
                    sampling_mode=profile.get("sampling_mode", "joint_fixture_fault"),fixed_fixture_seed=profile.get("fixed_fixture_seed"),
                    policy=policy,display_policy=policy if policy in ("M0", "M1") else profile["code"]+"_"+policy,
                    declared_attempts=expected,complete_attempts=n,unresolved_attempts=max(0,expected-n),
                    status=status,batch_complete=complete,confirmation_eligible=certifiable and complete,
                    successful_1pct=counts["1"],successful_2pct=counts["2"],successful_3pct=counts["3"],
                    estimate_1pct=ci["estimate"],lower95=ci["lower95"],upper95=ci["upper95"],
                    lower_one_sided95=ci["lower_one_sided95"],exact_outputs=sum(m["exact"] for m in metrics),
                    zero_reference_attempts=sum(m["zero_reference"] for m in metrics),
                    data_return_rate=1. if n else None,
                    gold_norm_min=min((math.sqrt(m["norm_sq"]) for m in metrics),default=None),
                    gold_norm_max=max((math.sqrt(m["norm_sq"]) for m in metrics),default=None),
                    infinite_coordinate_relative_error_attempts=sum(m["infinite_coordinate_relative_error"] for m in metrics),
                    max_nonzero_coordinate_relative_error=max((m["max_nonzero_coordinate_relative_error"] for m in metrics
                                                               if m["max_nonzero_coordinate_relative_error"] is not None),default=None),
                    E2_median=q["median"],E2_p95=q["p95"],E2_p99=q["p99"],E2_max=q["maximum"],
                    absolute_L2_max=max((m["absolute_L2"] for m in metrics),default=None),
                    absolute_Linf_max=max((m["absolute_Linf"] for m in metrics if m["absolute_Linf"] is not None),default=None),
                    certainty="pointwise; fixed sample heldout only" if certifiable else "exploratory / no certification",
                    **{f"target_{int(100*target)}":_target_label(ci,target,certifiable,complete) for target in (.99,.95,.90)})
                rows.append(row)
                strata=defaultdict(list)
                for metric in metrics:
                    bin_label="zero" if metric["norm_sq"]==0 else f"10^{math.floor(math.log10(metric['norm_sq'])/2)} to 10^{math.floor(math.log10(metric['norm_sq'])/2)+1}"
                    strata[bin_label].append(metric)
                for bin_label,items in strata.items():
                    norm_strata.append(dict(stage=stage,job_id=jid,policy=policy,gold_L2_bin=bin_label,
                        n=len(items),successes_1pct=sum(m["success"]["1"] for m in items),
                        estimate_1pct=sum(m["success"]["1"] for m in items)/len(items),
                        scope="descriptive fixed decade bins; not pooled into a stratified binomial certificate"))
                confidence.append(dict(stage=stage,job_id=jid,policy=policy,profile=profile,
                    intervals={str(k):exact_interval(counts[str(k)],n) for k in (1,2,3)},
                    confirmation_eligible=row["confirmation_eligible"],complete_batch=complete,
                    population="independent fault draws for named fixed fixture" if profile.get("sampling_mode")=="fixed_fixture_faults" else
                               "joint independent W/x from named synthetic distribution and independent physical faults",
                    seed_namespace=namespace,multiplicity="pointwise per frozen producer/policy; no family-wide guarantee",
                    no_optional_stopping_certificate=not complete))
                if moments[policy] is not None:
                    moment=moments[policy];mn=moment["n"]
                    residual_moments.append(dict(stage=stage,job_id=jid,policy=policy,n=mn,
                        mean_numerators=moment["sum"],mean_denominator=mn,
                        sample_covariance_diagonal_numerators=[mn*a-b*b for a,b in zip(moment["sum_of_squares"],moment["sum"])],
                        sample_covariance_denominator=mn*(mn-1) if mn>1 else None,
                        full_covariance="Lossless factorization in retained trial residual rows: Cov_ij=(n*sum(e_i*e_j)-sum(e_i)*sum(e_j))/(n*(n-1)); undefined at n<2",
                        residual_factor_file=str((folder/"trials.jsonl.gz").relative_to(run_dir))))
                costs = source_cost.get(policy, source_cost) if isinstance(source_cost, dict) else {}
                if not isinstance(costs, dict):
                    costs = {}
                numeric_costs = flatten_costs(costs)
                if "useful_MN_terms" in numeric_costs:
                    if numeric_costs["useful_MN_terms"] != profile["M"]*profile["N"]:
                        raise ValueError("observed useful_MN_terms differs from the intended M*N workload")
                    numeric_costs.pop("useful_MN_terms")
                # Prefer per-trial observed counters over a formula-only scalar if supplied.
                averaged=observed_costs[policy]
                cost_row = dict(stage=stage,job_id=jid,**{k:profile.get(k) for k in PROFILE_FIELDS},policy=policy,
                    complete_attempts=n,useful_MN_terms=profile["M"]*profile["N"],
                    **numeric_costs,**{"observed_mean."+k:v for k,v in averaged.items()},
                    **{"shared_trace_counter_mean."+k:v/len(observed_ids) for k,v in counters.items()} if observed_ids else {},
                    count_scope="functional bitline/reference operations, not native elapsed commands",
                    native_latency="OPEN",silicon_area="OPEN",physical_link_alignment="OPEN",
                    queue_buffer_feasibility="OPEN unless explicit calibrated model is separately supplied",
                    writeback_ACK="not present in fresh external merge; physical final output/capture still charged")
                cost_rows.append(cost_row)
    csvwrite(run_dir/"frontier.csv",rows)
    csvwrite(run_dir/"costs.csv",cost_rows)
    csvwrite(run_dir/"job_completion.csv",statuses)
    csvwrite(run_dir/"output_norm_strata.csv",norm_strata)
    by_id = defaultdict(dict)
    for row in rows:
        by_id[row["stage"],row["job_id"]][row["policy"]]=row
    for stage,base,plan in roots:
        for job in plan["jobs"]:
            if job.get("r",0)==0:
                continue
            policies = by_id[stage,job["job_id"]]
            raw = by_id.get((stage,job["companion_raw_job"]),{}).get("M0")
            for label in ("P0","P1"):
                protected = policies.get(label)
                matched = policies.get("M1")
                if protected is None:
                    continue
                no_correction.append(dict(stage=stage,job_id=job["job_id"],
                    **{k:job["profile"].get(k) for k in PROFILE_FIELDS},policy=label,
                    M0_n=raw["complete_attempts"] if raw else 0,M0_success=raw["estimate_1pct"] if raw else None,
                    M1_n=matched["complete_attempts"] if matched else 0,M1_success=matched["estimate_1pct"] if matched else None,
                    protected_n=protected["complete_attempts"],protected_success=protected["estimate_1pct"],
                    M0_E2_p95=raw["E2_p95"] if raw else None,M1_E2_p95=matched["E2_p95"] if matched else None,
                    protected_E2_p95=protected["E2_p95"],
                    baseline_notice="M0 has native data widths/no checks; M1 is the same protected trace and extra checks with data correction disabled"))
    csvwrite(run_dir/"no_correction_comparison.csv",no_correction)
    dump(run_dir/"confidence.json",dict(method="Exact Clopper-Pearson; two-sided95 and one-sided95 lower; pointwise only",
        fixed_sample_requirement="Only complete predeclared confirmation batches with heldout namespace are eligible for CONFIRMED",
        unknown_cells="NA, never zero",intervals=confidence))
    with gzip.open(run_dir/"residual_moments.jsonl.gz","wt") as stream:
        for moment in residual_moments:
            stream.write(json.dumps(moment,separators=(",", ":"))+"\n")
    boundaries = derive_boundaries(rows)
    csvwrite(run_dir/"largest_L_by_g.csv",boundaries["largest_L"])
    csvwrite(run_dir/"smallest_g_by_L.csv",boundaries["smallest_g"])
    csvwrite(run_dir/"cost_pareto.csv",cost_pareto(rows,cost_rows))
    csvwrite(run_dir/"external_service_MODEL.csv",service_model(cost_rows))
    plots = make_plots(run_dir,rows,cost_rows)
    write_analysis(run_dir,rows,statuses,boundaries,plots)
    receipt = dict(status="PASS",configurations=len(statuses),policy_rows=len(rows),measured_policy_rows=sum(r["complete_attempts"]>0 for r in rows),
        confirmation_eligible_policy_rows=sum(r["confirmation_eligible"] for r in rows),figures=plots,
        reporting_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    dump(run_dir/"reporting_receipt.json",receipt)
    checksums = {str(p.relative_to(run_dir)):hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in sorted(run_dir.rglob("*")) if p.is_file() and p.name!="report_checksums.json"}
    dump(run_dir/"report_checksums.json",checksums)
    return receipt


def pick_cost(row,names):
    for name in names:
        value=row.get(name,row.get("observed_mean."+name))
        if isinstance(value,(int,float)):
            return value
    return None


def cost_pareto(rows,cost_rows):
    by_id={(r["stage"],r["job_id"],r["policy"]):r for r in rows}
    groups=defaultdict(list)
    for cost in cost_rows:
        key=(cost["stage"],cost["job_id"],cost["policy"])
        quality=by_id[key]
        if cost["stage"]=="safety" or not quality["complete_attempts"]:
            continue
        maj=pick_cost(cost,("MAJ","MAJ_sites","maj_sites"))
        capture=pick_cost(cost,("capture_field_bytes","capture_bytes","field_rounded_capture_bytes"))
        if maj is None or capture is None:
            continue
        # Different physical width arms stay distinct. True M0 naturally has
        # another layout, and remains available as an explicit companion control.
        context=tuple(cost[k] for k in ("stage","M","N","input_family","p","layout"))
        groups[context].append(dict(stage=cost["stage"],job_id=cost["job_id"],policy=cost["policy"],
            **{k:cost.get(k) for k in PROFILE_FIELDS},MAJ=maj,capture_field_bytes=capture,
            success_estimate=quality["estimate_1pct"],lower_one_sided95=quality["lower_one_sided95"],
            confirmation_eligible=quality["confirmation_eligible"]))
    result=[]
    for context,values in groups.items():
        for row in values:
            dominated=any(other["MAJ"]<=row["MAJ"] and other["capture_field_bytes"]<=row["capture_field_bytes"] and
                other["success_estimate"]>=row["success_estimate"] and
                (other["MAJ"]<row["MAJ"] or other["capture_field_bytes"]<row["capture_field_bytes"] or
                 other["success_estimate"]>row["success_estimate"]) for other in values)
            result.append(dict(**row,empirical_point_estimate_Pareto=not dominated,
                uncertainty="Estimated trade-off only; statistical ranking and silicon timing not established"))
    return result


def service_model(cost_rows):
    """Named, uncalibrated lower bounds and homogeneous-arrival sensitivities.

    The model is not native timing and never changes quality/frontier labels.
    Actual arrival bursts, width-sensitive implementation and finite-buffer
    backpressure remain open; proposed capacity is recorded rather than assumed.
    """
    result=[]
    for row in cost_rows:
        if row["stage"]=="safety" or not row["complete_attempts"]:
            continue
        maj=pick_cost(row,("MAJ","MAJ_sites"))
        capture=pick_cost(row,("capture_field_bytes","capture_bytes"))
        terms=pick_cost(row,("normal_verification_terms","normal_Cy_terms"))
        tuples=row.get("shared_trace_counter_mean.tuples")
        supports=pick_cost(row,("solver_supports_tried",)) or 0
        if maj is None or capture is None or terms is None:
            continue
        for engines in (1,4):
            for bandwidth in (1e9,16e9):
                for coefficient_ns in (1,5):
                    producer=maj/1e8  # explicit functional bitline-rate parameter
                    link=capture/bandwidth
                    calls=0 if row["policy"]=="M0" else (tuples or 0)
                    serial_decoder=(calls*10+terms*coefficient_ns+supports*1)*1e-9
                    lower_bound=max(producer,link,serial_decoder/engines)
                    payload=capture/tuples if tuples else None
                    mean_service=serial_decoder/tuples if tuples else None
                    interval=producer/tuples if tuples else None
                    # In the homogeneous reference only, overload predicts a queue;
                    # actual variable alarm and mat scheduling need arrival traces.
                    outstanding=max(0,math.ceil(tuples-producer*engines/mean_service)) if tuples and mean_service else 0
                    for capacity in (1,64):
                        result.append(dict(stage=row["stage"],job_id=row["job_id"],policy=row["policy"],
                            **{k:row.get(k) for k in PROFILE_FIELDS},evidence="MODEL_UNCALIBRATED",
                            functional_MAJ_rate_per_s=1e8,link_bytes_per_s=bandwidth,decoder_engines=engines,
                            normal_coefficient_term_ns=coefficient_ns,fixed_dispatch_ns=10,solver_support_ns=1,
                            proposed_waiting_tuple_capacity=capacity,
                            proposed_payload_buffer_bytes=capacity*payload if payload is not None else None,
                            producer_reference_s=producer,serial_capture_link_reference_s=link,
                            decoder_aggregate_work_reference_s=serial_decoder,
                            perfect_overlap_latency_lower_bound_s=lower_bound,
                            equal_arrival_interval_s=interval,homogeneous_mean_decoder_service_s=mean_service,
                            homogeneous_outstanding_estimate=outstanding,
                            backpressure_required_in_homogeneous_reference=outstanding>capacity,
                            actual_queue_stall_final_drain="OPEN; native arrival traces and committed service schedule unavailable",
                            claim_limit="No measured hardware latency/area; constant mean service is an explicit sensitivity, not a burst-queue proof"))
    return result


def derive_boundaries(rows):
    keys = ("stage","architecture","M","N","input_family","p","layout","code","policy","sampling_mode","fixed_fixture_seed")
    groups=defaultdict(list)
    for row in rows:
        if row["policy"] not in ("P0","P1"):
            continue
        groups[tuple(row[k] for k in keys)].append(row)
    largest,smallest=[],[]
    for key,values in sorted(groups.items(),key=lambda item:str(item[0])):
        common=dict(zip(keys,key))
        for target in (90,95,99):
            for g in sorted(set(r["g"] for r in values)):
                subset=[r for r in values if r["g"]==g]
                passing=[r["L"] for r in subset if r[f"target_{target}"]=="CONFIRMED_POINTWISE"]
                measured=[r["L"] for r in subset if r["complete_attempts"]]
                largest.append(dict(**common,g=g,target=target,largest_confirmed_tested_L=max(passing) if passing else None,
                    largest_measured_L=max(measured) if measured else None,
                    tested_L=sorted(measured),failing_or_unresolved_L=[r["L"] for r in subset if r[f"target_{target}"]!="CONFIRMED_POINTWISE"],
                    conclusion="confirmed only at actual tested points; no monotonicity or untested interpolation"))
            for length in sorted(set(r["L"] for r in values)):
                subset=[r for r in values if r["L"]==length]
                passing=[r["g"] for r in subset if r[f"target_{target}"]=="CONFIRMED_POINTWISE"]
                measured=[r["g"] for r in subset if r["complete_attempts"]]
                smallest.append(dict(**common,L=length,target=target,smallest_confirmed_tested_g=min(passing) if passing else None,
                    measured_g=sorted(measured),conclusion="NA means no confirmed tested group; not impossibility"))
    return dict(largest_L=largest,smallest_g=smallest)


def _context(row):
    return tuple(row[k] for k in ("stage","architecture","M","N","input_family","p","layout"))


def make_plots(root,rows,cost_rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figure_dir=root/"figures";figure_dir.mkdir(exist_ok=True)
    measured=[r for r in rows if r["complete_attempts"] and r["stage"]!="safety"]
    # A true M0 has native widths, so it deliberately has another layout label.
    # Join it to matching protected population/producer/L comparisons explicitly.
    contexts=sorted(set(_context(r) for r in measured if r["policy"]!="M0"),key=str)
    filenames=[]
    for index,context in enumerate(contexts):
        values=[r for r in measured if _context(r)==context or
                (r["policy"]=="M0" and _context(r)[:-1]==context[:-1])]
        groups=sorted(set(r["g"] for r in values if r["g"] is not None)) or [1]
        fig,axes=plt.subplots(2,len(groups),figsize=(4.5*len(groups),6.5),squeeze=False,layout="constrained")
        for col,g in enumerate(groups):
            subset=[r for r in values if r["g"]==g or r["policy"]=="M0"]
            series=defaultdict(list)
            for row in subset:
                key=row["display_policy"]+("/"+row["code"] if row["policy"]=="M1" else "")
                series[key].append(row)
            for j,(label,points) in enumerate(sorted(series.items())):
                points=sorted(points,key=lambda r:r["L"])
                style={"marker":("o","s","^","D","v","P","X")[j%7],"linestyle":("-","--",":","-.")[j%4],"markersize":3}
                axes[0,col].errorbar([r["L"] for r in points],[r["estimate_1pct"] for r in points],
                    yerr=[[r["estimate_1pct"]-r["lower95"] for r in points],[r["upper95"]-r["estimate_1pct"] for r in points]],
                    label=label,linewidth=1,capsize=2,**style)
                epoints=[r for r in points if r["E2_p95"] is not None]
                axes[1,col].plot([r["L"] for r in epoints],[r["E2_p95"] for r in epoints],label=label,linewidth=1,**style)
            for target in (.90,.95,.99):
                axes[0,col].axhline(target,color=".6",linestyle=":",linewidth=.7)
            axes[0,col].set(xscale="log",ylim=(-.03,1.05),title=f"g={g}",ylabel="P(final E2 <= 1%)")
            axes[1,col].set(xscale="log",yscale="symlog",xlabel="L (architecture-specific)",ylabel="Final E2 p95 (ratio)")
            axes[1,col].axhline(.01,color=".6",linestyle=":")
            axes[0,col].legend(fontsize=6,ncol=2)
        title=" / ".join(map(str,context))
        fig.suptitle(title,fontsize=9)
        name=f"figures/context_{index:03d}_quality.png"
        fig.savefig(root/name,dpi=140);plt.close(fig);filenames.append(name)
    # A measured point cloud is a trade-off display, not a silicon timing claim.
    joined={(r["stage"],r["job_id"],r["policy"]):r for r in rows}
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    has_cost=False
    for policy,marker in (("M0","o"),("M1","x"),("P0","^"),("P1","s")):
        points=[c for c in cost_rows if c["policy"]==policy and joined[c["stage"],c["job_id"],c["policy"]]["complete_attempts"] and c["stage"]!="safety"]
        for ax,names in zip(axes,(("MAJ","maj","MAJ_sites","maj_sites","counts.MAJ","primitive.MAJ"),
                                 ("capture_bytes","capture_field_bytes","capture_field_rounded_bytes","field_rounded_capture_bytes"))):
            pairs=[]
            for point in points:
                val=next((point[key] for key in names if key in point),None)
                if val is not None and val>0:
                    pairs.append((val,joined[point["stage"],point["job_id"],point["policy"]]["estimate_1pct"]))
            if pairs:
                has_cost=True
                ax.scatter(*zip(*pairs),label=policy,marker=marker,s=16,alpha=.65)
    for ax,label in zip(axes,("MAJ bitline work / attempt","Field-rounded capture bytes / attempt")):
        ax.set(xscale="log",xlabel=label,ylabel="P(final E2 <= 1%)",ylim=(-.03,1.05))
        if has_cost:ax.legend(fontsize=7)
    fig.suptitle("Measured quality/cost trade-off; heterogeneous contexts are separate CSV rows",fontsize=9)
    name="figures/measured_quality_cost.png";fig.savefig(root/name,dpi=140);plt.close(fig);filenames.append(name)
    return filenames


def write_analysis(root,rows,statuses,boundaries,figures):
    measured=[r for r in rows if r["complete_attempts"] and r["stage"]!="safety"]
    complete=sum(s["complete_physical_records"] for s in statuses)
    missing=sum(s["unresolved_attempts"] for s in statuses)
    confirmations=[r for r in measured if r["confirmation_eligible"]]
    lines=["# EXP-20261030-03 — actual DEC/TEC quality-frontier execution", "",
        f"Saved physical attempt records: **{complete}**; unexecuted/unresolved planned attempts: **{missing}**. "
        "These counts span distinct configurations and are never pooled into one success estimate.", "",
        "The always-output policy includes raw DUE contributions in the final signed GEMV. "
        "M0 has no checks/natural widths; M1 retains each protected trace but disables correction. "
        "P0 is exact DEC/TEC with raw DUE passthrough; P1 adds only the candidate-range guard. "
        "Numeric 1% is a final-vector relative L2 criterion, not a learned-model accuracy tolerance.", "",
        "## Statistical scope", "",
        "All reported successes are recomputed using arbitrary-precision integer squared-norm comparisons. "
        "A zero reference succeeds only on an exactly zero residual. Each configuration's synthetic joint W/x/fault population "
        "or fixed-fixture conditional fault population remains separate. No stratified fixtures or matrix sizes are pooled.", "",
        "Intervals are exact Clopper–Pearson: two-sided95%, plus a one-sided95% lower bound. "
        "Only a complete prespecified held-out confirmation batch may be CONFIRMED90/95/99. "
        "Pilot/refinement points are exploratory; 32/32 is not a99% certificate. All intervals are pointwise, "
        "with no family-wide confidence claim or outcome-dependent early-stop certification.", "",
        "## Measured outcomes", "",
        "| Stage | Architecture | Shape | Population | Code/g/L | Policy | Successes/n | Estimate | Lower95 one-sided | Status99 |",
        "|---|---|---|---|---|---|---:|---:|---:|---|"]
    # Keep main prose bounded; CSV retains every cell including unmeasured cases.
    priority=confirmations or measured
    for r in priority[:80]:
        lines.append(f"| {r['stage']} | {r['architecture']} | {r['M']}x{r['N']} | {r['input_family']} | "
                     f"{r['code']}/{r['g']}/{r['L']} | {r['policy']} | {r['successful_1pct']}/{r['complete_attempts']} | "
                     f"{r['estimate_1pct']:.5f} | {r['lower_one_sided95']:.5f} | {r['target_99']} |")
    if len(priority)>80:lines += ["", "Additional configuration/policy rows are in frontier.csv; the display limit is not a sample filter."]
    lines += ["", "## Boundaries and remaining work", ""]
    confirmed=[r for r in boundaries["largest_L"] if r["largest_confirmed_tested_L"] is not None]
    if confirmed:
        for r in confirmed[:50]:
            lines.append(f"- {r['stage']} {r['architecture']} {r['M']}x{r['N']} {r['input_family']} {r['code']} "
                         f"{r['policy']} g{r['g']}: largest confirmed **tested** L={r['largest_confirmed_tested_L']} at target{r['target']}%. ")
    else:
        lines += ["**No largest confirmed L or smallest confirmed g can be reported from the saved evidence yet.** "
                  "This is unresolved execution/statistical coverage, not proof that no configuration can meet the target."]
    lines += ["", "largest_L_by_g.csv and smallest_g_by_L.csv retain each target, named context and all tested neighbors. "
              "Unmeasured cells are NA. No monotonicity in L/g or interpolation to untested points is assumed.", "",
              "## Cost and hardware scope", "",
              "costs.csv records available actual/reference producer counts, widths, storage/capture/external work "
              "and per-trial counter means for each policy. These are functional bitline/reference quantities, not native SIMD cycles. "
              "Missing operation/storage/traffic counters remain missing rather than being silently zero. "
              "Native decoder area, clock/service time, physical link alignment, finite queue/buffer feasibility, backpressure and final drain remain OPEN "
              "unless a separately named parameter model supplies them. external_service_MODEL.csv supplies uncalibrated, explicitly parameterized "
              "1/4-engine,1/64-tuple-capacity and bandwidth/service sensitivities, with aggregate latency lower bounds and homogeneous-queue diagnostics; "
              "it does not supply a native arrival trace or prove finite-buffer timing. Host simulation wall time is not hardware latency. "
              "A fresh external merge has no invented PuD state-repair ACK/writeback.", "",
              "No native gem5 throughput, physical MIMDRAM BER, real-model accuracy/PPL, universal safe tolerance "
              "or all-shape reliability guarantee follows from these functional measurements.", "",
              "## Reproducibility", "",
              "Stage plan.json files preserve profile lists, sample counts and namespaces; job_completion.csv lists missing/incomplete jobs. "
              "Per-job trials.jsonl.gz stores lossless residual/seeds/counters for replay. confidence.json gives each actual denominator and CI. "
              "residual_moments.jsonl.gz gives exact mean numerators and covariance diagonal factors; the retained residual rows supply a lossless "
              "factorization of the full covariance without allocating a matrix-sized square artifact. output_norm_strata.csv remains descriptive. "
              "No former analytical forecast or retained fixed-F run is counted as a new trial.", ""]
    for name in figures[:8]:lines.append(f"![Actual quality comparison]({name})\n")
    (root/"RESULT_ANALYSIS.md").write_text("\n".join(lines)+"\n")


def selftest():
    assert exact_interval(0,0)["estimate"] is None
    assert exact_interval(0,100)["lower_one_sided95"]==0
    assert math.isclose(exact_interval(100,100)["lower_one_sided95"],.05**.01,rel_tol=1e-12)
    assert exact_interval(32,32)["lower_one_sided95"]<.99
    assert exact_interval(299,299)["lower_one_sided95"]>=.99
    assert policy_metrics({"gold":[100],"error":[1]}, {})["success"]["1"]
    assert not policy_metrics({"gold":[99],"error":[1]}, {})["success"]["1"]
    assert policy_metrics({"gold":[0],"error":[0]}, {})["success"]["1"]
    assert not policy_metrics({"gold":[0],"error":[1]}, {})["success"]["1"]
    # Arbitrary-size squares and same-output residual cancellation.
    huge=1<<200
    assert policy_metrics({"gold":[huge],"error":[huge//100]}, {})["success"]["1"]
    ci=exact_interval(2000,2000)
    assert _target_label(ci,.99,False,True)!="CONFIRMED_POINTWISE"
    assert _target_label(ci,.99,True,False)!="CONFIRMED_POINTWISE"
    assert _target_label(ci,.99,True,True)=="CONFIRMED_POINTWISE"
    return dict(status="PASS",checks=13,scope="CI endpoints, fixed confirmation eligibility, integer threshold equality, zero norm, arbitrary integer squares")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",nargs="?",type=Path)
    parser.add_argument("--selftest",action="store_true")
    args=parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest()))
    elif args.run is not None:
        print(json.dumps(aggregate(args.run)))
    else:
        parser.error("run directory or --selftest required")
