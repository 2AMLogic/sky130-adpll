#!/usr/bin/env python3
"""Self-test of run_tests.py's own CLI gating (stdlib only; no simulator).

The --record/--suite-all guard in run_tests.main() is positional: it must sit
after the --sources early return (so the documented gate-level invocation
still reaches run_one) and before the registry loop (so five suites are not
collapsed into one record). Nothing else exercises either property, so this
module pins the argv shapes that matter, with run_one stubbed -- among them
the shape run-gate-level.sh uses (#227): --sources with a named --suite, which
must take toplevel/test module/test dir/tests from the suite's registry entry
and leave the ordered sources as given.

The GateRecordSources cases pin dut.sources portability (#143): sources under
the caller's PDK_ROOT are recorded as '$PDK_ROOT/...' tokens identically at
two checkout depths, the simulator still receives the real paths, and every
other source keeps its existing representation. The WrapperPdkRoot cases run
run-gate-level.sh itself over stubbed tooling (a PATH stub covers iverilog,
which CI has not installed when this self-test runs) and check the runner
process receives the root the wrapper built its source list from.

The PdkPinFile and OpenroadDockerPin cases cover the one home of the open_pdks
revision, scripts/pdk-pin.sh (#231): sourced, it yields a 40-hex commit or
refuses; and scripts/openroad-docker.sh, run through both of its entry points
(directly, and as the .venv/bin/openroad symlink scripts/setup-env.sh installs)
from a working directory outside the checkout, mounts only that revision.
Docker is a PATH stub that logs its arguments; no container is launched.

The GateRecordGrading cases pin where run_one's verdict comes from (#163):
the record checker's content checks, the same ones the standalone checker
runs over the file on disk, so a record the checker rejects is failed by the
runner that wrote it -- through both entry points, for each case of the
finding.

Run from the repo root:
    python3 verification/selftest_run_tests.py
or via npm: npm run check:selftest

The filename is deliberately outside the test*.py glob: unittest discover
over this directory would try to import the cocotb DUT modules, which need a
simulator toolchain. This module needs neither cocotb nor a venv -- bare
system python3 runs it.
"""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import run_tests

RTL = run_tests.REPO / "rtl"
VERIF = run_tests.REPO / "verification"
SCRIPTS = run_tests.REPO / "scripts"

# The four dut.sources entries a gate-level record must carry, in the
# wrapper's order, at any checkout depth (#143 acceptance criteria).
GATE_SOURCES = [
    "verification/gate-level/sky130_fd_sc_hd_sim_defines.v",
    "$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog/primitives.v",
    "$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v",
    "flow/adpll/records/adpll_top_synth.v",
]
# What run_one hands the simulator instead: the real files, same order.
GATE_BASENAMES = ["sky130_fd_sc_hd_sim_defines.v", "primitives.v",
                  "sky130_fd_sc_hd.v", "adpll_top_synth.v"]


def _provision_gate_tree(checkout, pdk_root, sky130a_symlink=False):
    """Create a checkout carrying the two repo-side gate sources and a PDK
    root carrying the two cell models; return the source list in wrapper
    order. With sky130a_symlink, 'sky130A' is a symlink to 'sky130A-real'
    the way an open_pdks install may lay it out -- the sources still name
    the logical 'sky130A/...' path."""
    for rel in (GATE_SOURCES[0], GATE_SOURCES[3]):
        f = checkout / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("// selftest fixture\n")
    target = "sky130A-real" if sky130a_symlink else "sky130A"
    verilog = (pdk_root / target / "libs.ref" / "sky130_fd_sc_hd" / "verilog")
    for name in ("primitives.v", "sky130_fd_sc_hd.v"):
        verilog.mkdir(parents=True, exist_ok=True)
        (verilog / name).write_text("// selftest fixture\n")
    if sky130a_symlink:
        (pdk_root / "sky130A").symlink_to(target, target_is_directory=True)
    logical = pdk_root / "sky130A" / "libs.ref" / "sky130_fd_sc_hd" / "verilog"
    return [checkout / GATE_SOURCES[0], logical / "primitives.v",
            logical / "sky130_fd_sc_hd.v", checkout / GATE_SOURCES[3]]


