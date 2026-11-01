#!/usr/bin/env python3
"""Generate the requested search catalogue and validate exact code structure; no MC."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from codes import describe, validate_minors

HERE = Path(__file__).resolve().parent


def catalogue(config):
    search = config["search"]
    coarse = search["initial_coarse"]
    common = {(g, L) for g in coarse["small_g"] for L in coarse["small_g_L"]}
    common.update(map(tuple, coarse["extra_pairs"]))
    large = {(g, L) for g in coarse["large_g"] for L in coarse["large_g_L"]}
    rows = []
    for code, t in search["codes"].items():
        for g in search["g_candidates"]:
            for L in search["L_candidates"]:
                supported = t != 3 or g <= 8
                K = describe(g, t) if supported else {}
                anchor = (g, L) in common or (t in (1, 2) and (g, L) in large)
                identity = dict(code=code, g=g, L=L, t=t, p=config["fault_profiles"][0]["p"],
                                matrix_sha256=K.get("matrix_sha256", "UNAVAILABLE"),
                                graph_version=config["architecture"]["graph_version"])
                key = hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                rows.append(dict(**identity, candidate_sha256=key, r=2*t,
                                 role="reference" if g == 2 else "primary",
                                 allocation="COARSE_REQUESTED" if anchor and supported else "ADAPTIVE_POOL" if supported else "CONDITIONAL",
                                 code_gate="DEC_IMPLEMENTATION_REQUIRED" if t == 2 else "PINNED_PREDECESSOR_REVALIDATION_REQUIRED" if supported else "UNAVAILABLE_DECODER",
                                 sampling_status="NOT_RUN", independent_MC_attempts=0,
                                 pilot_n_requested=search["pilot_n"] if anchor and supported else 0,
                                 source_role_bits=json.dumps(K.get("source_role_bits", []), separators=(",", ":")),
                                 root_role_bits=json.dumps(K.get("root_role_bits", []), separators=(",", ":")),
                                 checked_nodes=4096//g*(2*(4096//L)-1),
                                 path_check_stages=(4096//L).bit_length()))
    return rows


def validate_config(config, rows):
    assert config["fault_profiles"] == [{"id": "gemv_cs1_graph_iid_proxy", "p": 1.7e-6}]
    assert config["architecture"]["shape"] == [4096, 4096]
    assert config["architecture"]["graph_version"] == "canonical_full_tree_v1"
    assert config["policy"]["threshold"] == 0 and not config["policy"]["retry"]
    assert not config["policy"]["clipping"] and not config["policy"]["gold_substitution"]
    assert config["search"]["confirmation_n"] == 2000
    assert not config["search"]["pool_exploration_with_confirmation"]
    assert not config["resources"]["automatic_launch"] and not config["resources"]["automatic_resume"]
    assert len(rows) == 234 and len({r["candidate_sha256"] for r in rows}) == len(rows)
    assert sum(r["code_gate"] == "UNAVAILABLE_DECODER" for r in rows) == 39
    assert sum(r["code_gate"] == "DEC_IMPLEMENTATION_REQUIRED" for r in rows) == 78
    assert sum(r["allocation"] == "COARSE_REQUESTED" for r in rows) == 93
    assert 93 <= config["search"]["max_pilot_producers"]
    for r in rows:
        assert r["g"] >= 2 and 4096 % r["g"] == 4096 % r["L"] == 0
        assert r["L"] & (r["L"] - 1) == 0
        assert r["independent_MC_attempts"] == 0
    for code in config["search"]["codes"]:
        for g, L in ((4, 2), (8, 1), (8, 2)):
            assert any(r["code"] == code and (r["g"], r["L"]) == (g, L) and r["allocation"] == "COARSE_REQUESTED" for r in rows)


def pilot_requests(config, rows):
    """Round-robin strengths; no sample draws and no benchmark/quality pooling."""
    anchors = [(4, 2), (8, 1), (8, 2)]
    strata = []
    for code in config["search"]["codes"]:
        values = [r for r in rows if r["code"] == code and r["allocation"] == "COARSE_REQUESTED"]
        values.sort(key=lambda r: (anchors.index((r["g"], r["L"])) if (r["g"], r["L"]) in anchors else 3,
                                   r["L"], r["g"]))
        strata.append(values)
    ordered = [stratum[i] for i in range(max(map(len, strata))) for stratum in strata if i < len(stratum)]
    assert len(ordered) == 93
    requests = []
    for i, r in enumerate(ordered):
        profile = dict(architecture=config["architecture"]["primary"], schedule=config["architecture"]["schedule"],
                       M=4096, N=4096, g=r["g"], L=r["L"], B=0, t=r["t"], code=r["code"],
                       code_hash=r["matrix_sha256"], p=r["p"], fault_profile=config["fault_profiles"][0]["id"],
                       input_family="synthetic_fullrange", MAJ3_only=True, healthy_boundary=config["policy"]["healthy"],
                       graph_version="canonical_full_tree_v1", full_PUM=True,
                       stateful_feedback_policy="full_tuple_raw_on_due_or_unmaterializable_patch",
                       events_enabled=True, event_codec="state_delta_v1", attribution_vectors=True)
        requests.append(dict(request_order=i, candidate_sha256=r["candidate_sha256"], profile=profile,
                             requested_n=config["search"]["pilot_n"], execution_gate=r["code_gate"],
                             execution_status="NOT_RUN", policies=["M0", "M1", "P0"]))
    assert [r["profile"]["code"] for r in requests[:9]] == ["SEC", "DEC", "TEC"] * 3
    return dict(status="REQUESTS_ONLY_NOT_EXECUTED", independent_MC_attempts=0,
                runtime_admission_required=True, requests=requests)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE/"planning")
    parser.add_argument("--validate-codes", action="store_true", help="all declared exact square minors, including large DEC")
    args = parser.parse_args()
    config = json.loads((HERE/"config.json").read_text())
    rows = catalogue(config)
    validate_config(config, rows)
    requests = pilot_requests(config, rows)
    checks = []
    if args.validate_codes:
        for code, t in config["search"]["codes"].items():
            for g in config["search"]["g_candidates"]:
                if t == 3 and g > 8:
                    continue
                checks.append(dict(code=code, **validate_minors(g, t)))
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    with (out/"search_catalogue.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out/"pilot_requests.json").write_text(json.dumps(requests, indent=2)+"\n")
    summary = dict(status="PASS_PLANNING_AND_CODE_STRUCTURE_ONLY" if checks else "PASS_PLANNING_ONLY",
                   experiment_id=config["experiment_id"], independent_MC_attempts=0,
                   candidate_cells=len(rows), predecessor_revalidation_cells=117,
                   DEC_implementation_required_cells=78, unavailable_large_TEC_cells=39,
                   coarse_requested_cells=93, coarse_attempts_requested=93*config["search"]["pilot_n"],
                   code_profiles_validated=len(checks), exact_square_minors=sum(c["exact_square_minors"] for c in checks),
                   code_structure_checks=checks, full_PUM_DEC_validation="NOT_RUN",
                   native_timing="UNAVAILABLE", RTL_area="NOT_RUN",
                   source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/"config.json", HERE/"codes.py", HERE/"prepare_plan.py")})
    (out/"preflight.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("code_structure_checks", "source_hashes")}))


if __name__ == "__main__":
    main()
