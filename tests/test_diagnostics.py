"""Check the logging boundary without publishing local traces."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestDiagnostics(unittest.TestCase):
    def invoke(self, command, *args):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / command), *args],
                                    env=dict(os.environ, ARYABHATIYA_LOG_DIR=directory),
                                    capture_output=True, text=True)
            records = [json.loads(row) for f in sorted(Path(directory).glob("*.jsonl"))
                       for row in f.read_text().splitlines()]
        self.assertEqual(records[0]["stage"], "start")
        self.assertEqual(len({r["run"] for r in records}), 1)
        self.assertEqual(records[-1]["stage"], "error" if result.returncode else "complete")
        return result, {r["stage"]:r["data"] for r in records}

    def test_default_trace_is_separate(self):
        result, rows = self.invoke("aryabhatiya.py", "--days", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        obj = json.loads(result.stdout)
        self.assertNotIn("trace_deg", obj["bodies"]["Moon"])
        self.assertEqual(rows["profile"]["planetary_nodes"], "fixed")
        self.assertIn("trace_deg", rows["corrections"]["snapshot"]["bodies"]["Moon"])
        self.assertEqual(obj["tithi"], rows["corrections"]["snapshot"]["tithi"])

    def test_failures(self):
        for args in [["--days","nan"],["--days","0","--eclipses"]]:
            result, rows = self.invoke("aryabhatiya.py", *args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("reason", rows["invalid_input"])

    def test_independent_audit(self):
        result, rows = self.invoke("epoch_audit.py")
        expected = json.loads((ROOT / "validation/epoch.json").read_text())
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertEqual(rows["calendar_and_residuals"], expected)

    def test_local_events(self):
        for option, key in [(["--solar-day"], "horizon"),(["--eclipses","--span","365"], "eclipses")]:
            res, rows = self.invoke("aryabhatiya.py","--days","0","--lat","22.5","--east","75.7166666667",*option)
            self.assertEqual(rows[key]["result"],json.loads(res.stdout))
