# 0003 — Spec ratification: the scope proposed for operator approval

- **Status: Proposed.** Not ratified. Only the operator ratifies; an agent
  must not change this line to Ratified.
- Issue: #19 (child of #2). Spec tracker: #2 (an issue, not a PR).
- Authorization: operator ruling on #2, 2026-10-24, attended fleet:decide
  round 20261024-r1, Q10 option 1 — open the ratification PR; the operator
  ratifies, agents do not.
- Records in scope, as of `ba95b1c` (2026-11-22): [`../spec.md`](../spec.md),
  [`0001-target-spec.md`](0001-target-spec.md),
  [`0002-phase-detector-comparison.md`](0002-phase-detector-comparison.md),
  [`../placement-constraints.md`](../placement-constraints.md).
- **Unchanged by this record:** every spec number, every `Status: Proposed`
  line in the records above, and the README draft status.
- **Amended by [`0004-key-review-reconciliation.md`](0004-key-review-reconciliation.md)
  (Proposed).** Operator ruling on #2, 2026-12-23: do not ratify yet. The
  scope in §1 is **not ratified**. 0004 §3 supersedes the
  `placement-constraints.md` and O2 rows and the corner-set row of §1 A, the
  smoke-provenance sentence of §1 E, the Fallback-allowance sentence of §1 F
  and the exclusion rule of §2 stage 1; 0004 §4 holds findings E5, E6, E7, M2,
  M3 and the random-mismatch half of E8 under named gates. The text below is otherwise as merged at
  `3aa3348b`. Section 4's clause named the PR that carried this record
  (#149, merged 2026-12-04); it ratifies nothing through any later PR, and
  final ratification is the operator's act on #2.

## Context

0001 proposed the target spec and asked the operator to confirm or choose the
phase detector. The operator asked for an evidence-led comparison first; 0002
delivered it and recommends that neither detector be ratified on the present
evidence. This record puts the reference, loop, supply, implementation and
physical-verification requirements in §1 A to the operator. The remaining
groups identify the choices or evidence needed before the operator can bind
those requirements. All values refer to the source records at `ba95b1c`.

## 1. Scope proposed for ratification

Option A puts group A forward as written and authorizes the bounded plan in
§2. Group B contains the phase-detector choice. Groups C through F stay
**Proposed** under every detector option.

### A. Numeric and architecture targets outside the phase-detector fork

| Record | What is put forward |
|---|---|
| `spec/spec.md` corner sets | Use C27 and C27+skew to plan SPICE sweeps and C5 for iteration smoke. Approval of the grading grids stays in §1 E pending O1. |
| `spec/spec.md` rows | `4` reference stimulus, `8` digital PI structure, `12` single core rail with 1.62 V minimum and 1.80 V nominal as design inputs, `14` standard-cell design rule, `15` DRC and LVS acceptance gates. Section 1 E holds row 12’s maximum and C27 grading, and row 15’s STA and post-layout re-verification clauses. |
| `spec/spec.md` open items | O1, O4 and O7 remain evidence gates. O6 has a recorded pin for the operator to accept. O2 belongs to §1 B, O3 to §1 C and O5 to §1 F. |
| `0001-target-spec.md` decisions | 1 HD library, row 12 minimum and nominal supply, and −40 to +125 °C die temperature for test planning (maximum supply and grading grids held in §1 E), 4 digital PI with shift gains and integer-N first (bandwidth held in §1 D), 6 placement |
| `placement-constraints.md` | Pin the region rectangles, tap order and expected pitch as hashed inputs to the placement check. Archive passing checks after placement and routing with the result. O7 covers the extraction hand-off. |

| Open item | Evidence or decision due |
|---|---|
| O1 | Which PDK corner files implement C27 / C27+skew for `sky130_fd_sc_hd` |
| O2 | Whether a ≈170-tap delay line is affordable in the power budget and area *(phase-detector-coupled; §2)* |
| O3 | DCO tuning range and fine LSB actually achieved at each corner *(DCO-topology-coupled; §1 C)* |
| O4 | PI gains and word widths |
| O5 | Calibration of equivalent noise injection to device thermal noise |
| O6 | The `referenced` harness entry pins `2AMLogic/sky130-modexp@18f4d8f` and lists the DUT helper, cocotb suite, record checker and gate-level paths. The operator can accept that reference and its documented local differences, including the ADPLL runner and zero-delay `UNIT_DELAY`. [Harness reuse record](../../reuse.lock.json) |
| O7 | Path from extracted placed-block parasitics into ngspice |

For row 4 the testbench supplies a 10–50 MHz reference at the on-chip
boundary, typically 25 MHz, at 50% duty and ≤1 ps RMS source jitter.
For example, a host SoC could supply 25 MHz with N = 8 or 50 MHz with
N = 4 for the proposed 200 MHz output.
Section 6 measures the ideal stimulus at the DUT pin `ref_tb.dut.ref_clk`.
Duty-cycle tolerance and the jitter a locked loop can tolerate from a real
source are open. A source compatibility claim needs a duty range, a jitter
statistic and observation interval, and evidence of acquisition and sustained
lock at those limits for each claimed reference/output pair (§1 D).

Row 12 requires the controller, DCO and detector to share one core supply.
The 1.62 V minimum and 1.80 V nominal set the design and test voltages.
The smoke deck drives one HD inverter into 10 fF at 1.80 V and 27 °C.
The controller RTL exposes the DCO and detector through signal ports.
To claim block operation at 1.62 V, trace power and ground across all three
partition boundaries to the common supply and return in the integrated netlist.
For a digital gate-level Verilog reference, declare each HD metal supply and
return pin in the LVS request’s `options.power_connectivity.expected_nets`.
Take the intended net names from the integrated reference. For example, a
design with rails named `VDD` and `VSS` maps `VPWR` to `VDD` and `VGND` to
`VSS`. Cite the request map alongside the passing LVS report. Require
`power_connectivity.status` to be `match` and its `expected_nets` to match
the request. Compare the required pins from the instantiated HD masters to
the report’s `power_pins` and require an empty `unchecked_expected_pins`.
Use the extracted instance connections to confirm coverage of each required
metal pin on each instance. A missing or excluded required pin leaves rail
identity unverified. [KLT v0.9.2 power-connectivity report](https://github.com/2AMLogic/klayout-tools/blob/v0.9.2/src/klayout_tools/lvs_power.py#L796-L824)

For an analog SPICE reference, require a passing comparison whose
`net_correspondence` pairs every declared rail with its intended reference net.
Run the integrated, loaded design at 1.62 V with the reference and divider
for the claimed tier.
Show acquisition and sustained lock at the claimed output under the predicate
in §1 D. Record the design and tool revisions, executing PDK and models (§1 E),
applied voltage, process, die temperature and measured result for each run.
A temperature-range claim also needs passing endpoint runs at −40 and +125 °C.
[Smoke deck](../../sim/pdk-smoke/inv_tb.spice) · [Smoke conditions](../../sim/pdk-smoke/request.json)

Row 14 requires HD standard cells. The available netlists cover the synthesized
controller and structural DCO. Whole-block conformance awaits a leaf-cell
audit of the integrated netlist, including the selected detector, against the
pinned HD library.

For row 15, run `klt drc` on the assembled routed ADPLL top, including its
partition boundaries. Require a fresh JSON report with `status: clean`.
Match `provenance.input.content_hash` to the layout being graded. From
that same report cite `provenance.deck.content_hash` and disclose
`coverage.deck_scope`, `coverage.layers_in_stream_without_rules` and
`coverage.rules_skipped`. [Signoff manifest, T1 item 3](../../manifests/sky130-adpll.signoff.json)

Cite the passing LVS report for each partition. For digital partitions include
the row 12 intended-net map and pin-coverage check. For analog partitions
include the rail correspondence.
Require top-level LVS or an equivalent hierarchical comparison
that matches every extracted interpartition signal net to the pins in the
integrated reference. Check bus bit order, including each controller tuning
bit at its DCO pin. A swapped pair fails even if both wires are continuous.
Group E holds structural power-delivery signoff until the integrated layout
has the item 11 evidence below.

### B. Phase-detector-coupled rows

These are written in multi-bit TDC terms and wait on the operator's choice in
§2; group A does not ratify them.

| Item | Why it is coupled |
|---|---|
| `spec/spec.md` row `6` | Phase detector: names the multi-bit TDC |
| `spec/spec.md` row `6a` | TDC resolution: one delay-line LSB |
| `spec/spec.md` row `6b` | TDC range: delay-line length |
| `spec/spec.md` row `8a` | Word widths: the 9-bit signed phase error assumes a multi-bit detector |
| `spec/spec.md` row `9` | Lock definition in TDC LSBs. Its approval stays with row 10 in §1 D, including under B1 |
| Open item O2 | The delay line's cost against rows 13 and 6b |
| `0001-target-spec.md` decision 3 | Phase detector: multi-bit TDC |

Rows 11 and 13 supply the proposed jitter and power criteria for comparing
detectors (0002 §1, C1 and C2). Selecting a detector leaves their holds in
place.

### C. Oscillator topology, output frequency and power (held)

`0001` decision 2 proposes a variable-stage-count ring with a tap mux.
The committed `design/dco.v` closes a fixed five-stage ring and uses
binary-weighted parallel `einvp_1` banks for coarse and fine tuning. Its
output buffer follows the ring directly. In `rtl/adpll_top.v`, the divided
clock feeds the phase detector. The direct output requires a 10 ns ring
period for the 100 MHz Fallback. Row 2 calls for tuning coverage down to
150 MHz. Whether the ring also reaches 100 MHz awaits the O3 sweep.

Each tuning bank has 63 identical drivers on an adjacent `inv_2` stage.
One fine-code increment therefore adds the same nominal drive as a coarse
increment. The actual frequency steps depend on the stage loads. Before
spending the V1 grid, check O3 for the measured fine-code transfer, including
the effect of 2-bit dither against row 3’s 0.1% maximum mean step. Report
the minimum signed frequency step across each coarse carry, including the
fractional codes where dither clips at fine code 63. Give V3 the measured
local gain and usable monotonic code range along with the worst step and DNL.
Flag missing transfer data. V3 also needs the timing of output edges when
the tuning banks switch (§2, stage 1). The topology decision
must reconcile 0001’s tap mux and `ebufn` proposal with the fixed ring and
inverting banks.

| Item | Evidence for the operator's next decision |
|---|---|
| `0001-target-spec.md` decision 2, `spec/spec.md` rows `2` and `3`, O3 | Name the implemented topology and revision. Sweep its full tuning code over C27+skew before and after layout, including row 2's ≥ 20 % margin on both sides of 200 MHz and row 3's fine step. |
| Rows `1` and `5` (Target) | Show 200 MHz within the characterized range and verify the locked post-layout output with the specified reference and integer ratios over C27. The inverter smoke record does not characterize the loaded ring. |
| Rows `1f` and `5f` (Fallback) | Use the O3 sweep to check 100 MHz on the existing direct output. If its tuning range falls short, identify the circuit change needed, such as extended tuning or an output divider. Document the feedback and output ratios separately and verify a locked 100 MHz **at the output** after layout from 25 MHz (`fout/fref = 4`) at every C27 corner. |
| Row `13` (Target and Fallback clauses) | Measure whole-block supply power with the loop locked at the corresponding output frequency over C27, including the selected detector and any output divider. Section 1 E also holds the Stretch clause. |

The proposed frequencies, ratios and power limits stay available for design
comparisons. The operator can release each tier in a subsequent decision
record citing its implementation, supported reference/output pairs and
provisional results. Give the use-case basis for allowing 5 mW at the
100 MHz Fallback against 2 mW at the 200 MHz Target. Before V1, specify
the external capacitance at `clk_out` in fF from the intended receiver and
interconnect, or declare a numerical range if the tier covers several loads.
Use the same load for every detector in V1/V2 estimates and stage 2
measurements. For a range, test or bound power across that range. Report
the external load and rail with each result. Account separately for the
on-die feedback divider and internal wiring so each load is counted once.
Each tier’s jitter clause remains subject to §1 F.

### D. Closed-loop bandwidth and lock timing (held)

Row `7` and the bandwidth clause of `0001` decision 4 stay Proposed under
every detector option. At 25 MHz reference, fref/50 is a **500 kHz design
target** inside a proposed 250–1250 kHz acceptance interval. The top bench
drives the phase error and DCO clock independently, leaving the closed-loop
response unmeasured.

Release requires a pinned, runnable O4 sampled-loop model with the chosen
detector gain, O3 DCO gain per code, PI shifts, feedback ratio and loop
delay. State the stimulus amplitude and operating point, especially for a
bang-bang detector. Derive the first frequency where the magnitude of
the reference-phase to output-phase transfer falls to 1/√2 of its DC value.
Justify the lower endpoint against acquisition and noise tracking, and the
upper endpoint against sampled-loop delay and stability margin. Confirm
the response with closed-loop phase steps over C27. Report the −3 dB
frequency at 10, 25 and 50 MHz reference with the locked output frequency,
gains and corner for each supported configuration.

Row `10` ends at the first `lock` assertion, which row `9` defines in TDC LSBs
(group B). The RTL counts in-window samples on `pd_valid` and holds the count
on an invalid cycle. Even with one valid sample each cycle, at 10 MHz
qualification takes about 6.4 µs, above the 5 µs Stretch limit if
the full reference range applies to that tier. Rows `9` and `10` stay
Proposed under A, B1 and B2. A subsequent record must put the detector-specific
predicate, reference frequency for each tier and deadline to the operator
**together**, with acquisition evidence from reset over the specified starting
codes and corners. Give the phase window in ps at each operating point and
report reset-to-lock time separately from phase-step recovery.
To grade 64 consecutive reference cycles, demonstrate a valid result on
each cycle or specify how a gap interrupts qualification.
Include a gap after 63 accepted samples in the joint lock test and record
both elapsed cycles and accepted samples at first assertion.

### E. Stretch tier, model coverage and physical signoff (held)

| Item | Why it is held |
|---|---|
| `spec/spec.md` row `1s` | Binds 400 MHz at every corner; its implementing row `5s` reads "Not designed until integer-N closes" with no evidence column |
| `spec/spec.md` row `5s` | Held with `1s` until integer-N closes. For release, give the supported reference/output pairs, the usable fractional-N range, `k` in the ratio step `1/2^k`, and the smallest supported output step in Hz for each reference. |
| Stretch clauses of rows `11` (≤ 0.5 % jitter) and `13` (≤ 1 mW power) | Both require the locked 400 MHz output. Row 11 also requires the method in §1 F. Row 13 needs a whole-block power measurement at that operating point. |
| Corner sets C27 / C27+skew / C5 as an STA grading set, and the STA clause of row `15` | The installed `sky130_fd_sc_hd` liberty ships tt/ss/ff at T ∈ {−40, 25, 100} °C, V ∈ {1.28…1.95}: of C27's 27 points one (`tt_025C_1v80`) exists, and there is no SF/FS liberty. O1's answer for STA is therefore a definition change, not a file list |
| Row `15`, post-layout re-verification | Hold until O7 demonstrates the extraction round trip on a small ring within a stated tolerance. Archive placement checks. Verify body bias in each graded extracted deck and pass the routed controller regression as specified below. Rerun the extracted DCO tuning and selected detector benches, then the integrated loop for locked output, acquisition, jitter and whole-block power at each proposed tier and its applicable corners. Jitter grading also requires §1 F. |
| Structural power delivery for rows `12` and `15` | On the same routed revision, provide a passing `klt erc` supply check covering the common supply, return, routed layers and well/substrate ties. Each rail must be continuous across partitions and free of shorts. Archive the digital P&R result with `power.pdn: true` and a named `power.tapcell_master`. Apply §1 A to each partition on that revision. Cite each digital LVS request’s intended-net map with its passing report and verified metal-pin coverage, and each analog report’s rail correspondence. [Signoff manifest, T1 item 11](../../manifests/sky130-adpll.signoff.json) |
| Row `12` maximum, decision 1 upper supply and corner sets, O1 | The 1.98 V endpoint itself stays **Proposed**. Hold every 1.98 V SPICE point, including both FF/1.98 V points of C5. Approval of the complete C27 and C27+skew grading grids requires O1 evidence for the actual device biases or a separate operator decision revising the endpoint and affected grids. Report partial coverage explicitly. |

For row 15, record which device body terminals LVS compared with the
reference and which it treated as implicit or omitted. For each graded
extracted run, identify the deck used, trace each MOS body to its intended
well or substrate bias rail, and verify the body voltage at that run’s
supply and corner. A floating or misbiased body invalidates the run.
An unverified body keeps the post-layout clause open.

For the DCO and selected detector, archive the analog T1 item 7 `klt pex`
JSON reports. For each applicable spec row and corner, run the schematic
and extracted netlists of the same revision with the same stimulus, load,
process, supply and temperature. Record both values and their delta. Check
the extracted value against the row limit. A missing comparison keeps the
analog post-layout clause open. [Signoff manifest, T1 item 7](../../manifests/sky130-adpll.signoff.json)

Run the bit-exact controller suite on the routed gate-level netlist with
the SDF from the same routed revision and timing corner. Archive the
`klt functional-verification` report with `environment.sdf.annotated` set
to `true` and the simulator annotation log. Check that the intended
controller instances, cell delays and interconnect delays were annotated.
Release the digital post-layout re-verification clause only when that
coverage is verified and the suite passes. [Signoff manifest, T1 item 7](../../manifests/sky130-adpll.signoff.json)

At a rail-high inverter input the NMOS can see 1.98 V from gate to source.
The published 1.8 V NMOS model covers gate-source and drain-source voltages
up to 1.95 V. With that model, nine of the 27 C27 points lack a validated
high-rail basis. A revised grid would require an explicit operator decision.
[SKY130 device details, 1.8 V NMOS](https://github.com/google/skywater-pdk/blob/7198cf6471/docs/rules/device-details.rst#L11-L17)

The sibling sky130 PLL approved 1.62–1.98 V and a five-process grid at
−40/27/125 °C on open_pdks `c6d73a35`, and recorded cold-start simulations
at 1.98 V. Those runs establish what that PLL simulated. This ADPLL retains
its proposed 25 °C nominal point. The sibling adopted ±10% as an input
tolerance. Here the proposed upper endpoint also sets the voltage for V1.
The 1.62 V and 1.80 V inputs lie within the cited NMOS bias range. At
1.98 V, adopting the sibling’s convention would still leave V1 without a
validated high-rail model. Group E puts that endpoint and its test grid to
the operator together. The model limit alone establishes no silicon rating.
[Supply decision](https://github.com/2AMLogic/sky130-pll/blob/f81cf1793a14119f78d0b5d93154cbfa60240e80/spec/decision-records/DR-002-row1-supply-range-ratification.md) ·
[PVT grid](https://github.com/2AMLogic/sky130-pll/blob/f81cf1793a14119f78d0b5d93154cbfa60240e80/spec/decision-records/DR-003-corner-and-temperature-scope.md) ·
[Cold-start results](https://github.com/2AMLogic/sky130-pll/blob/f81cf1793a14119f78d0b5d93154cbfa60240e80/spec/decision-records/DR-005-pll-lock-cold-start-initial-conditions.md)

The 1.80 V inverter smoke ran on worker ngspice-46 with open_pdks
`c6d73a35`. Its ngspice-42 binary hash and model-library hash came from the
client, which used a different PDK revision. Following the GF180 PLL’s
cross-version quarantine, keep that smoke as a toolchain check. For grading,
V0 must map corners to model sections and record the executing simulator
version and binary hash, PDK revision, and model and cell-deck hashes.
Combining results from different builds requires an overlap check on the
ADPLL deck and quantity being compared. A subsequent decision must also
define the STA grading set.
[Inverter smoke](../../sim/pdk-smoke/records.json) ·
[GF180 DR-028](https://github.com/2AMLogic/gf180-pll/blob/afb6e8e0dd11fa9f35f9847f5b5722b6bafbff8f/spec/decision-records/DR-028-batch-executed-records-run-a-second-ngspice-version.md) ·
[GF180 DR-039](https://github.com/2AMLogic/gf180-pll/blob/afb6e8e0dd11fa9f35f9847f5b5722b6bafbff8f/spec/decision-records/DR-039-batch-job-image-signs-off-ngspice-46-and-the-wedge-probe-converges-on-it.md)

### F. Jitter method and dependent rows (held)

The entire jitter method in `spec/spec.md`, `0001` decision 5, O5, row `11`
(period jitter, all tiers) and row `11l` (informational 100-cycle jitter)
stay **Proposed**. The pooled standard deviation describes the edge times in
a simulated waveform. Its convergence across seeds cannot establish that
an injected stationary noise source represents device noise across a ring's
switching cycle. The gf180 PLL established an upper bound on random period
jitter using conservative source amplitudes and a transfer argument specific
to its circuit. Its result supplies no calibration for the sky130 ring.
[gf180 PLL decision DR-032](https://github.com/2AMLogic/gf180-pll/blob/1e87cacc7b6148ca0f28346eb07911d17f599a09/spec/decision-records/DR-032-random-period-jitter-bounded-over-the-grid.md)

The sibling SKY130 PLL set a period-jitter limit on an ideal DC supply. In its
supply-ripple analysis it allocated half the budget to deterministic rail
pushing and reserved half for random jitter. Even on an ideal supply, this
ADPLL's quantization, DCO-code dither and possible bang-bang limit cycle can
modulate the output period. Their combined contribution has yet to be
bounded for a candidate in lock, so that allocation cannot justify either
half of row 11 here.
[SKY130 PLL decision DR-006, rows 9 and 13](https://github.com/2AMLogic/sky130-pll/blob/f81cf1793a14119f78d0b5d93154cbfa60240e80/spec/decision-records/DR-006-statistical-rows-ratification.md)

A subsequent decision record must close O5 with a reproducible sky130
ring bench on a named ngspice build and PDK revision. Document the injection
sites and amplitudes, their calibration against the reference in O5, the
error from approximating time-varying device noise, and independent,
repeatable noise seeds. Before collecting data, specify the confidence level
and method for each statistical decision on pooled RMS jitter. Use a
one-sided upper confidence limit for a pass and a one-sided lower confidence
limit for a miss. Treat independent seed runs as replicates, preserving
correlations among periods within each run. The 5% seed-halving check
remains a convergence check. Either endpoint may instead come from an
independently justified physical bound that transfers to the locked block.
For each claimed pair and corner, carry deterministic period variation,
random jitter, model uncertainty and the measurement uncertainty below
through the endpoint used for the decision.

Include edge-time measurement error in both V3 and stage 2. For transient
waveforms, record the maximum timestep and bracket each linearly interpolated
rising VDD/2 crossing. Refine the timestep on matched traces and bound
the remaining interpolation and solver error, or use conservative crossing
time bounds. For behavioral timestamps, record the time quantum and
rounding rule. If quantization affects the loop trajectory itself, refine
the model timebase or bound that effect too. Bound each period using both
of its edge times. For example, rounding each edge to the nearest tick of
width q can change a period by up to q. Propagate the edge bounds through
the pooled standard deviation, keeping shared edges consistent, and include
the resulting numerical uncertainty in the reported jitter interval.
An unresolved measurement error that could change the decision leaves it
inconclusive.

A pass requires an upper endpoint at or below the applicable limit. A miss
requires a lower bound strictly above it. An upper endpoint above the limit
alone leaves the comparison inconclusive.
For each claimed reference/output pair, report
RMS period jitter and the separate informational row 11l result in ps with
its 100-cycle observation interval. Grading row 11 awaits operator approval
of the method and evidence at the corresponding locked output (§1 C or E).
Before release, identify the clock consumer’s timing requirement that the
tier’s jitter limit serves. For the 100 MHz Fallback, show how its proposed
200 ps RMS allowance fits the receiver timing budget or propose a tighter
limit. Compare period jitter at matched output frequency, load and temperature.
Preliminary jitter figures must carry their method and provisional status.

## 2. The phase-detector fork: the operator's choice

**Stage 1 — provisional recommendation from V0–V3.** Option A starts with
the multi-bit TDC as a placeholder. At the 200 MHz Target, report the
0002 §6 rule 3 result (≤60 ps LSB and ≤2 mW whole-block power over C27)
separately from compatibility with the proposed row 6a and 6b limits below.
A provisional recommendation for either detector requires acquisition
from every mandatory V3 reset start. A timeout at any one start withholds
the recommendation even if settled jitter passes. Report the failed
start and elapsed time separately. Retain the placeholder if neither
candidate qualifies. A TDC sizing must also pass both hardware screens
and the jitter test below. Group B remains Proposed. Record the reference
frequency and integer N for each result
(10 MHz/20, 25 MHz/8 and 50 MHz/4 are examples).
A tier-wide comparison must test or conservatively bound reference-dependent
activity, power and jitter across every claimed pair.

Compare both candidates at each operating point with the same revision of
the external `sky130_fd_sc_hd__buf_1` driver, corner and input waveform.
Use a rail-to-rail trapezoid with the inverter smoke deck's 100 ps
full-swing rise and fall times, row 4 period and 50% input duty. Apply
the same input edge times and jitter.
Connect the output to each candidate's own reference network. At the
loaded block reference pin, record rising and falling VDD/2 crossings,
rise and fall slews, period, high and low times, duty and RMS period error.
Unequal propagation delays change the pin's high time by
`tPHL − tPLH` relative to the driver input.

For graded runs, require the row 4 waveform at that pin for each candidate
and corner, including with extracted loads in stage 2. If the common-input
run misses it, retain that trace and adjust the external input edge times
to reproduce the same target pin crossings, including any prescribed jitter.
Keep the driver model, input slopes and candidate load, record the adjustment
and remeasure at the pin. Report crossing-time resolution with the measured
period and 50% duty. Include timing uncertainty in the ≤1 ps RMS source
jitter check. Withhold the grade if the pin waveform cannot be verified.
Use the resulting loaded clock and data pin slews for aperture, readout
timing and on-chip power.
Exclude the external driver's supply current from row 13 (§1 A).

Before spending the V1 grid, V0 must establish model coverage under O1,
including validity at the actual 1.98 V device biases (§1 E), or cite an
operator decision revising the rail and affected grids. If any required
point still lacks support, record it, retain the placeholder and pause V1.
Use the resulting documented grids for both stages.

1. Use the same V1 grid to assess the full delay line and the hybrid
   (a short fine line with a coarse counter, V2). Size each to cover
   row 6b's slowest DCO period. State the required period in ps and its
   basis in row 2 or O3. For the full line, use the V1 segment data to bound
   the usable span from below at each C27+skew corner, including end effects
   and loading. Choose one tap count that covers the required span at every
   corner. For example, if
   usable taps were 35 ps at typical and 26.6 ps at the fastest point,
   one 150 MHz period would need 191 and 251 taps respectively before
   allowances. Use the faster corner's count, plus allowances, for area
   and power at every point in that example.
   Record whether V1 establishes the minimum usable delay or only a lower
   bound. Sizing from a lower bound gives a sufficient tap count. For the
   hybrid, fix the counter width, coarse interval and fine-line length, and bound
   continuous coverage across coarse/fine rollover at every corner.
   For each implementation, use V1 to estimate row 6a's mean tap delay. Check
   ≤40 ps at TT/1.80 V/25 °C and ≤60 ps at every C27+skew corner. A
   demonstrated miss of either limit fails the row 6a screen. Report the
   measured worst-to-typical delay ratio. For a ratio of 1.8, for example,
   meeting 60 ps would require a typical delay of at most 60/1.8 ps.
   Show that the extracted segment data cover each implementation's tap load.
   Any change to row 6a or 0001 decision 3 requires an operator amendment.
   If V1 cannot bound the delay with the DCO running, mark that limit
   inconclusive and carry it to the separately authorized stage 2 test.
   Require extrapolated whole-block power ≤2 mW at every C27 corner. Include
   leakage and switching of all installed taps, capture and readout, any
   coarse counter, the running DCO and digital logic at their respective
   clock rates and loads, including the output driver's supply power at the
   external load fixed in §1 C. Measure or conservatively bound each contribution
   and record the activity assumptions. For O2, report the HD cell area
   (µm²) of each sized implementation from its instance counts and cell
   footprints. Include all installed taps, capture flops, encoder/readout
   and any coarse counter. Report placement and routing allowance separately.
   O2 has no numeric area limit.

   Record span, typical and worst-corner resolution, and whole-block power
   separately for each implementation. An implementation passes if it meets
   all four limits and fails if it demonstrably misses any one. For power,
   an upper bound ≤2 mW passes and a lower bound >2 mW fails. An interval
   spanning the limit is inconclusive. If none fails and any limit is
   unresolved, name it and mark the implementation inconclusive.

   For each sizing that passes all four limits and the mandatory V3
   acquisition tests, check locked-period jitter at every required 200 MHz
   operating point. A §1 F lower bound above 50 ps RMS at any one
   point rules out recommending that sizing,
   even if it passes 0002 rule 3. State what the lower bound includes and why
   it holds across the remaining model uncertainty. If the total upper bound
   is ≤50 ps RMS everywhere required, recommend the sizing provisionally.
   An upper bound above 50 ps alone leaves jitter unresolved. A sizing
   whose qualified V3 windows meet 50 ps for the modeled contributions can
   receive a conditional recommendation if only ring noise remains unbounded.
   Record that gap under O5 and require stage 2 to confirm total jitter
   ≤50 ps RMS.
   Keep the placeholder if no sizing qualifies. Stage 2 confirmation is
   required for binding selection in every case.

   A miss applies to the sizing tested.
   To exclude the full line or hybrid, show that every permitted sizing
   of that architecture misses at least one limit. For example, bound the
   minimum hardware necessary for span and show that even this hardware puts
   whole-block power above 2 mW. If neither candidate passes and a tap
   count or coarse/fine split remains unresolved, retain the placeholder.
2. Consider bang-bang once the full line and hybrid are both excluded.
   At each claimed 200 MHz clock pair, load and corner, carry forward any
   power lower bounds that also apply to bang-bang. Justify shared DCO and
   controller activity at that point and add any known bang-bang contributions
   without double counting. If the whole-block lower bound exceeds 2 mW
   anywhere required, report the power miss to the operator and withhold
   the recommendation regardless of jitter.

   In the absence of a power miss, recommend bang-bang provisionally only
   if it passes the mandatory V3 acquisition tests and its 200 MHz locked
   period jitter has an upper bound ≤40 ps RMS (≥20% margin to row 11),
   including limit-cycle jitter and applicable ring noise. State
   the maximum remaining power budget and the contributions still to be
   bounded. Make the recommendation conditional on stage 2
   confirming whole-block power at the same load. V3 must reproduce
   the RTL widths, arithmetic right shifts, integrator update, saturation, output clamp
   and dither. For example, codes +1/−1 with a proportional shift of 3
   give terms of 0/−1. Specify the signed early/late codes and compare the
   model and RTL traces using the same codes and valid enables to check the PI.

   Use O3's measured gain and fine steps for steady codes. For all reachable
   fine and coarse transitions, including dither toggles in both directions
   and carries between banks, use extracted delays or conservative bounds on
   per-bit arrival times and tuning-logic glitches at the bank enables. Cover
   the ring phases reached while switching.
   For example, at fine 31→32 all six bits toggle. Depending on their order,
   the bank can briefly enable zero or all 63 drivers. Bound the duration and
   effect of reachable intermediate states at each claimed corner. A pass
   that depends on assuming simultaneous switching is inconclusive.

   At the loaded divider clock pin, check logic levels and high and low pulse
   widths against the receiving cells' limits at the actual slew. Match the
   switched and steady-code output edges one to one and verify that the
   divider counts each rising edge exactly once. Where this holds, propagate
   the measured or bounded edge displacements into successive output periods.
   Otherwise carry every admissible extra, missed or ambiguous count through
   the divider state, feedback phase and subsequent detector and PI updates.
   Compute jitter from the resulting output edge sequences, including added
   or missing edges. An unresolved count that could change lock or the 40 ps
   RMS verdict leaves V3 inconclusive.

   At each corner, state the range of edge offsets at which a sample may
   produce either detector decision or be suppressed. For each candidate
   model, trace late capture through its readout to the consuming PI edge
   using the settling-time check below. Include every admissible outcome and
   latency in V3, including a deferred update or timely suppression where the
   design allows it. Bound jitter jointly over these sequences and the DCO
   and divider edge sequences. Each accepted update can change the next edge
   offset and detector decision.
   A suppressed sample holds the PI code, integrator and lock count while
   the dither accumulator continues to clock. Qualify the locked windows
   with the reference step, phase restoration and in-window activity checks
   below. Report the upper RMS bound over the admissible cases for each
   claimed pair and corner. If timing or capture uncertainty can take a
   passing estimate above 40 ps, mark V3 inconclusive and retain the
   placeholder. Do the same when a required input or bound is unavailable
   within the V0–V3 cap.

   For stage 2 specify an extracted sweep of signed edge offsets through
   coincidence, from reference-leading to reference-lagging. Outside the
   per-corner aperture derived in stage 2, require one valid correction
   with the expected sign on each side. Inside it, observe the consuming
   clock edge and require one stable legal update, or an explicitly
   suppressed sample that holds the PI code, integrator and lock count.
   Reject an unstable valid output and a duplicate update.
3. When both TDC architectures are excluded and bang-bang has no demonstrated
   power miss, apply the jitter branch of 0002 §6 rule 3 in two steps.
   Apply the §1 F endpoints first to the 40 ps selection screen, then to
   the Target row 11 limit of 50 ps RMS at 200 MHz. With a lower bound
   above 40 ps and an upper bound at or below 50 ps, keep the tier target.
   Ask the operator to revise the selection margin or request further design work.
   Propose relaxing row 11 only when the lower bound exceeds 50 ps. If the
   evidence cannot decide a comparison, report it as inconclusive and retain
   the placeholder pending evidence or an operator decision.

**V3 reset-to-lock comparison (pre-layout).** Run both detector models
from reset at the same reference and divider ratio (25 MHz and N = 8 for
the nominal Target). Before either run, list the mandatory reset starts
at each required operating point, including the nominal reset phase and
at least one phase initially outside the lock window. Predeclare alternate
out-of-window phases for the zero-error control. Specify the initial
block-pin reference and DCO phases, corner, load, O3 curve and noise seed
for each paired start. Start with `rst_n = 0`, the reference running, N stable and
the DCO disabled. After a rising reference edge establishes PI mid-code,
zero integrator, dither accumulator and lock count, enable the DCO while
holding reset low. With the ring running, verify in each trace a rising
edge at the divider clock pin that samples reset low and produces
`count = 0, fb_clk = 1`. A missing edge invalidates the start. Keep the
DCO enabled and release reset away from either active edge at the declared
phases. For each detector, record how its reset and clocks establish the
coarse counter, tap or early/late capture registers, and pending error and
valid pipeline stages as applicable. For state without a defined reset,
cover the realizable release states or bound their effects on acquisition.
Trace the first accepted error and valid to their source edges through
capture and readout. Count pipeline fill from release, including cycles
with no valid result. A stale or untraceable result cannot qualify a run.

Before the runs, set a common physical phase window in ps, divided-frequency
tolerance and timeout. Time acquisition from reset release with the DCO
already running. Record enable-to-release time separately so oscillator
startup is excluded from the acquisition interval. Qualify lock at
the end of the first 64 consecutive reference cycles with one accepted
result per cycle, one-to-one pairing of reference and divided-feedback rising
edges without slips, edge separation inside the phase window and measured
divided frequency within tolerance of the reference.
A missing update, missing edge or excursion restarts qualification. Report
elapsed time at the 64th qualifying edge for each detector and starting
condition. For a timeout, report the candidate, start and elapsed time
under acquisition and withhold its recommendation. Keep settled jitter
as a separate result.

For each initially out-of-window start, replay from the identical release
state with the same stimulus, noise and recorded valid timing. Substitute
numerical zero at the PI input on every accepted update. Require the live
trace to show the signed corrections and tuning response that bring the
edges into qualification by the deadline. The zero-error replay must miss
the same 64-cycle criterion by that deadline. If it also qualifies, record
alignment and test the next predeclared out-of-window phase with both
detectors and their controls. Retain the original results, including any
timeout. Withhold the recommendation if a mandatory run is missing, the
effect of a start state is unknown, or the controls cannot distinguish
capture from alignment. Give the worst time among qualifying starts.
Rows 9 and 10 await the joint decision in §1 D.

**Stage 2 — binding selection by the operator.** Bring a separate decision
to the operator with post-layout evidence for both row 11 jitter (≤50 ps RMS)
and row 13 whole-block power (≤2 mW) at the locked 200 MHz output over C27.
Resolve the grading grid under O1. At each claimed reference/output pair and
corner, require the §1 F upper endpoint for locked jitter, including ring
noise, to be ≤50 ps RMS for the TDC or ≤40 ps RMS for bang-bang under the
proposed selection margin.

Before binding either B1 or B2, repeat the V3 reset-to-lock protocol on the
integrated extracted candidate at each claimed clock pair, load and corner.
Use every mandatory start, the same predeclared phase and frequency bounds,
64-cycle qualification and timeout, and the matched zero-error controls for
out-of-window starts. Verify PI mid-code and zero integrator on reset, the
running divider's reset edge with `count = 0, fb_clk = 1`, and the detector
and pending pipeline state at release. Trace the first accepted result to its
source edges. Record release-to-qualification time including pipeline fill
for every pass and elapsed time for every timeout. A missing or timed-out
mandatory start or an unresolved control withholds binding selection, even
if the candidate passes the detuned and settled trials below.

For either detector, qualify each stage 2 jitter and power window and each
V3 locked-jitter window with a reference-frequency step. Start the loop
settled at a nearby reference frequency. With N fixed, change only the
reference frequency in one small, phase-continuous step and hold it at the
claimed measurement point. Keep both references within row 4 and both DCO
frequencies within the characterized tuning range. Before the run, declare
the two reference frequencies, settling allowance, phase-error bound,
frequency tolerance and observation window. Choose a step and measurement
resolution that distinguish the two expected mean DCO frequencies within
that tolerance.

Trace the detector corrections accepted by the PI after the step and the
resulting tuning-code response. Measure mean DCO frequency from output edges
before the step and after settling. Require it to move from N times the old
reference frequency to N times the new one within the declared tolerance.
Pair reference and divided-feedback edges by cycle count and track their
unwrapped time difference through the step, settling and the entire measurement.
At the new frequency, save the settled state. In separate trials from this
state, advance the reference edges in one trial and delay them in the other,
then continue at the same period and N. Predeclare both offsets and a common
recovery deadline. Each offset must take the unwrapped error measurably
outside its lock bound while preserving edge pairing. For each direction,
trace accepted corrections and PI code changes. Require the live loop to
restore and sustain the original phase bound by the deadline without a slip.
Replay that direction from the same state, stimulus and noise seed, forcing
`pd_valid = 0` from just before the step. Verify that PI code and integrator
hold and that this frozen replay fails the same recovery criterion. Both
directions must qualify for either detector.

Predeclare which recovered live trial supplies the undisturbed measurement
window. For every V3 locked-jitter window and each stage 2 jitter or power
window, record the number of reference edges at which the PI accepts a
coherent detector result, including a valid zero error. Also record the
longest run of reference edges without an accepted
update, including the runs before the first update and after the last. Before
the run, specify the maximum permissible gap in cycles for that operating
point. Justify it from the detector cadence and the loop's ability to keep
phase within its bound during a gap at the worst supported frequency drift.
Choose a window long enough to require repeated updates under that limit.
Require a positive accepted count, a longest gap within the limit, the
claimed frequency ratio, bounded phase and zero slips. An unsupported gap
limit leaves the window unqualified.

For both V3 and stage 2 locked-period jitter, cover an integer number of
complete cycles of combined detector, PI, DCO-code and dither activity in
the undisturbed output periods. At N = 8 a four-reference-cycle dither
pattern spans 32 output periods in lock. Even if all other activity repeats
in those four cycles, 2,000 periods end halfway through a repeat. Extend
the window to cover whole repeats while meeting the applicable minimum
length. If a joint cycle cannot be established or fully observed, bound
the omitted phases' contribution to period variance across start phases
and window lengths, including differences in their mean periods. Propagate
both that uncertainty and §1 F's edge-time measurement bounds into the
RMS interval before declaring a pass or miss at 40 or 50 ps. Independent
noise seeds can share the same activity phase. Without coverage or a
decisive bound, report jitter as inconclusive.

For stage 2 power, apply the §1 C external load or range used in V1/V2
with the candidate’s internal divider connected. Integrate the power delivered
by the common supply, `∫ VDD(t) × IDD(t) dt`, over the undisturbed locked window
and divide by elapsed time. Cover complete cycles of the combined detector, PI, DCO-bank
and dither activity. For example, a held fractional code of 1 produces a
carry every four reference edges. Away from fine-code saturation, a shorter
window can miss the bank switch.
If a joint cycle cannot be established, bound the bias in the mean across
starting phases and window lengths, including infrequent switches. Apply
the 2 mW limit to the whole-block mean with this uncertainty. An interval
that spans the limit leaves the power comparison inconclusive.

Replay from the recovered state with the same stimulus and noise seed. Set
`pd_valid = 0` at the measurement boundary and hold it low across every
consuming edge in the window. The check must reject the replay for zero
accepted updates even if the clocks coast at the claimed ratio and `lock`
stays high.

Check that accepted errors can still restore phase inside each window.
Replay from the same measurement-boundary state for each predeclared lead
and lag, applying the step at the same point inside the window. For each
direction record the live detector’s valid timing and trace its signed
corrections through the PI to slip-free recovery within the original bound
and deadline. For each direction, branch two controls from the live state
immediately before the perturbation edge, with identical stimulus and noise.
In one, replay the recorded valid timing and supply zero for each accepted
error. A valid zero recomputes the PI word and can remove its proportional
term. In the other, suppress PI updates from that edge and verify that the
pre-step PI word and integrator hold while the dither accumulator continues
to clock. Apply the same phase bound, slip check and deadline to all three
traces. Only the live trace may restore and sustain phase. If either control
recovers or the live trace fails for either sign, the window is unqualified.
Use only the undisturbed run for the reported jitter and power. An unqualified
window in an admissible V3 trajectory precludes a passing locked-jitter bound
for that operating point. Rows 9 and 10 await §1 D.

For both extracted offset sweeps, establish setup and hold limits for the
selected detector capture flops and the controller’s receiving flops at
each swept corner. Use timing data for the actual clock and data slews at
their pins. Where Liberty lacks that coverage (§1 E), characterize the
selected cells or document conservative bounds that cover the corner,
transition directions and slew ranges. Record the source and limits used.
If a limit lacks support, or its bounds cannot decide an offset, mark the
affected aperture, suppression and capture results inconclusive at that
corner. An inconclusive result cannot qualify the candidate there.

Derive the permitted aperture before examining detector outputs. For each
coincidence or tap boundary, translate extracted launch and capture clock/data
path delays and the capture flop's setup and hold times into earliest and latest
input offsets at which capture is ambiguous. Record both endpoints and sweep
across them. Allow suppression only at offsets that lie inside the interval
for every supported value of the timing limits.

For a sample inside the aperture, establish separately how long the capture
flops have to resolve. Trace the bang-bang decision and valid paths, or the
TDC captured taps, any coarse count, encoder and valid paths, to each receiving
edge. For each stage, subtract worst-case readout and routing delay, clock
uncertainty and receiver setup from the capture-to-receive time. Record the
remaining settling time and check hold at the receiver. Show that `pd_valid`
meets setup and hold on every consuming edge. On acceptance, the complete
`pd_err` for that same sample must meet both limits. On suppression, valid
must be low in time to prevent acceptance. Trace a late result into subsequent
cycles to check for stale or duplicate updates.

Setup and hold locate the ambiguous interval. To claim a resolution latency,
give evidence for the capture cells at the applicable corner, slew and load.
A statistical argument must characterize the resolution-time tail, use the
available settling time and capture-event rate to bound the rate of late or
incoherent updates, and compare it with a stated acceptable error rate.
Account for the residual events in any claimed V3 jitter bound. An observed
controller timing violation fails the test. If resolution, coherent delivery
or timely suppression cannot be bounded, mark the affected capture test and
V3 comparison inconclusive.

For a TDC, verify the extracted mean tap delay with the DCO running
(≤40 ps typical and ≤60 ps over C27+skew, row 6a). For row 6b, use the
same slowest-DCO period in ps established in stage 1 as the minimum at
**every C27+skew corner**. Declare the signed code map and phase-sweep
resolution. At each corner with nominal local devices, sweep the extracted
candidate and record the endpoints of its usable linear range, transition
offsets and bin widths in ps. Compare the continuous span between the
endpoints with the required period, including continuity through every
coarse/fine rollover of a hybrid. Exclude saturated tails and count
overlapping intervals only once. A measured shortfall fails even with
uniform bins. If the sweep resolution leaves the comparison uncertain,
record it as inconclusive. Require a positive, resolved interval
outside the capture apertures for every intended interior code, in monotonic
order through any coarse/fine rollover. A confirmed missing or out-of-order
code fails. If the sweep cannot resolve a bin's width, record it as
inconclusive.

For systematic differential nonlinearity (DNL), predeclare the first and
last transitions of the unsaturated code map and the number of intended
bins between them, including hybrid rollover bins. At each corner define
the ideal width as the span between those transitions divided by that
count. Bracket each transition using the phase sweep resolution and capture
ambiguity. If successive transition offsets lie in [a, b] and [c, d] ps,
the bin width lies in [c − b, d − a] ps. Propagate the transition bounds
into the ideal width too. For every bin bound `DNL = width / ideal_width − 1`
over the allowed transition locations with positive ideal width. Require
the whole interval to lie within ±1 LSB for every bin. An interval wholly
outside fails. One that crosses a limit leaves B1 open pending a finer
sweep or tighter bounds. Random tap mismatch and yield require separate
characterization.

Test the extracted capture and encoder at the controller's sampling edge.
Use the declared `pd_err` map and specify the result latency. Sweep phase
through tap boundaries, including any hybrid rollover. Exercise early and
late resolution of capture flops within their setup/hold aperture and
record `pd_err` and `pd_valid` at the consuming reference edge. Outside the
derived aperture require one valid result with the expected code. Inside it
accept one stable `pd_valid = 1` result in either immediately adjacent physical bin,
with the correct signed encoding, or suppress the sample with a stable
`pd_valid = 0` if the candidate cannot resolve it in time. On suppression
the PI code, integrator and lock qualification count must hold. Fail on
an accepted nonadjacent code, an unresolved valid signal or a duplicate
update. Report invalid gaps alongside the independent lock measurement.

Specify acquisition outside the line's fine range. With a 200 MHz DCO
(5 ns period) and `N=8`, successive divided-feedback rising edges are
40 ns apart (measured in the RTL divider), so a reference-to-feedback
offset can lie beyond either end of a line that passes row 6b. State which
edge launches and which captures, and which signed `pd_err` code, or
recovery sequence, the controller receives for an offset beyond each end,
and how the candidate counts, saturates or recovers there. Keep row 6b's
minimum span. Grade phase recovery and frequency acquisition separately.

**TDC phase recovery.** Start with matched frequencies (`fDCO/N = fref`).
Record the initial PI integrator, DCO code and divider state. From that
state run two signed offsets, one beyond each end of the fine range.
Declare the offsets, initial edge pairs, recovery deadline and phase
bound before the runs. Check the expected sign or recovery sequence at
the PI input, trace the code change through its declared latency and use
the measured local DCO gain to check the frequency response. Lagging
feedback needs a speed-up and leading feedback a slow-down. Track unwrapped
phase from the initial pairing. Require zero slips through recovery, entry
into the bound by the deadline and sustained, slip-free lock over the
declared observation window.

**Frequency acquisition for either detector (B1 and B2).** At fixed
`fref` and N, declare the detuning interval (`fDCO/N − fref`). Use the
measured DCO tuning curve to select the furthest in-range start on each
side of target. For each run record the signed detuning measured from
clock edges, initial edge phase and pairing, divider state, PI code and
integrator, and dither state. Declare the capture predicate, deadline,
frequency tolerance, phase bound and post-capture observation interval
before the run. Both starts must lie outside the frequency tolerance,
accounting for dither.

Start from a PI state that holds the detuned tuning word on accepted
zero-error samples. Trace the active detector's accepted errors through
the PI and DCO codes. Use the measured tuning curve and output edges to
verify that those corrections drive the divided frequency into tolerance.
Track unwrapped phase from the initial pairing. For bang-bang, include
starting phases that exercise early/late decisions across a phase wrap
during pull-in from each direction. Record capture time and pre-lock slip
count for each start. Each run must capture by the deadline and sustain the
frequency ratio and bounded phase about its captured edge pairing with
zero further slips throughout the observation interval.

Replay each start with the same initial state, reference, noise seed and
accepted-update timing. At the PI input substitute numerical zero for
every accepted error, including for bang-bang. Check that the tuning word
holds and the replay misses the same edge-based capture criterion by the
deadline. If the replay captures, that start gives no evidence of
detector-driven pull-in.

Report capture only for the tested combinations of detuning, starting
code and initial edge phase at each operating point. A continuous range
claim also needs tests or a conservative bound covering interior DCO gain
extrema, both sides of coarse carries (including flat or reversed steps),
and initial edge phases across a divided-feedback period. Identify which
codes and phases each bound covers. Leave uncovered starts unverified.

[Controller connections](../../rtl/adpll_top.v)

After stage 1 the operator can separately authorize the candidate layout
and tests in §5, including the running-DCO test if the V1 delay estimate
was inconclusive. The operator chooses the detector after reviewing those
results. Any V4 campaign needs its own estimate and approval.

**The plan and its cap (0002 §7).**

| Step | Work |
|---|---|
| V0 | Map executing PDK corner files and simulator provenance under O1. Resolve high-rail coverage or obtain the operator’s revised grid before V1 (§1 E). |
| V1 | Build an exploratory cell-level SPICE bench with one extracted HD delay tap and a 16-tap segment. Measure delay, dynamic and leakage power, and LSB spread on supported C27+skew points in one grid. Screen both row 6a limits and record the DCO switching condition. For a sized full line, extrapolate span and power and report its O2 area as in stage 1. Confirm row 6a with the DCO running in stage 2. |
| V2 | Use the same V1 grid at the hybrid's tap load to check both row 6a limits and span across rollover. Estimate whole-block power with the hybrid's activity bounds and report O2 area on the same basis as the full line. |
| V3 | Compare bang-bang and TDC using V1 and O3 with row 4 verified at the loaded pin. Require acquisition from every mandatory running-DCO reset start and the matched zero-error control for out-of-window starts. Report any timeout and elapsed time separately from jitter and withhold that candidate’s recommendation. Model bank skew and glitches. Check pulse widths and edge counts at the loaded divider. Propagate edge timing, count uncertainty and detector outcomes and latencies through the loop. Qualify tracking in both directions and bound joint activity and edge-time error before applying the 50 ps TDC and 40 ps bang-bang screens. |
| V4 | Excluded: ngspice transient-noise confirmation needs its own estimate and approval |

Cap: V0–V3 only — at most one corner grid of V1 (`klt sim` corners request on
the batch fleet) and zero transient-noise campaigns.

**The options.**

- **A — keep the TDC placeholder (0002 §6–7, recommended).** Operator
  approval would bind group A and authorize V0–V3 within the cap. Groups B
  through F stay **Proposed** as enumerated in §1. The operator
  chooses the detector in a later decision record at stage 2.
- **B1 — choose the multi-bit TDC now.** An amendment would put group A,
  rows 6, 6a, 6b and 8a, and 0001 decision 3 forward for approval with the
  stage 2 evidence above, including acquisition from the mandatory reset
  starts and detector-driven pull-in from both signs of detuning. Row 6b
  requires the full stage 1 span in ps at every
  C27+skew corner as well as a resolved positive width for
  every intended interior code in order through any hybrid rollover, and
  each bin’s DNL interval within ±1 LSB after propagating transition
  uncertainty into the bin and ideal widths at that corner. Use nominal
  local devices. An inconclusive bin prevents acceptance. Random tap
  mismatch and yield remain open under B1. For row 8a, O4 also needs a bit-accurate acquisition and
  tracking check with the selected detector and PI gains over the O3 gain
  range. Show that the signed error fits and quantify accumulator saturation
  and its effect on lock. O2 stays open as the risk to row 13. Rows 9 and
  10 stay held for joint approval under §1 D. Groups C through F stay
  **Proposed**, including bandwidth, output tiers, power and jitter.
- **B2 — choose the bang-bang detector now.** A new decision record must
  supply replacement values and the stage 2 evidence, including acquisition
  from the mandatory reset starts and detector-driven pull-in from both signs
  of detuning. Per 0002 §3 it
  would rewrite row 6 and decision 3, retire TDC rows 6a/6b and O2, replace
  row 8a’s 9-bit phase error and re-examine the 2-bit dither in decision 2.
  The replacement for row 9’s lock-in-TDC-LSBs predicate would come back
  for joint approval with row 10 (§1 D).

**Recording the choice.** As written, this record puts option A to the
operator. B1 requires an amendment and B2 requires a new decision record.
The operator identifies the chosen scope in the ratification comment so
the text approved and the text merged agree. Only option A can be approved
without an explicit detector choice. Groups C through F stay held under
every option.

## 3. What this ratification does not do

- O1–O5 and O7 await the evidence in §1. The sibling harness revision for O6
  is recorded. Operator acceptance of that pin and its local adaptations is
  the remaining O6 decision.
- Option A would authorize V0–V3 within the cap. Section 6 measures the
  reference waveform at the controller input pin. V4 stays excluded.
- Ratifies no detector on the present evidence (option A).
- Changes no numeric target.
- Claims no performance. No locked-loop, extracted or post-layout record exists
  for rows 1, 1f, 1s, 11 or 13: the inverter smoke bench (one inverter into
  10 fF at TT/FF/SS, 1.80 V, 27 °C) and the zero-delay gate-level run support
  only their own narrow scope. Device mismatch and yield still lack
  characterization. The proposed jitter seeds sample time-domain noise only.
- Flips no `Status` line and removes no README draft marker: after the
  operator's approval, those are updated on the operator's instruction, and #2
  keeps that sign-off.

## 4. Ratification

**This record is ratified only on human merge approval by the operator;
merging this PR ratifies the named scope above.**

Two independent key reviews, EE and market, precede that approval and are
posted on this PR by review sessions other than the one that wrote this
record. No agent ratifies, and no agent merge substitutes for the operator's
approval. Once ratified, a change to any row, decision or open item named
here needs a new decision record (0001, Consequences).

## 5. Downstream

1. **Stage 1.** After option A approval and V0 grid clearance, run the
   exploratory tap and 16-tap segment bench in V1. It can use test-cell
   layouts and extraction before a full detector netlist exists. Charge
   both structures to the one V1 corner grid. The full-detector benches
   in #52 have their own scope.
2. **After the stage 1 comparison.** The operator can issue a separate
   authorization naming the candidate and the work released to collect
   stage 2 evidence. It can cover integration of that detector with the DCO
   and controller, a candidate placement and route using #29’s constraints,
   the placement checks, O7 extraction, and closed-loop benches for locked
   200 MHz output jitter and whole-block supply power. For either candidate,
   require the extracted reset-to-lock starts and controls in §2 before
   binding selection. Include two-sided frequency acquisition with its
   zero-error replays, the reference-frequency step, settled lead and lag
   with their frozen-PI controls, and the update-activity check. For each
   in-window lead and lag include both controls (zero error and held PI).
   For a TDC candidate, include extracted resolution with the DCO running,
   usable span in ps at every C27+skew
   corner, interior code widths and order, systematic DNL, phase recovery
   and the capture-boundary test at the controller (§2).
   For a bang-bang candidate, include the extracted coincidence sweep (§2).
   Record that scope as exploratory work against a named design revision.
   The operator reviews the results before choosing a detector.
3. **After binding selection.** The production layout in #29 needs the
   selected detector in the integrated netlist and the placement tooling.
   #30, #31 and #33 depend on that routed layout. A TDC choice and a TDC
   netlist release #52 for its pre-layout cell benches. Under B2, #52
   closes as not planned. Each issue retains its own acceptance criteria.

## 6. Validation of this record (what a reviewer should check)

- The four records and `README.md` are unchanged since `ba95b1c`:
  `git diff --stat ba95b1c HEAD -- spec/spec.md
  spec/decisions/0001-target-spec.md
  spec/decisions/0002-phase-detector-comparison.md spec/placement-constraints.md
  README.md` prints nothing.
- Check the 23 row IDs against §1. Counting each row once in its primary
  group gives A (5), B (5), C (7), D (2), E (2), F (2). Check that B1 holds
  row 9 with row 10, and row 7 with decision 4’s bandwidth clause in D.
  Check the tier clauses of 11 and 13 against their output conditions.
  For row 15, re-hash the assembled routed layout and match it to the fresh
  clean DRC report for its top. Check the deck hash and all three coverage
  disclosures against that report. Two individually clean cells can violate
  spacing at their boundary. Check LVS signal pins and bus bits against
  the integrated reference. Verify the row 12 digital pin-to-rail map
  and its coverage in the row 15 and item 11 evidence.
  In E, check the STA hold and the post-layout requirements for LVS body
  coverage, body bias in each graded deck, matched per-row and per-corner
  analog `klt pex` deltas, and a passing bit-exact routed controller run
  with verified SDF annotation. Trace row 12’s 1.98 V maximum,
  decision 1’s grid and all three sets’ 1.98 V points to E. Check all six
  decisions in 0001 and O1–O7, including the harness entry for O6. For row 12,
  compare the single-rail wiring requirement and test voltages with the
  actual load, voltage and temperature in the inverter smoke deck and request.
- Trace the option A sequence from 0002 §6–7 through §§2 and 5. V0 clears
  the grid before the single V1 sweep. For each of the full line and the
  hybrid, match the hardware used for span (including hybrid rollover) to
  the tap load, both row 6a limits, whole-block power and O2 area. Check
  the required corners, reference rates and the external load fixed before
  V1 against the stage 2 conditions. For a TDC sizing passing all four
  hardware limits, try a V3 lower bound of 55 ps RMS at one required point.
  The 0002 rule 3 result still passes, but the sizing cannot be recommended.
  A 55 ps upper bound alone leaves the jitter verdict open.
  For a statistical check, consider independent, equal-length seed runs
  with equal mean periods and two possible within-run RMS values. Nine
  runs at 54 ps and seven at 46 ps give 50.66 ps when their variances are
  pooled. The exact one-sided 95% binomial lower limit on the fraction of
  54 ps runs is 0.3334, giving a lower RMS bound of 48.81 ps before model
  and measurement uncertainty. This sample leaves the 50 ps comparison
  inconclusive for both the TDC veto and a proposed tier relaxation.
  Apply the same lower-bound test at the 40 ps bang-bang screen. Check any
  recommendation conditional on O5 against the qualified V3 windows and the
  stage 2 confirmation requirement. If a 26.6 ps lower bound suggests 251 taps
  for a 150 MHz period but a 35 ps minimum would need only 191 (before allowances), a power
  miss at 251 alone leaves the full line unresolved. Apply the same sizing
  check to the hybrid. Only exclusion of both opens the bang-bang branch.
  At a required point, a shared 2.05 mW lower bound rules out a bang-bang
  recommendation even with a 39 ps jitter bound.
- For V3 lock time, verify a rising reference edge and a rising divider
  clock edge with reset low in both traces, including divider count zero
  and feedback high after the latter. A static disabled DCO cannot supply
  that edge. Compare acquisition times from the matched running-DCO reset
  release and report the preceding enable interval separately. Check the
  physical edge criterion in both traces, including that a gap at cycle 64
  restarts qualification.
  Check the predeclared mandatory starts and the detector state at release,
  including coarse count, capture and pending results where present. Trace
  the first accepted update back to its edges and include pipeline fill in
  elapsed time. At each out-of-window start, a matched zero-error replay
  that qualifies identifies alignment and requires a discriminating trial.
  Consider a candidate that meets its settled jitter limit but times out at
  one mandatory start. Verify that the acquisition result names the start
  and elapsed time and withholds the recommendation, including under O5.
  At stage 2 check the same starts, first accepted result, controls and
  release-to-qualification times on the extracted candidate at every claimed
  point. A timeout there blocks selection even if V3 and the extracted
  preloaded frequency trials pass.
- For V3, trace reachable fine, dither and coarse transitions through per-bit
  skew and tuning-logic glitches. Check legal pulse widths at the loaded
  divider and one-to-one edge counts. Where counts can differ, follow every
  extra, missed or ambiguous count through feedback and the resulting output
  periods. Check the jitter bound across admissible detector decisions,
  suppression and update latencies.
  Apply rule 3 to a hypothetical demonstrated 45 ps RMS at 200 MHz after
  both TDC architectures are excluded and there is no known bang-bang
  power miss. The 5,000 ps period makes 45 ps equal to 0.9%. It misses
  the 40 ps screen and meets the 50 ps tier limit. Verify that only the
  margin or further design work goes to the operator. If 45 ps is only an
  upper bound, the screen is inconclusive. For stage 2, check the §1 F
  uncertainty method and the 40 ps or 50 ps upper endpoint at every claimed
  point. For V3 and stage 2, check complete joint activity cycles or a bound
  on period variance over omitted phases. For example, 2,000 periods at
  5,000 ps followed by 1,000 pairs at 4,920 and 5,080 ps repeat with
  about 56.6 ps RMS jitter. Sampling only the first half cannot establish a
  pass. Check edge-time bounds too. For 2,000 alternating 5,051 and
  4,949 ps periods starting at time zero, rounding cumulative edge times
  to the nearest 40 ps gives about 40.01 ps sample deviation instead of
  51.01 ps. Such a trace cannot establish a 50 ps pass. At either screen,
  an interval spanning the limit remains inconclusive. Stage 2 candidate
  tests need separate operator authorization.
- For either detector, trace the §2 reference step through accepted corrections,
  PI code and measured mean DCO frequency at fixed N. For each stage 2 jitter
  and power window and each V3 locked-jitter window, check that the active
  loop restores a lead and a lag from the same settled state, slip-free
  by the deadline, and both matched frozen-PI replays fail to recover.
  Verify the ratio and bounded, slip-free phase over the measurement.
  Check the accepted update count and longest gap including both ends against
  the justified activity limit. Verify that suppressing updates from the
  measurement boundary rejects each replay even when its clocks stay aligned.
  Inside each window check both signs again. For each sign, verify that the
  live loop recovers, the zero-error replay with identical valid timing
  misses recovery, and the replay holding the pre-step PI word and integrator
  with dither running also misses. A held word that passively restores phase
  invalidates the window even if the zero-error replay fails. Exclude
  disturbed samples from jitter and power. For power
  check integrated supply energy divided by window duration and coverage of
  combined activity cycles, or the bias bound against 2 mW.
- Match the reference driver, corner and input waveform in the common-driver
  comparison. For each graded run verify period, high and low times and
  source jitter from both midrail crossings at the loaded block pin. Check
  any input timing adjustment against the same pin target and trace the
  measured slews into aperture and on-chip power.
  Check the timing source or bound for both detectors’ offset sweeps at
  each corner and actual flop pin slew. Verify the derived aperture and
  controller setup/hold. Trace settling time through each candidate's capture
  and readout to coherent error and valid at acceptance or timely suppression.
  Check a statistical latency claim against the resolution-time tail and
  allowed error rate. Verify that V3 includes the resulting outcomes and delays
  and marks unsupported bounds inconclusive. For row 6b and B1,
  compare each corner's measured continuous span in ps against the one
  slowest-DCO period from stage 1, including hybrid rollover. Check that
  every intended interior code has a resolved positive interval
  in monotonic order through any hybrid rollover. Check the per-corner ideal
  width and DNL interval for each bin with nominal local devices. For a
  40 ps ideal width, a 79–83 ps bin gives +0.975 to +1.075 LSB. Its positive
  width is resolved, but B1 stays open. A missing code fails. A sub-resolution
  width also leaves the result inconclusive.
- Check the TDC phase-only runs for matched initial frequencies, the signed
  starts beyond both fine limits, the PI state and the paired edges. Verify
  the correction against measured DCO gain and slip-free recovery by the
  deadline.
- For both B1 and B2, check starts above and below target, each outside
  frequency tolerance. Trace accepted corrections through the tuning curve
  to measured capture. Verify that each matched zero-error replay holds
  its starting code and misses capture. Check each active run's deadline,
  pre-lock slips and sustained, slip-free frequency and phase window.
  Limit the conclusion to the tested starts unless gain extrema, coarse
  carries and initial edge phases across the claimed range are covered.

### Reproduce the row 4 reference stimulus

Run from the repository root with the activated environment from
`scripts/setup-env.sh` and Python 3. The check uses Icarus Verilog to drive
the actual `adpll_top.ref_clk` input with 16 cycles at each frequency.
It reads the driver and DUT pin by their full VCD paths. The connected
pin must show 32 transitions at the specified half-period. This gives 50%
duty and zero RMS error against the specified period over 15 rising-edge
intervals at 1 ps resolution. The negative control repeats each run with
the DUT pin tied low while the driver continues toggling.

```sh
python3 - <<'PY'
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory


def read_clocks(trace):
    header, changes = trace.read_text().split("$enddefinitions $end")
    if "$timescale 1ps $end" not in " ".join(header.split()):
        raise ValueError("expected a 1 ps VCD timescale")
    scope = []
    ids = {}
    for line in header.splitlines():
        fields = line.split()
        if line.startswith("$scope "):
            scope.append(fields[2])
        elif line.startswith("$upscope "):
            scope.pop()
        elif line.startswith("$var ") and fields[2] == "1":
            ids[".".join([*scope, fields[4]])] = fields[3]
    driver = ids["ref_tb.ref_clk"]
    pin = ids["ref_tb.dut.ref_clk"]
    waves = {driver: [], pin: []}  # Icarus can alias connected nets.
    for line in changes.splitlines():
        if line.startswith("#"):
            time_ps = int(line[1:])
        elif line[:1] in ("0", "1", "x", "z") and line[1:] in waves:
            waves[line[1:]].append((time_ps, line[0]))
    return waves[driver], waves[pin]


def simulate(scratch, period_ps, connection):
    bench = scratch / "ref_tb.v"
    bench.write_text(f"""`timescale 1ps/1ps
module ref_tb;
    reg ref_clk = 1'b0;
    adpll_top dut (.ref_clk({connection}));
    initial begin
        $dumpfile("ref.vcd");
        $dumpvars(0, ref_tb.ref_clk, ref_tb.dut.ref_clk);
        repeat (32) #({period_ps // 2}) ref_clk = ~ref_clk;
        $finish;
    end
endmodule
""")
    sim = scratch / "ref.vvp"
    run(["iverilog", "-g2012", "-o", str(sim), "-s", "ref_tb",
         str(bench), *map(str, sorted(Path("rtl").glob("*.v")))], check=True)
    run(["vvp", "-n", str(sim)], cwd=scratch, check=True, capture_output=True)
    return read_clocks(scratch / "ref.vcd")


for mhz in (10, 25, 50):
    period_ps = 1_000_000 // mhz
    expected = [(i * period_ps // 2, str(i % 2)) for i in range(33)]
    for connection in ("ref_clk", "1'b0"):
        with TemporaryDirectory() as scratch:
            driver, pin = simulate(Path(scratch), period_ps, connection)
        if driver != expected:
            raise ValueError(f"{mhz} MHz testbench driver edge mismatch")
        pin_passes = pin == expected
        if connection == "ref_clk":
            if not pin_passes:
                raise ValueError(f"{mhz} MHz DUT reference edge mismatch")
            print(f"{mhz} MHz: {period_ps // 1000} ns, 50% duty, 0 ps RMS period error")
        else:
            if pin_passes or pin != [(0, "0")]:
                raise ValueError(f"{mhz} MHz tied-low control failed")
            print(f"{mhz} MHz: tied-low DUT rejected, driver still toggles")
PY
```

With the RTL at `e8abcc4` and Icarus Verilog 13.0 (v13_0), the connected
runs gave the following results. At each frequency the same edge check
rejected the tied-low DUT pin while all 32 driver transitions were present.

| Reference | DUT pin period | Duty | RMS period error over 15 intervals |
|---|---|---|---|
| 10 MHz | 100 ns | 50% | 0 ps |
| 25 MHz | 40 ns | 50% | 0 ps |
| 50 MHz | 20 ns | 50% | 0 ps |
