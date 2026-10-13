"""Canonical fixture generation; never used by runtime recovery decisions."""
from pathlib import Path
import hashlib
import json
import random

MASK64 = (1 << 64) - 1


class SplitMix64:
    def __init__(self, seed):
        self.state = seed & MASK64

    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return (z ^ (z >> 31)) & MASK64

    def int8(self):
        return (self.next() & 255) - 128


def mac_fixture(seed, family, k=32):
    rng = SplitMix64(seed ^ {"U": 1, "O": 2, "H": 3}[family])
    if family == "H":
        w = [[127] * k for _ in range(8)]
        x = [127] * k
    else:
        w = [[rng.int8() for _ in range(k)] for _ in range(8)]
        if family == "U":
            x = [rng.int8() for _ in range(k)]
        else:
            x = [0] * k
            value = 0
            while value == 0:
                value = rng.int8()
            x[seed % k] = value
    return {"seed": seed, "family": family, "rows": 8, "K": k, "W": w, "x": x}


def cell_fixture(seed, index, k=128):
    prefix = f"EXP-20261011-01|fixture|{seed}|{index}"
    rng = random.Random(int.from_bytes(hashlib.sha256(prefix.encode()).digest(), "big"))
    w = [[rng.randrange(-128, 128) for _ in range(k)] for _ in range(4)]
    x = [rng.randrange(-128, 128) for _ in range(k)]
    selection_rng = random.Random(int.from_bytes(hashlib.sha256((prefix + "|locations").encode()).digest(), "big"))
    locations = selection_rng.sample(range(4 * k * 8 + 2 * k * 16), 128)
    return {"seed": seed, "fixture_index": index, "rows": 4, "K": k,
            "W": w, "x": x, "locations": locations}


def write_fixture(directory, name, fixture):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (name + ".txt")
    lines = [f"{fixture['rows']} {fixture['K']}"]
    lines.extend(" ".join(map(str, row)) for row in fixture["W"])
    lines.append(" ".join(map(str, fixture["x"])))
    payload = ("\n".join(lines) + "\n").encode()
    path.write_bytes(payload)
    record = dict(fixture, fixture_path=str(path), fixture_sha256=hashlib.sha256(payload).hexdigest())
    if "locations" in fixture:
        selection = directory / (name + ".locations.txt")
        selected_bytes = (" ".join(map(str, fixture["locations"])) + "\n").encode()
        selection.write_bytes(selected_bytes)
        record.update(locations_path=str(selection), locations_sha256=hashlib.sha256(selected_bytes).hexdigest())
    (directory / (name + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    return record
