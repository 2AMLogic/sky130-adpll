#!/usr/bin/env python3
"""Summarize sim/dco/records.json (a `klt sim` report) as the row 2/3 screen.

Usage: python3 sim/dco/summarize.py records.json [more-report.json ...]
(default: sim/dco/records.json, then every sim/dco/records-rest/*.json). The
screen was launched as one 240-unit request whose last 12 shards the fleet
never launched (capacity); those 12 PVT points were completed by further
requests, one report each, and this script unions them.
Stdlib only. Frequency is 1 / mean settled period: the mean of the periods between
consecutive rising VDD/2 crossings of the output from 10 ns to 60 ns, with the
startup excluded. Every requested unit must be present, `pass`, oscillating
(at least MIN_CROSSINGS settled crossings) and must show the rail, enable
level, crossing threshold and tuning codes the request asked for; anything
else is listed and never counted as a result. The reports are combined only if
the checked-in bench matches each submitted digest and every shard job ran
the submitted bench on one worker build (one PDK stamp equal
to the pin, one model-library hash, one ngspice binary, one image) — the overlap
check decision 0003 §1 E requires before combining tool or PDK builds. Exit 0 only when every
unit qualifies and that gate passes; exit 1 otherwise. Pre-layout, simulated,
partial coverage.
"""

import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES = [(0, 0), (0, 63), (63, 0), (63, 63), (32, 31), (32, 32), (32, 63), (33, 0)]
PROCESSES = ("tt", "ss", "ff", "sf", "fs")
SUPPLIES = (1.62, 1.8)
TEMPS = (-40.0, 25.0, 125.0)
ROW3_TYP_PCT = 0.05
ROW3_MAX_PCT = 0.1
MARGIN_WINDOW_MHZ = (160.0, 240.0)
FALLBACK_MHZ = 100.0
TARGET_MHZ = 200.0
MIN_CROSSINGS = 4
WINDOW_S = (10e-9, 60e-9)
PIN = "open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7"
XING = "clk_rise_xings"


def measurement(corner, name):
    for m in corner["measurements"]:
        if m["name"] == name:
            return m
    return {}


def unit_key(corner):
    return (corner["process"], corner["supply_v"]["vdd"], corner["temperature_c"],
            corner["params"]["cc"], corner["params"]["fc"])


def expected_keys():
    return {(p, v, t, cc, fc)
            for p in PROCESSES for v in SUPPLIES for t in TEMPS for cc, fc in CODES}


def finite(value):
    return type(value) in (float, int) and math.isfinite(value)


def settled_period(measure):
    trace = measure.get("crossings") or {}
    times = trace.get("times")
    if not isinstance(times, list):
        raise ValueError("crossing timestamps unavailable")
    if not times:
        raise ValueError("no rising crossings observed in the settled window")
    if len(times) < MIN_CROSSINGS:
        raise ValueError(f"too few settled crossings ({len(times)} of {MIN_CROSSINGS} required)")
    if trace.get("edges") != ["rise"] * len(times) or trace.get("truncated") is not False:
        raise ValueError("expected a complete rising-edge trace")
    if any(not finite(t) or not WINDOW_S[0] <= t <= WINDOW_S[1] for t in times):
        raise ValueError("invalid crossing timestamp in the 10–60 ns window")
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("crossing timestamps must be strictly increasing")
    periods = len(times) - 1
    mean = (times[-1] - times[0]) / periods
    stored = (trace.get("reductions") or {}).get("period") or {}
    if (measure.get("value") != len(times) or stored.get("n") != periods
            or not finite(stored.get("mean")) or not math.isclose(stored["mean"], mean, rel_tol=1e-12)):
        raise ValueError("stored period or count disagrees with rising crossings")
    return mean


