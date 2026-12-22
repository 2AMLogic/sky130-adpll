# Target specification — PROPOSED

Status: **Proposed** (decision record `decisions/0001-target-spec.md`). Agents
do not ratify this spec; the operator does. Every number below is a **design
target**, not a result. No row has been simulated or measured; each cites the
evidence that will grade it.

Tiers match the README table: **Target** = 200 MHz integer-N, **Fallback** =
100 MHz / 25 MHz fixed reference, **Stretch** = 400 MHz and fractional-N.
Integer-N must close before fractional-N influences the loop architecture.

## Corner sets

Library: `sky130_fd_sc_hd` (high-density, 1.8 V core). Supply 1.80 V ±10 %
(1.62 – 1.98 V). Temperature −40 °C to +125 °C. No narrower set is argued for.

| Set | Definition | Used for |
|---|---|---|
| **C27** | process {SS, TT, FF} × VDD {1.62, 1.80, 1.98} × T {−40, 25, 125} °C | every recorded, graded result |
| **C27+skew** | C27 plus SF and FS process at the same VDD/T grid | DCO and TDC cell-level SPICE (ring duty cycle and delay-line linearity depend on N/P skew) |
| **C5** | TT/1.80/25, SS/1.62/125, SS/1.62/−40, FF/1.98/−40, FF/1.98/125 | iteration smoke only; never a recorded result |

