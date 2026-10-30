"""Deterministic metadata planner. It does not run or simulate GEMV.

Default: print counts for the bounded pilot. --out writes a full immutable plan.
Refinement/confirmation require an explicit frozen JSON list of protected profiles.
Each profile has architecture,M,N,g,code,L,p,layout,input_family. Optional
sampling_mode=fixed_fixture_faults and fixed_fixture_seed name a conditional
fixed-input profile within the SAME stage budget. Companion raw
baselines are deduplicated by producer/shape/segment/input/fault-rate identity.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("architecture", "M", "N", "g", "code", "L", "p", "layout", "input_family")
OPTIONAL_FIELDS = ("sampling_mode", "fixed_fixture_seed")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def stable_hash(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def seed(value):
    return int(stable_hash(value)[:16], 16)


def validate_profile(p, config):
    if not set(FIELDS) <= set(p) or set(p) - set(FIELDS) - set(OPTIONAL_FIELDS):
        raise ValueError("A selected profile needs: " + ",".join(FIELDS) + "; optional: " + ",".join(OPTIONAL_FIELDS))
    mode = p.get("sampling_mode", "joint_fixture_fault")
    if mode not in ("joint_fixture_fault", "fixed_fixture_faults"):
        raise ValueError("unknown sampling mode")
    if mode == "fixed_fixture_faults":
        if type(p.get("fixed_fixture_seed")) is not int or p["fixed_fixture_seed"] < 0:
            raise ValueError("fixed_fixture_faults requires a nonnegative integer fixed_fixture_seed")
    elif "fixed_fixture_seed" in p:
        raise ValueError("fixed_fixture_seed requires fixed_fixture_faults mode")
    if p["architecture"] not in config["architectures"]:
        raise ValueError("unknown architecture")
    valid_shapes = sum((config["search_space"][k] for k in ("tiny_shapes", "screening_shapes", "target_shapes")), [])
    if [p["M"], p["N"]] not in valid_shapes:
        raise ValueError("shape outside authorized grid")
    if p["g"] not in [1, 2, 4, 8] or p["code"] not in ["DEC", "TEC"]:
        raise ValueError("unsupported group or code")
    if type(p["L"]) is not int or not 1 <= p["L"] <= p["N"]:
        raise ValueError("L must be a positive integer no greater than N")
    if p["p"] not in config["fault_model"]["p_grid"]:
        raise ValueError("p outside configured sensitivity grid")
    if p["layout"] not in config["search_space"]["layouts"]:
        raise ValueError("unknown layout")
    if p["input_family"] not in config["search_space"]["input_families"]:
        raise ValueError("unknown input family")
    return p


def grid_profiles(config, stage):
    s = config["stages"][stage]
    for shape, arch, g, code, length, p, layout, family in itertools.product(
        s["shapes"], s["architectures"], s["g"], ("DEC", "TEC"), s["L"],
        s["p"], s["layouts"], s["input_families"]
    ):
        M, N = shape
        L = N if length == "N" else length
        yield validate_profile(dict(zip(FIELDS, (arch, M, N, g, code, L, p, layout, family))), config)


def load_profiles(config, stage, selection):
    s = config["stages"][stage]
    if s.get("requires_selection_file"):
        if selection is None:
            raise ValueError(stage + " requires --selection with a frozen profile list")
        profiles = json.loads(selection.read_text(encoding="utf-8"))
        if not isinstance(profiles, list) or not profiles:
            raise ValueError("selection must be a nonempty JSON list")
        if len(profiles) > s["max_selected_protected_profiles"]:
            raise ValueError("selected profile count exceeds stage cap")
        profiles = [validate_profile(p, config) for p in profiles]
    else:
        if selection is not None:
            raise ValueError("selection is only used for refinement or confirmation")
        profiles = list(grid_profiles(config, stage))
    hashes = [stable_hash(p) for p in profiles]
    if len(set(hashes)) != len(hashes):
        raise ValueError("duplicate protected profile")
    # Selection order is the prespecified execution priority, especially when
    # the resource cap prevents all confirmation finalists from completing.
    return profiles if s.get("requires_selection_file") else sorted(profiles, key=canonical)


def fixture_seed(namespace, profile, trial, role):
    if role not in ("W", "x"):
        raise ValueError("fixture role must be W or x")
    if profile.get("sampling_mode") == "fixed_fixture_faults":
        # This named input is held fixed; the independent fault seeds still vary
        # with stage namespace and trial. Report conditional fixed-input rates.
        return seed(["named-fixed-fixture", profile["M"], profile["N"], profile["input_family"], profile["fixed_fixture_seed"], role])
    # Same inputs across candidate g/L/code/layout/architecture at one shape/family.
    return seed([namespace, "fixture", profile["M"], profile["N"], profile["input_family"], trial, role])


def fault_seed(namespace, profile, trial, role):
    if role not in ("data", "checksum"):
        raise ValueError("fault role must be data or checksum")
    # The executor must key draws by actual semantic primitive sites. Sharing the
    # seed does NOT assert that two different producer traces have identical sites.
    shared = [namespace, "fault", profile["M"], profile["N"], profile["input_family"],
              profile["architecture"], profile["p"], trial, role]
    if role == "checksum":
        shared += [profile.get("g"), profile.get("code"), profile.get("L"), profile.get("layout")]
    return seed(shared)


def raw_identity(p):
    keys = ("architecture", "M", "N", "L", "p", "input_family")
    return {**{k: p[k] for k in keys}, **{k: p[k] for k in OPTIONAL_FIELDS if k in p},
            "g": None, "code": "NONE", "layout": "native_data_width_no_checks"}


def make_plan(config, stage, profiles):
    attempts = config["stages"][stage]["attempts_per_profile"]
    namespace = config["seed_contract"]["confirmation_namespace" if stage == "confirmation" else "discovery_namespace"] + "/" + stage
    jobs = []
    baselines = {}
    bundles = []
    for p in profiles:
        t = 2 if p["code"] == "DEC" else 3
        raw = raw_identity(p)
        raw_id = "raw-" + stable_hash(raw)[:16]
        baselines[raw_id] = raw
        jobs.append({"job_id": "protected-" + stable_hash(p)[:16], "profile": p,
                     "t": t, "r": 2*t, "attempts": attempts,
                     "policies": config["policies"]["protected_trace_variants"],
                     "policy_labels": ["M1", "P0", "P1"],
                     "companion_raw_job": raw_id,
                     "L_unit": config["architectures"][p["architecture"]]["L_unit"]})
        bundles.append({"priority": len(bundles)+1, "protected_job": jobs[-1]["job_id"],
                        "companion_raw_job": raw_id,
                        "execution_rule": "Complete this protected profile and its M0 companion before adding lower-priority profiles; reuse a completed deduplicated M0."})
    for jid, p in sorted(baselines.items()):
        jobs.append({"job_id": jid, "profile": p, "t": 0, "r": 0, "attempts": attempts,
                     "policies": ["raw_no_checks_companion"],
                     "policy_labels": ["M0"],
                     "L_unit": config["architectures"][p["architecture"]]["L_unit"]})
    for job in jobs:
        p = job["profile"]
        family = p["input_family"]
        missing = family == "actual_model_capture" and not config["search_space"]["fixture_paths"].get(family)
        job["readiness"] = "UNAVAILABLE_FIXTURE_PATH" if missing else "REQUIRES_VALIDATED_VSC_BACKEND"
        job["seed_namespace"] = namespace
        job["trial_zero_seed_examples"] = {"W": fixture_seed(namespace, p, 0, "W"),
                                            "x": fixture_seed(namespace, p, 0, "x"),
                                            "data_fault": fault_seed(namespace, p, 0, "data"),
                                            "checksum_fault": fault_seed(namespace, p, 0, "checksum")}
    return {"schema_version": 1, "experiment_id": config["experiment_id"], "stage": stage,
            "status": "METADATA_ONLY_NOT_EXECUTED", "config_sha256": stable_hash(config),
            "frozen_profile_list_sha256": stable_hash(profiles),
            "protected_profile_count": len(profiles), "raw_baseline_profile_count": len(baselines),
            "physical_attempt_budget": len(jobs)*attempts,
            "policy_output_record_budget": sum(j["attempts"]*len(j["policies"]) for j in jobs),
            "stage_wall_seconds_cap": config["stages"][stage]["wall_seconds_cap"],
            "campaign_resource_caps": config["resources"],
            "execution_bundles": bundles,
            "execution_notice": "This file is not an executor. VSC must implement and validate the requested backend; do not replace missing arithmetic with an output-level fault proxy.",
            "jobs": jobs}


def selftest(config):
    pilot = make_plan(config, "pilot", load_profiles(config, "pilot", None))
    assert pilot["protected_profile_count"] == 96
    assert pilot["raw_baseline_profile_count"] == 16
    assert pilot["physical_attempt_budget"] == 3584
    assert pilot["policy_output_record_budget"] == 9728
    safety = make_plan(config, "safety", load_profiles(config, "safety", None))
    assert safety["protected_profile_count"] == 1296
    assert safety["raw_baseline_profile_count"] == 108
    p = pilot["jobs"][0]["profile"]
    changed = {**p, "code": "TEC" if p["code"] == "DEC" else "DEC", "g": 4}
    assert fixture_seed("n", p, 2, "W") == fixture_seed("n", changed, 2, "W")
    assert fixture_seed("n", p, 2, "W") != fixture_seed("n", p, 2, "x")
    assert fixture_seed("discovery", p, 2, "W") != fixture_seed("heldout", p, 2, "W")
    assert fault_seed("n", p, 2, "data") == fault_seed("n", changed, 2, "data")
    fixed = validate_profile({**p, "sampling_mode": "fixed_fixture_faults", "fixed_fixture_seed": 20261030}, config)
    assert fixture_seed("n", fixed, 2, "W") == fixture_seed("n", fixed, 3, "W")
    assert fault_seed("n", fixed, 2, "data") != fault_seed("n", fixed, 3, "data")
    assert raw_identity(fixed)["fixed_fixture_seed"] == 20261030
    assert stable_hash(make_plan(config, "pilot", load_profiles(config, "pilot", None))) == stable_hash(pilot)
    try:
        validate_profile({**p, "L": p["N"]+1}, config)
        raise AssertionError("invalid L was accepted")
    except ValueError:
        pass
    return {"status": "PASS", "checks": ["bounded pilot/safety counts", "baseline deduplication", "reproducible hashes", "input pairing", "independent W/x seeds", "heldout separation", "semantic data fault seed pairing", "fixed fixture with independently varied faults", "fixed fixture raw companion identity", "invalid L rejection"],
            "pilot_physical_attempts": pilot["physical_attempt_budget"],
            "safety_physical_attempts": safety["physical_attempt_budget"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=HERE/"config.json")
    parser.add_argument("--stage", choices=("safety", "pilot", "refinement", "confirmation"), default="pilot")
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--out", type=Path, help="write full plan to a NEW file; never executes jobs")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    if args.validate:
        print(json.dumps(selftest(config), indent=2))
        return
    plan = make_plan(config, args.stage, load_profiles(config, args.stage, args.selection))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(plan, f, indent=2)
            f.write("\n")
    summary = {k: v for k, v in plan.items() if k not in ("jobs", "execution_bundles", "campaign_resource_caps")}
    summary["plan_sha256"] = stable_hash(plan)
    summary["output_path"] = str(args.out.resolve()) if args.out else None
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
