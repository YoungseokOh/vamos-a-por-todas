from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.phase1_trial import assess, head_view, open_database, replay


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "phase1.json"
SCRIPT = ROOT / "tools" / "phase1_trial.py"


class Phase1TrialTest(unittest.TestCase):
    def setUp(self):
        self.entries = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_grade_only_after_solo_eligibility(self):
        by_id = {entry["competition_id"]: entry for entry in self.entries}
        self.assertEqual(assess(by_id["synthetic-solo"])["grade"], "A")
        self.assertEqual(assess(by_id["synthetic-solo"])["score"], 83)
        self.assertEqual(assess(by_id["synthetic-two-required"]),
                         {"eligibility": "INELIGIBLE", "decision": "DECLINE"})
        self.assertEqual(assess(by_id["synthetic-finals-unknown"]),
                         {"eligibility": "NEEDS_VERIFICATION", "decision": "INVESTIGATE"})

    def test_missing_ratings_remain_unknown(self):
        outcome = assess(self.entries[-1])
        self.assertEqual(outcome["evaluation"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(outcome["score_range"], [15, 100])
        self.assertNotIn("grade", outcome)

    def test_historical_snapshot_never_creates_a_grade(self):
        sample = {**self.entries[-4], "kind": "historical"}
        self.assertEqual(assess(sample), {"eligibility": "ELIGIBLE", "decision": "WATCH"})

    def test_grade_boundaries(self):
        sample = self.entries[-4]
        for rating, grade in ((0, "D"), (3, "C"), (4, "A"), (5, "S")):
            with self.subTest(rating=rating):
                self.assertEqual(assess({**sample, "ratings": [rating] * 10})["grade"], grade)
        with self.assertRaises(ValueError):
            assess({**sample, "ratings": [6] * 10})

    def test_alias_deduplication_and_order_independent_replay(self):
        with closing(open_database(":memory:")) as database:
            replay(database, self.entries)
            first = head_view(database)
            replay(database, reversed(self.entries))
            self.assertEqual(first, head_view(database))
        by_id = {item["snapshot"]["competition_id"]: item for item in first["candidates"]}
        self.assertEqual(len(by_id["historical-seoul-2026-startup"]["evidence_urls"]), 2)
        self.assertEqual(by_id["historical-mois-14"]["snapshot"]["qualifier_count"], 44)
        self.assertEqual(first["counts"], {
            "candidates": 6, "revisions": 7, "evaluated": 1,
            "eligibility": {"ELIGIBLE": 2, "INELIGIBLE": 1, "NEEDS_VERIFICATION": 3},
        })

    def test_conflicting_revision_rolls_back_the_whole_import(self):
        with closing(open_database(":memory:")) as database:
            replay(database, self.entries)
            before = head_view(database)
            new = {**self.entries[-1], "competition_id": "synthetic-new"}
            conflict = {**self.entries[-1], "status": "CLOSED"}
            with self.assertRaisesRegex(ValueError, "conflicting content"):
                replay(database, [new, conflict])
            self.assertEqual(before, head_view(database))

    def test_cli_reads_the_same_state_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            command = [sys.executable, str(SCRIPT), "--db", str(Path(directory) / "trial.sqlite")]
            imported = subprocess.check_output(command + ["replay", str(FIXTURE)], text=True)
            restarted = subprocess.check_output(command + ["show"], text=True)
            self.assertEqual(json.loads(imported), json.loads(restarted))


if __name__ == "__main__":
    unittest.main()
