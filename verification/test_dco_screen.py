#!/usr/bin/env python3
"""Unit tests for the sim/dco screen gate (sim/dco/summarize.py) over the
committed `klt sim` reports it reads (stdlib only).

Run from the repo root:
    python3 -m unittest discover -s verification -p 'test_dco_screen.py'
or directly: python3 verification/test_dco_screen.py

The screen's claim ("every requested unit is a usable settled result from one
worker build") is only as good as the gate that produces it, so each way a
unit could be silently counted -- missing, errored, non-oscillating, read
back at the wrong rail or code, duplicated, or run on a different tool or
PDK build -- is driven through the real script on a mutated copy of the
committed reports and must fail the run with a message naming it.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DCO = REPO / "sim" / "dco"
REPORTS = [DCO / "records.json"] + sorted((DCO / "records-rest").glob("*.json"))
CODES = {(0, 0), (0, 63), (63, 0), (63, 63), (32, 31), (32, 32), (32, 63), (33, 0)}
POINTS = {(p, v, t) for p in ("tt", "ss", "ff", "sf", "fs") for v in (1.62, 1.8)
          for t in (-40.0, 25.0, 125.0)}
LOST = "lost_shard"
XING = "clk_rise_xings"


def load_reports():
    return [json.loads(path.read_text()) for path in REPORTS]


def run_gate(docs):
    """Write `docs` as report files and run summarize.py over them by path."""
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, doc in enumerate(docs):
            path = Path(tmp) / f"report-{i}.json"
            path.write_text(json.dumps(doc))
            paths.append(path)
        result = subprocess.run([sys.executable, str(DCO / "summarize.py"), *map(str, paths)],
                                capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def first_job(doc):
    remote = doc["environment"]["remote"]
    return next(job for job in (remote.get("fleet") or [remote]) if job)


def a_passing_corner(docs):
    for doc in docs:
        for corner in doc["corners"]:
            if corner["status"] == "pass":
                return doc, corner
    raise AssertionError("no passing corner")


class CommittedReports(unittest.TestCase):
    """The committed evidence, checked at the smoke fixture's report level."""

    def setUp(self):
        self.docs = load_reports()

    def test_same_klt_report_schema_as_the_smoke_fixture(self):
        smoke = json.loads((REPO / "sim/pdk-smoke/records.json").read_text())
        for doc in self.docs:
            self.assertEqual(doc["schema_version"], smoke["schema_version"])
            for key in ("corners", "environment", "provenance", "passed", "failed",
                        "errored", "measurements", "coverage", "metrics", "netlist"):
                self.assertIn(key, doc)
            self.assertEqual(doc["corner_count"], len(doc["corners"]))
            self.assertEqual(doc["provenance"]["pdk"]["version"],
                             smoke["provenance"]["pdk"]["version"])
            for corner in doc["corners"]:
                for key in ("corner_id", "status", "process", "supply_v", "temperature_c",
                            "params", "measurements", "diagnostics"):
                    self.assertIn(key, corner, corner["corner_id"])

    def test_units_are_the_30_permitted_points_at_the_eight_code_pairs(self):
        units = set()
        for doc in self.docs:
            for corner in doc["corners"]:
                self.assertNotIn(1.98, (corner["supply_v"]["vdd"], round(corner["supply_v"]["vdd"], 2)),
                                 corner["corner_id"])
                units.add((corner["process"], round(corner["supply_v"]["vdd"], 3),
                           round(corner["temperature_c"], 1),
                           (corner["params"]["cc"], corner["params"]["fc"])))
        self.assertEqual({u[:3] for u in units}, POINTS)
        self.assertEqual(len(units), len(POINTS) * len(CODES))
        self.assertEqual({u[3] for u in units}, CODES)

    def test_every_requested_unit_has_a_passing_entry_and_the_lost_shards_are_kept(self):
        passing = set()
        lost = 0
        for doc in self.docs:
            for corner in doc["corners"]:
                key = (corner["process"], round(corner["supply_v"]["vdd"], 3),
                       round(corner["temperature_c"], 1), corner["params"]["cc"], corner["params"]["fc"])
                if corner["status"] == "pass":
                    passing.add(key)
                else:
                    self.assertEqual(corner["status"], "error", corner["corner_id"])
                    self.assertIn(LOST, [d["code"] for d in corner["diagnostics"]], corner["corner_id"])
                    lost += 1
        self.assertEqual(len(passing), len(POINTS) * len(CODES))
        self.assertEqual(lost, 104)

    def test_passing_units_oscillate_in_the_settled_window_at_the_requested_rail(self):
        for doc in self.docs:
            for corner in doc["corners"]:
                if corner["status"] != "pass":
                    continue
                vdd = corner["supply_v"]["vdd"]
                values = {m["name"]: m["value"] for m in corner["measurements"]}
                self.assertAlmostEqual(values["vdd_mean"], vdd, places=6, msg=corner["corner_id"])
                self.assertAlmostEqual(values["en_max"], vdd, places=6, msg=corner["corner_id"])
                self.assertEqual(values["cc_pins"], corner["params"]["cc"], corner["corner_id"])
                self.assertEqual(values["fc_pins"], corner["params"]["fc"], corner["corner_id"])
                xing = next(m for m in corner["measurements"] if m["name"] == XING)
                times = xing["crossings"]["times"]
                self.assertGreaterEqual(len(times), 10, corner["corner_id"])
                self.assertGreater(times[0], 10e-9, corner["corner_id"])
                self.assertLessEqual(times[-1], 60e-9, corner["corner_id"])
                self.assertAlmostEqual(xing["crossings"]["level"], vdd / 2, msg=corner["corner_id"])
                periods = [b - a for a, b in zip(times, times[1:])]
                self.assertAlmostEqual(xing["crossings"]["reductions"]["period"]["mean"],
                                       sum(periods) / len(periods), places=25, msg=corner["corner_id"])

    def test_every_job_ran_on_one_pinned_build(self):
        builds, stamps, shas = set(), set(), set()
        for doc in self.docs:
            remote = doc["environment"]["remote"]
            for job in (remote.get("fleet") or [remote]):
                if job is None:
                    continue
                self.assertEqual((job["state"], str(job["exit_code"])), ("done", "0"), job["job_id"])
                worker = job["worker_environment"]
                builds.add((worker["simulator"]["binary_sha256"], job["ami_id"]))
                stamps.add(worker["pdk"]["stamp_text"])
                shas.add(job["runner_models_lib_sha256"])
        self.assertEqual(len(builds), 1)
        self.assertEqual(stamps, {"open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7"})
        self.assertEqual(len(shas), 1)

    def test_readme_results_block_is_the_current_summary(self):
        text = (DCO / "README.md").read_text()
        begin, end = "<!-- summarize:begin -->\n", "\n<!-- summarize:end -->"
        block = text[text.index(begin) + len(begin):text.index(end)]
        code, out = run_gate(self.docs)
        self.assertEqual(code, 0, out)
        self.assertEqual(block, "\n".join("#" + l if l.startswith("## ") else l
                                          for l in out.rstrip("\n").split("\n")))


