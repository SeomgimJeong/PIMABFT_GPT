"""Exact binomial confidence bounds and fixed-N stratified aggregation.

Completion intervals cover missing F strata. Confidence intervals additionally
cover sampled-stratum uncertainty using exact binomial bounds and Bonferroni.
No independence between outcome metrics is assumed by the union bound.
"""
from __future__ import annotations
import math
from pathlib import Path
import sys
from scipy.stats import beta

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"tools"))
from binomial_sweep import binomial_pmf, binomial_cdf, binomial_sf, interval_mass

OUTCOMES=("exact_accepted","due","wrong_accepted")
CONDITIONAL={
    "conditional_data_correction":("corrected_data_accepted","prewrong_data"),
    "codeword_restoration":("restored_codeword_accepted","prewrong_codeword"),
    "checksum_only_correction":("checksum_only_restored","checksum_only_wrong"),
    "masking_given_injection":("masked_codeword","injected_any"),
}
FIELDS=tuple(dict.fromkeys((*OUTCOMES,*(v for pair in CONDITIONAL.values() for v in pair))))


def cp_bounds(successes:int,trials:int,alpha:float=0.05,one_sided:bool=False)->tuple[float,float]:
    """Clopper-Pearson limits, including nonzero uncertainty at k=0/n."""
    if not isinstance(trials,int) or not isinstance(successes,int) or not 0<=successes<=trials or trials<0:
        raise ValueError("integer 0 <= successes <= trials required")
    if not 0<alpha<1:
        raise ValueError("alpha must be in (0,1)")
    if trials==0:
        return 0.0,1.0
    q=alpha if one_sided else alpha/2
    low=0.0 if successes==0 else float(beta.ppf(q,successes,trials-successes+1))
    high=1.0 if successes==trials else float(beta.isf(q,successes+1,trials-successes))
    return low,high


def validate_counts(row:dict)->None:
    n=row["trials"]
    if not isinstance(n,int) or n<1:
        raise ValueError("positive trials required")
    if any(not isinstance(row.get(k),int) or not 0<=row[k]<=n for k in OUTCOMES):
        raise ValueError("invalid outcome counts")
    if sum(row[k] for k in OUTCOMES)!=n:
        raise ValueError("outcomes do not partition trials")
    # Conditional denominators can count checkpoints rather than GEMVs.
    for numerator,denominator in CONDITIONAL.values():
        if numerator in row or denominator in row:
            if not isinstance(row.get(numerator),int) or not isinstance(row.get(denominator),int):
                raise ValueError("conditional numerator/denominator must both exist")
            if not 0<=row[numerator]<=row[denominator]:
                raise ValueError("invalid conditional counts")


def missing_mass(n:int,p:float,measured_f:list[int])->float:
    previous=-1
    gaps=[]
    for f in sorted(measured_f):
        if not 0<=f<=n or f==previous:
            raise ValueError("unique 0<=f<=N required")
        gaps.append(interval_mass(n,p,previous+1,f-1))
        previous=f
    gaps.append(interval_mass(n,p,previous+1,n))
    return min(1.0,math.fsum(gaps))


