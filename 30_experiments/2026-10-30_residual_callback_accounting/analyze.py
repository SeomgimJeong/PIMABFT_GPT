"""EXP30-01: exact replay of retained trials; original engines stay immutable."""
from collections import Counter, defaultdict
from datetime import datetime
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import subprocess
import sys
import time

CAMPAIGN = Path(__file__).resolve().parent
REPO = CAMPAIGN.parents[1]
OLD = REPO / "30_experiments/2026-10-27_pum_throughput_ber_request"
RUN = REPO / "30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900"
PROFILE = "pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027"
ROOT = REPO / "30_experiments/runs/EXP-20261030-01_residual_callback_accounting"
sys.path.insert(0, str(OLD / "src"))
from pum.experiment import fixture  # No build/build_template/run_job call.
from codes.exact import decode, syndrome


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def js(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def read(path):
    return json.loads(Path(path).read_text())


def csvout(path, rows):
    if not rows:
        Path(path).write_text("")
        return
    with Path(path).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: json.dumps(v, separators=(",", ":")) if isinstance(v, (list, dict)) else v
                         for k, v in row.items()} for row in rows)


def rel(path):
    return str(Path(path).relative_to(REPO))


def stats(values):
    values = sorted(values)
    if not values:
        return dict(n=0, median=None, p95=None, p99=None, maximum=None)
    def q(p):
        return values[max(0, math.ceil(p * len(values)) - 1)]
    return dict(n=len(values), median=q(.5), p95=q(.95), p99=q(.99), maximum=values[-1])


