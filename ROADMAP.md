# Roadmap

sky130-adpll is a standard-cell-only all-digital PLL on SkyWater sky130 (DCO,
phase detector, digital PI loop filter, divider, lock detect), built to push
the open digital flow through placement-dependent timing. It is driving
toward a 200 MHz integer-N loop whose DCO and phase detector are placed under
explicit constraints, extracted and graded post-layout across PVT, with every
jitter number carrying its method, and toward T1 on the `klt signoff`
checklist. Every number in the spec is still a Proposed target, not a result.

Status as of 2026-12-21, `main` @ `7a2bb5b`.

This file orders the work. [`WORK_PLAN.md`](WORK_PLAN.md) is the
machine-generated view of label state, not direction. The verdict of record
is [`manifests/sky130-adpll.signoff.json`](manifests/sky130-adpll.signoff.json);
the scope put to the operator is
[`spec/decisions/0003-spec-ratification.md`](spec/decisions/0003-spec-ratification.md);
the gap tracker is #6. The Now list is a point-in-time view of the tracker:
regenerate it against the tracker, do not hand-maintain it.

## Where it stands

On the README's ladder (spec ratified → loop modelled and RTL verified → DCO
and TDC characterized post-layout → … → measured silicon) the block is still
before the first rung: `spec/spec.md` and decision records 0001 to 0003 all
read **Proposed**, and the README keeps its DRAFT marker.

Done and evidenced on `main`:

- **Spec proposed** (#9): [`spec/spec.md`](spec/spec.md) (parameter table,
  corner sets C27 / C27+skew / C5, jitter method, open items O1–O7),
  [`spec/placement-constraints.md`](spec/placement-constraints.md), decision
  record `0001`.
