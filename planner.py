"""Small, exact scheduling benchmark for a shared quantum-device lab."""
import argparse
import json
from itertools import product
from pathlib import Path


def validate(data):
    slots = data["slots"]
    jobs = data["jobs"]
    assert isinstance(slots, list) and len(slots) == len(set(slots)) and slots
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)) and ids
    for j in jobs:
        assert j["value"] >= 0 and j["duration"] > 0
        assert j["deadline"] in slots and j["resource"] in data["resources"]
    return data


def candidates(data, job):
    slots = data["slots"]
    end = slots.index(job["deadline"])
    blocked = set(data["resources"][job["resource"]])
    return [tuple(range(s, s + job["duration"])) for s in range(end + 2 - job["duration"])
            if all(slots[k] not in blocked for k in range(s, s + job["duration"]))]


def feasible(data, assignment):
    occupied = set()
    for j, window in zip(data["jobs"], assignment):
        if window is None:
            continue
        for k in window:
            key = (j["resource"], k)
            if key in occupied:
                return False
            occupied.add(key)
    return True


def solve(data):
    data = validate(data)
    jobs = data["jobs"]
    if len(jobs) > 12:
        raise ValueError("Exact enumerator supports at most 12 jobs")
    options = [[None] + candidates(data, j) for j in jobs]
    best = None
    for assignment in product(*options):
        if not feasible(data, assignment):
            continue
        score = sum(j["value"] for j, w in zip(jobs, assignment) if w is not None)
        signature = tuple(-1 if w is None else w[0] for w in assignment)
        if best is None or (score, signature) > (best[0], best[1]):
            best = (score, signature, assignment)
    return {"objective": best[0], "scheduled": [
        {"job": j["id"], "resource": j["resource"],
         "slots": [data["slots"][k] for k in w]}
        for j, w in zip(jobs, best[2]) if w is not None],
        "unscheduled": [j["id"] for j, w in zip(jobs, best[2]) if w is None]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("instance", nargs="?", default=str(Path(__file__).with_name("example.json")))
    args = parser.parse_args()
    print(json.dumps(solve(json.loads(Path(args.instance).read_text())), indent=2))
