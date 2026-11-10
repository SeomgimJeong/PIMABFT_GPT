#!/usr/bin/env python3
"""Standalone local validation and conditional-Monte-Carlo runner for SEC59."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from model import (DATA_LANES, CHECK_LIMBS, PHYSICAL_LANES, Prepared,
                   binomial_weights, evaluate, sample_bit_sites, sample_storage_sites)


HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE / "config.json"


def load_config():
    with DEFAULT_CONFIG.open() as stream:
        config = json.load(stream)
    physical = config["architecture"]
    assert physical["data_lanes"] == DATA_LANES
    assert physical["physical_lanes"] == PHYSICAL_LANES
    assert tuple(physical["check_limb_lanes"]) == CHECK_LIMBS
    assert physical["MAC_products_per_update"] == 8
    assert physical["MAC_accumulator_bits"] == 32
    return config


def make_seed(*parts):
    key = "|".join(map(str, parts))
    return int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:16], "little")


def sha_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_hashes():
    return {name: sha_file(HERE / name) for name in
            ("run.py", "model.py", "config.json", "requirements.txt")}


def generate_smoke(seed=20261110):
    rng = np.random.default_rng(seed)
    W = rng.integers(-128, 128, (118, 128), dtype=np.int8)
    x = rng.integers(-128, 128, 128, dtype=np.int8)
    x[0] = 1
    return Prepared(W, x)


def check_smoke():
    config = load_config()
    prepared = generate_smoke()
    Ls = (64, 128)
    prepared.check_all_segments(Ls)
    # Forcing a W-storage fault and a CHECK-limb ACC fault exercises both models.
    storage_site = ((0 * prepared.N + 0) * 8) + 0
    check_site = ((59 * prepared.U + 0) * 32) + 7
    forced = [evaluate(prepared, L, (storage_site,), (check_site,)) for L in Ls]
    for row in forced:
        assert row["total_checkpoints"] == prepared.G * prepared.N // row["L"]
        assert row["storage_bit_faults"] == 1 and row["compute_bit_faults"] == 1
        assert row["CE"] + row["DUE"] + row["SDC"] + row["clean"] == row["total_checkpoints"]
    return dict(status="PASS", input="synthetic_INT8_validation_only",
                physical_mapping="59_DATA+2_C0_limbs+3_C1_limbs",
                storage_model="pre_MAC_DATA_W_bit_flip",
                compute_model="post_B8_ACC32_bit_flip", forced=forced,
                config_schema=config["schema"])


def real_input(data_root, module, sample_index):
    directory = Path(data_root).resolve() / "modules" / module
    paths = {name: directory / filename for name, filename in (
        ("W", "W_int8.npy"), ("X", "X_int8.npy"), ("Y", "Y_ref_int64.npy"))}
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(str(path))
    W = np.load(str(paths["W"]), mmap_mode="r")
    X = np.load(str(paths["X"]), mmap_mode="r")
    Y = np.load(str(paths["Y"]), mmap_mode="r")
    if not 0 <= sample_index < len(X):
        raise ValueError("sample-index outside captured X")
    prepared = Prepared(W, np.asarray(X[sample_index], dtype=np.int8))
    if not np.array_equal(prepared.gold, np.asarray(Y[sample_index], dtype=np.int64)):
        raise ValueError("W/X do not reproduce the captured Y_ref_int64")
    metadata = dict(module=module, sample_index=sample_index, W_shape=list(W.shape),
                    X_shape=list(X.shape), Y_shape=list(Y.shape),
                    file_sha256={key: sha_file(path) for key, path in paths.items()})
    return prepared, metadata


def experiment(prepared, Ls, probabilities, trials_per_F, storage_probability,
               seed, output_directory, input_metadata, tail_limit):
    """Reweight conditional-F simulations to the requested computation BER.

    The same sampled F-site ensemble is shared among p values and all L.
    W storage faults are independently drawn in each ensemble member before MAC.
    """
    prepared.check_all_segments(Ls)
    if trials_per_F < 1:
        raise ValueError("trials-per-F must be positive")
    if not 0 <= storage_probability < 1:
        raise ValueError("bad storage BER")
    if any(not (0 <= value < 1) for value in probabilities):
        raise ValueError("bad computation BER")
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=False)
    distributions = {}
    for p in probabilities:
        weights, tail = binomial_weights(prepared.compute_bit_sites, p, tail_limit)
        distributions[p] = dict(weights=weights, tail=tail)
    max_F = max(len(item["weights"]) - 1 for item in distributions.values())
    metrics = ("CE", "DUE", "SDC", "detector_alarm",
               "CE_any_vector", "DUE_any_vector", "SDC_any_vector",
               "logical_miscorrection", "raw_data_corrupted_checkpoints",
               "raw_check_corrupted_checkpoints", "padded_only_wrong_accepted_checkpoints")
    strata = {L: {} for L in Ls}
    trial_path = output_directory / "trials.jsonl.gz"
    try:
        with gzip.open(str(trial_path), "wt", encoding="utf-8") as raw_output:
            for F in range(max_F + 1):
                aggregates = {L: {name: 0.0 for name in metrics} for L in Ls}
                for rep in range(trials_per_F):
                    key = make_seed("KJH_SEC59_v1", seed, F, rep)
                    rng = np.random.default_rng(key)
                    storage_sites = sample_storage_sites(rng, prepared, storage_probability)
                    compute_sites = sample_bit_sites(rng, prepared.compute_bit_sites, F)
                    for L in Ls:
                        row = evaluate(prepared, L, storage_sites, compute_sites)
                        for name in metrics:
                            aggregates[L][name] += float(row[name])
                        row.update(F=F, replicate=rep, seed=str(key),
                                   source="conditional_F", storage_sites=storage_sites,
                                   compute_sites=compute_sites)
                        raw_output.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
                for L in Ls:
                    strata[L][F] = {name: aggregates[L][name] / trials_per_F for name in metrics}
                print("completed conditional F={} / {} ({} trials x {} L values)".format(
                    F, max_F, trials_per_F, len(Ls)), flush=True)
        rows = []
        for L in Ls:
            for p in probabilities:
                distribution = distributions[p]
                row = dict(L=L, computation_p=p, storage_p=storage_probability,
                           group_size=DATA_LANES, physical_lanes=PHYSICAL_LANES,
                           logical_checksum_count=2, checksum_physical_lanes=5,
                           normal_checkpoints=prepared.G * prepared.N // L,
                           compute_bit_sites=prepared.compute_bit_sites,
                           storage_bit_sites=prepared.storage_bit_sites,
                           trials_per_F=trials_per_F,
                           sampled_F_max=max_F, omitted_probability_mass=distribution["tail"])
                for name in metrics:
                    row["expected_" + name] = sum(
                        weight * strata[L][F][name]
                        for F, weight in enumerate(distribution["weights"]))
                rows.append(row)
        summary_path = output_directory / "summary.csv"
        with summary_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        receipt = dict(status="DONE", kind="functional_MODEL_only",
                       note="CE/DUE/SDC outcome rates are estimates from conditional Monte Carlo, "
                            "not physical hardware measurements or native latency",
                       valid_Ls=list(Ls), computation_probabilities=list(probabilities),
                       storage_probability=storage_probability, trials_per_F=trials_per_F,
                       max_conditional_F=max_F, seed=seed, input=input_metadata,
                       source_sha256=source_hashes(), trials_sha256=sha_file(trial_path),
                       summary_sha256=sha_file(summary_path))
        with (output_directory / "receipt.json").open("w", encoding="utf-8") as stream:
            json.dump(receipt, stream, indent=2, sort_keys=True)
            stream.write("\n")
        return receipt
    except Exception as error:
        with (output_directory / "failure.json").open("w", encoding="utf-8") as stream:
            json.dump(dict(status="FAILED_OR_PARTIAL", error=str(error)), stream, indent=2)
            stream.write("\n")
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="synthetic no-fault and forced-fault smoke test")
    run = sub.add_parser("experiment", help="conditional-F real OPT reliability experiment")
    run.add_argument("--data", required=True, help="absolute OPT decode capture directory")
    run.add_argument("--module", required=True, help="e.g., layer0_q_proj")
    run.add_argument("--sample-index", type=int, default=0)
    run.add_argument("--output", required=True, help="must be a new directory")
    run.add_argument("--trials-per-F", type=int, default=128)
    run.add_argument("--seed", type=int, default=20261110)
    run.add_argument("--Ls", default=None, help="comma-separated L choices")
    args = parser.parse_args()
    config = load_config()
    if args.command == "validate":
        print(json.dumps(check_smoke(), indent=2, sort_keys=True))
        return
    prepared, metadata = real_input(args.data, args.module, args.sample_index)
    Ls = [int(part) for part in args.Ls.split(",")] if args.Ls else config["checkpoint"]["Ls"]
    experiment(prepared, Ls, config["faults"]["computation"]["probabilities"],
               args.trials_per_F, config["faults"]["storage"]["p_per_stored_W_bit"],
               args.seed, args.output, metadata, config["reporting"]["probability_tail_limit"])
    print("saved experiment results to", args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("ERROR:", error, file=sys.stderr)
        raise