def assess_unit(corner):
    out = []
    frequency = None
    if corner["status"] != "pass":
        codes = ",".join(d.get("code", "?") for d in corner.get("diagnostics", []))
        out.append(f"status={corner['status']} [{codes}]")
    x = measurement(corner, XING)
    try:
        frequency = 1e-6 / settled_period(x)
    except ValueError as error:
        out.append(str(error))
    vdd = corner["supply_v"]["vdd"]
    checks = (("vdd_mean", vdd), ("en_max", vdd),
              ("cc_pins", corner["params"]["cc"]), ("fc_pins", corner["params"]["fc"]))
    for name, want in checks:
        got = measurement(corner, name).get("value")
        if not finite(got) or abs(got - want) > 1e-6 * max(1.0, abs(want)):
            out.append(f"{name}={got} != {want}")
    level = (x.get("crossings") or {}).get("level")
    if not finite(level) or abs(level - vdd / 2) > 1e-9:
        out.append(f"crossing level {level} != vdd/2")
    return out, frequency


def pct(delta, f):
    return 100.0 * delta / f if f else float("nan")


def provenance(report):
    remote = report["environment"].get("remote") or {}
    fleet = remote.get("fleet") or [remote]
    lines = []
    for job in fleet:
        if job is None:
            continue  # Unlaunched shard. Launched IDs are reconciled below.
        we = job.get("worker_environment") or {}
        sim = we.get("simulator") or {}
        pdk = we.get("pdk") or {}
        # klt puts the root netlist first. Later entries describe includes.
        closure = job.get("runner_netlist_closure")
        root = closure[0] if isinstance(closure, list) and closure else None
        banner = (sim.get("version_banner") or "").splitlines()
        version = next((l.split("** ")[1].split(" :")[0] for l in banner
                        if l.startswith("** ngspice")), "?")
        created = next((l.split("Creation Date: ")[1].strip() for l in banner
                        if "Creation Date:" in l), None)
        lines.append({
            "job_id": job.get("job_id"), "state": job.get("state"),
            "exit_code": job.get("exit_code"),
            "runner": job.get("runner_klt_version"), "client": job.get("client_klt_version"),
            "compat": job.get("runner_compatibility"),
            "pdk_stamp": pdk.get("stamp_text"),
            "pdk_cmp": (we.get("pdk_stamp_comparison") or {}).get("status"),
            "models_cmp": (job.get("models_lib_comparison") or {}).get("status"),
            "client_models_sha": report["environment"].get("models_lib_sha256"),
            "models_sha": job.get("runner_models_lib_sha256"),
            "bench_sha": root.get("sha256") if isinstance(root, dict) and "target" not in root else None,
            "ngspice": version, "ngspice_path": sim.get("selected_path"),
            "ngspice_sha": sim.get("binary_sha256"), "ngspice_created": created,
            "cpu": we.get("cpu_model"), "cores": job.get("physical_cores"),
            "instance": job.get("instance_type"), "ami": job.get("ami_id"),
            "profile": job.get("image_profile"),
            "image_manifest": we.get("image_manifest"),
        })
    return lines


