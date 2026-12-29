# flow/adpll

`klt synthesize` of the digital ADPLL RTL (`rtl/`, top `adpll_top`) on
`sky130_fd_sc_hd`, `tt_025C_1v80`. Stage 3 of issue #28.

```bash
./scripts/setup-env.sh && source .venv/bin/activate
cd flow/adpll
PDK=sky130A PDK_ROOT=$HOME/.ciel klt synthesize synthesize.json --format json > records/synthesize-output.json
run_id=$(jq -er .run_id records/synthesize-output.json)
cp ".klt/synthesize/$run_id/adpll_top_synth.v" records/
```

`records/adpll_top_synth.v` is the generated gate-level netlist; rerunning the
request reproduces it byte for byte (checked with klt 0.10.10, YoWASP Yosys 0.68,
open_pdks `f6eeac7dad08`).

## Scope and caveats

- **Synthesis.** `clock_period_ns` is `null`, so ABC ran without a delay
  target. The static timing screen below uses the committed netlist.
- **No phase detector.** Its choice waits on decision 0002 (PENDING); the
  top-level exposes `pd_err`/`pd_valid` as ports. `design/dco.v` (the DCO ring)
  is not part of this request: it is already a structural netlist.
- **Netlist audit.** All 515 leaf instances are `sky130_fd_sc_hd__*` cells
  (`engine_version` `0.68`), matching `instance_count` in the response.
  The four remaining instances are the synthesized sub-modules defined in the
  same file (hierarchy is kept).
- **Spec numbers are provisional** (Proposed spec), as in the RTL.

## Digital static timing

The [pre-layout timing record](sta/timing.md) covers the register-to-register
paths in both clock domains of `adpll_top`. At the slowest screened point
(SS, −40 °C, 1.60 V), the divider's highest passing whole-MHz clock is
294 MHz. At 295 MHz the path from `count[0]` (`u_div/_88_/Q`) to the
`fb_clk` register (`u_div/_93_/D`) misses setup by 0.00533 ns. Setup limits
the divider at all ten corners. The oscillator's tuning range and the locked
loop's output frequency require separate post-layout evidence.

### Constraints and boundary paths

The [klt request](sta/request.json) uses two ideal clocks at 50% duty.
The reference runs at 50 MHz (20 ns, the upper end of Proposed row 4) and
the divider baseline is 200 MHz (5 ns, row 1). Independent clock groups allow
arbitrary relative phase during acquisition. The netlist has no register
path from one clock to the other. Both clocks use zero uncertainty and the
Liberty `Small` wire-load model in `top` mode supplies the interconnect
estimate. There is no placed clock tree or extracted RC.

| Ports and direction | Timing treatment |
|---|---|
| `ref_clk` → filter, lock detector and code path | Times 48 rising-edge registers. |
| `dco_clk` → divider | Times six rising-edge registers, including the register driving `fb_clk`. |
| `rst_n` → both domains | Synchronous reset sampled in each domain with no synchronizer. External assertion and release have no launch-clock or arrival budget. Input paths are excluded. |
| `n[4:0]` → divider | The integration contract holds the ratio stable. With no specified update edge, input timing is excluded. The divider is timed with the ratio variable. |
| `fb_clk` → external detector → `pd_err[8:0]`, `pd_valid` → reference logic | The detector closes this crossing outside the netlist. Its launch and return delays are unspecified. The divider output has no internal clock sinks, and the detector inputs have no input-delay budget. |
| Reference logic → `dco_coarse[5:0]`, `dco_fine[5:0]` → oscillator → `dco_clk` | Both code buses end at the external DCO. The returning oscillator clock is a primary clock. |
| `lock` → external consumer | The status output has no specified capture clock or delay budget. |

All 14 unconstrained endpoints at each corner are output bits (12 code,
one feedback, one lock). The 16 non-clock input bits above have no input
delays and are startpoints. Every internal register has a clock. Timing these
interfaces requires the external launch/capture contracts, loads and detector
implementation.

### Corners and method

Each corner in the record names
`sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__<corner>.lib`.
The ten files cover SS, TT and FF near the Proposed 1.62–1.98 V range.
1.60 V is a near-rail sample below that range. The libraries omit both
exact endpoint voltages, 125 °C, TT away from 1.80 V, SS above 1.76 V,
and SF/FS. The results apply only to the listed files, with no interpolation
to the spec's C27 grid.

For each Liberty, klt loads the same hierarchical netlist and counts
unconstrained endpoints and unclocked registers. The [OpenSTA queries](sta/screen.tcl)
replay that corner's generated Tcl, obtain the worst setup and hold path
by capture clock, and report the worst Liberty pulse-width slack across
both polarities at every register clock pin. This includes met pulse checks, for which
klt 0.10.10's aggregate violator report supplies no margin. A missing path,
pulse check or endpoint count stops record generation.

The divider search holds the reference at 20 ns and bisects 1–2000 MHz on
a 1 MHz grid. At every trial it requires nonnegative divider setup, hold
and pulse-width slack. With same-edge registers, fixed wire loads and a
50% clock, shortening the period tightens setup and pulse width while hold
is independent of the period. The record includes both adjacent trials at
the boundary. The sweep concerns only the digital divider's clock input.

From the repository root, with the pinned sky130A and klt installed by
`scripts/setup-env.sh`, put the recorded OpenROAD build on `PATH` and run

```bash
source .venv/bin/activate
export PDK_ROOT="${PDK_ROOT:-$HOME/.ciel}"
mkdir -p flow/build
python flow/adpll/sta/report.py > flow/build/timing.md
diff -u flow/adpll/sta/timing.md flow/build/timing.md
```

With the same OpenROAD build on `PATH`, run `flow/adpll/sta/check-setup.sh`
to provision an empty PDK root and compare the regenerated ten-corner report
with the committed file.
