# verification

cocotb + Icarus testbench harness. `run_tests.py` runs the registered suites
(`SUITES` in the script), one suite per ADPLL block in `rtl/`. Each suite has
its own `negative_control` and writes `sim/build/verification/<suite>.json`.
`--suite NAME` runs one; `--sources` runs a custom, ordered source list (the
gate-level re-run) and takes the DUT's toplevel, test module, directory and
smoke testcases from an explicitly named `--suite NAME`, or from all four of
`--toplevel`, `--test-module`, `--test-dir` and `--tests` for an ad-hoc DUT.

## Cold start

From a fresh clone (needs `iverilog`, `verilator`, `uv` on `PATH`; a
missing tool is an error, not a skip):

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r verification/requirements.txt
.venv/bin/python verification/run_tests.py
.venv/bin/python verification/check_records.py
scripts/lint-rtl.sh
python3 verification/selftest_run_tests.py  # runner CLI-gating self-test; no venv needed
```

`run_tests.py` writes one record per suite,
`sim/build/verification/<suite>.json` (gitignored scratch): per-test
pass/fail and `expected_fail`, seed (`--seed N` to replay), commit, `dirty`
flag, DUT, and the version of every tool used. It exits 0 only if the
smoke tests pass **and** the negative control fails — and it takes that
verdict from `check_records.py`: before `ok` and `problems` are assigned,
the runner grades the record with the checker's content checks, the same
function the checker runs over the file on disk. The two entry points
cannot disagree: a record the checker would reject is failed by the runner
that wrote it, with the checker's diagnostic in `problems`.
`check_records.py` validates every record in that directory, and CI
uploads them as the `verification-result` artifact.

## Layout

| Path | Role |
|---|---|
| `run_tests.py` | runner: smoke group + negative-control group, writes the record |
| `check_records.py` | validates a record (versions present, control failed on an assertion, gate provenance); its content checks also grade the runner's own record before `ok` is assigned |
| `selftest_run_tests.py` | self-test of `run_tests.py`'s CLI gating and record grading, and of the PDK-pin plumbing of the gate-level and OpenROAD Docker launchers (stdlib only; `python3 verification/selftest_run_tests.py`) |
| `requirements.txt` | pinned Python deps |
| `test_<block>.py` | per-block cocotb tests (loop filter, divider, lock detect, DCO code, top) |
| `gate-level/` | re-runs `test_top` on the synthesized netlist (`run-gate-level.sh`, sim defines, committed record); pre-layout zero-delay functional, no SDF |
| `../scripts/lint-rtl.sh` | `verilator --lint-only -Wall` over `rtl/`; a missing or empty `rtl/` is an error (exit 2) |

## Negative control

`negative_control` compares the DUT against a deliberately wrong model and
must fail on its assertion. If it passes, or dies on some other error, the
runner reports a failure: a harness that cannot fail proves nothing.

## Tool versions

Python deps are pinned in `requirements.txt` — the pin of record for cocotb;
`scripts/setup-env.sh` installs from it (`-r verification/requirements.txt`)
rather than pinning in parallel. That script additionally installs the
pinned `klt` -- from `../scripts/klt-pin.sh`, the one file
`../.github/workflows/signoff.yml` and the `../manifests/README.md`
regeneration recipe read it from too, so all three install the same release
-- and Yosys, and sources the sky130A PDK pin (open_pdks `f6eeac7d…`) from
`../scripts/pdk-pin.sh` -- the one file `gate-level/run-gate-level.sh` and
`../scripts/openroad-docker.sh` read it from too, so all three grade the same
revision; `iverilog` and
`verilator` still come from the host, and their versions are read from each
tool's own `--version` output into every record. The T1 item 9 inventory
(`../manifests/item9.inventory.json`) pins the PDK revision and the tool
versions the committed attestation was produced with.

## T1 item 9

`../manifests/item9.inventory.json` lists the five `test_*.py` suites, the
runner and checker, and `../sim/pdk-smoke/`; its `cold_start` is the command
block above. The cold start is `local_only` (CI has no iverilog), so CI
carries the committed outcome and `klt signoff --attest 9 --check` detects
drift in the inventory or any listed file. DCO and TDC benches are not
inventoried yet (#51, #52); regenerate the attestation when they land.

## Reference

Shape follows `2AMLogic/sky130-modexp` @ `18f4d8fd5e104f64550817a5468f262c159f734f`
(`verification/_dut.py`, `test_modexp.py`, `check_records.py`,
`gate-level/`); see `reuse.lock.json`. The `check_records.py` here is a new,
smaller checker for run records, not a copy of modexp's evidence-record linter.