def metrics(values, gold):
    e = [a-b for a, b in zip(values, gold)]
    square = sum(x*x for x in e)
    norm2 = sum(x*x for x in gold)
    return dict(error=e, L2=math.sqrt(square), RMS=math.sqrt(square/len(e)),
                Einf=max(map(abs, e)), E2=math.sqrt(square/norm2) if norm2 else None,
                gold_norm=math.sqrt(norm2), zero_gold_norm=norm2 == 0,
                affected_outputs=sum(x != 0 for x in e),
                largest_error_energy_fraction=max((x*x for x in e), default=0)/square if square else 0,
                highest_error_magnitude_bit=max((abs(x).bit_length()-1 for x in e), default=-1),
                highest_changed_return_bit=max((((a & ((1 << 29)-1)) ^ (b & ((1 << 29)-1))).bit_length()-1
                                               for a, b in zip(values, gold))),
                sign_changes=sum((a < 0) != (b < 0) for a, b in zip(values, gold)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    available_cpus = sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {available_cpus[0]})
    resource.setrlimit(resource.RLIMIT_FSIZE, (100*1024**2, 100*1024**2))
    out = args.output or ROOT / datetime.now().astimezone().strftime("replay_%Y%m%dT%H%M%S_%f%z")
    out.mkdir(parents=True, exist_ok=False)
    def budget(seconds, since):
        if time.monotonic() - since > seconds:
            raise TimeoutError(f"stage exceeded {seconds}s; evidence retained at {out}")
        if sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) > 100*1024**2:
            raise RuntimeError("100 MiB aggregate output limit exceeded")
    manifest = dict(experiment_id="EXP-20261030-01", status="APPROVED", created_at=datetime.now().astimezone().isoformat(),
                    authorization="2026-10-30 user: 응 수행해; execute the highest-priority EXP30-01 slice discussed immediately before approval",
                    base_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
                    original_run=rel(RUN), profile_id=PROFILE, T=0, PIEC_retries=0,
                    workers=1, affinity=sorted(os.sched_getaffinity(0)), available_cpus_before_binding=available_cpus,
                    native_build=False, fresh_sampling=False, raw_originals_modified=False)
    js(out / "manifest.json", manifest)
    config = dict(profile_id=PROFILE, M=4, N=16, g=4, t=3, r=6, L=4,
                  precision="signed INT8 inputs; uniform source19/product27/ACC29",
                  checkpoint_semantics="numeric_prefix_segment_fresh_reset", clean_trials=1,
                  max_trials_per_f=100, f_range=list(range(1, 11)),
                  order="lexicographic immutable job_id, then numeric original trial_id; no outcome filtering",
                  reuse_policy="existing binary/input/source; deterministic exact replay of previously executed trials only",
                  preflight_wall_cap_seconds=300, replay_and_analysis_wall_cap_seconds=600,
                  aggregate_RAM_cap_MiB=2048, inherited_per_process_address_space_MiB=768,
                  aggregate_output_cap_MiB=100, native_service_costs="OPEN")
    js(out / "config.json", config)
    (out / "approved_slice.md").write_text("# Approved slice\n\nUser approval: 2026-10-30, `응 수행해`, accepting EXP-20261030-01 as the next task.\n\n"
        "One frozen signed M4 TEC profile; <=1001 retained unique attempts, no new RNG samples. "
        "Existing records first, then lossless same-trial replay where vectors are absent. "
        "No expansion to EXP29-01, EXP30-02, other strengths, native builds, GPU or new BER sweeps. "
        "Publish code, validation, partial/negative evidence and analysis under the standing instruction.\n")
    profile_path = RUN / "profiles" / PROFILE / "profile.json"
    profile = read(profile_path)
    template = profile["measured"]
    assert template["config"] == dict(G=4, K=16, M=4, m=4, t=3, r=6, scheme="MP", seed=20261027,
                                      family="dense", uniform_source_width=True, code_family="moment")
    assert template["N"] == 135680 and profile["N_ref"] == 31744
    assert template["counts_by_role"]["data"]["MAJ"] == 54272
    assert template["counts_by_role"]["check"]["MAJ"] == 81408
    assert template["source_signed_bits"] == [8,8,8,8,10,12,13,15,17,19]
    assert set(template["product_bits"]) == {27} and set(template["accumulator_bits"]) == {29}
    binary = Path(template["binary"])
    input_path = Path(template["path"]) / "input.txt"
    expected_binary = "66d381cfeac309ab6075223c5879c6dd15131d8fda14d5215afdddfe21a41e55"
    expected_input = "d0d68c0c283f1655d7665b5ea90f5960c599b02b63a861c857cf8e8436d4eadf"
    assert sha(binary) == template["build"]["binary_sha256"] == expected_binary
    assert sha(input_path) == template["input_sha256"] == expected_input
    for path, digest in template["source_hashes"].items():
        assert sha(OLD / path) == digest, path
    W, x = fixture(template["config"])
    assert hashlib.sha256(json.dumps(W).encode()).hexdigest() == template["fixture_W_sha256"]
    assert hashlib.sha256(json.dumps(x).encode()).hexdigest() == template["fixture_x_sha256"]
    # Reconstruct the complete frozen kernel interface independently of build_template.
    lines = ["40"]
    gold = [sum(a*b for a, b in zip(row, x)) for row in W]
    assert gold == template["golden_whole"] == [14893,-8637,-4643,-32786]
    for ci, cp in enumerate(template["checkpoints"]):
        assert (cp["K_start"],cp["K_end"],cp["site_start"],cp["site_end"]) == (4*ci,4*ci+4,33920*ci,33920*(ci+1))
        start, end = cp["K_start"], cp["K_end"]
        data = [row[start:end] for row in W]
        checks = [[sum((i+1)**j*data[i][k] for i in range(4)) for k in range(4)] for j in range(6)]
        sources = data + checks
        assert [sum(a*b for a,b in zip(row,x[start:end])) for row in sources] == cp["golden"]
        assert not any(syndrome(cp["golden"],4,6))
        for di, row in enumerate(sources):
            lines += [f"19 {int(di>=4)} {ci} 4", " ".join(map(str,row)), " ".join(map(str,x[start:end]))]
    reconstructed = "\n".join(lines)+"\n"
    assert reconstructed.encode() == input_path.read_bytes()
    (out / "frozen_input.txt").write_text(reconstructed)
    js(out / "fixture.json", dict(W=W,x=x,gold=gold,profile_sha256=sha(profile_path)))
    # Cross-check the local raw records with the already-published per-file archive index.
    indexed = {}
    with gzip.open(RUN / "job_records_index.jsonl.gz", "rt") as stream:
        for line in stream:
            entry = json.loads(line)
            indexed[entry["path"]] = entry
    plan = read(RUN / "plan.json")
    jobs = sorted((j for j in plan["jobs"] if j["spec"].get("profile_id") == PROFILE
                   and j["spec"].get("sampling_mode") == "fixed_f"), key=lambda j:j["job_id"])
    assert len(jobs) == 66
    selected = []
    records, job_receipts = {}, []
    availability = Counter()
    for f in range(11):
        candidates = []
        for job in jobs:
            spec, jid = job["spec"], job["job_id"]
            if spec["f"] != f:
                continue
            folder = RUN / "jobs" / jid
            saved = read(folder / "result.json")
            assert saved["status"] == "DONE" and saved["spec"] == spec
            original = saved["result"]
            assert original["source_hashes"] == template["source_hashes"]
            assert original["binary_sha256"] == expected_binary
            assert original["template_input_sha256"] == expected_input
            witnesses = read(folder / "trial_witnesses.json")
            availability["retained_witnesses"] += len(witnesses)
            records[jid] = dict(saved=original, witnesses={a["trial_id"]:a for a in witnesses}, spec=spec)
            paths = {}
            for name in ("job.json","result.json","trial_witnesses.json","propagation.csv"):
                p = folder / name
                digest = sha(p)
                key = str(p.relative_to(RUN))
                assert indexed[key]["sha256"] == digest, key
                paths[rel(p)] = digest
            job_receipts.append(dict(job_id=jid, f=f, trials=spec["trials"], trial_offset=spec.get("trial_offset",0), hashes=paths))
            for tid in range(spec.get("trial_offset",0), spec.get("trial_offset",0)+spec["trials"]):
                rng_seed = (template["config"]["seed"] << 40) ^ tid ^ 0x5049454350554d
                sites = sorted(random.Random(rng_seed).sample(range(template["N"]), f))
                candidates.append(dict(job_id=jid,trial_id=tid,f=f,rng_seed=rng_seed,sites=sites,
                                       sites_sha256=hashlib.sha256(json.dumps(sites).encode()).hexdigest()))
        assert len({a["trial_id"] for a in candidates}) == len(candidates)
        availability[f"available_f{f}"] = len(candidates)
        selected.extend(candidates[:1 if f==0 else 100])
    assert len(selected) == 1001
    csvout(out / "selected_trial_ids.csv", selected)
    js(out / "provenance.json", dict(profile=rel(profile_path), profile_sha256=sha(profile_path),
        profile_git_blob=subprocess.check_output(["git","hash-object",str(profile_path)],text=True,cwd=REPO).strip(),
        original_manifest_sha256=sha(RUN/"manifest.json"),plan_sha256=sha(RUN/"plan.json"),
        original_archive_sha256=sha(RUN/"job_records.tar.gz"),index_sha256=sha(RUN/"job_records_index.jsonl.gz"),
        input_sha256=expected_input,binary_path=str(binary),binary_sha256=expected_binary,
        source_hashes=template["source_hashes"],jobs=job_receipts,
        driver_sha256=sha(__file__),validator_sha256=sha(CAMPAIGN/"validate.py")))
    js(out / "artifact_availability.json", dict(availability, selected=1001,
        full_trial_vectors_retained=False, deterministic_original_site_regeneration=True,
        archived_raw_files_checked=True, no_source_or_binary_change=True))
    (out / "artifact_availability_and_semantic_mismatch.md").write_text(
        "# Artifact availability and semantic boundary\n\n"
        "All 66 original fixed-F jobs, input/template and binary exist and match saved/published hashes. "
        "Only limited witness trials were retained; full residual vectors for the requested subset were not. "
        "Exact sites are recoverable from the frozen Python RNG seed, trial ID, f, N and original sampler. "
        "The original kernel and decoder are reused without modifications or recompilation.\n\n"
        "This is signed INT8 M4/N16/g4/t3/r6/L4, uniform source19/product27/ACC29. "
        "Four fresh-reset numeric segments execute even after DUE; accepted segments are host-summed and any DUE withholds publication. "
        "It is not the UINT8 M256/N64 cumulative live-prefix selection-table model. "
        "There are no native asynchronous callback, ACK, queue, PuD repair/writeback or stale-prefix interfaces here. "
        "Those costs/closure properties remain OPEN; the measured host merge is not a native committed writeback. "
        "The frozen decoder uses exact integers and full syndrome/support rechecks but has no repaired-word signed29 range guard. "
        "Candidate range is recorded without silently changing historical acceptance.\n")
    budget(300, started)
    preflight_elapsed = time.monotonic()-started
    replay_started = time.monotonic()
    manifest.update(status="RUNNING_EXACT_REPLAY",preflight_wall_seconds=preflight_elapsed,selected_unique_attempts=len(selected))
    js(out/"manifest.json",manifest)
    sites_file = out / "fault_sites.txt"
    with sites_file.open("w") as stream:
        stream.write(str(len(selected))+"\n")
        for trial in selected:
            stream.write(str(trial["f"])+" "+" ".join(map(str,trial["sites"]))+"\n")
    observation_path = out / "kernel_observations.txt"
    command = [str(binary),str(input_path),str(observation_path),str(sites_file)]
    kernel_start = time.monotonic()
    result = subprocess.run(command,text=True,capture_output=True,timeout=600)
    (out/"kernel.log").write_text(result.stdout+result.stderr)
    result.check_returncode()
    kernel_seconds = time.monotonic()-kernel_start
    observations = [list(map(int,line.split())) for line in observation_path.read_text().splitlines()]
    assert len(observations) == len(selected)
    checkpoint_rows, quality_rows, service_rows, trial_records = [], [], [], []
    by_job_counts, by_job_hist, selected_per_job = defaultdict(Counter), defaultdict(Counter), Counter()
    witness_checks = []
    decoder_seconds = 0
    for index, (trial, observation) in enumerate(zip(selected,observations)):
        budget(600,replay_started)
        jid, tid, f = trial["job_id"],trial["trial_id"],trial["f"]
        assert observation[:6] == [index,135680,369920,78880,455600,f]
        observed = observation[6:]
        assert len(observed)==40 and all(-(1<<28)<=v<(1<<28) for v in observed)
        counts = by_job_counts[jid]
        counts["trials"] += 1
        counts["injected_faults_F"] += f
        selected_per_job[jid] += 1
        whole, raw_whole = [0]*4, [0]*4
        due, any_correction = False, False
        cp_records = []
        for cp in template["checkpoints"]:
            ci = cp["index"]
            raw = observed[cp["dot_start"]:cp["dot_end"]]
            gold_cp = cp["golden"]
            qd = sum(a!=b for a,b in zip(raw[:4],gold_cp[:4]))
            qc = sum(a!=b for a,b in zip(raw[4:],gold_cp[4:]))
            active = sum(cp["site_start"]<=s<cp["site_end"] for s in trial["sites"])
            s = syndrome(raw,4,6)
            clock = time.perf_counter()
            status,pub,locations = decode(raw,4,6,3)
            elapsed = time.perf_counter()-clock
            decoder_seconds += elapsed
            accepted = status!="DUE"
            restored = accepted and pub==gold_cp
            data_restored = accepted and pub[:4]==gold_cp[:4]
            for key,value in dict(prewrong_data=qd>0,corrected_data_accepted=qd>0 and data_restored,
                prewrong_codeword=qd+qc>0,restored_codeword_accepted=qd+qc>0 and restored,
                checksum_only_wrong=qd==0 and qc>0,checksum_only_restored=qd==0 and qc>0 and restored,
                injected_any=active>0,masked_codeword=active>0 and qd+qc==0).items():
                counts[key] += int(value)
            counts["checkpoints"] += 1
            counts["correction_symbols"] += len(locations)
            by_job_hist[jid][active,qd,qc,status] += 1
            due |= not accepted
            any_correction |= status=="CORRECTED"
            for j in range(4):
                raw_whole[j] += raw[j]
                if accepted:
                    whole[j] += pub[j]
            # These counters describe reached host work / explicit parametric interfaces,
            # never native physical latency or actual ACK/packet events.
            service_rows.append(dict(job_id=jid,trial_id=tid,f=f,checkpoint=ci,
                host_decoder_calls=1,normal_Cy_coefficient_terms=24,normal_Cy_additions=18,normal_subtractions=6,
                alarm_decode_calls=int(any(s)),postrepair_Cy_coefficient_terms=24*int(status=="CORRECTED"),
                changed_fields=len(locations),host_merge_additions=4*int(accepted),
                logical_capture_bits=290,field_rounded_capture_bytes=40,
                hypothetical_patch_payload_bits=29*len(locations),hypothetical_patch_field_bytes=4*len(locations),
                hypothetical_full_refresh_bytes=40*int(status=="CORRECTED"),
                modeled_fixed_dispatches=1,actual_callback_events="UNAVAILABLE",
                native_ACK_bytes="OPEN",native_writeback_bytes="OPEN",native_queue_seconds="OPEN",
                native_commit_order="OPEN",host_decoder_seconds=elapsed,order="capture->decode->host_merge_or_reject"))
            cp_record = dict(index=ci,K_start=cp["K_start"],K_end=cp["K_end"],F=active,Q_data=qd,Q_check=qc,
                status=status,received=raw,published=pub,changed=list(locations),syndrome=list(s),
                raw_error=[a-b for a,b in zip(raw,gold_cp)],
                correction_deltas=[pub[j]-raw[j] for j in locations] if accepted else [],
                post_error=[a-b for a,b in zip(pub,gold_cp)] if accepted else None,
                accepted=accepted,codeword_restored=restored,data_restored=data_restored,
                candidate_within_signed29=all(-(1<<28)<=v<(1<<28) for v in pub) if accepted else None,
                codeword_recheck=not any(syndrome(pub,4,6)) if accepted else None,
                host_segment_merge_performed=accepted,native_live_state_restoration="UNAVAILABLE")
            if qd+qc<=3:
                assert restored, "supported pattern did not restore original tuple"
            cp_records.append(cp_record)
            checkpoint_rows.append(dict(job_id=jid,trial_id=tid,f=f,checkpoint=ci,F=active,Q_data=qd,Q_check=qc,
                status=status,accepted=accepted,codeword_restored=restored,data_restored=data_restored,
                miscorrected_accepted=accepted and not restored,changed=list(locations),
                correction_deltas=cp_record["correction_deltas"],syndrome=list(s),
                raw_data_L2=metrics(raw[:4],gold_cp[:4])["L2"],
                final_data_L2=metrics(pub[:4],gold_cp[:4])["L2"] if accepted else None,
                candidate_within_signed29=cp_record["candidate_within_signed29"]))
        outcome = "DUE" if due else "exact_accepted" if whole==gold else "wrong_accepted"
        counts[outcome] += 1
        counts["miscorrected_accepted"] += int(outcome=="wrong_accepted" and any_correction)
        returned = not due
        final_metrics = metrics(whole,gold) if returned else None
        raw_metrics = metrics(raw_whole,gold)
        record = dict(job_id=jid,trial_id=tid,f=f,fault_sites=trial["sites"],rng_seed=trial["rng_seed"],
            fault_sites_sha256=trial["sites_sha256"],outcome=outcome,returned=returned,
            first_DUE_checkpoint=next((c["index"] for c in cp_records if c["status"]=="DUE"),None),
            raw_whole=raw_whole,host_partial_merge=whole,final=whole if returned else None,
            raw_metrics=raw_metrics,final_metrics=final_metrics,checkpoints=cp_records)
        trial_records.append(record)
        quality_rows.append(dict(job_id=jid,trial_id=tid,f=f,outcome=outcome,returned=returned,
            exact=outcome=="exact_accepted",final_error=final_metrics["error"] if returned else None,
            **{k:final_metrics[k] if returned else None for k in ("L2","RMS","Einf","E2","highest_error_magnitude_bit",
                "highest_changed_return_bit","sign_changes","affected_outputs","largest_error_energy_fraction")},
            gold_norm=raw_metrics["gold_norm"],zero_gold_norm=raw_metrics["zero_gold_norm"],
            raw_predecode_E2=raw_metrics["E2"],raw_predecode_Einf=raw_metrics["Einf"],
            **{f"quality_E2_le_{eps:g}pct":bool(returned and final_metrics["E2"] is not None and final_metrics["E2"]<=eps/100)
               for eps in (.1,.5,1,2,5)}))
        witness = records[jid]["witnesses"].get(tid)
        if witness is not None:
            assert witness["fault_sites_sha256"]==trial["sites_sha256"]
            assert witness["fault_sites"]==trial["sites"][:16]
            assert witness["outcome"]==outcome and witness["F"]==f
            for old_cp,new_cp in zip(witness["checkpoints"],cp_records):
                for key in ("index","Q_data","Q_check","F","status","received","published","changed"):
                    assert old_cp[key]==new_cp[key],(jid,tid,key)
            witness_checks.append(dict(job_id=jid,trial_id=tid,f=f,status="PASS"))
    original_checks = []
    for jid,n in sorted(selected_per_job.items()):
        old = records[jid]["saved"]
        complete = n==old["trials"]
        replay_counts = by_job_counts[jid]
        replay_counts["due"]=replay_counts["DUE"]
        for key,value in old["counts"].items():
            assert replay_counts[key]==value if complete else replay_counts[key]<=value,(jid,key)
        saved_hist = Counter({(h["F"],h["Q_data"],h["Q_check"],h["status"]):h["count"] for h in old["q_histogram"]})
        assert by_job_hist[jid]==saved_hist if complete else not (by_job_hist[jid]-saved_hist)
        original_checks.append(dict(job_id=jid,selected=n,original_trials=old["trials"],
            comparison="FULL_JOB_COUNTS_AND_JOINT_HISTOGRAM_EXACT" if complete else "PARTIAL_SUBSET_COUNTS_AND_HISTOGRAM_BOUNDED_BY_ORIGINAL",
            status="PASS"))
    csvout(out/"checkpoint_outcomes.csv",checkpoint_rows)
    csvout(out/"gemv_quality.csv",quality_rows)
    csvout(out/"callback_service_and_bytes.csv",service_rows)
    with gzip.open(out/"trial_records.jsonl.gz","wt") as stream:
        for row in trial_records:
            stream.write(json.dumps(row,separators=(",", ":"))+"\n")
    js(out/"original_outcome_consistency.json",dict(witnesses=witness_checks,jobs=original_checks,
        scope="Exact individual matches where saved witnesses exist; exact aggregates for fully selected jobs. "
              "Partial job subsets cannot claim unavailable original per-trial outcome comparisons."))
    summaries=[]
    cost_rows=[]
    for f in range(11):
        rows=[r for r in trial_records if r["f"]==f]
        qrows=[r for r in quality_rows if r["f"]==f]
        services=[r for r in service_rows if r["f"]==f]
        counts=Counter(r["outcome"] for r in rows)
        n=len(rows)
        returned=n-counts["DUE"]
        row=dict(f=f,n=n,exact=counts["exact_accepted"],DUE=counts["DUE"],wrong_accepted=counts["wrong_accepted"],
            P_return=returned/n,returned_E2=stats([r["final_metrics"]["E2"] for r in rows if r["returned"]]),
            raw_predecode_E2=stats([r["raw_metrics"]["E2"] for r in rows]),
            returned_wrong_E2=stats([r["final_metrics"]["E2"] for r in rows if r["outcome"]=="wrong_accepted"]))
        for eps in (.1,.5,1,2,5):
            good=sum(r[f"quality_E2_le_{eps:g}pct"] for r in qrows)
            row[f"quality_{eps:g}pct"]=dict(return_and_quality=good/n,quality_given_return=good/returned if returned else None,
                                           numerator=good,attempts=n,returned=returned)
        summaries.append(row)
        cost_rows.append(dict(f=f,attempts=n,MAJ_per_attempt=135680,copy_per_attempt=369920,NOT_per_attempt=78880,
            modeled_dispatch_per_attempt=4,normal_Cy_terms_per_attempt=96,capture_bytes_per_attempt=160,
            mean_alarm_calls=sum(r["alarm_decode_calls"] for r in services)/n,
            mean_postrepair_Cy_terms=sum(r["postrepair_Cy_coefficient_terms"] for r in services)/n,
            mean_changed_fields=sum(r["changed_fields"] for r in services)/n,
            mean_patch_field_bytes=sum(r["hypothetical_patch_field_bytes"] for r in services)/n,
            mean_host_merge_adds=sum(r["host_merge_additions"] for r in services)/n,
            parametric_external_cost="4*c0_profile + mean_alarm_calls*c1_profile + 160*beta + mean_changed_fields*c_patch + metadata_ACK_commit_queue",
            native_c0="OPEN",native_c1="OPEN",native_bandwidth="OPEN",native_final_drain="OPEN"))
    js(out/"summary.json",dict(strata=summaries,quantile_method="nearest rank ceil(p*n); descriptive, not confidence intervals",
        no_new_probability_estimate="Fixed retained subsets, one profile/seed; no IID or pooled BER/generalization claims",
        scope="Same-trial replay, fresh-reset segments; exact/DUE/wrong-accepted labels preserved"))
    csvout(out/"cost_selection_parametric.csv",cost_rows)
    receipt=dict(status="PASS",N=135680,data_MAJ=54272,check_MAJ=81408,segments=4,MAJ_per_segment=33920,
        source_bits=19,product_bits=27,accumulator_bits=29,role_source_bits=template["source_signed_bits"],
        direct_syndrome_signed_bits=[32,33,34,36,38,40],arbitrary_precision_decoder=True,
        gold=gold,actual_callback_interface=False,native_state_restoration="OPEN",
        captured_fields=10,logical_bits_per_segment=290,rounded_field_bytes_per_segment=40,
        full_selected_job_matches=sum(c["comparison"].startswith("FULL") for c in original_checks),
        individual_witness_matches=len(witness_checks),all_segments_executed_after_DUE=True,
        repaired_candidates_outside_signed29=sum(c["candidate_within_signed29"] is False for c in checkpoint_rows),
        supported_patterns_checked=sum(c["Q_data"]+c["Q_check"]<=3 for c in checkpoint_rows))
    js(out/"count_and_segment_merge_receipts.json",receipt)
    resource_receipt=dict(status="PASS",preflight_wall_seconds=preflight_elapsed,
        replay_analysis_wall_seconds=time.monotonic()-replay_started,kernel_wall_seconds=kernel_seconds,
        decoder_host_seconds=decoder_seconds,max_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        max_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        conservative_sum_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        inherited_per_process_address_space_MiB=768,max_simultaneous_processes=2,workers=1,
        affinity=sorted(os.sched_getaffinity(0)),attempts=1001,missing_selected_trials=0,
        missing_native_fields=["callbacks","ACK","physical_packets","queue_time","commit/writeback","native_c0/c1"],
        source_rebuilt=False,originals_modified=False)
    assert resource_receipt["conservative_sum_peak_RSS_KiB"]<2*1024**2
    js(out/"resources_missing_trials_and_limits.json",resource_receipt)
    commands=dict(reproduce=["./run.sh"],kernel_command=command,python=sys.version,platform=platform.platform(),
        analysis_argv=sys.argv,working_directory=str(Path.cwd()),
        original_compile_receipt=template["build"],source_hashes={rel(p):sha(p) for p in CAMPAIGN.glob("*.py")})
    js(out/"environment_and_commands.json",commands)
    table=["| f | Attempts | Exact returned | DUE | Wrong returned |", "|---:|---:|---:|---:|---:|"]
    table += [f"| {r['f']} | {r['n']} | {r['exact']} | {r['DUE']} | {r['wrong_accepted']} |" for r in summaries]
    (out/"RESULT_ANALYSIS.md").write_text("# EXP-20261030-01 — retained TEC residual and service accounting\n\n"
        "**Executed:** 1,001 distinct retained attempts, signed M4/N16/g4/t3/r6/L4; same frozen kernel, input, seeds and sites. "
        "Four fresh-reset segments run in every attempt, including after DUE; publication is withheld if any segment is DUE. "
        "No native build, new random sampling or source modification. Independent verification is recorded separately.\n\n"
        +"\n".join(table)+"\n\n"
        "The table describes the fixed retained subsets, not an IID campaign or unconditional BER curve. "
        "Do not pool f strata. See summary.json for returned and predecode residual distributions and "
        "P(return), P(quality|return), P(return AND quality) with actual denominators. "
        "DUE has no final published vector: partial host sums are diagnostic only. Numeric budgets are proposed offline cuts, not validated model tolerances.\n\n"
        "## Reached service and selection impact\n\n"
        "Every attempt reaches 4 host decoder calls, 96 normal Cy coefficient terms and 160 per-field-rounded capture bytes "
        "(1,160 logical bits, excluding headers/alignment). Alarm counts, repaired fields, postrepair checks and host merge work vary by trial; "
        "callback_service_and_bytes.csv and cost_selection_parametric.csv retain them. These are scoped host/reference counts and hypothetical payloads, "
        "not measured hardware packets or native service time. Python decoder timing is host software time only.\n\n"
        "Native c0/c1, ACK, queues, PuD committed repair/writeback and finite-service throughput remain OPEN. "
        "This one signed, fresh-reset case cannot select g,L for the UINT8 live-prefix matrix table. "
        "It measures whether actual accepted residuals are small/large in the retained slice and exposes normal/error cost coefficients; "
        "it cannot certify model accuracy/PPL, 99% reliability, physical BER, or general restoration.\n\n"
        "## Historical consistency and limitations\n\n"
        "Original raw file hashes match the published archive index. Original_outcome_consistency.json distinguishes exact saved-witness matches, "
        "full-job count/joint-histogram matches and partial-subset containment checks. "
        "Most original per-trial vectors were not archived, so a historical per-trial comparison is unavailable for those rows. "
        "The original decoder has no explicit repaired signed29 range guard; the unchanged acceptance and posthoc range flag are both preserved. "
        "Exact independent arithmetic/state checks and negative controls are in independent_validation.json after ./run.sh validate.\n")
    manifest.update(status="REPLAY_COMPLETE_PENDING_INDEPENDENT_VALIDATION",replayed_attempts=1001,
        replay_analysis_wall_seconds=time.monotonic()-replay_started,finished_at=datetime.now().astimezone().isoformat(),
        native_callback_and_timing="OPEN", result_path=rel(out))
    js(out/"manifest.json",manifest)
    budget(600,replay_started)
    validation_command = [sys.executable,str(CAMPAIGN/"validate.py"),str(out)]
    validation = subprocess.run(validation_command,text=True,capture_output=True,
        timeout=min(300, max(1,600-(time.monotonic()-replay_started))))
    (out/"independent_validation.log").write_text(validation.stdout+validation.stderr)
    validation.check_returncode()
    budget(600,replay_started)
    resource_receipt.update(replay_analysis_and_validation_wall_seconds=time.monotonic()-replay_started,
        max_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        max_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        conservative_sum_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        actual_output_bytes=sum(p.stat().st_size for p in out.rglob("*") if p.is_file()))
    assert resource_receipt["conservative_sum_peak_RSS_KiB"]<2*1024**2
    js(out/"resources_missing_trials_and_limits.json",resource_receipt)
    print(json.dumps(dict(output=str(out),status=read(out/"manifest.json")["status"],
        strata=[{k:r[k] for k in ('f','n','exact','DUE','wrong_accepted')} for r in summaries])))


if __name__ == "__main__":
    main()
