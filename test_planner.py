import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from planner import solve


class PlannerTests(unittest.TestCase):
    def test_outage_and_resource_conflict(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        result = solve(data)
        self.assertEqual(result["objective"], 28)
        self.assertEqual(result["unscheduled"], ["backup-scan"])
        self.assertNotIn("Mon-AM", next(x["slots"] for x in result["scheduled"] if x["job"] == "gate-deposition"))


if __name__ == "__main__":
    unittest.main()