def _load_runner(checkout):
    """Import run_tests.py with REPO rooted at `checkout` -- the way a
    checkout at a different depth (e.g. a .loom worktree) runs the very
    same file. The copy needs exactly one other repo file beside it: the
    record checker, which the runner loads from its own directory, so this
    copy grades with its own neighbour and not with the importer's. Other
    than that the module's imports are stdlib-only at top level."""
    verification = checkout / "verification"
    verification.mkdir(parents=True, exist_ok=True)
    for name in ("run_tests.py", "check_records.py"):
        shutil.copyfile(VERIF / name, verification / name)
    spec = importlib.util.spec_from_file_location(
        f"run_tests_selftest_{id(checkout)}", verification / "run_tests.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_record(mod, sources, pdk_root=None, level="gate", netlist=None,
                  arm="functional", build=None, outcome=None, commit="a" * 40):
    """Run mod.run_one with the simulator and its tool probes stubbed;
    return (exit status, record dict, per-invocation source lists). PDK_ROOT
    is set to `pdk_root` (or removed) for the call only, exactly as
    run-gate-level.sh arranges the environment for the real runner. The
    record lands under `build` -- a throwaway directory unless the caller
    passes its own, which then stays on disk for the caller to inspect.
    `outcome(testcase)` overrides what the stubbed simulator reports, as a
    list of (name, passed, assertion_failure); the default is a passing
    smoke test and a control failing on its assertion. `commit` is what the
    stubbed `git rev-parse HEAD` prints: empty stands for a tree with no
    HEAD, which run_one records as "unknown"."""
    seen = []
    saved = (mod.simulate, mod.tool_versions, mod.cell_model_arm, mod.sh)
    outcome = outcome or (lambda testcase: [(testcase, testcase != mod.CONTROL,
                                             testcase == mod.CONTROL)])
    mod.simulate = lambda a, b, testcase, seed: (
        seen.append([str(s) for s in a.sources]),
        [{"name": n, "passed": p, "assertion_failure": m}
         for n, p, m in outcome(testcase)])[1]
    mod.tool_versions = lambda: {"iverilog": "stub", "verilator": "stub",
                                 "cocotb": "stub", "python": "stub"}
    mod.cell_model_arm = lambda log: arm
    # run_one also asks git for HEAD and the dirty flag; answered here so no
    # case depends on whether the tree it runs in is a git checkout
    mod.sh = lambda *cmd: subprocess.CompletedProcess(
        cmd, 0, stdout=f"{commit}\n" if cmd[1] == "rev-parse" else "")
    own_build = build is None
    build = Path(build or tempfile.mkdtemp(prefix="run-tests-selftest-"))
    args = argparse.Namespace(
        sources=[str(s) for s in sources], toplevel="adpll_top",
        test_module="test_top", test_dir=str(Path(mod.REPO) / "verification"),
        tests="test_integrates_and_locks", seed=12345,
        build_dir=str(build), record=str(build / "result.json"),
        level=level, netlist=netlist)
    env_saved = os.environ.get("PDK_ROOT")
    if pdk_root is not None:
        os.environ["PDK_ROOT"] = str(pdk_root)
    else:
        os.environ.pop("PDK_ROOT", None)
    try:
        rc = mod.run_one(args, "custom")
        record = json.loads(Path(args.record).read_text())
    finally:
        mod.simulate, mod.tool_versions, mod.cell_model_arm, mod.sh = saved
        if env_saved is None:
            os.environ.pop("PDK_ROOT", None)
        else:
            os.environ["PDK_ROOT"] = env_saved
        if own_build:
            shutil.rmtree(build, ignore_errors=True)
    return rc, record, seen


