"""Small, exact scheduling benchmark for a shared quantum-device lab."""
import argparse
import json
from itertools import product
from pathlib import Path


def validate(data):
    slots, jobs, resources = data["slots"], data["jobs"], data["resources"]
    if not isinstance(slots, list) or not slots or len(set(slots)) != len(slots):
        raise ValueError("slots must be a nonempty list of unique labels")
    if not isinstance(jobs, list) or not jobs or len({j["id"] for j in jobs}) != len(jobs):
        raise ValueError("jobs must be nonempty with unique IDs")
    if not resources or any(not set(blocked) <= set(slots) for blocked in resources.values()):
        raise ValueError("resources must use known blocked slots")
    for j in jobs:
        if (not isinstance(j["duration"], int) or isinstance(j["duration"], bool)
                or j["duration"] <= 0 or not isinstance(j["value"], (int, float))
                or j["value"] < 0 or j["deadline"] not in slots
                or j["resource"] not in resources):
            raise ValueError(f"Invalid job: {j['id']}")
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
