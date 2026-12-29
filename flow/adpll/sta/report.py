"""Run the two-clock pre-layout screen and print its Markdown record."""

import json
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def run(argv):
    result = subprocess.run(argv, cwd=ROOT, text=True, stdout=subprocess.PIPE)
    if result.returncode:
        raise SystemExit(result.stdout or f"{argv[0]} exited {result.returncode}")
    return result.stdout


def screen_corner(work, corner):
    # Replay the exact deck, model, netlist and constraints klt timed.
    session = work / ".klt/sta" / corner["engine_log"]["script_name"]
    probe = work / "screen.tcl"
    probe.write_text(session.read_text() + "\n" + (HERE / "screen.tcl").read_text())
    log = run(["openroad", "-no_init", "-exit", probe])

    values = {}
    for line in log.splitlines():
        if line.startswith("SCREEN "):
            _, key, *fields = line.split()
            values[key] = fields
    if values.keys() != {"opensta", "ref_clk", "dco_clk", "pass_mhz", "fail_mhz"}:
        raise ValueError(f"Incomplete screen for {corner['corner']}:\n{log}")
    for key in ("unconstrained_endpoints", "unclocked_registers"):
        check = corner["constraint_completeness"][key]
        if check["status"] != "ok":
            raise ValueError(f"{corner['corner']}: {key} unavailable")
        values[key] = check["count"]
    return values


def collect():
    request = json.loads((HERE / "request.json").read_text())
    # klt writes Tcl beside the request. Isolate each run under the worktree
    # so the repo's Docker-backed openroad can also see the scripts.
    scratch = ROOT / "flow/build"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        work = Path(directory)
        request["verilog"] = str((HERE / request["verilog"]).resolve())
        request_path = work / "request.json"
        request_path.write_text(json.dumps(request))
        sta = json.loads(run(["klt", "sta", request_path, "--pdk", "sky130A", "--format", "json"]))
        corners = {c["corner"]: screen_corner(work, c) for c in sta["corners"]}
        if list(corners) != request["pdk"]["corners"]:
            raise ValueError("Timing report does not cover every requested corner")
    return sta, corners


def table_row(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def report():
    sta, corners = collect()
    prov = sta["provenance"]
    version, = {row["opensta"][0] for row in corners.values()}
    print("# Digital pre-layout timing\n")
    print(f"OpenROAD {sta['engine_version']}, OpenSTA {version}, klt {prov['klt_version']}.")
    print(f"PDK {prov['pdk']['name']}, `{prov['pdk']['version']}`.")
    print(f"Netlist `{sta['verilog_path']['path']}`, `{prov['input']['content_hash']}`.\n")
    print(f"Ideal clocks, Liberty `{sta['wire_load_model']}` wire-load estimate in "
          f"`{sta['wire_load_mode']}` mode. [Constraints and method](../README.md#digital-static-timing).\n")

    print("## Baseline worst slack (ns)\n")
    for clock in sta["clock_targets"]["clocks"]:
        print(f"- `{clock['port']}` at {clock['period_ns']:g} ns, 50% duty.")
    print()
    table_row("Liberty corner", "Ref setup", "Ref hold", "Ref pulse", "Divider setup",
              "Divider hold", "Divider pulse", "Unconstrained endpoints", "Unclocked registers")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, row in corners.items():
        slacks = row["ref_clk"] + row["dco_clk"]
        table_row(name, *(f"{float(s):.5f}" for s in slacks),
                  row["unconstrained_endpoints"], row["unclocked_registers"])

    print("\n## Divider limit on a 1 MHz grid\n")
    print("Proposed row 1 targets 200 MHz, with a 100 MHz fallback (1f) and a 400 MHz stretch (1s). "
          "Row 2 proposes a DCO tuning range from 150 to at least 300 MHz with ≥20% margin on "
          "either side of 200 MHz. [Proposed specification](../../../spec/spec.md)\n")
    table_row("Liberty corner", "Highest passing MHz", "Setup (ns)", "Hold (ns)", "Pulse (ns)",
              "First failing MHz", "Violated check", "Slack at failure (ns)")
    print("|---|---:|---:|---:|---:|---:|---|---:|")
    for name, row in corners.items():
        low, *passing = row["pass_mhz"]
        high, *failing = row["fail_mhz"]
        for label, slack in zip(("setup", "hold", "pulse"), failing, strict=True):
            if float(slack) < 0:
                table_row(name, low, *(f"{float(s):.6f}" for s in passing),
                          high, label, f"{float(slack):.6f}")


if __name__ == "__main__":
    report()
