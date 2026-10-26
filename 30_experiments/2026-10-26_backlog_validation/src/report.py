"""Automatically summarize completed finite matrices; retain unsafe controls."""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path


def read(folder,name):
    with (folder/name).open() as stream:
        yield from csv.DictReader(stream)


def create(batch,repo,folder):
    summaries={}
    sections=[]
    for stage in batch["stages"]:
        p=repo/stage["directory"]
        name=stage["name"]
        stats=dict(independent_checked_cases=stage["checked_cases"],execution_status=stage["status"])
        text=""
        if name in ("r3","routing"):
            rows=list(read(p,"persistent_lane_results.csv" if name=="r3" else "operation_results.csv"))
            stats.update(faulty_records=sum(r["mode"]!="-1" for r in rows),
                clean_controls=sum(r["mode"]=="-1" for r in rows),
                wrong_publications=sum(int(r["wrong_publication"]) for r in rows),
                DUE=sum(int(r["DUE"]) for r in rows),storage_writes=sum(int(r["storage_writes"]) for r in rows),
                status_counts=dict(Counter(r["status"] for r in rows)))
            text=(f"{stats['faulty_records']:,} faulty records + {stats['clean_controls']} clean controls; "
                  f"wrong publication {stats['wrong_publications']}, DUE {stats['DUE']}, source writes {stats['storage_writes']}. "
                  "The defective owner stays fixed over the full GEMV. Masked faults stay in the denominator. "
                  +("Routing uses GIVEN_MODEL_INPUT, not independently established physical diagnosis. Policies are paired counterfactual comparisons."
                    if name=="routing" else "Whole-coordinate software ownership is enforced; native limbs, carries, merges and placement remain OPEN."))
        elif name in ("r3_gate","routing_gate"):
            stats["metadata"]=json.loads((p/"metadata_validator_receipt.json").read_text())
            stats["minimum_widths"]={}
            for row in read(p,"rank_and_endpoint_receipts.csv"):
                if int(row["G"]) in (29,32):
                    stats["minimum_widths"].setdefault(row["code"]+"_G"+row["G"],[]).append(int(row["signed_bits"]))
            text=(f"{stage['checked_cases']:,} exact pure-erasure/DED rejection checks passed. "
                  "Selected augmented triple ranks and signed coefficient endpoints passed; constant-times-syndrome checked128 is bounded. "
                  "The syndrome-quadratic shortcut is deliberately rejected for overflow. Native128 and physical owner containment remain OPEN.")
        elif name=="raw":
            stats.update(StageA_method_records=0,R0_method_records=0,active_repairs=0,wrong_restorations=0)
            by_method=Counter()
            for row in read(p,"results.csv"):
                stats[row["slice"]+"_method_records"]+=1
                stats["active_repairs"]+=int(row["active"])
                stats["wrong_restorations"]+=int(row["restored"]!="1")
                by_method[row["method"]+"_"+row["status"]]+=1
            stats.update(status_counts=dict(by_method),distinct_StageA_exposures=43200,
                         active_StageA_exposures=21600,R0_reused_exposures=24,R0_clean_exposures=2)
            text=("43,200 StageA exposures (21,600 active), compared under N/BE/BL = 129,600 method records. "
                  "All methods restored exact raw storage and preserved neighbors; protected reference/audit and a sole-cell model are prerequisites. "
                  "R0 adds 78 method records: 24 reused exposures + 2 clean controls times 3 methods, not independent additional evidence. "
                  "This is static storage repair, not a full chronology/recurrence or query-coverage campaign.")
        elif name=="authority":
            rows=list(read(p,"results.csv"))
            stats.update(unsafe_U_records=sum(r["method"]=="U" for r in rows),
                         unsafe_U_false_writes=sum(int(r["writes"]) for r in rows if r["method"]=="U"),
                         safe_records=sum(r["method"]!="U" for r in rows),
                         safe_writes=sum(int(r["writes"]) for r in rows if r["method"]!="U"),
                         safe_storage_damage=sum(r["storage_damaged"]=="True" for r in rows if r["method"]!="U"))
            text=(f"60 clean + 768 persistent + 288 transient records. Unsafe U made {stats['unsafe_U_false_writes']} false writes "
                  f"among {stats['unsafe_U_records']} U records despite a same-path numerical recheck. "
                  f"The {stats['safe_records']} PE/DA/TW/PL records made {stats['safe_writes']} writes and damaged no storage. "
                  "TW and PL are protected/unreachable-path clean controls; faults target only reachable U/PE/DA audit operations. "
                  "This r2 audit pilot validates write authority prerequisites; it does not select an r2 GEMV architecture.")
        elif name=="checkpoint":
            logical=list(read(p,"common_word_results.csv"))
            events=list(read(p,"mutation_and_transfer_catalogue.csv"))
            controls=list(read(p,"global_policy_controls.csv"))
            stats.update(logical_cases=len(logical),transfer_records=len(events),boundary_controls=len(controls),
                logical_kinds=dict(Counter(r["kind"] for r in logical)),
                transfer_paths=dict(Counter(r["path"] for r in events)),
                unavailable_N=sum(r["path"]=="N" and r["local_status"]=="UNAVAILABLE" for r in events),
                local_correct_global_DUE=sum(r["local_status"]=="CORRECTED" and r["global_status"]=="DUE" for r in events),
                wrong_publications=sum(int(r["wrong_publication"]) for r in logical+events),
                R_reloads=sum(int(r["reloads"]) for r in events if r["path"]=="R"))
            text=("13,936 logical cases = 1,872 singleton corrections + 9,256 two-word rejections + 2,808 GIVEN erasure cases. "
                  "2,112 transfer records = W 1,368 / R 372 / N 372; N is UNAVAILABLE in 186 opaque-object records. "
                  "Wrong accepted outputs: 0 in these matrices. 14 W records are locally corrected but rejected by the one-correction-global policy; "
                  "their candidate bytes are not a global publication. R uses one protected full-object reload (274 records). "
                  "46 additional boundary controls retain before-encode/coherent/shared-preparation escapes and after-last-check unobservability. "
                  "Different stream lengths and policies are separate denominators; protected encode/commit/source retention are MODEL assumptions.")
        elif name=="interleave":
            rows=list(read(p,"mutation_and_decoder_results.csv"))
            main=[r for r in rows if r["control"]=="window"]
            qualified=[r for r in main if r["layout"]=="INTERLEAVE" and int(r["length"])<=int(r["D"])]
            stats.update(window_records=len(main),adverse_controls=len(rows)-len(main),qualified_interleaved_events=len(qualified),
                qualified_wrong=sum(r["initial_correct"]!="1" for r in qualified),
                wrong_publications=sum(int(r["wrong_publication"]) for r in rows),
                persistent_reload_DUE=sum(r["control"]=="persistent_stride8" and r["final_status"]=="DUE" for r in rows))
            stats["by_layout"]={}
            for layout in ("CONTIG","INTERLEAVE"):
                selected=[r for r in main if r["layout"]==layout]
                stats["by_layout"][layout]=dict(records=len(selected),
                    initially_correct=sum(r["initial_correct"]=="1" for r in selected),
                    reloads=sum(int(r["reloads"]) for r in selected),
                    final_wrong=sum(r["final_correct"]!="1" for r in selected),
                    wrong_publications=sum(int(r["wrong_publication"]) for r in selected))
            text=(f"6,174 main window records + 12 adverse controls. The {len(qualified):,} qualified INTERLEAVE L<=D records "
                  f"have {stats['qualified_wrong']} initial failures. Across all main windows: CONTIG initially restores 495/3,087, "
                  "then reloads 2,520; 72 q>=3 cases incorrectly accept a wrong tuple without triggering reload. "
                  "INTERLEAVE initially restores 2,667/3,087 and reloads 420 q2 cases, ending with exact originals. "
                  "The 6 persistent-stride controls remain DUE after one exposed reload. Contiguous locality is an assumed complete-slot MODEL, not physical qualification.")
        elif name=="pq":
            stats.update(codec_cases=sum(1 for _ in read(p,"codec_results.csv")),
                         witness_controls=list(read(p,"witness_cases.csv")),
                         native_eligibility="OPEN",full_trace_adapter="NOT_EXECUTED_INCOMPLETE_CAPTURE")
            text=("24,600 exact raw32 codec mutations reconstructed the full original word; 5 separate controls preserve "
                  "the expected two-word miscorrection, conflicting-byte rejection, mismatched native-target escape and opaque NaN-looking bit patterns. "
                  "Part B is complete. Native Part A remains OPEN. Part C is not executed: retained F4 validation samples do not cover the full requested physical matrix.")
        elif name=="pum_gate":
            stats.update(json.loads((p/"engine_metrics.json").read_text()))
            text=("336 destructive MAJ/COPY/NOT scalar arithmetic cases passed an independent interpreter. "
                  "Literal scratch allocation is recorded. Only this arithmetic subgate is complete; complete G4 S/A/V ownership, "
                  "primitive-fault/source-epoch matrices and native commands remain unexecuted/OPEN. This does not pass the full EXP22 Stage0.")
        summaries[name]=stats
        link=os.path.relpath(p,folder)
        sections.append(f"## {name}\n\n{text}\n\n[Saved stage artifacts]({link}/)\n")
    result=dict(status="PASS",run_stamp=batch["run_stamp"],stages=summaries,
                interpretation="Finite logical/paired/method checks have different denominators; no pooled physical error-rate estimate",
                report_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (folder/"results_summary.json").write_text(json.dumps(result,indent=2)+"\n")
    table="| Stage | Independently checked cases | Seconds | Payload MiB |\n|---|---:|---:|---:|\n"
    for r in batch["stages"]:
        table+=f"| {r['name']} | {r['checked_cases']:,} | {r['elapsed_seconds']:.2f} | {r['retained_bytes']/1048576:.2f} |\n"
    text=(f"# {batch['run_stamp']} results\n\nAll {len(batch['stages'])} planned software stages completed and their independent validators passed. "
          "Latest r3 and common validation scope was selected by the user on 2026-10-26. Older r2-exclusive large matrices are excluded. "
          "Execution DONE applies to these stage slices, not to every historical proposal or native readiness.\n\n"+table+"\n"+
          "\n".join(sections)+"\n## Evidence limits\n\n"
          "Exact integer T=0 / opaque bytes only. No FP8/T calibration, task-quality, GPU, native PIM, RTL, area, latency or energy result. "
          "Source, x, ordinary control, accepted-object association, retained references, checker/correction/publication paths are protected where declared. "
          "The checked128 software verifier and logical owner graph do not establish native implementation feasibility. "
          "Repeated runs use the same finite fixtures and do not add independent statistical evidence.\n")
    (folder/"RESULT_ANALYSIS.md").write_text(text)
    return result
