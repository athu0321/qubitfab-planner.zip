import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from milp import solve_milp
from planner import solve


class MilpTests(unittest.TestCase):
    def test_exact_agreement(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        self.assertEqual(solve_milp(data)["objective"], solve(data)["objective"])


if __name__ == "__main__":
    unittest.main()
