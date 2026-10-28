"""Selective, explicit pilot plans; no full Cartesian-product launch."""
from __future__ import annotations
import importlib
from pathlib import Path
from runtime import fingerprint,save,sha

SEEDS=(20261027,20261028,20261029)
LAMBDAS=(0.,.001,.01,.1,.3,1.,3.,10.)
FAMILIES=("dense","sparse90","alternating","one_hot")


def job(backend,spec,profile_id):
    spec=dict(spec,backend=backend,profile_id=profile_id)
    # Stable ids bind sampling offsets/config, not completion order or workers.
    jid=fingerprint(spec)[:24]
    return dict(job_id=jid,backend=backend,spec=spec,address_space_MiB=768,
                timeout_seconds=600)


def probabilistic_profiles(backend,config,root,stage="pilot",target_trials=1000,chunk_size=64):
    module=importlib.import_module(backend+".experiment")
    jobs=[];profiles=[];omissions=[]
    if backend=="pum":
        geometries=[dict(G=4,M=4,K=16,m=4,code_family="moment"),
                    dict(G=16,M=16,K=64,m=16,code_family="systematic_rs_integer")]
        if stage=="main":geometries+=[dict(G=8,M=8,K=64,m=16),dict(G=16,M=16,K=64,m=16)]
        variants=[dict(scheme="MP",t=t,r=2*t,uniform_source_width=True,layout="uniform_mat") for t in (1,2,3,4)]
        panels=[None]
    else:
        geometries=[dict(G=61,M=61,K=64),dict(G=61,M=122,K=64)]
        if stage=="main":geometries+=[dict(G=61,M=244,K=256),dict(G=61,M=61,K=4096)]
        variants=[dict(t=1,r=3,mapping="identity",write_mapping=False)]
        panels=["accumulator_iid","storage_iid"]
    for geom in geometries:
        for variant in variants:
            if backend=="pum" and geom["G"]>8 and variant["t"]>1 and geom.get("code_family","moment")=="moment":
                omissions.append(dict(geometry=geom,variant=variant,status="BLOCKED_MOMENT_LARGE_G_DECODER",
                     reason="Primary exact support decoder is certified only G<=8 for t>=2; alternative C needs separate profile/proof"))
                continue
            for panel in panels:
                for family in (FAMILIES if geom.get("code_family")!="systematic_rs_integer" else ("dense","sparse90")):
                    for si,seed in enumerate(SEEDS):
                        base=dict(geom,**variant,fixture=family,input_family=family,fixture_seed=seed,seed=seed,
                                  family="fixed_f",sampling_mode="fixed_f",trace_limit=0)
                        if panel:base["panel"]=panel
                        if backend=="pim":base["independent_trials"]=chunk_size
                        measured=module.measure(base)
                        if backend=="pum":
                            assert sha(Path(measured["path"])/"input.txt")==measured["input_sha256"]
                            assert sha(Path(measured["binary"]))==measured["build"]["binary_sha256"]
                        N=int(measured["N"])
                        if backend=="pum":
                            baseline=module.measure(dict(base,scheme="M0",t=0,r=0))
                            nref=int(baseline["N"])
                        else:nref=int(measured["N_ref"])
                        grid=[value/nref for value in LAMBDAS if value/nref<=1]
                        title=(f"{backend}_{panel or 'MAJ'}_{geom.get('code_family','power')}_g{geom['G']}_M{geom['M']}_k{geom['K']}_"
                               f"m{geom.get('m','final')}_t{variant['t']}_{family}_s{seed}")
                        base.update(p_grid=grid,N_ref=nref,measured_N=N)
                        profile=dict(profile_id=title,spec=base,N=N,N_ref=nref,p_grid=grid,
                                     measured=measured,fixture_mixture="Separate seed profiles; no iid pooling over heterogeneous inputs")
                        profiles.append(profile)
                        folder=root/"profiles"/title;folder.mkdir(parents=True,exist_ok=True)
                        save(folder/"profile.json",profile)
                        if backend=="pim":
                            from pim.experiment import _prepared,mapping_receipt
                            save(folder/"mapping.json",mapping_receipt(_prepared(base)))
                        share=target_trials//len(SEEDS)+int(si<target_trials%len(SEEDS))
                        for f in range(11):
                            if f>N:continue
                            for offset in range(0,share,chunk_size):
                                count=min(chunk_size,share-offset)
                                spec=dict(base,f=f,trials=count,trial_offset=offset,chunk=offset//chunk_size)
                                if backend=="pim":spec["sampling_seed"]=int(fingerprint([title,"fixed_f",f,offset])[:15],16)
                                else:spec["sampling_contract"]="Random((fixture_seed<<40) XOR trial_offset XOR 0x5049454350554d); offsets increase per trial"
                                spec["trace_limit"]=1 if offset==0 and f in (0,1,4,10) else 0
                                jobs.append(job(backend,spec,title))
                        # Direct MC at ALL common p points resolves large-f
                        # tails without assigning omitted mass to success.
                        for pi,p in enumerate(grid):
                            for offset in range(0,share,chunk_size):
                                spec=dict(base,family="direct_mc",sampling_mode="direct_mc",mode="direct_mc",p=p,
                                          trials=min(chunk_size,share-offset),trial_offset=1000000+pi*100000+offset,
                                          chunk=offset//chunk_size,trace_limit=0)
                                if backend=="pim":spec["sampling_seed"]=int(fingerprint([title,"direct_mc",pi,offset])[:15],16)
                                else:spec["sampling_contract"]="Random((fixture_seed<<40) XOR trial_offset XOR 0x5049454350554d); disjoint direct trial offsets"
                                jobs.append(job(backend,spec,title))
    if backend=="pim":
        for family in ("dense","sparse90","alternating"):
            for seed in SEEDS:
                base=dict(G=61,M=122,K=64,fixture=family,fixture_seed=seed,seed=seed,mapping="identity",
                     panel="persistent_lane",family="permanent_lane",trials=1,write_mapping=False,trace_limit=1,independent_trials=1)
                measured=module.measure(base)
                widths=measured["width_contract"]["accumulator_bits"]
                for lane in range(64):
                    bits=[0,widths[0 if lane<61 else lane-60]-1]
                    modes=[("product_stuck0",0),("product_sign_inversion",0),
                         *((mode,bit) for mode in ("accumulator_selected_bit_stuck0","accumulator_selected_bit_stuck1") for bit in bits)]
                    for mode,bit in modes:
                        title=f"pim_lane_identity_{family}_s{seed}"
                        jobs.append(job(backend,dict(base,lane=lane,mode=mode,bit=bit),title))
        for mapping,fixture,lane,mode in (("time_reused","zero",0,"accumulator_selected_bit_stuck1"),
                                         ("shared_checker","basis",63,"product_stuck0"),
                                         ("shared_data_checker","basis",0,"product_stuck0"),
                                         ("permuted","alternating",63,"product_sign_inversion")):
            base=dict(G=61,M=122,K=64,fixture=fixture,seed=SEEDS[0],fixture_seed=SEEDS[0],mapping=mapping,
                      panel="persistent_lane",family="permanent_lane",trials=1,lane=lane,mode=mode,bit=0,
                      write_mapping=True,trace_limit=1,independent_trials=1)
            jobs.append(job(backend,base,"pim_adverse_"+mapping))
    save(root/"planned_profiles.json",dict(profiles=profiles,omissions=omissions,
         requested_trials_per_f_across_seeds=target_trials,initial_f=list(range(11)),
         directMC_all_p=True,tail_handling="Direct MC resolves high-tail points; stratified intervals retain missing mass",
         main_precision_target=0.002,main_99pct_claim_requires_valid_lower_bounds=True))
    # All strengths/f values get early slots, instead of finishing only SEC.
    jobs.sort(key=lambda j:(j["spec"].get("chunk",0),j["spec"].get("f",20),j["spec"].get("t",1),j["job_id"]))
    return jobs


def throughput_jobs(config,root,stage="pilot"):
    jobs=[]
    base=dict(M=256,K=256,G=16,m=16,banks=1,service_fraction=.05,buffer_groups=2,
              seed=SEEDS[0],fixture="dense",input_family="dense",uniform_source_width=True,
              family="timing",mode="p0",trials=1)
    arms=[dict(arm="M0")]+[dict(arm="MP",t=t,r=2*t) for t in (1,2,3,4)]+[dict(arm="MC",h=h) for h in (1,2,3)]
    for arm in arms:
        for m in (16,64,"final_only"):
            spec=dict(base,**arm);spec["m"]=m
            jobs.append(job("throughput",spec,"timing_"+fingerprint(spec)[:16]))
    if stage=="main":
        for geometry in (dict(M=1024,K=256,G=16,m=64,banks=4),dict(M=4096,K=256,G=32,m=64,banks=16)):
            for arm in (dict(arm="M0"),dict(arm="MP",t=1,r=2),dict(arm="MP",t=4,r=8),dict(arm="MC",h=1)):
                spec=dict(base,**arm);spec.update(geometry)
                jobs.append(job("throughput",spec,"selected_main_"+fingerprint(spec)[:16]))
    # One-at-a-time resource sensitivities, not a Cartesian product.
    for arm in (dict(arm="MP",t=2,r=4),dict(arm="MC",h=1)):
        for fraction in (0.,.01,.1,.5,1.):
            spec=dict(base,**arm);spec["service_fraction"]=fraction
            jobs.append(job("throughput",spec,"service_"+fingerprint(spec)[:16]))
        for banks,buffers in ((4,2),(16,2),(1,8)):
            spec=dict(base,**arm);spec.update(banks=banks,buffer_groups=buffers)
            jobs.append(job("throughput",spec,"resource_"+fingerprint(spec)[:16]))
    # C2M path length depends on detected faults/replay; only direct MC here.
    from pum.experiment import measure
    tiny=dict(base,M=4,K=16,G=4,m=4)
    nref=int(measure(dict(tiny,scheme="M0"))["N"])
    for h in (1,2,3):
        for p in (0.,.1/nref,1/nref,3/nref,10/nref):
            for seed in SEEDS:
                spec=dict(tiny,arm="MC",h=h,family="direct_mc",mode="direct_mc",p=p,trials=8,seed=seed,
                          N_ref=nref,paper_informed=False)
                jobs.append(job("throughput",spec,"c2m_iid_h"+str(h)+"_s"+str(seed)))
        for seed in SEEDS:
            spec=dict(tiny,arm="MC",h=h,family="direct_mc",mode="direct_mc",p=3/nref,trials=8,seed=seed,
                      N_ref=nref,paper_informed=True,fault_model="paper_informed")
            jobs.append(job("throughput",spec,"c2m_paper_informed_h"+str(h)+"_s"+str(seed)))
    save(root/"planned_profiles.json",dict(timing_jobs=sum(j["spec"]["family"]=="timing" for j in jobs),
          adaptive_directMC_jobs=sum(j["spec"]["family"]=="direct_mc" for j in jobs),
          status="PuD_PROXY until native MAT timing and capacity/commands verified",
          selection="M256K256 p0; one-axis resource sensitivities; tiny C2M dynamic BER all h"))
    return jobs