def weighted_counts(n:int,p:float,strata:dict[int,dict],alpha:float=0.05,
                    checkpoint_cap:int=1)->dict:
    """Aggregate actual outcome counts at FIXED N, plus simultaneous CIs.

    Conditional counts may be checkpoints with a declared per-GEMV bound. For
    cap>1, bounded-cluster Hoeffding intervals avoid treating correlated
    checkpoints within a GEMV as independent Bernoulli observations.
    """
    if checkpoint_cap<1:
        raise ValueError("checkpoint_cap must be positive")
    for row in strata.values():
        validate_counts(row)
    active={f:row for f,row in strata.items() if binomial_pmf(n,p,f)>0}
    weights={f:binomial_pmf(n,p,f) for f in active}
    tail=missing_mass(n,p,list(strata))
    available=[k for k in FIELDS if active and all(k in row for row in active.values())]
    comparisons=max(1,len(active)*len(available))
    per_alpha=alpha/comparisons
    result=dict(N=n,p=p,expected_F=n*p,tail_mass=tail,sampled_mass=math.fsum(weights.values()),
                alpha=alpha,simultaneous_comparisons=comparisons,checkpoint_cap=checkpoint_cap,
                analytical_P_F_le_t_is_not_measured_coverage=True)
    sums={}
    for key in available:
        estimate=math.fsum(weights[f]*active[f][key]/active[f]["trials"] for f in active)
        low=high=one_low=one_high=0.0
        bound=checkpoint_cap if key not in OUTCOMES else 1
        for f,row in active.items():
            if row[key]>bound*row["trials"]:
                raise ValueError("counts exceed declared per-GEMV bound")
            if bound==1:
                a,b=cp_bounds(row[key],row["trials"],per_alpha)
                # Both endpoints are used in conditional ratios. Allocate to
                # each endpoint, not alpha twice for the same family.
                c,d=cp_bounds(row[key],row["trials"],per_alpha/2,one_sided=True)
            else:
                mean=row[key]/row["trials"]
                radius=bound*math.sqrt(math.log(2/per_alpha)/(2*row["trials"]))
                a=c=max(0.0,mean-radius)
                b=d=min(float(bound),mean+radius)
            low+=weights[f]*a;high+=weights[f]*b
            one_low+=weights[f]*c;one_high+=weights[f]*d
        high=min(float(bound),high+bound*tail);one_high=min(float(bound),one_high+bound*tail)
        result.update({key+"_estimate_known_mass":estimate,
                       key+"_completion_low":estimate,key+"_completion_high":min(float(bound),estimate+bound*tail),
                       key+"_CI_low":low,key+"_CI_high":high,
                       key+"_CI_method":"exact_CP_Bonferroni" if bound==1 else "bounded_GEMV_cluster_Hoeffding_Bonferroni",
                       key+"_one_sided_low":one_low,key+"_one_sided_high":one_high})
        sums[key]=(estimate,low,high,one_low,one_high)
    for metric,(numerator,denominator) in CONDITIONAL.items():
        if numerator in sums and denominator in sums:
            a,b=sums[numerator],sums[denominator]
            result[metric]=a[0]/b[0] if b[0]>0 else None
            result[metric+"_CI_low"]=min(1.0,a[1]/b[2]) if b[2]>0 else None
            result[metric+"_CI_high"]=min(1.0,a[2]/b[1]) if b[1]>0 else 1.0
            result[metric+"_one_sided_low"]=a[3]/b[4] if b[4]>0 else None
        else:
            result[metric]=None
            result[metric+"_CI_low"]=None
            result[metric+"_CI_high"]=None
    result["success_CI_halfwidth"]=(result.get("exact_accepted_CI_high",1)-result.get("exact_accepted_CI_low",0))/2
    result["meets_99pct_success"]=result.get("exact_accepted_one_sided_low",0)>=0.99 and tail<=1e-4
    correction=result.get("conditional_data_correction_one_sided_low")
    result["meets_99pct_conditional_correction"]=correction is not None and correction>=0.99 and tail<=1e-4
    return result


def direct_summary(row:dict,alpha:float=0.05,checkpoint_cap:int=1)->dict:
    validate_counts(row)
    result=dict(trials=row["trials"],CI_method="Clopper-Pearson",checkpoint_cap=checkpoint_cap)
    for key in OUTCOMES:
        low,high=cp_bounds(row[key],row["trials"],alpha)
        one_low,one_high=cp_bounds(row[key],row["trials"],alpha,one_sided=True)
        result.update({key:row[key]/row["trials"],key+"_CI_low":low,key+"_CI_high":high,
                       key+"_one_sided_low":one_low,key+"_one_sided_high":one_high})
    for metric,(num,den) in CONDITIONAL.items():
        result[metric]=row[num]/row[den] if row.get(den,0)>0 else None
        if checkpoint_cap==1 and row.get(den,0)>0:
            low,high=cp_bounds(row[num],row[den],alpha)
            result.update({metric+"_CI_low":low,metric+"_CI_high":high})
        elif checkpoint_cap>1 and row.get(den,0)>0:
            radius=checkpoint_cap*math.sqrt(math.log(4/alpha)/(2*row["trials"]))
            numerator=row[num]/row["trials"]
            denominator=row[den]/row["trials"]
            result.update({metric+"_CI_low":max(0.0,numerator-radius)/min(float(checkpoint_cap),denominator+radius),
                           metric+"_CI_high":min(1.0,(numerator+radius)/(denominator-radius)) if denominator>radius else 1.0,
                           metric+"_CI_method":"bounded_GEMV_cluster_Hoeffding"})
        else:
            result.update({metric+"_CI_low":None,metric+"_CI_high":None})
    if row["wrong_accepted"]==0:
        result["SDC_zero_events_95pct_upper"]=-math.expm1(math.log(alpha)/row["trials"])
    return result