- **Phase-detector comparison** (#20): decision record `0002`. It recommends
  ratifying neither detector on present evidence and carries the multi-bit
  TDC as a placeholder baseline.
- **Ratification scope written** (#19, PR #149, merged 2026-12-04): decision
  record `0003`. It puts group A (rows 4, 8, 12, 14, 15 and the placement
  inputs) forward, holds groups B to F, defines the two-stage detector
  selection and the bounded V0–V3 plan, and in §5 orders the downstream work.
- **Digital RTL** (#34): loop filter, divider, lock detect, DCO code path and
  `adpll_top` under `rtl/`, with the phase detector left as a port boundary
  (`fb_clk`, `pd_err`, `pd_valid`). Cocotb suites with negative controls run
  in CI ([`verification/`](verification/README.md)).
- **Synthesized netlist** (#49, #69): `flow/adpll/records/adpll_top_synth.v`,
  515 `sky130_fd_sc_hd` leaf cells, byte-reproducible with the pinned klt
  0.10.10 ([`flow/adpll/README.md`](flow/adpll/README.md)).
- **Gate-level functional re-run** (#70, #114): the `top` suite runs on that
  netlist, zero-delay, with the graded netlist's sha256 recorded and checked
  ([`verification/gate-level/README.md`](verification/gate-level/README.md)).
  [Digital pre-layout STA](flow/adpll/sta/timing.md) separately reports both clock
  domains and the divider limit at ten Liberty corners. SDF and post-layout
  timing remain open.
- **DCO structural netlist** (#48): `design/dco.v`, library cells only,
  provisional until cell SPICE (O3). There is no phase-detector netlist.
- **Pinned environment and smoke runs** (#10): `flow/smoke/`, `sim/pdk-smoke/`.
- **Placement features in the pinned klt** (#251): region enforcement and fixed
  ordered placement are present in 0.10.10, checked on the smoke netlist at the
  place stage only ([`flow/placement-features/`](flow/placement-features/README.md)).

Not on `main`: any DCO or TDC SPICE record, any layout, any locked-loop,
extracted or post-layout result, any jitter number.

T1 checklist (`klt signoff`, klt 0.10.10). The manifest is now mixed-signal
(#175), so each item is graded once per partition: 5 of 22 met.

| Item | Analog (DCO, TDC) | Digital (loop) | Evidence or gap |
|---|---|---|---|
| 1 Design sources | unmet | met | `manifests/item1.attestation.json`; no analog-partition sources attested |
| 2 Layout | unmet | unmet | #29 |
| 3 DRC clean | unmet | unmet | #30, needs item 2 |
| 4 LVS clean | unmet | unmet | #31, needs items 1 and 2 |
| 5 Corner verification vs a ratified spec | unmet | unmet | no issue; needs a ratified spec (#2) |
| 6 Monte Carlo for statistical claims | unmet | unmet | no issue |
| 7 Post-layout verification | unmet | unmet | no issue; needs items 2 and 5 and the O7 extraction path |
| 8 Characterization report | unmet | unmet | no issue; needs items 5–7 |
| 9 Testbenches shipped | met | met | `manifests/item9.attestation.json`; includes the DCO screen bench (pre-layout, partial, sampled misses on rows 2, 3); TDC benches not in it (#52) |
| 10 Repo hygiene | met | met | `manifests/item10.attestation.json` |
| 11 Power delivery | unmet | unmet | #33, needs items 2 and 4 |

## Now

One item is in flight; everything else open is held (see Blocked and waiting).

1. **O1 corner mapping and the bounded DCO screen** (#51, PR #235). The PR
   records the O1 corner-file mapping in `spec/spec.md` and a pre-layout DCO
   screen under `sim/dco/` at the C27+skew points decision 0003 §1 E leaves
   runnable. Its own summary reports that the provisional ring in
   `design/dco.v` misses rows 2 and 3 at every screened point; that is a
   pre-layout, partial-coverage finding, O3 stays open and no number changes.
   The PR is Judge-approved and held for ratification keys because it edits
   `spec/spec.md`. Done when it merges with #51's acceptance criteria met.

## Next

- **Act on the DCO screen.** If #235 lands as described, the ring topology or
  the row 2 / row 3 targets need a decision; 0003 §1 C already holds the
  oscillator topology, output frequency and power rows for that reason. The
  decision is the operator's, tracked on #2; an agent does not relax a number
  to make the ring pass. No issue is filed for a revised ring.
- **Stage 1 of the detector comparison (V0–V3)**, per 0003 §2 and §5.1: V0
  model coverage under O1, then the exploratory tap and 16-tap segment bench
  on one V1 corner grid, the hybrid sizing (V2) and the behavioural loop
  model with acquisition tests (V3, O4). No issue is filed for V1–V3; see the
  first open question before filing one.

## Later

Ordered by 0003 §5; each waits on the step before it.

- **Stage 2 evidence for a named candidate** (0003 §5.2): integrate the
  detector with the DCO and controller, a candidate placement and route under
  #29's constraints, O7 extraction, and closed-loop benches for locked 200 MHz
  jitter and whole-block power. Needs a separate operator authorization.
- **A top-level netlist carrying the selected detector and the DCO**, and the
  analog-partition half of item 1. No issue exists; #29 notes that clearing
  #2 without one re-dispatches a builder onto the same gap.
- **TDC cell benches** (#52, rows 6a and 6b): only if the operator selects
  the multi-bit TDC and its netlist has landed.
- **Production layout** (#29, item 2), then **DRC, LVS, power delivery**
  (#30, #31, #33; items 3, 4, 11).
- **Extraction hand-off into ngspice (O7)** and **jitter evidence (rows 11,
  11l; O5)**: how the equivalent noise injection is calibrated to device
  thermal noise is still open.
- **Items 5–8.** None has an issue, and none should be filed before the spec
  is ratified.

## Blocked and waiting

- **Spec ratification and binding detector selection** (#2, `loom:operator`,
  `loom:very-important`). Only the operator ratifies and only the operator
  selects the detector (0003 §3 to §5). Every item below traces back to it.
- **PR #235** waits on the EE ratification key at its head; the market key is
  posted.
- **#29** (layout): parked on #2 and on 2AMLogic/klayout-tools#6897, which
  stays open for the batch workers; also needs the integrated netlist and the
  pin bump above.
- **#30, #31, #33**: after #29's routed layout.
- **#52**: parked on #2; closes as not planned if bang-bang is selected.
- **1.98 V operating points**: on hold under 0003 §1 E until device-bias
  model coverage is shown or the operator revises the rail.

## Not planned

- The reference oscillator, any analog loop element, any hand-drawn cell
  ([README](README.md) scope; [CLAUDE.md](CLAUDE.md)).
- Fractional-N and 400 MHz before integer-N closes; they are stretches.
- Relaxing a Proposed or ratified number to make a result pass.
- V4 of the validation plan (ngspice transient-noise confirmation), which
  0003 excludes until it has its own estimate and approval.
- Installing separate reviewer trees in this repo (#18, closed as not planned).

## Open direction questions

1. Decision 0003 merged on 2026-12-04 and the triage note on #2 (2026-12-06) says its veto window closed, yet 0003, `spec/spec.md` and the README still read Proposed: is group A of 0003 ratified, and should the Status lines and the README DRAFT marker now be changed?
2. Is option A's bounded V0–V3 plan (0003 §2) authorised to run, so that issues for V1, V2 and V3 can be filed, or does it wait on a further ruling on #2?
3. If PR #235's finding holds (the provisional ring misses rows 2 and 3 at every screened point), should the next step be a redesigned DCO ring against the current targets, or a revision of the row 2 / row 3 targets and the 100 MHz fallback?
4. Should a top-level netlist that instantiates the DCO with a placeholder detector be built before binding detector selection, or only after it, given that #29 names the missing netlist issue as a gap?
5. Should the 1.98 V supply endpoint stay in the grading grids pending model-coverage evidence, or be revised now (0003 §1 E)?