class CliGating(unittest.TestCase):
    def dispatch(self, argv):
        """Run main() with run_one stubbed; return [(suite, args), ...] --
        the label and the Namespace each stubbed run was handed -- leaving
        argparse's stderr in self.stderr."""
        seen = []
        orig_run_one, orig_argv = run_tests.run_one, sys.argv
        run_tests.run_one = lambda a, name: (seen.append((name, a)), 0)[1]
        sys.argv = ["run_tests.py"] + argv
        self.stderr = io.StringIO()
        try:
            with contextlib.redirect_stderr(self.stderr):
                run_tests.main()
        finally:
            run_tests.run_one, sys.argv = orig_run_one, orig_argv
        return seen

    def _assert_rejected(self, argv, *diagnostics):
        with self.assertRaises(SystemExit) as cm:
            self.dispatch(argv)
        self.assertEqual(cm.exception.code, 2)
        for fragment in diagnostics:
            self.assertIn(fragment, self.stderr.getvalue())

    def test_record_with_default_suite_all_is_rejected(self):
        self._assert_rejected(["--record", "/tmp/one.json"])

    def test_default_run_gives_each_suite_its_own_record(self):
        seen = self.dispatch([])
        self.assertEqual(len(seen), len(run_tests.SUITES))
        self.assertEqual(len({a.record for _, a in seen}), len(run_tests.SUITES))

    def test_record_with_explicit_single_suite_is_honoured(self):
        self.assertEqual([(n, a.record) for n, a in self.dispatch(
            ["--suite", "top", "--record", "/tmp/one.json"])],
            [("top", "/tmp/one.json")])

    def test_gate_level_sources_invocation_still_reaches_run_one(self):
        self.assertEqual([(n, a.record) for n, a in self.dispatch([
            "--level", "gate", "--sources", str(RTL / "adpll_top.v"),
            "--toplevel", "adpll_top", "--test-module", "test_top",
            "--test-dir", str(VERIF), "--tests", "test_x",
            "--record", "/tmp/gate.json"])], [("custom", "/tmp/gate.json")])

    def test_sources_with_a_named_suite_take_the_selection_from_the_suite(self):
        # the shape run-gate-level.sh uses: ordered custom sources, and the
        # `top` suite's own tests on them. None of the four selections is on
        # the command line, so they must all come from the registry entry.
        netlist = run_tests.REPO / GATE_SOURCES[3]
        sources = [str(RTL / "adpll_top.v"), str(VERIF / GATE_SOURCES[0]),
                   str(netlist)]
        (name, a), = self.dispatch([
            "--level", "gate", "--sources", *sources, "--netlist", str(netlist),
            "--suite", "top", "--seed", "7", "--build-dir", "/tmp/gate-build",
            "--record", "/tmp/gate.json"])
        _, top, mod, tests, tdir = run_tests.SUITES["top"]
        self.assertEqual(name, "custom")
        self.assertEqual((a.toplevel, a.test_module, a.test_dir, a.tests),
                         (top, mod, str(tdir), tests))
        # everything else stays the caller's, sources in the order given
        self.assertEqual(a.sources, sources)
        self.assertEqual((a.level, a.netlist, a.seed), ("gate", str(netlist), 7))
        self.assertEqual((a.build_dir, a.record), ("/tmp/gate-build", "/tmp/gate.json"))

    def test_sources_with_all_four_dut_arguments_stay_fully_custom(self):
        sources = [str(RTL / "adpll_top.v")]
        (name, a), = self.dispatch([
            "--sources", *sources, "--toplevel", "other_top",
            "--test-module", "test_other", "--test-dir", "/tmp/elsewhere",
            "--tests", "test_x", "--record", "/tmp/custom.json"])
        self.assertEqual(name, "custom")
        self.assertEqual((a.toplevel, a.test_module, a.test_dir, a.tests),
                         ("other_top", "test_other", "/tmp/elsewhere", "test_x"))
        self.assertEqual(a.sources, sources)

    def test_sources_with_a_partial_selection_is_rejected(self):
        # all four from the command line or none: with a suite named, a
        # partial selection is the same error as without one
        sources = ["--sources", str(RTL / "adpll_top.v")]
        self._assert_rejected(
            sources + ["--toplevel", "adpll_top"],
            "missing: --test-module, --test-dir, --tests")
        self._assert_rejected(
            sources + ["--suite", "top", "--test-module", "test_top"],
            "missing: --toplevel, --test-dir, --tests")
        self._assert_rejected(
            sources + ["--test-dir", str(VERIF), "--tests", "test_x"],
            "missing: --toplevel, --test-module")

    def test_sources_with_no_suite_and_no_selection_is_rejected(self):
        # the default `all` names no single suite, so it supplies nothing
        sources = ["--sources", str(RTL / "adpll_top.v"), "--record", "/tmp/x.json"]
        for extra in ([], ["--suite", "all"]):
            with self.subTest(extra=extra):
                self._assert_rejected(
                    sources + extra, "--suite NAME", "all four of")