class Gate(unittest.TestCase):
    """The gate must fail, and say why, on every way a unit could slip through."""

    def test_committed_reports_pass(self):
        code, out = run_gate(load_reports())
        self.assertEqual(code, 0, out)
        self.assertIn("usable: 240; missing: 0; excluded: 0", out)
        self.assertIn("Verdict: every requested unit is a usable settled result.", out)
        self.assertNotIn("**FAIL**", out)

    def test_missing_unit_fails(self):
        docs = load_reports()
        docs[0]["corners"] = [c for c in docs[0]["corners"] if c["corner_id"] != "tt/1.620V/-40C/params:cc=0,fc=0"]
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("usable: 239; missing: 1", out)
        self.assertIn("Missing by PVT point: tt/1.62 V/-40 °C 1 codes", out)

    def test_errored_unit_that_ran_is_excluded_not_skipped(self):
        docs = load_reports()
        _, corner = a_passing_corner(docs)
        corner["status"] = "error"
        corner["diagnostics"] = [{"severity": "error", "code": "engine_exit", "message": "ngspice exit 1"}]
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn(f"**Excluded unit** `{corner['corner_id']}`: status=error [engine_exit]", out)
        self.assertIn("usable: 239; missing: 1; excluded: 1", out)

    def test_non_oscillating_pass_is_excluded(self):
        docs = load_reports()
        _, corner = a_passing_corner(docs)
        xing = next(m for m in corner["measurements"] if m["name"] == XING)
        xing["crossings"]["reductions"]["period"]["mean"] = None
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn(f"**Excluded unit** `{corner['corner_id']}`: no settled period", out)

    def test_wrong_rail_or_enable_readback_is_excluded(self):
        for name in ("vdd_mean", "en_max"):
            with self.subTest(measurement=name):
                docs = load_reports()
                _, corner = a_passing_corner(docs)
                next(m for m in corner["measurements"] if m["name"] == name)["value"] = 1.8
                if corner["supply_v"]["vdd"] == 1.8:
                    next(m for m in corner["measurements"] if m["name"] == name)["value"] = 1.62
                code, out = run_gate(docs)
                self.assertEqual(code, 1)
                self.assertIn(f"**Excluded unit** `{corner['corner_id']}`: {name}=", out)

    def test_wrong_code_readback_is_excluded(self):
        for name, param in (("cc_pins", "cc"), ("fc_pins", "fc")):
            with self.subTest(measurement=name):
                docs = load_reports()
                _, corner = a_passing_corner(docs)
                next(m for m in corner["measurements"] if m["name"] == name)["value"] = float(corner["params"][param] ^ 1)
                code, out = run_gate(docs)
                self.assertEqual(code, 1)
                self.assertIn(f"**Excluded unit** `{corner['corner_id']}`: {name}=", out)

    def test_wrong_crossing_threshold_is_excluded(self):
        docs = load_reports()
        _, corner = a_passing_corner(docs)
        xing = next(m for m in corner["measurements"] if m["name"] == XING)
        xing["crossings"]["level"] = 0.9 if corner["supply_v"]["vdd"] == 1.62 else 0.81
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn(f"**Excluded unit** `{corner['corner_id']}`: crossing level", out)

    def test_duplicate_usable_unit_fails(self):
        docs = load_reports()
        _, corner = a_passing_corner(docs)
        docs[0]["corners"].append(json.loads(json.dumps(corner)))
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn(f"**Duplicate unit** `{corner['corner_id']}`", out)

    def test_lost_shard_placeholder_is_neither_a_result_nor_a_duplicate(self):
        # The set's passing report for a point can sort before the request
        # that lost that shard; the placeholder must not be flagged then.
        docs = load_reports()
        fs_set = next(d for d in docs if d["corners"][0]["process"] == "fs" and len(d["corners"]) == 48)
        fs_point = next(d for d in docs if d["corner_count"] == 8
                        and all(c["corner_id"].startswith("fs/1.800V/-40C/") for c in d["corners"]))
        self.assertIn(LOST, [d["code"] for c in fs_set["corners"] if c["status"] != "pass" for d in c["diagnostics"]])
        code, out = run_gate([fs_point, fs_set])
        self.assertNotIn("Duplicate unit", out)
        self.assertIn("usable: 48; missing: 192", out)
        self.assertEqual(code, 1)

    def test_a_point_lost_in_every_report_is_missing_not_usable(self):
        docs = [d for d in load_reports()
                if not all(c["corner_id"].startswith("ss/1.620V/25C/") for c in d["corners"])]
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("Missing by PVT point: ss/1.62 V/25 °C 8 codes", out)
        self.assertIn("usable: 232", out)

    def test_a_second_worker_simulator_build_fails_the_combining_gate(self):
        docs = load_reports()
        job = first_job(docs[-1])
        job["worker_environment"]["simulator"]["binary_sha256"] = "0" * 64
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("one ngspice build: **FAIL**", out)
        self.assertIn("Distinct worker ngspice builds (binary hash, creation date): 2", out)
        self.assertNotIn("Verdict: every requested unit", out)

    def test_a_second_worker_ami_fails_the_combining_gate(self):
        docs = load_reports()
        first_job(docs[-1])["ami_id"] = "ami-00000000000000000"
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("one AMI: **FAIL**", out)

    def test_an_unpinned_worker_pdk_stamp_fails_the_combining_gate(self):
        docs = load_reports()
        first_job(docs[-1])["worker_environment"]["pdk"]["stamp_text"] = "open_pdks c6d73a35"
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("pinned PDK stamp: **FAIL**", out)

    def test_a_second_model_library_fails_the_combining_gate(self):
        docs = load_reports()
        first_job(docs[-1])["runner_models_lib_sha256"] = "f" * 64
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("one model library: **FAIL**", out)

    def test_a_job_that_did_not_finish_fails_the_combining_gate(self):
        docs = load_reports()
        first_job(docs[-1])["state"] = "running"
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("jobs done: **FAIL**", out)

    def test_a_runner_client_version_mismatch_fails_the_combining_gate(self):
        docs = load_reports()
        first_job(docs[-1])["runner_compatibility"] = "mismatch"
        code, out = run_gate(docs)
        self.assertEqual(code, 1)
        self.assertIn("runner match: **FAIL**", out)


if __name__ == "__main__":
    unittest.main()