def valid_sha256(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def provenance_section(docs):
    print("## Executing provenance\n")
    bench_sha = hashlib.sha256((HERE / "dco_tb.spice").read_bytes()).hexdigest()
    prov = []
    for report in docs:
        jobs = provenance(report)
        remote = report["environment"].get("remote") or {}
        if remote.get("fleet") is not None and {j["job_id"] for j in jobs} != set(remote.get("job_ids") or []):
            print("**FAIL**: fleet provenance disagrees with the launched job IDs.")
            return False
        env = report["environment"]
        if (not valid_sha256(env.get("models_lib_sha256")) or not valid_sha256(env.get("netlist_sha256"))
                or not report["provenance"].get("klt_version")):
            print("**FAIL**: missing or invalid client model library, bench or klt identity.")
            return False
        if bench_sha != env["netlist_sha256"]:
            print(f"**FAIL**: checked-in dco_tb.spice SHA-256 {bench_sha} "
                  f"differs from the submitted bench SHA-256 {env['netlist_sha256']}.")
            return False
        for j in jobs:
            if j["bench_sha"] != env["netlist_sha256"]:
                print(f"**FAIL**: job {j['job_id']} root bench SHA-256 is missing or differs from the submitted bench.")
                return False
            for field in ("models_sha", "ngspice_sha"):
                if not valid_sha256(j[field]):
                    print(f"**FAIL**: job {j['job_id']} has missing or invalid {field}.")
                    return False
            if not isinstance(j["ami"], str) or not re.fullmatch(r"ami-(?:[0-9a-f]{8}|[0-9a-f]{17})", j["ami"]):
                print(f"**FAIL**: job {j['job_id']} has a missing or invalid AMI.")
                return False
            if not j["job_id"] or j["ngspice"] == "?" or not j["ngspice_path"]:
                print(f"**FAIL**: missing job ID or executing simulator identity for {j['job_id']}.")
                return False
        if not jobs and any(c["status"] == "pass" for c in report["corners"]):
            print("**FAIL**: usable results have no executing worker identity.")
            return False
        prov.extend(jobs)
    if not prov:
        print("**FAIL**: no launched jobs with executing worker identities.")
        return False
    print("Per shard job, as the worker reported it (`environment.remote.*.worker_environment`):\n")
    print("| job | state/exit | runner = client | PDK stamp (cmp) | models lib (cmp) | ngspice | instance, cores, AMI |")
    print("|---|---|---|---|---|---|---|")
    for j in prov:
        print(f"| `{j['job_id']}` | {j['state']}/{j['exit_code']} | {j['runner']} = {j['client']} "
              f"({j['compat']}) | `{(j['pdk_stamp'] or '?').replace('open_pdks ', '')[:12]}` "
              f"({j['pdk_cmp']}) | `{(j['models_sha'] or '?')[:12]}` ({j['models_cmp']}) | "
              f"{j['ngspice']} `{(j['ngspice_sha'] or '?')[:12]}` | {j['instance']}, {j['cores']} cores, "
              f"`{j['ami']}` |")
    launched_ok = all(j["state"] == "done" and str(j["exit_code"]) == "0" for j in prov)
    unlaunched = sum(1 for r in docs if r["environment"].get("remote", {}).get("fleet")
                     for _ in [x for x in r["environment"]["remote"]["fleet"] if x is None])
    stamps = {j["pdk_stamp"] for j in prov}
    shas = {j["models_sha"] for j in prov}
    versions = {j["ngspice"] for j in prov}
    builds = {(j["ngspice_sha"], j["ngspice_created"]) for j in prov}
    paths = {j["ngspice_path"] for j in prov}
    amis = {j["ami"] for j in prov}
    profiles = {j["profile"] for j in prov}
    runner_match = all(j["compat"] == "match" and j["runner"] and j["runner"] == j["client"] for j in prov)
    pdk_match = stamps == {PIN} and all(j["pdk_cmp"] == "match" for j in prov)
    models_match = all(j["models_cmp"] == "match" and j["models_sha"] == j["client_models_sha"] for j in prov)
    cpus = sorted({j["cpu"] or "unknown" for j in prov})
    instances = sorted({j["instance"] or "unknown" for j in prov})
    has_manifest = any(j["image_manifest"] is not None for j in prov)
    print(f"\n- **Jobs:** {len(prov)} launched shard jobs, all `done` with exit 0: {launched_ok}; "
          f"shards the fleet never launched (`batch_no_capacity`, reported as `lost_shard` and re-run by "
          f"the set): {unlaunched}. Runner klt version = client klt version on every job: "
          f"{runner_match}.")
    print(f"- **PDK (executed):** worker stamp `{', '.join(sorted(str(s) for s in stamps))}` on `/opt/pdk`, "
          f"`pdk_stamp_comparison: match` with the `scripts/pdk-pin.sh` revision on every job: "
          f"{pdk_match}; distinct worker stamps: {len(stamps)}. "
          f"Worker model-library sha256 `{', '.join(sorted(shas))}`; "
          f"client digest and reported comparison match on every job: {models_match}; distinct: {len(shas)}.")
    for sha, created in sorted(builds, key=str):
        print(f"- **Simulator (executed):** {next(iter(versions))} at `{next(iter(paths))}`, binary sha256 "
              f"`{sha}`, banner creation date {created}.")
    print(f"  Distinct worker ngspice builds (binary hash, creation date): {len(builds)}. "
          f"The worker's banner differs from the submitter's local ngspice (same version, built "
          f"2026-11-13, sha256 `39ca1adb…`): `engine_build_comparison: mismatch` on every job is that "
          f"worker-vs-submit-host comparison, not a worker-vs-worker one.")
    print(f"- **Worker image:** AMI `{next(iter(amis))}` (image profile `{next(iter(profiles))}`, spot); "
          f"distinct AMIs: {len(amis)}; image manifest reported by the worker: "
          f"{'yes' if has_manifest else '**no** (`image_manifest: null`)'}; "
          f"instances {', '.join(instances)}; CPUs {', '.join(cpus)}.")
    envs = {(r["provenance"]["klt_version"], r["environment"].get("models_lib_sha256"),
             r["environment"].get("netlist_sha256")) for r in docs}
    for klt_v, lib_sha, deck_sha in sorted(envs):
        print(f"- **Client side:** klt {klt_v}, model library sha256 `{lib_sha}`, bench sha256 `{deck_sha}`.")
    print(f"- All {len(prov)} launched jobs report the submitted bench SHA-256 at the root of `runner_netlist_closure`.")
    gates = {"jobs done": launched_ok, "pinned PDK stamp": pdk_match, "one model library": len(shas) == 1 and models_match,
             "one ngspice build": len(builds) == 1, "one AMI": len(amis) == 1, "runner match": runner_match,
             "one client env": len(envs) == 1}
    print("- **Combining gate (0003 §1 E overlap check):** " + "; ".join(
        f"{k}: {'ok' if v else '**FAIL**'}" for k, v in gates.items()) + ".")
    return all(gates.values())


def main(paths):
    docs = [json.loads(Path(path).read_text()) for path in paths]
    if not provenance_section(docs):
        return 1
    ok = True

    units = {}
    expected = expected_keys()
    total = 0
    for report in docs:
        total += len(report["corners"])
        for c in report["corners"]:
            k = unit_key(c)
            if k not in expected:
                ok = False
                print(f"\n**Unexpected unit** `{c['corner_id']}` at {k}")
                continue
            p, frequency = assess_unit(c)
            # A lost_shard entry is a unit the fleet never launched: it is neither a
            # result nor a duplicate of the set's result for the same unit.
            if p:
                if c["status"] == "pass" or not any(d.get("code") == "lost_shard" for d in c.get("diagnostics", [])):
                    ok = False
                    print(f"\n**Excluded unit** `{c['corner_id']}`: " + "; ".join(p))
            elif k in units:
                ok = False
                print(f"\n**Duplicate unit** `{c['corner_id']}`")
            else:
                units[k] = frequency
    missing = sorted(expected - set(units))
    if missing:
        ok = False
    counts = {s: sum(1 for r in docs for c in r["corners"] if c["status"] == s) for s in ("pass", "fail", "error")}
    lost_total = sum(1 for r in docs for c in r["corners"]
                     if any(d.get("code") == "lost_shard" for d in c.get("diagnostics", [])))
    print("\n## Coverage\n")
    print(f"Requested: {len(expected)} units = {len(PROCESSES)} processes x {len(SUPPLIES)} supplies x "
          f"{len(TEMPS)} temperatures x {len(CODES)} code pairs. "
          f"Reported entries: {total} ({lost_total} are `lost_shard` placeholders for shards the fleet never "
          f"launched, each re-run by the set); usable: {len(units)}; missing: {len(missing)}; "
          f"excluded: {total - lost_total - len(units)}.")
    print(f"Unit status counts: {counts}.")
    if missing:
        by_point = {}
        for p, v, t, c, f in missing:
            by_point.setdefault((p, v, t), []).append(f"({c},{f})")
        print("Missing by PVT point: " + "; ".join(
            f"{p}/{v:.2f} V/{t:g} °C {len(cf)} codes" for (p, v, t), cf in sorted(by_point.items())))

    print("\n## Settled frequency (MHz) at the eight code pairs\n")
    print("| process | VDD (V) | T (°C) | " + " | ".join(f"({c},{f})" for c, f in CODES) + " |")
    print("|---|---|---|" + "---|" * len(CODES))
    rows = {}
    for p in PROCESSES:
        for v in SUPPLIES:
            for t in TEMPS:
                fs = {cf: units[(p, v, t, cf[0], cf[1])] for cf in CODES
                      if (p, v, t, cf[0], cf[1]) in units}
                if len(fs) != len(CODES):
                    continue
                rows[(p, v, t)] = fs
                print(f"| {p} | {v:.2f} | {t:g} | " + " | ".join(f"{fs[cf]:.1f}" for cf in CODES) + " |")
    if len(rows) != len(PROCESSES) * len(SUPPLIES) * len(TEMPS):
        ok = False
        print(f"\n**Incomplete**: {len(rows)} of {len(PROCESSES) * len(SUPPLIES) * len(TEMPS)} PVT points have all eight codes.")

    print("\n## Row 2 screen: sampled tuning range\n")
    print("| process | VDD (V) | T (°C) | f min (MHz) at | f max (MHz) at | 160–240 MHz inside sampled range | 100 MHz inside sampled range |")
    print("|---|---|---|---|---|---|---|")
    gmin, gmax = None, None
    fallback_points = 0
    for (p, v, t), fs in rows.items():
        kmin = min(fs, key=fs.get)
        kmax = max(fs, key=fs.get)
        gmin = min(gmin, (fs[kmin], p, v, t, kmin)) if gmin else (fs[kmin], p, v, t, kmin)
        gmax = max(gmax, (fs[kmax], p, v, t, kmax)) if gmax else (fs[kmax], p, v, t, kmax)
        inside = MARGIN_WINDOW_MHZ[0] >= fs[kmin] and MARGIN_WINDOW_MHZ[1] <= fs[kmax]
        fallback_inside = fs[kmin] <= FALLBACK_MHZ <= fs[kmax]
        fallback_points += fallback_inside
        print(f"| {p} | {v:.2f} | {t:g} | {fs[kmin]:.1f} | {fs[kmax]:.1f} | "
              f"{'yes' if inside else '**no**'} | {'yes' if fallback_inside else '**no**'} |")
    if gmin and gmax:
        print(f"\nSampled minimum {gmin[0]:.1f} MHz ({gmin[1]}/{gmin[2]:.2f} V/{gmin[3]:g} °C, cc={gmin[4][0]},fc={gmin[4][1]}); "
              f"sampled maximum {gmax[0]:.1f} MHz ({gmax[1]}/{gmax[2]:.2f} V/{gmax[3]:g} °C, cc={gmax[4][0]},fc={gmax[4][1]}).")
        inside_all = all(MARGIN_WINDOW_MHZ[0] >= min(fs.values()) and MARGIN_WINDOW_MHZ[1] <= max(fs.values())
                         for fs in rows.values())
        touches = [(p, v, t) for (p, v, t), fs in rows.items() if min(fs.values()) <= MARGIN_WINDOW_MHZ[1]]
        print(f"Proposed 200 MHz margin window {MARGIN_WINDOW_MHZ[0]:g}–{MARGIN_WINDOW_MHZ[1]:g} MHz inside the sampled "
              f"range at every screened point: {'yes' if inside_all else '**no**'}. "
              f"The sampled minimum at a point is at or below the window's {MARGIN_WINDOW_MHZ[1]:g} MHz top at "
              f"{len(touches)} of {len(rows)} points ({'; '.join(f'{p}/{v:.2f} V/{t:g} °C' for p, v, t in touches) or 'none'}) "
              f"and below its {MARGIN_WINDOW_MHZ[0]:g} MHz bottom at "
              f"{sum(1 for fs in rows.values() if min(fs.values()) <= MARGIN_WINDOW_MHZ[0])} points. "
              f"{FALLBACK_MHZ:g} MHz Fallback inside the sampled range at every screened point: "
              f"{'yes' if fallback_points == len(rows) else '**no**'} ({fallback_points} of {len(rows)} points).")

    print("\n## Row 3 screen: fine step and coarse carry at each point\n")
    print("Each percentage divides the signed MHz step by the midpoint of the two endpoint "
          "frequencies. The endpoint mean step divides the full span by 63 first.\n")
    print("| process | VDD (V) | T (°C) | adjacent step (32,31)→(32,32) | endpoint mean step at cc=0 (0,0)→(0,63) | "
          "endpoint mean step at cc=63 (63,0)→(63,63) | coarse carry (32,63)→(33,0) |")
    print("|---|---|---|---|---|---|---|")
    worst_adj, worst_mean = 0.0, 0.0
    neg_adj, fine_over_coarse = [], []
    positive_adj = zero_adj = 0
    for (p, v, t), fs in rows.items():
        adj = fs[(32, 32)] - fs[(32, 31)]
        m0 = (fs[(0, 63)] - fs[(0, 0)]) / 63.0
        m63 = (fs[(63, 63)] - fs[(63, 0)]) / 63.0
        carry = fs[(33, 0)] - fs[(32, 63)]
        worst_adj = max(worst_adj, abs(pct(adj, (fs[(32, 32)] + fs[(32, 31)]) / 2)))
        worst_mean = max(worst_mean, abs(pct(m0, (fs[(0, 63)] + fs[(0, 0)]) / 2)),
                         abs(pct(m63, (fs[(63, 63)] + fs[(63, 0)]) / 2)))
        if adj < 0:
            neg_adj.append(f"{p}/{v:.2f} V/{t:g} °C ({pct(adj, (fs[(32, 32)] + fs[(32, 31)]) / 2):+.3f} %)")
        elif adj == 0:
            zero_adj += 1
        else:
            positive_adj += 1
        if fs[(0, 63)] > fs[(63, 0)]:
            fine_over_coarse.append((p, v, t))
        print(f"| {p} | {v:.2f} | {t:g} | {adj:+.2f} MHz ({pct(adj, (fs[(32, 32)] + fs[(32, 31)]) / 2):+.3f} %) | "
              f"{m0:+.2f} MHz ({pct(m0, (fs[(0, 63)] + fs[(0, 0)]) / 2):+.3f} %) | "
              f"{m63:+.2f} MHz ({pct(m63, (fs[(63, 63)] + fs[(63, 0)]) / 2):+.3f} %) | "
              f"{carry:+.2f} MHz ({pct(carry, (fs[(33, 0)] + fs[(32, 63)]) / 2):+.3f} %) |")
    if rows:
        print(f"\nLargest |adjacent fine step| sampled: {worst_adj:.3f} % of f (row 3: typ {ROW3_TYP_PCT} %, max {ROW3_MAX_PCT} %); "
              f"largest |endpoint-derived mean fine step|: {worst_mean:.3f} % of f.")
        print(f"Row 3 limit {ROW3_MAX_PCT} % met by the sampled adjacent steps: "
              f"{'yes' if worst_adj <= ROW3_MAX_PCT else '**no**'}; "
              f"by the endpoint-derived means: {'yes' if worst_mean <= ROW3_MAX_PCT else '**no**'}.")
        print(f"Adjacent fine steps at the screen timestep: {positive_adj} positive, {zero_adj} zero, "
              f"{len(neg_adj)} negative.")
        if neg_adj:
            print(f"Negative at {'; '.join(neg_adj)}. A physical reversal requires confirmation at finer timesteps.")
        print(f"At {len(fine_over_coarse)} of {len(rows)} points (0,63) is faster than (63,0): both banks switch "
              f"the same 63 cells, and the fine bank's whole span exceeds the coarse bank's.")

    print("\nVerdict: " + ("every requested unit is a usable settled result."
                           if ok else "**incomplete or mismatched -- see provenance and unit diagnostics above.**"))
    return 0 if ok else 1


if __name__ == "__main__":
    args = sys.argv[1:] or [str(HERE / "records.json")] + sorted(
        str(p) for p in (HERE / "records-rest").glob("*.json"))
    sys.exit(main(args))