Mapping of these names to the installed PDK files — open item O1. The
**file mapping is complete**; the 1.98 V device-bias coverage, the STA
grading-set definition and approval of the grading grids stay open under
[decision 0003 §1 E](decisions/0003-spec-ratification.md) (#2). Inventory
taken 2026-12-21 from the tree `scripts/setup-env.sh` installs:
`$PDK_ROOT/sky130A` → `ciel/sky130/versions/f6eeac7dad08…/sky130A`, whose
`SOURCES` file reads `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`, the
revision `scripts/pdk-pin.sh` pins. Obtained with `cat SOURCES`,
`rg -i '^\s*\.lib\s+' libs.tech/combined/sky130.lib.spice`,
`ls libs.ref/sky130_fd_sc_hd/lib/` and `sha256sum` of the two SPICE files.

- **SPICE model library.** `libs.tech/combined/sky130.lib.spice` (sha256
  `48de7c677e2c6e7d09b2559279de9f818be71010a4aa933d728eb4db3b133c84`)
  defines 49 `.lib` sections. These include the five process corners
  `tt`, `ss`, `ff`, `sf`, `fs` (each selecting `continuous/parameters_fet_<p>.spice`),
  four RC-only corners `ll`, `hh`, `hl`, `lh`, and 15 process/RC combinations
  (`{ss,ff,fs}_{ll,hl,lh,hh}` and `sf_{ll,hl,hh}`). Each of those 24 sections
  has a corresponding `_mm` mismatch section. The last section is `mc`.
  The header lists `sf_lh` and `sf_lh_mm`, but the file defines neither.
  C27 maps to `.lib tt`, `.lib ss`, `.lib ff`; C27+skew adds
  `.lib sf` and `.lib fs`. The library's header labels `sf` "Slow N/Fast P" and
  `fs` "Fast N/Slow P", but in the pinned parameters `sf` lowers NFET Vth0 by
  27 mV and raises NFET u0 by 5 % while making PFET Vth0 37 mV more negative
  (`fs` is the mirror): as implemented `sf` is the fast-N/slow-P skew and `fs`
  the slow-N/fast-P one. Benches reference the sections by name and inherit
  the implemented skew.
- **Cell deck.** `libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice`
  (installed sha256 `6dec6626decd1ee15afacafab9925b1a336ab344b7b5e1bec9d7483f2a6badc3`)
  defines every `sky130_fd_sc_hd__*` subcircuit inline. Its devices are
  the `sky130_fd_pr__*` models the `.lib` section selects.
- **Supply and temperature** are simulator inputs (`corners.supply_v`,
  `corners.temperature_c`), not PDK files; the spec's 25 °C is used, not the
  smoke bench's 27 °C. A section existing for a process is not model validity
  at a voltage: the published 1.8 V NMOS model is characterised to 1.95 V
  (0003 §1 E), so every 1.98 V point is held — 15 of C27+skew's 45 points
  (9 C27 and 6 skew; both 1.98 V points of C5 are among them) — until O1 has
  evidence for the actual device biases or the operator revises the endpoint
  (#2). Only the 30 points at 1.62 V and 1.80 V are runnable today, so the
  DCO screen in `sim/dco/` is partial coverage of the proposed grid.
- **Liberty (STA).** `libs.ref/sky130_fd_sc_hd/lib/` ships 18 files = 16
  corners plus two `_ccsnoise` re-releases: `tt_025C_1v80`, `tt_100C_1v80`;
  `ff_n40C_{1v56,1v65,1v76,1v95}` (`_ccsnoise` at 1v95), `ff_100C_{1v65,1v95}`;
  `ss_n40C_{1v28,1v35,1v40,1v44,1v60,1v76}` (`_ccsnoise` at 1v60),
  `ss_100C_{1v40,1v60}`. Of C27's 27 points exactly one has a liberty file
  (`tt_025C_1v80`). There is no liberty for `sf`/`fs`, none for `tt` at
  1.62/1.98 V or −40 °C, none at 25 °C for ff/ss, and none at 125 °C for any
  process; of C5 only TT/1.80/25 matches. STA cannot span C27 or C27+skew,
  liberty corners are never a substitute for the SPICE grid, and the STA
  grading set remains a definition change under 0003 §1 E.
- **Installed revision versus executing revision.** The inventory above is
  the submitter's install. What actually ran is recorded per job under
  `environment.remote.worker_environment` of each `klt sim` report. The
  inverter smoke (`sim/pdk-smoke/records.json`) executed on worker PDK
  `c6d73a35` with ngspice-46 against a client at `f6eeac7dad08` with
  ngspice-42, which is why 0003 §1 E keeps it a toolchain check only. The DCO
  screen (`sim/dco/records.json`) executed on worker PDK `f6eeac7dad08` (stamp
  match with the pin, model-library hash match) with ngspice-47. The stamp
  hashes `SOURCES`, and those reports carry no hash for the cell deck
  (`unhashed_reason: env_var`). Its worker-side digest was read on 2026-12-22
  from two instances of the image all 30 screen jobs ran on,
  `ami-001472b34c8e75632` (jobs `rs-20261222T221707Z-e17ee9ee-s00` and
  `rs-20261222T222225Z-f409f081-s00`, records in `sim/dco/worker-digest/`):
  `/opt/pdk/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice` has
  sha256 `6dec6626decd1ee15afacafab9925b1a336ab344b7b5e1bec9d7483f2a6badc3`,
  **equal to the installed deck above**. This is a same-image observation, not
  a hash the screen jobs computed; `sim/dco/README.md` records how it is tied
  to them.
  Results from different tool or PDK builds are combined only after the overlap check
  0003 §1 E names; `sim/dco/README.md` records that check for the DCO screen.

This records installed files and executing revisions; no grading number
changes.

## Parameter table

"Corners" is the set the row is graded over. "—" in min or max means the row is
one-sided. Typ is graded at TT/1.80 V/25 °C unless the condition says otherwise.

| # | Parameter | Min | Typ | Max | Grading condition | Corners | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | Output frequency (Target) | 200 MHz at every corner | 200 MHz | — | Locked, N set for 200 MHz | C27 | post-layout loop sim |
| 1f | Output frequency (Fallback) | 100 MHz at every corner | 100 MHz | — | fref = 25 MHz, N = 4 | C27 | post-layout loop sim |
| 1s | Output frequency (Stretch) | 400 MHz at every corner | 400 MHz | — | fref = 25 MHz or 50 MHz, N = 16 or 8 | C27 | post-layout loop sim |
| 2 | DCO tuning range | 150 MHz | — | ≥ 300 MHz | Open-loop sweep of full code; the range must contain 200 MHz with ≥ 20 % margin on both sides at every corner (so process spread cannot push the lock point to a code limit) | C27+skew | DCO cell SPICE, post-layout |
| 3 | DCO frequency resolution (fine LSB, after dither) | — | 0.05 % of f (100 kHz at 200 MHz) | 0.1 % of f | Mean frequency step between adjacent fine codes, measured over the whole fine range | C27+skew | DCO cell SPICE |
| 4 | Reference input frequency | 10 MHz | 25 MHz | 50 MHz | Reference is an ideal source at the block boundary, 50 % duty, ≤ 1 ps rms jitter | n/a (boundary) | testbench |
| 5 | Multiplication N (integer-N, Target) | 4 | 8 | 20 | N = fout / fref, integer, fout = 200 MHz | C27 | RTL + loop sim |
| 5f | Multiplication (Fallback) | fixed N = 4 | N = 4 | fixed N = 4 | fref = 25 MHz fixed | C27 | RTL + loop sim |
| 5s | Multiplication (Stretch) | integer 8 | — | fractional-N (sigma-delta, 1/2^k step) | Not designed until integer-N closes | C27 | — |
| 6 | Phase detector | — | multi-bit TDC (delay line of `hd` cells) | — | See decision record | — | — |
| 6a | TDC resolution (one LSB) | — | ≤ 40 ps | ≤ 60 ps | Mean per-tap delay under the extracted layout, with the DCO running | C27+skew | TDC cell SPICE, post-layout |
| 6b | TDC range | ≥ 1 DCO period at the slowest corner (see note) | 1 DCO period | — | Linear range, DNL ≤ 1 LSB | C27+skew | TDC cell SPICE, post-layout |
| 7 | Loop bandwidth | fref / 100 | fref / 50 | fref / 20 | Closed-loop −3 dB of the linearised model, then confirmed from step response | C27 | behavioural model, then loop sim |
| 8 | Loop filter | — | digital PI: proportional gain Kp = 2^-a, integral gain Ki = 2^-b, power-of-two shifts | — | Structure fixed; values set by the behavioural model | — | behavioural model |
| 8a | Word widths (initial) | — | phase error 9 b signed, integrator 24 b, DCO code 12 b (coarse 6 b + fine 6 b) + 2 b sigma-delta dither | — | Re-derived when O4 closes; any change is a spec change | — | behavioural model |
| 9 | Lock definition | — | \|phase error\| ≤ 4 TDC LSB for 64 consecutive reference cycles, and `lock` asserted | — | Starting from reset, DCO at mid-code | C27 | RTL sim, loop sim |
| 10 | Lock time | — | ≤ 20 µs | ≤ 20 µs (Fallback ≤ 100 µs, Stretch ≤ 5 µs) | Reset release to first `lock` assertion, worst case over fref 10–50 MHz and over starting code | C27 | RTL sim, loop sim |
| 11 | Period jitter (rms) | — | ≤ 1 % of output period (≤ 50 ps at 200 MHz) | ≤ 1 % at every corner (Fallback ≤ 2 %, Stretch ≤ 0.5 %) | Method in "Jitter method" below; post-layout only | C27 | post-layout transient noise |
| 11l | Long-term jitter (informational) | — | reported, not graded | — | Same method; 100-cycle accumulated jitter | C27 | post-layout transient noise |
| 12 | Supply | 1.62 V | 1.80 V | 1.98 V | Single 1.8 V core supply, `hd` cells only | C27 | — |
| 13 | Power | — | ≤ 2 mW | ≤ 2 mW (Fallback ≤ 5 mW, Stretch ≤ 1 mW) | Average supply current × VDD, locked at the tier's frequency, whole block (DCO + TDC + digital) | C27 | post-layout transient |
| 14 | Implementation | standard cells only, no custom analog | | | Netlist contains only library cells; a hand-drawn cell is a spec change | — | netlist audit |
| 15 | Signoff | DRC clean, LVS clean, STA and post-layout re-verified | | | Through `klt` | — | layout flow |

Note on 6b: range is stated relative to the DCO period at the *slowest* corner
(about 6.7 ns if the slow-corner DCO is at its 150 MHz floor). At 40 ps per tap
that is on the order of 170 taps. The area and power cost of that delay line is
the main risk to row 13 and is open item O2.

## Jitter method

Every recorded jitter figure must restate these items next to the number.

- **Basis.** Post-layout (extracted parasitics of the placed DCO, TDC and
  block) is the only graded basis. Pre-layout numbers may be recorded but are
  labelled "pre-layout, not graded".
- **Simulator and noise.** ngspice transient noise. ngspice has no
  periodic-noise (PSS/PNOISE) analysis. Noise is injected through `trnoise`
  sources and noisy resistors; whether ngspice injects MOSFET channel noise
  directly in transient is not assumed. Where it does not, an equivalent
  `trnoise` current source is placed at each DCO stage output, with its level
  calibrated to the device thermal-noise PSD (open item O5).
- **Run length.** After lock, at least 2000 consecutive output periods
  (10 µs at 200 MHz), the lock-in transient discarded.
- **Seeds.** At least 16 independent noise seeds per corner; the seed list is
  recorded.
- **Estimator.** Edge times are the linearly interpolated rising crossings of
  VDD/2 on the output. Period jitter is the sample standard deviation of
  successive periods, pooled across seeds. The reported figure is the pooled
  value with the across-seed spread (min/max of the per-seed estimates). Long-term
  jitter is the standard deviation of the 100-cycle accumulated edge error.
- **Convergence check.** A result is only recorded if halving the seed count
  moves the pooled value by less than 5 %.
- **Supply noise.** Graded runs use a quiet ideal supply; a separate
  supply-noise sensitivity run is informational.

## Open items

Each names the measurement that settles it. None is settled by guessing a number.

| ID | Question | Settled by |
|---|---|---|
| O1 | Which PDK corner files implement C27 / C27+skew for `sky130_fd_sc_hd` | **File mapping recorded** ("Corner sets" above); `sim/dco/records.json` carries the executing worker's PDK stamp, model-library hash and simulator identity, and `sim/dco/worker-digest/` the worker image's cell-deck digest, which equals the installed deck. **Still open under 0003 §1 E (#2):** 1.98 V device-bias evidence for the 15 held points, the STA grading-set definition, and approval of the grading grids |
| O2 | Is a ≈170-tap delay line affordable in the 2 mW budget and area | Characterize one tap and a 16-tap segment extracted; extrapolate; revisit row 6b range or add a coarse counter |
| O3 | DCO tuning range and fine LSB actually achieved by the chosen structure at each corner | SPICE sweep of the DCO code over C27+skew, pre- then post-layout |
| O4 | PI gains and word widths | Behavioural loop model (see `placement-constraints.md` for the layout side); gains must meet rows 7, 9, 10 over the DCO gain spread from O3 |
| O5 | Calibration of equivalent noise injection to device thermal noise | Compare an ngspice small ring with injected noise against a published or analytical ring-oscillator phase-noise estimate |
| O6 | Pinned harness reference from a sibling (for example `sky130-modexp`) | Tracked in #3; recorded in `reuse.lock.json` there, not here |
| O7 | Path from extracted placed-block parasitics into ngspice | See `placement-constraints.md` § Extraction hand-off |
