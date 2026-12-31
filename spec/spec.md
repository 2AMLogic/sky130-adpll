# Target specification

**Status: Partially Ratified on merge of [decision 0005](decisions/0005-group-a-ratification.md).**
Only the design requirements listed there take effect when the EE and market
keys pass at the ratification PR's head and it merges. All other clauses stay
**Proposed**. Each row names the evidence needed to grade it. The pre-layout
DCO screen bears on rows 1, 1f, 2 and 3 (see the notes under the table).

Tiers match the README table: **Target** = 200 MHz integer-N, **Fallback** =
100 MHz / 25 MHz fixed reference, **Stretch** = 400 MHz and fractional-N.
Integer-N must close before fractional-N influences the loop architecture.
The [README table](../README.md#target-specification) summarizes these
requirements. The claim boundaries below apply to both tables.

## Corner sets

Group A fixes the `sky130_fd_sc_hd` library, the 1.62 V minimum and 1.80 V
nominal supply as design inputs, and −40 °C to +125 °C die temperature for
test planning. The full 1.80 V ±10 % range (1.62 – 1.98 V) and grading grids
are Proposed. Group A covers C27 and C27+skew for planning and only the
three runnable C5 points for iteration smoke.

| Set | Definition | Used for |
|---|---|---|
| **C27** | process {SS, TT, FF} × VDD {1.62, 1.80, 1.98} × T {−40, 25, 125} °C | every recorded, graded result |
| **C27+skew** | C27 plus SF and FS process at the same VDD/T grid | DCO and TDC cell-level SPICE (ring duty cycle and delay-line linearity depend on N/P skew) |
| **C5** | TT/1.80/25, SS/1.62/125, SS/1.62/−40, FF/1.98/−40, FF/1.98/125 | iteration smoke only; never a recorded result. Only the first three points are used: both FF/1.98 V points are held under [decision 0003 §1 E](decisions/0003-spec-ratification.md) ([0004 §3.5](decisions/0004-key-review-reconciliation.md)) |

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
All rows are **Proposed** except for the clauses marked **group A**, effective
on merge of 0005. Row 11 and its receiver-budget hold are detailed below.

| # | Parameter | Min | Typ | Max | Grading condition | Corners | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | Output frequency (Target) | 200 MHz at every corner | 200 MHz | — | Locked, N set for 200 MHz | C27 | post-layout loop sim |
| 1f | Output frequency (Fallback) | 100 MHz at every corner | 100 MHz | — | fref = 25 MHz, N = 4 | C27 | post-layout loop sim |
| 1s | Output frequency (Stretch) | 400 MHz at every corner | 400 MHz | — | fref = 25 MHz or 50 MHz, N = 16 or 8 | C27 | post-layout loop sim |
| 2 | DCO tuning range | 150 MHz | — | ≥ 300 MHz | Open-loop sweep of full code; the range must contain 200 MHz with ≥ 20 % margin on both sides at every corner (so process spread cannot push the lock point to a code limit) | C27+skew | DCO cell SPICE, post-layout |
| 3 | DCO frequency resolution (fine LSB, after dither) | — | 0.05 % of f (100 kHz at 200 MHz) | 0.1 % of f | Mean frequency step between adjacent fine codes, measured over the whole fine range | C27+skew | DCO cell SPICE |
| 4 | Reference input frequency (**group A**: ideal stimulus only) | 10 MHz | 25 MHz | 50 MHz | Test stimulus: an ideal source at the block boundary, 50 % duty, ≤ 1 ps rms jitter. Tolerance to a real source's duty and jitter is open (O9) | n/a (boundary) | testbench |
| 5 | Multiplication N (integer-N, Target) | 4 | 8 | 20 | N = fout / fref, integer, fout = 200 MHz | C27 | RTL + loop sim |
| 5f | Multiplication (Fallback) | fixed N = 4 | N = 4 | fixed N = 4 | fref = 25 MHz fixed | C27 | RTL + loop sim |
| 5s | Multiplication (Stretch) | integer 8 | — | fractional-N (sigma-delta, 1/2^k step; k open, O11) | Not designed until integer-N closes; no fractional ratio or range is claimed | C27 | — |
| 6 | Phase detector | — | multi-bit TDC (delay line of `hd` cells) | — | See decision record | — | — |
| 6a | TDC resolution (one LSB) | — | ≤ 40 ps | ≤ 60 ps | Mean per-tap delay under the extracted layout, with the DCO running | C27+skew | TDC cell SPICE, post-layout |
| 6b | TDC range | ≥ 1 DCO period at the slowest corner (see note) | 1 DCO period | — | Linear range; systematic DNL ≤ 1 LSB over C27+skew at nominal local devices. Random mismatch DNL is not graded; it is open item O10 ([0004 §3.4, §4.6](decisions/0004-key-review-reconciliation.md)) | C27+skew | TDC cell SPICE, post-layout |
| 7 | Loop bandwidth | fref / 100 | fref / 50 | fref / 20 | Closed-loop −3 dB of the linearised model, then confirmed from step response | C27 | behavioural model, then loop sim |
| 8 | Loop filter (**group A**: PI structure only) | — | digital PI: proportional gain Kp = 2^-a, integral gain Ki = 2^-b, power-of-two shifts | — | Structure fixed; values set by the behavioural model | — | behavioural model |
| 8a | Word widths (initial) | — | phase error 9 b signed, integrator 24 b, DCO code 12 b (coarse 6 b + fine 6 b) + 2 b sigma-delta dither | — | Re-derived when O4 closes; any change is a spec change | — | behavioural model |
| 9 | Lock definition | — | \|phase error\| ≤ 4 TDC LSB for 64 consecutive reference cycles, and `lock` asserted | — | Starting from reset, DCO at mid-code. Each qualifying cycle needs a fresh valid in-window result. | C27 | RTL sim, loop sim |
| 10 | Lock time | — | ≤ 20 µs | Target ≤ 20 µs, Fallback ≤ 100 µs, Stretch ≤ 5 µs | Reset release to first `lock` assertion, independently qualified as in the note below. Reject an assertion before qualification; record the first independently qualified window's elapsed time. Worst case over starting codes at each reference → output pair (MHz). Target (200/N) → 200 for every integer N from 4 to 20. Fallback 25 → 100 (N = 4). Stretch 25 → 400 (N = 16) and 50 → 400 (N = 8). [0004 §4.5](decisions/0004-key-review-reconciliation.md) | C27 | RTL sim, loop sim |
| 11 | Period jitter (rms) | — | ≤ 1 % of output period (≤ 50 ps at 200 MHz) | ≤ 1 % at every corner (Fallback ≤ 1 % of the 100 MHz period, ≤ 100 ps; Stretch ≤ 0.5 %) | Method in "Jitter method" below; post-layout only. The Fallback allowance is [0004 §3.7](decisions/0004-key-review-reconciliation.md) | C27 | post-layout transient noise |
| 11l | Long-term jitter (informational) | — | reported, not graded, with its observation interval | — | Same method; 100-cycle accumulated jitter, its interval stated beside the value: 500 ns at 200 MHz, 1 µs at 100 MHz, 250 ns at 400 MHz | C27 | post-layout transient noise |
| 12 | Supply (**group A**: single rail, minimum and nominal only) | 1.62 V | 1.80 V | 1.98 V | Single 1.8 V core supply, `hd` cells only | C27 | — |
| 13 | Power | — | ≤ 2 mW | ≤ 2 mW (Fallback ≤ 5 mW, Stretch ≤ 1 mW) | Average supply current × VDD with the loop locked at the tier's frequency: the whole block (DCO + detector + digital, including any output divider), at the external `clk_out` load declared under [0003 §1 C](decisions/0003-spec-ratification.md), with output frequency, load and rail reported beside each value ([0004 §3.9](decisions/0004-key-review-reconciliation.md)) | C27 | post-layout transient |
| 14 | Implementation (**group A**: HD standard cells only) | standard cells only, no custom analog | | | Netlist contains only library cells; a hand-drawn cell is a spec change | — | netlist audit |
| 15 | Signoff (**group A**: DRC and LVS gates only) | DRC clean, LVS clean, STA and post-layout re-verified | | | Through `klt` | — | layout flow |

Note on 6b: range is stated relative to the DCO period at the *slowest* corner
(about 6.7 ns if the slow-corner DCO is at its 150 MHz floor). For the full
line, the tap count is set by the *fastest* tap corner, because one count
must cover that period at every corner of
[0003 §2](decisions/0003-spec-ratification.md). About 170 taps
(6,666.7 ps / 40 ps) is the typical-corner count at row 6a's typical
limit; 0003's worked example gives 191 taps at its typical 35 ps and 251 at
its fastest 26.6 ps before allowances, and sizes the line at 251.
For a hybrid, the fine line covers the coarse interval and the combined
counter/fine code map must cover the period continuously through rollover
at every required corner. The area and power of the sized TDC are the
main risk to row 13 and open item O2.

Note on 6a: ≤ 40 ps typical and ≤ 60 ps maximum together allow a
worst-to-typical delay ratio of at most 60 / 40 = 1.5 for a tap at the typical
limit. Each limit applies to its measured delay on its own; the ratio is a
diagnostic that V1 reports (0003 §2), not a further limit. Any change to the
pair is the operator's ([0004 §4.3](decisions/0004-key-review-reconciliation.md)).

For rows 9 and 10, qualification alone takes 64 / fref with a valid in-window
sample every reference cycle. That is 6.4 µs at 10 MHz, 2.56 µs at 25 MHz and
1.28 µs at 50 MHz. The grader independently counts consecutive qualifying
reference cycles. A missing, invalid, stale or out-of-window result restarts
qualification. At the first `lock` assertion the count must be at least 64,
including the asserting cycle. An early assertion fails even if a later
window qualifies. Record elapsed cycles and accepted samples at first
assertion, and the elapsed time from reset release to the first assertion
and to the end of the first independently qualified window (its 64th
qualifying cycle). Both times must meet the row 10 deadline. A missing assertion or
qualification timeout fails. The joint lock decision (0003 §1 D) requires
the detector predicate, phase window in ps and reset-to-lock time for each
operating point and 0003 §2's physical acquisition criteria for
detector-selection evidence.

Note on rows 1, 1f, 2 and 3: the pre-layout screen of `design/dco.v`
(`sim/dco/README.md`: simulated, ideal wires, 10 fF on `clk_out`, 30 of the
45 C27+skew points, eight code pairs) gives a sampled range of
236.3–1326.2 MHz. No sampled code runs at or below 200 MHz, and the sampled
range misses row 2's lower end. The sampled adjacent fine step is
−0.014 % to +0.515 % from static codes without dither. The 29 positive steps
exceed row 3's numerical 0.1 % threshold, and the one negative value changes
sign at a finer timestep. The full range and after-dither grade remain O3's.
The rows stay Proposed, held under 0003 §1 C
([0004 §4.1, §4.2](decisions/0004-key-review-reconciliation.md)).

## Claim boundaries

The table states design requirements. None of them is a delivered capability
([0004 §3.10](decisions/0004-key-review-reconciliation.md)).

- **Receiver (row 11, Proposed).** No receiver of `clk_out` is named. No tier's jitter
  limit is derived from a receiver's timing budget, and no compatibility with
  any receiver, interface standard, converter clock or link clock is claimed.
  The operator's hold of 2026-12-23
  ([ruling](https://github.com/2AMLogic/sky130-adpll/pull/247#issuecomment-8016387897))
  holds record 0003 and row 11 until a named receiver's timing budget
  justifies the 100 ps Fallback limit.
- **Output frequency (rows 1, 1f, 1s).** None is claimed until the loop is
  shown locked, with its output loaded, at every corner of that row. The
  open-loop DCO screen establishes no locked output.
- **Reference and N (rows 4, 5, 5f, 5s).** The only source considered is row
  4's ideal stimulus. No real-source duty or jitter tolerance is claimed (O9).
  The pairs still to be verified are: Target, integer N = 4 to 20 with
  fref = 200 MHz / N (50 MHz down to 10 MHz); Fallback, 25 MHz with N = 4;
  Stretch, 25 MHz with N = 16 and 50 MHz with N = 8. No pair is supported yet.
- **Fractional-N (row 5s).** No smallest ratio step and no usable output range
  is claimed (O11).
- **Loop and lock (rows 7, 9, 10).** A tier's bandwidth, lock window in ps and
  reset-to-lock time are claimed only together, at a stated reference. For
  the multi-bit TDC, row 9 accepts signed codes −4 through +4. Row 6a limits
  the mean tap delay, while the widths of the accepted bins can vary. The TDC
  window stays held until the signed code map and bounded transitions from
  the extracted phase sweep establish both edges in ps at each operating point.
  [0004 §4.5](decisions/0004-key-review-reconciliation.md)
- **Long-term jitter (row 11l).** No comparison with another part is claimed.
- **Supply and temperature (row 12, corner sets).** Temperature is the
  simulated device (die) temperature. No ambient-temperature or package rating
  is claimed. No operation at 1.98 V is claimed while those points are held.
- **Power (row 13).** No power advantage over any other part is claimed. Row
  13's boundary is the whole block, which may differ from a vendor's per-PLL
  current.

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
  Every reported long-term value states its observation interval: 100 cycles
  is 500 ns at 200 MHz, 1 µs at 100 MHz and 250 ns at 400 MHz. Compare it only
  with a figure taken over the same interval.
- **Convergence check.** A result is only recorded if halving the seed count
  moves the pooled value by less than 5 %.
- **Supply noise.** Graded runs use a quiet ideal supply; a separate
  supply-noise sensitivity run is informational.

## Open items

Each names the measurement that settles it. None is settled by guessing a number.

| ID | Question | Settled by |
|---|---|---|
| O1 | Which PDK corner files implement C27 / C27+skew for `sky130_fd_sc_hd` | **File mapping recorded** ("Corner sets" above); `sim/dco/records.json` carries the executing worker's PDK stamp, model-library hash and simulator identity, and `sim/dco/worker-digest/` the worker image's cell-deck digest, which equals the installed deck. **Still open under 0003 §1 E (#2):** 1.98 V device-bias evidence for the 15 held points, the STA grading-set definition, and approval of the grading grids |
| O2 | Is a TDC sized by [0003 §2](decisions/0003-spec-ratification.md) affordable in the 2 mW budget and area: a full line sized by the fastest tap (191 to 251 taps before allowances in the worked example) or a hybrid sized by the coarse interval and fine-line span through rollover, with continuous coverage of the slowest DCO period at every C27+skew corner | Characterize one tap and a 16-tap segment extracted; extrapolate using each implementation's tap load, including any counter and readout. A V1 result may size a detector; it may exclude an architecture only under [0004 §3.6](decisions/0004-key-review-reconciliation.md) |
| O3 | DCO tuning range and fine LSB actually achieved by the chosen structure at each corner | SPICE sweep of the DCO code over C27+skew, pre- then post-layout |
| O4 | PI gains and word widths | Behavioural loop model (see `placement-constraints.md` for the layout side); gains must meet rows 7, 9, 10 over the DCO gain spread from O3 |
| O5 | Calibration of equivalent noise injection to device thermal noise | Compare an ngspice small ring with injected noise against a published or analytical ring-oscillator phase-noise estimate |
| O6 | Pinned harness reference from a sibling (for example `sky130-modexp`) | Tracked in #3; recorded in `reuse.lock.json` there, not here |
| O7 | Path from extracted placed-block parasitics into ngspice | See `placement-constraints.md` § Extraction hand-off: a round trip on a small ring within a tolerance declared before the run. A V1 result may exclude an architecture only after that round trip passes on the same route, or with a stated extraction-accuracy bound ([0004 §3.6](decisions/0004-key-review-reconciliation.md)) |
| O8 | The DCO's (and, once selected, the detector's) placement region rectangles, tap order and expected pitch, and the `klt` / OpenROAD mechanism that enforces them | The first constrained placement (#29) and its passing checks after placement and routing; until then only the approach of `placement-constraints.md` is put forward ([0004 §3.1](decisions/0004-key-review-reconciliation.md)). A TDC candidate layout built before detector selection (0003 §5 step 2) still declares and checks its own placement values. [Placement-feature smoke evidence on main](https://github.com/2AMLogic/sky130-adpll/blob/c3a74244b80b2d77a108ad1b525f06c2373870ea/flow/placement-features/README.md) verifies region enforcement and fixed order in the pinned klt 0.10.10 wheel at the place stage. The PLL's placement inputs, mechanism and post-route check remain open |
| O9 | The duty range and the reference-jitter statistic and interval under which each claimed reference/output pair acquires and stays locked | A source-compatibility bench per 0003 §1 A, with acquisition and sustained-lock evidence at those limits for each pair, in the joint lock decision of 0003 §1 D ([0004 §4.4](decisions/0004-key-review-reconciliation.md)) |
| O10 | Random tap-mismatch DNL and yield of the delay line, which row 6b's systematic figure does not cover. Applies only if the multi-bit TDC (B1) is selected | Monte Carlo mismatch on the extracted line over C27+skew, with sample count, seeds, estimator, confidence level, limit and a deterministic negative control declared before the run, reported by `klt yield` (T1 item 6); owned by the detector decision of 0003 §2 ([0004 §4.6](decisions/0004-key-review-reconciliation.md)) |
| O11 | Fractional-N resolution and range: `k` in the `1/2^k` ratio step, the smallest supported output step in Hz for each reference, and the usable ratio and output range | The release record for row 5s that [0003](decisions/0003-spec-ratification.md) calls for, after integer-N closes ([0004 §3.10](decisions/0004-key-review-reconciliation.md)) |
