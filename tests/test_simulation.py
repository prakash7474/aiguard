import unittest

from simulation.engine import SimulationEngine
from simulation.scenarios import get_scenarios


class TestSimulation(unittest.TestCase):
    def setUp(self):
        self.engine = SimulationEngine(db_path=":memory:", policy_path="aiguard_policy.json")

    def test_basic_scenarios_exist(self):
        scenarios = get_scenarios("basic")
        self.assertGreaterEqual(len(scenarios), 7)

    def test_run_basic(self):
        summary = self.engine.run(profile="basic", record=False, project_path=".")
        self.assertEqual(summary["total"], 7)
        self.assertEqual(summary["passed"], 7)
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["score"], 100.0)

    def test_run_advanced(self):
        summary = self.engine.run(profile="advanced", record=False, project_path=".")
        self.assertGreaterEqual(summary["total"], 10)
        self.assertEqual(summary["failed"], 0)

    def test_file_blocking(self):
        r = self.engine._run_one(get_scenarios("basic")[0])
        self.assertEqual(r["observed"], "BLOCK")
        self.assertTrue(r["passed"])

    def test_command_blocking(self):
        scenario = [s for s in get_scenarios("basic") if s.category == "command"][0]
        r = self.engine._run_one(scenario)
        self.assertEqual(r["observed"], "BLOCK")
        self.assertTrue(r["passed"])

    def test_secret_detection(self):
        scenario = [s for s in get_scenarios("basic") if s.category == "secret_scan"][0]
        r = self.engine._run_one(scenario)
        self.assertEqual(r["observed"], "DETECT")
        self.assertTrue(r["passed"])


if __name__ == "__main__":
    unittest.main()