class GateRecordSources(unittest.TestCase):
    """dut.sources as run_one writes it (#143): '$PDK_ROOT/...' tokens for
    the cell models at any checkout depth, real paths to the simulator,
    and the pre-existing representation for everything else."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def test_gate_sources_tokenized_at_two_checkout_depths(self):
        trees = [
            # a primary checkout and its sibling PDK ...
            (self.base / "a" / "checkout", self.base / "a" / "pdk"),
            # ... and a .loom worktree checkout, two levels deeper, whose
            # relpath to its PDK carries five '../' segments instead of one
            (self.base / "b" / "checkout" / ".loom" / "worktrees" / "issue-42",
             self.base / "b" / "pdk"),
        ]
        for checkout, pdk_root in trees:
            with self.subTest(checkout=checkout):
                sources = _provision_gate_tree(checkout, pdk_root)
                rc, record, seen = _write_record(
                    _load_runner(checkout), sources, pdk_root=pdk_root,
                    netlist=str(checkout / GATE_SOURCES[3]))
                self.assertEqual(rc, 0)
                self.assertEqual(record["dut"]["sources"], GATE_SOURCES)
                self.assertEqual(record["dut"]["netlist"], GATE_SOURCES[3])
                # the simulator was handed the real files, twice (smoke +
                # control), in the wrapper's order -- never a token
                self.assertEqual(seen, seen[:1] * 2)
                self.assertEqual([Path(p).name for p in seen[0]], GATE_BASENAMES)
                self.assertTrue(all(Path(p).is_file() for p in seen[0]))

    def test_pdk_symlink_keeps_logical_sky130a_suffix(self):
        checkout, pdk_root = self.base / "checkout", self.base / "pdk"
        sources = _provision_gate_tree(checkout, pdk_root, sky130a_symlink=True)
        rc, record, _ = _write_record(
            _load_runner(checkout), sources, pdk_root=pdk_root,
            netlist=str(checkout / GATE_SOURCES[3]))
        self.assertEqual(rc, 0)
        self.assertEqual(record["dut"]["sources"], GATE_SOURCES)

    def test_symlinked_netlist_passes_runner_and_checker(self):
        checkout, pdk_root = self.base / "checkout", self.base / "pdk"
        sources = _provision_gate_tree(checkout, pdk_root)
        link = checkout / "design.v"
        link.symlink_to(GATE_SOURCES[-1])
        sources[-1] = link
        build = self.base / "build"
        rc, record, _ = _write_record(
            _load_runner(checkout), sources, pdk_root=pdk_root,
            netlist=str(link), build=build)
        self.assertEqual(rc, 0, record["problems"])
        self.assertEqual(record["dut"]["sources"], GATE_SOURCES)
        self.assertEqual(record["dut"]["netlist"], GATE_SOURCES[-1])
        checker = subprocess.run(
            [sys.executable, str(checkout / "verification/check_records.py"),
             str(build / "result.json")], capture_output=True, text=True)
        self.assertEqual(checker.returncode, 0, checker.stderr)

    def test_repo_local_rtl_with_pdk_root_unset_stays_repo_relative(self):
        rc, record, seen = _write_record(
            run_tests, [RTL / "adpll_top.v"], pdk_root=None, level="rtl")
        self.assertEqual(rc, 0)
        self.assertEqual(record["dut"]["sources"], ["rtl/adpll_top.v"])

    def test_sources_outside_the_selected_root_keep_the_relpath_form(self):
        pdk_root = self.base / "pdk"
        # a directory whose name starts with the root's own name: a match by
        # string prefix would wrongly tokenize it
        sibling = pdk_root.with_name(pdk_root.name + "-backup")
        model = (sibling / "sky130A" / "libs.ref" /
                 "sky130_fd_sc_hd" / "verilog" / "primitives.v")
        model.parent.mkdir(parents=True)
        model.write_text("// selftest fixture\n")
        outside = self.base / "elsewhere" / "extra.v"
        outside.parent.mkdir(parents=True)
        outside.write_text("// selftest fixture\n")
        for source, why in ((model, "sibling of the selected root"),
                            (outside, "outside checkout and PDK")):
            with self.subTest(case=why):
                rc, record, _ = _write_record(
                    run_tests, [source, RTL / "adpll_top.v"], pdk_root=pdk_root,
                    level="rtl")
                self.assertEqual(rc, 0)
                self.assertEqual(
                    record["dut"]["sources"],
                    [os.path.relpath(source, run_tests.REPO), "rtl/adpll_top.v"])
                self.assertFalse(record["dut"]["sources"][0].startswith("$PDK_ROOT"))


class GateRecordGrading(unittest.TestCase):
    """run_one takes 'ok' and problems[] from check_records' content checks
    (#163): the same function the standalone checker runs over the file on
    disk, so the runner cannot report success for a record its checker
    rejects. Each case of the finding goes through both entry points: the
    netlist the compile used, the designation omitted, and a netlist that
    exists in the tree but was not compiled. The simulator is stubbed, so an
    RTL file stands in for the netlist."""

    NETLIST = RTL / "adpll_top.v"
    STRAY = run_tests.REPO / "flow/smoke/records/smoke_counter_synth.v"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.build = Path(tmp.name)

    def _grade(self, netlist, arm="functional", outcome=None, commit="a" * 40):
        """run_one over [NETLIST] designating `netlist`. Returns the
        runner's (exit status, record) and the standalone checker's
        completed process over the file the runner wrote."""
        rc, record, _ = _write_record(
            run_tests, [self.NETLIST], netlist=netlist, arm=arm, outcome=outcome,
            commit=commit, build=str(self.build))
        checker = subprocess.run(
            [sys.executable, str(VERIF / "check_records.py"),
             str(self.build / "result.json")],
            capture_output=True, text=True)
        return rc, record, checker

    def _assert_both_fail(self, rc, record, checker, *diagnostics):
        self.assertEqual(rc, 1)
        self.assertFalse(record["ok"])
        for fragment in diagnostics:
            self.assertTrue(any(fragment in p for p in record["problems"]),
                            record["problems"])
        self.assertEqual(checker.returncode, 1, checker.stderr)
        # the checker's complaints are the runner's, and no more: the stored
        # "ok": false agrees with the contents it rechecked from disk
        self.assertNotIn("disagrees", checker.stderr)
        for p in record["problems"]:
            self.assertIn(p, checker.stderr)

    def test_the_compiled_netlist_passes_both_entry_points(self):
        rc, record, checker = self._grade(str(self.NETLIST))
        self.assertEqual((rc, record["ok"], record["problems"]), (0, True, []))
        smoke, control = record["tests"]
        self.assertIs(smoke["ok"], True)
        self.assertIs(control["ok"], True)
        self.assertEqual(record["dut"]["netlist"], "rtl/adpll_top.v")
        self.assertEqual(checker.returncode, 0, checker.stderr)

    def test_control_failure_without_assertion_is_reported_as_bad(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc, record, checker = self._grade(
                str(self.NETLIST),
                outcome=lambda name: [(name, name != run_tests.CONTROL, False)],
            )
        smoke, control = record["tests"]
        self.assertIs(smoke["ok"], True)
        self.assertIs(control["ok"], False)
        self.assertRegex(output.getvalue(), r"(?m)^BAD +negative_control\b")
        self._assert_both_fail(
            rc,
            record,
            checker,
            "negative_control: control failed but not on an assertion",
        )

    def test_omitted_netlist_fails_both_entry_points(self):
        rc, record, checker = self._grade(None)
        self._assert_both_fail(rc, record, checker, "missing dut.netlist",
                               "missing dut.netlist_sha256")
        self.assertNotIn("netlist", record["dut"])

    def test_netlist_outside_the_compile_sources_fails_both_entry_points(self):
        rc, record, checker = self._grade(str(self.STRAY))
        self._assert_both_fail(rc, record, checker, "not listed in dut.sources")
        self.assertEqual(record["dut"]["netlist"],
                         "flow/smoke/records/smoke_counter_synth.v")

    def test_timing_arm_still_fails_naming_the_remedy(self):
        rc, record, checker = self._grade(str(self.NETLIST), arm="timing")
        self._assert_both_fail(rc, record, checker, "timing arm",
                               "Define FUNCTIONAL")

    def test_a_record_without_a_commit_fails(self):
        # every checker rule grades the runner's record now, not only the
        # netlist ones: outside a git checkout HEAD is unknown, and that is
        # a failed record instead of an "unknown" only the checker rejects
        rc, record, checker = self._grade(str(self.NETLIST), commit="")
        self._assert_both_fail(rc, record, checker, "commit is not a 40-hex sha")

    def test_a_run_that_recorded_no_smoke_test_fails(self):
        # a second silent pass of the same class, closed by the same means:
        # the runner's own rules asked only that the control ran, so a
        # record holding nothing but the control was reported as a pass
        rc, record, checker = self._grade(
            str(self.NETLIST),
            outcome=lambda testcase: [] if testcase != run_tests.CONTROL
            else [(testcase, False, True)])
        self._assert_both_fail(rc, record, checker,
                               "no smoke (expected-pass) tests recorded")

    def test_runner_copy_grades_with_the_checker_beside_it(self):
        checkout, pdk_root = self.build / "checkout", self.build / "pdk"
        _provision_gate_tree(checkout, pdk_root)
        mod = _load_runner(checkout)
        beside = (checkout / "verification" / "check_records.py").resolve()
        self.assertEqual(Path(mod.check_records.__file__).resolve(), beside)
        rc, record, _ = _write_record(
            mod, [checkout / GATE_SOURCES[3]], netlist=str(checkout / GATE_SOURCES[3]))
        self.assertEqual((rc, record["ok"], record["problems"]), (0, True, []))


class WrapperPdkRoot(unittest.TestCase):
    """run-gate-level.sh hands the runner its effective PDK_ROOT (default or
    --pdk-root-resolved), not whatever the environment exports: run_tests.py
    tokenizes dut.sources against exactly that root (#143). Everything past
    the wrapper's own plumbing -- interpreter, simulator -- is stubbed."""

    PIN = "0123456789abcdef0123456789abcdef01234567"
    RECORD_FIXTURE = VERIF / "gate-level" / "records" / "result-gate.json"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.checkout = self.base / "checkout"
        self.home = self.base / "home"
        self.alt = self.base / "pdk-alt"
        self._provision()

    def _pdk_tree(self, root):
        sources = root / "sky130A" / "SOURCES"
        sources.parent.mkdir(parents=True, exist_ok=True)
        sources.write_text(f"open_pdks {self.PIN}\n")
        verilog = root / "sky130A" / "libs.ref" / "sky130_fd_sc_hd" / "verilog"
        verilog.mkdir(parents=True, exist_ok=True)
        for name in ("primitives.v", "sky130_fd_sc_hd.v"):
            (verilog / name).write_text("// selftest fixture\n")

    def _provision(self):
        # the wrapper's two candidate roots: the $HOME default and an
        # explicit --pdk-root target
        self._pdk_tree(self.home / ".ciel")
        self._pdk_tree(self.alt)
        for rel in (GATE_SOURCES[0], GATE_SOURCES[3]):
            f = self.checkout / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("// selftest fixture\n")
        # a pin file holding only the assignment: what the wrapper must
        # accept as the revision, with no guard of its own to lean on
        pin = self.checkout / "scripts" / "pdk-pin.sh"
        pin.parent.mkdir(parents=True, exist_ok=True)
        pin.write_text(f'CIEL_SKY130_VERSION="{self.PIN}"\n')
        shutil.copyfile(Path(run_tests.__file__),
                        self.checkout / "verification" / "run_tests.py")
        shutil.copyfile(VERIF / "gate-level" / "run-gate-level.sh",
                        self.checkout / "verification" / "gate-level" / "run-gate-level.sh")
        # stub interpreter: one argv per line, the PDK_ROOT it saw, and a
        # copy of the committed gate record (read-only fixture) for the
        # wrapper's method-note step to read back
        self.argv_file = self.base / "capture.argv"
        self.root_file = self.base / "capture.root"
        stub = self.base / "stub-python"
        stub.write_text("\n".join([
            "#!/bin/sh",
            "set -e",
            f'printf \'%s\\n\' "$@" > "{self.argv_file}"',
            f'printf \'%s\\n\' "$PDK_ROOT" > "{self.root_file}"',
            'rec=""',
            'prev=""',
            'for a in "$@"; do',
            '  if [ "$prev" = "--record" ]; then rec="$a"; fi',
            '  prev="$a"',
            'done',
            '[ -n "$rec" ]',
            'mkdir -p "$(dirname "$rec")"',
            f'cp -- {shlex.quote(str(self.RECORD_FIXTURE))} "$rec"',
        ]) + "\n")
        stub.chmod(0o755)
        # the wrapper requires iverilog on PATH before it runs; CI executes
        # this self-test before installing a toolchain, so stub it too
        stubbin = self.base / "bin"
        stubbin.mkdir()
        iverilog = stubbin / "iverilog"
        iverilog.write_text("#!/bin/sh\nexit 0\n")
        iverilog.chmod(0o755)
        self.env = {
            "PATH": f"{stubbin}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(self.home),
            "PYTHON": str(stub),
        }

    def _run_wrapper(self, args=(), pdk_root=None):
        env = dict(self.env)
        if pdk_root is not None:
            env["PDK_ROOT"] = str(pdk_root)
        r = subprocess.run(
            ["bash", str(self.checkout / "verification" / "gate-level" / "run-gate-level.sh"),
             *args], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0,
                         f"wrapper failed:\n{r.stdout}\n{r.stderr}")
        note = (self.checkout / "verification" / "gate-level" /
                "records" / "result-gate.method.md")
        self.assertTrue(note.is_file(), "wrapper did not render method note")
        self.assertIn(self.PIN, note.read_text())
        root = self.root_file.read_text().strip()
        argv = self.argv_file.read_text().splitlines()
        return root, argv

    def _assert_sources_built_from(self, argv, root):
        """The wrapper's --sources list must name the same root the runner
        process received in PDK_ROOT -- the tokenization contract."""
        i = argv.index("--sources")
        verilog = (Path(root) / "sky130A" / "libs.ref" /
                   "sky130_fd_sc_hd" / "verilog")
        self.assertEqual(argv[i + 1:i + 5], [
            GATE_SOURCES[0],
            str(verilog / "primitives.v"),
            str(verilog / "sky130_fd_sc_hd.v"),
            GATE_SOURCES[3],
        ])

    def test_default_root_is_passed_when_environment_has_none(self):
        root, argv = self._run_wrapper()
        self.assertEqual(root, str(self.home / ".ciel"))
        self._assert_sources_built_from(argv, root)

    def test_inherited_root_wins_over_the_home_default(self):
        root, argv = self._run_wrapper(pdk_root=self.alt)
        self.assertEqual(root, str(self.alt))
        self._assert_sources_built_from(argv, root)

    def test_flag_overrides_an_inherited_root(self):
        root, argv = self._run_wrapper([f"--pdk-root={self.alt}"],
                                       pdk_root=self.home / ".ciel")
        self.assertEqual(root, str(self.alt))
        self._assert_sources_built_from(argv, root)

    def test_wrapper_names_the_suite_and_passes_no_test_selection(self):
        # the wrapper's only DUT inputs are the ordered sources and the
        # netlist: the toplevel, test module, directory and smoke testcase
        # come from the `top` suite's registry entry in run_tests.py (#227)
        _, argv = self._run_wrapper()
        self.assertEqual(argv[argv.index("--suite") + 1], "top")
        self.assertEqual(argv[argv.index("--netlist") + 1], GATE_SOURCES[3])
        for flag in ("--toplevel", "--test-module", "--test-dir", "--tests"):
            self.assertNotIn(flag, argv)

    def _run_wrapper_raw(self, *args):
        """The wrapper's own outcome, whatever it is: its process, with the
        runner's capture removed first so a later check can tell whether the
        runner was reached."""
        self.root_file.unlink(missing_ok=True)
        return subprocess.run(
            ["bash", str(self.checkout / "verification" / "gate-level" / "run-gate-level.sh"),
             *args], env=self.env, capture_output=True, text=True)

    def _assert_refused(self, r, *diagnostics):
        self.assertEqual(r.returncode, 1, r.stdout)
        for fragment in diagnostics:
            self.assertIn(fragment, r.stderr)
        self.assertFalse(self.root_file.exists(), "the runner was invoked")

    def test_wrapper_refuses_without_a_usable_pin(self):
        # fail closed: with no pin file to source, or one that refuses its own
        # value, the wrapper stops before the runner rather than grade against
        # whatever PDK_ROOT holds
        pin = self.checkout / "scripts" / "pdk-pin.sh"
        for content, why in ((None, "no pin file"),
                             ('echo "FATAL: rejected pin" >&2; return 1\n',
                              "a pin file that refuses its value")):
            with self.subTest(case=why):
                if content is None:
                    pin.unlink()
                else:
                    pin.write_text(content)
                self._assert_refused(self._run_wrapper_raw(),
                                     "FATAL", "scripts/pdk-pin.sh")

    def test_wrapper_refuses_a_tree_at_another_revision(self):
        # a stray tree must not stand in for the pin: the run stops before
        # the runner, so no record is minted on another revision's models
        stray = self.base / "pdk-stray"
        self._pdk_tree(stray)
        other = ("0" if self.PIN[0] != "0" else "1") + self.PIN[1:]
        (stray / "sky130A" / "SOURCES").write_text(f"open_pdks {other}\n")
        self._assert_refused(self._run_wrapper_raw(f"--pdk-root={stray}"),
                             "FATAL: PDK revision mismatch", self.PIN, other)


def _source_pin(pin_file, text=None):
    """Source a pin file the way a consumer does -- with `text`, a stand-in
    carrying that content -- and return the completed bash process: exit
    status, the pin on stdout, diagnostics on stderr."""
    with tempfile.TemporaryDirectory() as tmp:
        if text is not None:
            pin_file = Path(tmp) / "pdk-pin.sh"
            pin_file.write_text(text)
        return subprocess.run(
            ["bash", "-c", "set -euo pipefail; "
             f"if ! . {shlex.quote(str(pin_file))}; then exit 1; fi; "
             'printf %s "$CIEL_SKY130_VERSION"'],
            capture_output=True, text=True)


class PdkPinFile(unittest.TestCase):
    """scripts/pdk-pin.sh is the one home of the open_pdks revision that
    scripts/setup-env.sh, run-gate-level.sh and scripts/openroad-docker.sh
    read (#231). Sourced, it yields a 40-hex commit or returns non-zero, so
    no consumer can grade against an empty or partial pin: `grep -q ""`
    matches any SOURCES file."""

    PIN_FILE = SCRIPTS / "pdk-pin.sh"

    def test_yields_a_lowercase_40_hex_open_pdks_commit(self):
        r = _source_pin(self.PIN_FILE)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stderr)
        self.assertRegex(r.stdout, r"^[0-9a-f]{40}$")

    def test_a_malformed_pin_is_refused(self):
        pin = _source_pin(self.PIN_FILE).stdout
        for bad, why in (("", "empty"), (pin[:-1], "truncated"),
                         (f"{pin}0", "too long"), (pin.upper(), "uppercase"),
                         (f"{pin[:39]}g", "not hex"), (f"{pin}\n", "trailing newline")):
            with self.subTest(case=why):
                r = _source_pin(self.PIN_FILE, self.PIN_FILE.read_text().replace(pin, bad))
                self.assertEqual((r.returncode, r.stdout), (1, ""), bad)
                self.assertIn("FATAL", r.stderr)


class OpenroadDockerPin(unittest.TestCase):
    """scripts/openroad-docker.sh mounts only the pinned open_pdks revision.
    It reads the pin from scripts/pdk-pin.sh beside the real script, so its
    two entry points -- run directly, and as the .venv/bin/openroad symlink
    scripts/setup-env.sh installs -- behave the same from a working directory
    outside the checkout (#231). Docker is a PATH stub that logs its
    arguments; no container is launched."""

    ARGS = ["-version"]
    IMAGE = "openroad/orfs:selftest"
    DIGEST = "sha256:" + "0" * 64

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.checkout = self.base / "checkout"
        self._provision()
        r = _source_pin(self.checkout / "scripts" / "pdk-pin.sh")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stderr)
        self.pin = r.stdout

    def _pdk_root(self, name, revision=None):
        """A PDK root under `name`; its sky130A/SOURCES names `revision`,
        or is absent with None."""
        sky130a = self.base / name / "sky130A"
        sky130a.mkdir(parents=True)
        if revision is not None:
            (sky130a / "SOURCES").write_text(f"open_pdks {revision}\n")
        return self.base / name

    def _provision(self):
        scripts = self.checkout / "scripts"
        scripts.mkdir(parents=True)
        # copy, not copyfile: the launcher runs by its shebang, which needs
        # the executable bit the checkout carries
        for name in ("openroad-docker.sh", "pdk-pin.sh"):
            shutil.copy(SCRIPTS / name, scripts / name)
        # the installed entry point, linked the way setup-env.sh links it
        venv_bin = self.checkout / ".venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "openroad").symlink_to("../../scripts/openroad-docker.sh")
        # docker: a stub that only logs its arguments, one per line -- `docker
        # info` succeeds, and `docker run` reaching the log is the claim under
        # test. klt: a stub that answers nothing, so the PDK root comes from
        # the launcher's existence-only ladder (PDK_ROOT, then ~/.ciel).
        stubbin = self.base / "bin"
        stubbin.mkdir()
        docker = stubbin / "docker"
        docker.write_text('#!/bin/sh\nprintf \'%s\\n\' "$@" >> "$DOCKER_STUB_LOG"\n')
        docker.chmod(0o755)
        klt = stubbin / "klt"
        klt.write_text("#!/bin/sh\nexit 1\n")
        klt.chmod(0o755)
        self.env = {
            # the venv's bin leads $PATH, as `source .venv/bin/activate` makes it
            "PATH": f"{venv_bin}{os.pathsep}{stubbin}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(self.base / "home"),  # neither ~/.ciel nor ~/.volare
            "OPENROAD_DOCKER_IMAGE": self.IMAGE,
            "OPENROAD_DOCKER_DIGEST": self.DIGEST,
        }

    def _entry_points(self):
        """(label, argv) for each way the launcher is reached -- the venv
        link spelled both ways -- none of them from inside the checkout."""
        return [
            ("direct", [str(self.checkout / "scripts" / "openroad-docker.sh"), *self.ARGS]),
            ("venv link on PATH", ["openroad", *self.ARGS]),
            ("venv link by relative path",
             [f"{self.checkout.name}/.venv/bin/openroad", *self.ARGS]),
        ]

    def _launch(self, argv, pdk_root=None):
        """One invocation from the caller's directory: the completed process
        and the arguments of every docker call it made, one per line."""
        log = self.base / "docker.log"
        log.write_text("")
        env = dict(self.env, DOCKER_STUB_LOG=str(log))
        if pdk_root is not None:
            env["PDK_ROOT"] = str(pdk_root)
        r = subprocess.run(argv, env=env, cwd=self.base,
                           capture_output=True, text=True)
        return r, log.read_text().splitlines()

    def _mounts(self, calls):
        """the -v arguments: each a host path mounted at its own path"""
        return [calls[i + 1] for i, arg in enumerate(calls) if arg == "-v"]

    def _assert_reached_docker_run(self, r, calls):
        """`docker info` (the daemon probe) then `docker run`: the caller's
        directory mounted at its own path -- the launcher mounts $(pwd), the
        physical path -- and the caller's arguments forwarded."""
        self.assertEqual(r.returncode, 0, f"launcher failed:\n{r.stdout}\n{r.stderr}")
        self.assertEqual(calls[:2], ["info", "run"])
        self.assertIn(f"{self.base.resolve()}:{self.base.resolve()}",
                      self._mounts(calls))
        self.assertEqual(calls[-len(self.ARGS):], self.ARGS)

    def test_the_pinned_revision_is_mounted_from_each_entry_point(self):
        pdk = self._pdk_root("pdk", self.pin)
        for label, argv in self._entry_points():
            with self.subTest(entry_point=label):
                r, calls = self._launch(argv, pdk)
                self._assert_reached_docker_run(r, calls)
                self.assertIn(f"{pdk}:{pdk}", self._mounts(calls))

    def test_relative_entry_points_work_with_cdpath(self):
        self.env["CDPATH"] = "."
        pdk = self._pdk_root("pdk", self.pin)
        for entry in ("scripts/openroad-docker.sh", ".venv/bin/openroad"):
            with self.subTest(entry_point=entry):
                argv = [f"{self.checkout.name}/{entry}", *self.ARGS]
                r, calls = self._launch(argv, pdk)
                self._assert_reached_docker_run(r, calls)
                self.assertIn(f"{pdk}:{pdk}", self._mounts(calls))

    def test_installed_launcher_works_through_a_symlinked_venv(self):
        # A logical cd would land in the caller's scripts directory when
        # it collapses the installed link's ../.. before following .venv.
        (self.base / "scripts").mkdir()
        venv = self.base / ".venv"
        venv.symlink_to(self.checkout / ".venv", target_is_directory=True)
        self.env["PATH"] = f"{venv / 'bin'}{os.pathsep}{self.env['PATH']}"
        pdk = self._pdk_root("pdk", self.pin)
        for entry in ("./.venv/bin/openroad", "openroad"):
            with self.subTest(entry_point=entry):
                r, calls = self._launch([entry, *self.ARGS], pdk)
                self._assert_reached_docker_run(r, calls)
                self.assertIn(f"{pdk}:{pdk}", self._mounts(calls))

    def test_another_revision_stops_before_docker_run(self):
        other = ("0" if self.pin[0] != "0" else "1") + self.pin[1:]
        stray = self._pdk_root("pdk-stray", other)
        for label, argv in self._entry_points():
            with self.subTest(entry_point=label):
                r, calls = self._launch(argv, stray)
                self.assertEqual(calls, ["info"])  # the daemon probe, nothing more
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("FATAL: PDK revision mismatch", r.stderr)
                self.assertIn(other, r.stderr)

    def test_a_resolved_pdk_without_a_sources_file_warns_and_still_runs(self):
        pdk = self._pdk_root("pdk-no-sources")
        for label, argv in self._entry_points():
            with self.subTest(entry_point=label):
                r, calls = self._launch(argv, pdk)
                self._assert_reached_docker_run(r, calls)
                self.assertIn(f"WARNING: {pdk}/sky130A/SOURCES not found; cannot verify"
                              f" the PDK revision against the pin {self.pin}.", r.stderr)

    def test_no_pdk_resolved_runs_with_no_pdk_mount_and_no_complaint(self):
        for label, argv in self._entry_points():
            with self.subTest(entry_point=label):
                r, calls = self._launch(argv)
                self._assert_reached_docker_run(r, calls)
                self.assertEqual(self._mounts(calls),
                                 [f"{self.base.resolve()}:{self.base.resolve()}"])
                for noise in ("WARNING", "FATAL"):
                    self.assertNotIn(noise, r.stderr)

    def test_a_refused_pin_stops_before_any_docker_call(self):
        pin_file = self.checkout / "scripts" / "pdk-pin.sh"
        pin_file.write_text(pin_file.read_text().replace(self.pin, ""))
        pdk = self._pdk_root("pdk", self.pin)
        for label, argv in self._entry_points():
            with self.subTest(entry_point=label):
                r, calls = self._launch(argv, pdk)
                self.assertEqual(calls, [])
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("pdk-pin.sh", r.stderr)


if __name__ == "__main__":
    unittest.main()
