# QubitFab Planner

An exact, reproducible scheduler for small quantum-device laboratories. Assign jobs to discrete slots with resource outages, deadlines, durations and values. One resource runs at most one job per slot. The objective is the total value of completed jobs.

```bash
python3 planner.py example.json
python3 -m unittest discover -s tests
```

The sample is synthetic and makes no claim about any real facility. The exact enumerator is deliberately capped at 12 jobs. Next milestone: add a mixed-integer and QUBO encoding, compare feasible solutions with this exact oracle on small cases, then benchmark larger instances with honest wall-clock timings. An infeasible QUBO bitstring must never be treated as a valid schedule.

Collaboration: Athulya can own user stories, scheduling policy, documentation and a dashboard; Athul can check resource constraints and optimization formulations. Contributors should be credited for actual work, not for a proposed role.

License: MIT (see LICENSE).
