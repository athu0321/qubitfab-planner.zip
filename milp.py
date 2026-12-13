"""Scalable mixed-integer version of the discrete scheduler."""
import numpy as np
import argparse
import json
from pathlib import Path
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix
from planner import candidates, validate


def solve_milp(data, time_limit=30):
    validate(data)
    options = [(i, w) for i, job in enumerate(data["jobs"]) for w in candidates(data, job)]
    if not options:
        return {"objective": 0, "scheduled": [], "unscheduled": [j["id"] for j in data["jobs"]], "status": "optimal", "bound": 0}
    resources = sorted({(job["resource"], k) for job in data["jobs"] for k in range(len(data["slots"]))})
    rows = len(data["jobs"]) + len(resources)
    matrix = lil_matrix((rows, len(options)))
    row_of = {key: len(data["jobs"]) + i for i, key in enumerate(resources)}
    for col, (i, window) in enumerate(options):
        matrix[i, col] = 1
        for k in window:
            matrix[row_of[(data["jobs"][i]["resource"], k)], col] = 1
    values = np.array([data["jobs"][i]["value"] for i, _ in options], dtype=float)
    result = milp(-values, integrality=np.ones(len(options)), bounds=Bounds(0, 1),
                  constraints=LinearConstraint(matrix.tocsr(), 0, 1),
                  options={"time_limit": time_limit})
    if result.x is None:
        raise RuntimeError(f"Solver found no incumbent: {result.message}")
    selected = [(i, w) for (i, w), x in zip(options, result.x) if x > 0.5]
    chosen = {i for i, _ in selected}
    return {"objective": sum(data["jobs"][i]["value"] for i in chosen),
            "scheduled": [{"job": data["jobs"][i]["id"], "resource": data["jobs"][i]["resource"],
                           "slots": [data["slots"][k] for k in w]} for i, w in selected],
            "unscheduled": [j["id"] for i, j in enumerate(data["jobs"]) if i not in chosen],
            "status": "optimal" if result.success else "time_limit",
            "bound": None if result.mip_dual_bound is None else -result.mip_dual_bound}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Schedule fabrication jobs with a mixed-integer solver")
    parser.add_argument("instance", nargs="?", default=str(Path(__file__).with_name("example.json")))
    parser.add_argument("--time-limit", type=float, default=30)
    args = parser.parse_args()
    print(json.dumps(solve_milp(json.loads(Path(args.instance).read_text()), args.time_limit), indent=2))
