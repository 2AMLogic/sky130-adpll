# 0004 — Reconciliation of the EE and market key reviews on 0003

- **Status: Proposed.** Not ratified. Only the operator ratifies; an agent
  must not change this line to Ratified.
- Issue: #2 (an issue, not a PR). Record reconciled:
  [`0003-spec-ratification.md`](0003-spec-ratification.md) as merged at
  `3aa3348b` in PR #149.
- Authorization: operator ruling on #2, 2026-12-23, attended `/fleet:decide`
  round `20261223-r48`, `r47-n109`, revision 2. Do not ratify yet; open a
  reconciliation PR that answers the EE `request-changes` findings and the
  market `uncompetitive` verdict on 0003. Final ratification returns to the
  operator.
- **Unchanged by this record:** every `Status` line, the README draft marker,
  the phase-detector placeholder, and every file under `design/` and `rtl/`.
  No simulation was run to write it.

## 1. Context

PR #149 merged at `3aa3348b` on 2026-12-04T04:30:05Z by Champion auto-merge
under the 2026-12-03 keys ruling, while both keys read `approve` and
`adequate-for-catalog` at that head. The key reviews kept posting on the same
head after the merge. `loom-daemon ratification-lane status 149` reports the
effective verdicts:

| Key | Effective verdict | Review |
|---|---|---|
| EE | `request-changes` | [C](https://github.com/2AMLogic/sky130-adpll/pull/149#issuecomment-7401519699), 2026-12-04T04:41:08Z; earlier `request-changes` at [A](https://github.com/2AMLogic/sky130-adpll/pull/149#issuecomment-7401338616) and [B](https://github.com/2AMLogic/sky130-adpll/pull/149#issuecomment-7401470692) |
| Market | `uncompetitive` | [M](https://github.com/2AMLogic/sky130-adpll/pull/149#issuecomment-7401471355), 2026-12-04T04:38:49Z |

The answer is `GATE: HOLD`. On 2026-12-23 the operator ruled that the spec is
not ratified and that this record answer the findings.

Each finding has one of three dispositions. **Fixed**: the passage that gave
rise to it is superseded by the text in §3, here and in the file it names.
**Rebutted**: the record already required what the finding asks; the passage
is cited and, where the row lives, made explicit. **Held**: the finding
stands, and the change it needs is outside this record's reach — a circuit
change, a measurement or an operator decision. A named gate and the evidence
that releases it are stated.

Findings are named as the tracker on #2 names them: E1–E10 from reviews A, B
and C, M1–M5 from review M.

Evidence that postdates the reviews is the pre-layout DCO screen in
[`sim/dco/README.md`](../../sim/dco/README.md). §5 states its limits; it is
cited nowhere without them.

## 2. Dispositions

| ID | Finding | Disposition | Where |
|---|---|---|---|
| E1 | §1 A puts region rectangles, tap order and pitch forward; the cited file holds none of the three | Fixed | §3.1. The approach only is put forward; values and mechanism are open item O8 |
| E2 | The TDC-dependent placement clause sits in §1 A while its basis is held in §1 B | Fixed | §3.1. The production clause moves to §1 B; a TDC candidate layout still needs a declared, checked placement; `placement-constraints.md` separates the two |
| E3 | O2's "≈170 taps" contradicts the record's own sizing rule | Fixed | §3.2. O2 is restated against 0003 §2: 191 to 251 taps before allowances in the worked example |
| E4 | §1 E's smoke provenance blames the client's PDK revision | Fixed | §3.3. The executing worker's revision is the one off the pin |
| E5 | The fine step is structurally far above row 3's 0.1 % maximum | Held | §4.1. Gate: the 0003 §1 C topology decision |
| E6 | The coarse/fine code map is non-monotonic at carries | Held | §4.2. Same gate; V3 and B1's O4 check need a declared monotonic code map |
| E7 | Row 6a's 40 ps typical / 60 ps maximum pair against the expected PVT spread | Held | §4.3. Gate: V1's measured typical and worst tap delays against both limits; an amendment is the operator's |
| E8 | Row 6b's DNL needs mismatch evidence or a systematic-only statement | Fixed; mismatch half held | §3.4. Row 6b claims systematic DNL only; random-mismatch DNL is held as open item O10 (§4.6) |
| E9 | §1 A approves C5 while §1 E holds two of its points | Fixed | §3.5. The three runnable points are named |
| E10 | V1 can exclude a TDC architecture on an uncharacterized extraction path | Fixed | §3.6. Exclusion needs the O7 round trip or a stated extraction-accuracy bound |
| M1 | Row 11 lets the 100 MHz Fallback carry 200 ps rms against 3 ps maximum for the cited part | Fixed, tightened | §3.7. Fallback ≤ 1 % of its period (≤ 100 ps rms). No receiver is named, so the receiver budget stays held under 0003 §1 F |
| M2 | Row 4's 50 % duty and 1 ps rms describe the test source, not a tolerance | Held | §4.4. Row 4 stays the stimulus; per-pair tolerance is open item O9 under the 0003 §1 D decision |
| M3 | Publish the lock window in ps with reset-to-lock time; bind the 5 µs Stretch limit to its references | Held | §4.5. Rows 9 and 10 stay Proposed under 0003 §1 D. Row 10 gives the reference/output pairs for each tier's deadline |
| M4 | Keep the 100-cycle interval beside each row 11l value | Fixed | §3.8. Row 11l and the jitter method state the interval per tier |
| M5 | Report whole-block power at each claimed output and load | Rebutted, clarified | §3.9. 0003 §1 C already requires it; row 13's condition now says so |

Nine findings are fixed (E1–E4, E8–E10, M1, M4), one is rebutted (M5) and
five are held (E5–E7, M2, M3). E8's fix also leaves one quantity held
(§4.6).

## 3. Amendments

Each item names the passage it supersedes. 0003 carries an amendment note at
its top and is otherwise unchanged, so the reviews stay checkable against the
text they reviewed.

### 3.1 Placement scope (E1, E2)

**Supersedes** the `placement-constraints.md` row of 0003 §1 A and the
reading of 0001 decision 6 it carries. Both put forward "the region
rectangles, tap order and expected pitch as hashed inputs to the placement
check".

[`placement-constraints.md`](../placement-constraints.md) at `3aa3348b` holds
none of the three. It gives no rectangle coordinate and no pitch value, and
names the mechanism as "the first thing to find out". The row now puts
forward the approach only:

> Constrain the DCO ring and tuning-bank cells as `placement-constraints.md`
> describes: grouped, in an explicit region, in ring order, with the check
> that reads the placed design after placement and after routing, and with
> passing checks archived beside the result they support. O7 covers the
> extraction hand-off.

The region rectangles, the tap order, the expected pitch and the `klt` /
OpenROAD mechanism that enforces them are open item **O8** of
[`spec.md`](../spec.md). They are settled by the first constrained placement
(#29) and its passing check. From then on they are hashed inputs to the
check, and a change to them is a spec change. 0001 decision 6 is read the
same way.

The [placement-feature smoke on main](https://github.com/2AMLogic/sky130-adpll/blob/c3a74244b80b2d77a108ad1b525f06c2373870ea/flow/placement-features/README.md)
establishes region enforcement and fixed ordered placement at the place
stage using main's pinned klt 0.10.10 wheel. It uses the 10-cell smoke
netlist. O8 still needs the PLL's actual placement inputs, their enforcement
and passing checks after placement and after routing.

The TDC delay-line clause of `placement-constraints.md` depends on rows 6a
and 6b and on the TDC cells, all held in 0003 §1 B. It is therefore part of
§1 B, not §1 A: as a production constraint it binds only if the operator
selects the multi-bit TDC (B1) and is void under B2.
`placement-constraints.md` now carries the DCO clause and the delay-line
clause separately.

That hold does not free a candidate layout from placement control. Under 0003
§5 step 2 a separately authorized TDC candidate supplies a constrained,
placement-checked layout **before** the operator selects a detector. Its
delay line is grouped in a region in tap order, with the region, order and
pitch declared before the run and checked after placement and after routing,
and the passing check is archived with the evidence. Those declared values
belong to that candidate's evidence. They are not the production values,
which stay held in §1 B and open under O8.

### 3.2 O2 restated (E3)

**Supersedes** the O2 row of 0003 §1 A ("Whether a ≈170-tap delay line is
affordable in the power budget and area"), open item O2 of `spec.md` and the
note on row 6b.

For the full line, 0003 §2 sizes one tap count that covers the required span
at every C27+skew corner, so the count follows the fastest tap. For a hybrid,
the coarse counter and fine line jointly cover that same period across
rollover. O2 now reads:

> Whether a TDC sized by 0003 §2 is affordable in the power budget and area:
> a full line with one tap count covering the slowest DCO period at every
> C27+skew corner, or a hybrid with the same continuous coverage from its
> coarse counter and fine line together.

The full-line arithmetic, for the 6,666.7 ps period of a 150 MHz DCO:

| Tap delay | Count | What it is |
|---|---|---|
| 40 ps | 6,666.7 / 40 = 166.7 → 167 | The typical-corner count at row 6a's typical limit: the former "≈170" |
| 60 ps | 6,666.7 / 60 = 111.1 → 112 | A single-corner count at row 6a's maximum |
| 35 ps | 6,666.7 / 35 = 190.5 → 191 | 0003 §2's worked typical point |
| 26.6 ps | 6,666.7 / 26.6 = 250.6 → 251 | 0003 §2's worked fastest point; the count to size, before allowances |

"≈170" understates the full line by about 1.5× in this example
(251 / 167 = 1.50). The single-delay counts in 0002 §2 and §4 are covering
counts of 167 at 40 ps and 112 at 60 ps, rounded up. The 60 ps example's
111 taps would span only 6,660 ps. Hybrid sizing follows §3.6.

### 3.3 Smoke provenance (E4)

**Supersedes** one sentence of 0003 §1 E: the smoke's "ngspice-42 binary hash
and model-library hash came from the client, which used a different PDK
revision".

[`sim/pdk-smoke/records.json`](../../sim/pdk-smoke/records.json) records the
other way round. Its `environment.remote.worker_environment.pdk.stamp_text`
is `open_pdks c6d73a35…` and its `pdk_stamp_comparison.status` is `mismatch`;
`f6eeac7dad08…`, the revision `scripts/pdk-pin.sh` pins, is the client's. The
sentence now reads:

> The 1.80 V inverter smoke ran on worker ngspice-46 with open_pdks
> `c6d73a35`, which is off the repository pin. Its ngspice-42 binary hash and
> model-library hash came from the client, which ran the pinned revision
> `f6eeac7dad08`.

The consequence 0003 draws is unchanged: the smoke stays a toolchain check.

### 3.4 Row 6b: systematic DNL (E8)

**Supersedes** the grading condition of `spec.md` row 6b at `3c5d332`,
"Linear range, DNL ≤ 1 LSB".

Differential nonlinearity is a matching figure, and no corner-only basis
carries it. 0003 §2 measures DNL at each corner "with nominal local devices"
and leaves random tap mismatch to separate characterization; row 6b claimed
more than that method measures. It now claims what it measures:

> Linear range; **systematic** DNL ≤ 1 LSB over C27+skew with nominal local
> devices.

Random tap mismatch (Monte Carlo) DNL and yield are not graded and not
claimed. A mismatch DNL figure needs Monte Carlo evidence, which is T1 item 6.
It is held as open item O10 of `spec.md` (§4.6), so that narrowing the row does
not drop the quantity. The ≤ 1 LSB number is unchanged. The claim is
narrowed to the evidence 0003 specifies.

### 3.5 C5's runnable points (E9)

**Supersedes** the corner-set row of 0003 §1 A ("Use C27 and C27+skew to plan
SPICE sweeps and C5 for iteration smoke").

§1 A approved all five points of C5 while §1 E holds both of its FF/1.98 V
points. The row now reads:

> Use C27 and C27+skew to plan SPICE sweeps. For iteration smoke use three of
> C5's five points: TT/1.80 V/25 °C, SS/1.62 V/125 °C and SS/1.62 V/−40 °C.
> C5's other two points, FF/1.98 V/−40 °C and FF/1.98 V/125 °C, are held in
> §1 E with every other 1.98 V point. Approval of the grading grids stays in
> §1 E pending O1.

The C5 row of `spec.md` says the same.

### 3.6 What a V1 result may conclude (E10)

**Amends** 0003 §2, stage 1, item 1, and open item O7.

0003 requires the O7 round trip "within a stated tolerance" only for row 15
post-layout, and V0 covers model and corner provenance, not extraction
accuracy. Yet the V1 extracted tap and 16-tap segment feed the power
extrapolation that can exclude both TDC lines, and only their exclusion opens
the bang-bang branch. An uncharacterized extraction can manufacture a miss in
either direction: too much extracted capacitance inflates tap delay (a false
row 6a miss) and power per tap, and too short a delay inflates the tap count,
so delay-line power. The rule is now:

- A V1 result may **size** an implementation. For the full line, a lower
  bound on usable tap delay across C27+skew gives a sufficient tap count
  for the required DCO period, with allowances for loading and end effects.
  For a hybrid, size the counter for the required period and the fine line
  for the coarse interval, bounding continuous coverage across rollover.
  Estimate area and power for the implementation so sized. A miss there
  applies to that sizing only (0003 §2).
- A V1 result may not **exclude** the full line or the hybrid, and so may not
  open the bang-bang branch (0003 §2, item 2), unless one of these holds for
  the extraction route its segment went through:
  1. the O7 round trip has been run on that route and passed within a
     tolerance declared before the run; or
  2. an extraction-accuracy bound for tap delay is stated with its source,
     and the miss holds throughout the allowed extraction uncertainty,
     using bounds on the quantities that establish it.
- Either way, exclusion still needs what 0003 §2 asks: every admissible
  sizing demonstrably misses a limit. Apply the architecture's span rule:
  - **Full line.** One installed tap count must cover the required DCO
    period at every C27+skew corner, including loading and end effects.
    For exclusion consider even the **fewest** taps compatible with that
    span: the count at the largest fastest-corner usable tap delay that the
    bounds and row 6a's limits allow.
  - **Hybrid.** For each admissible split, use the counter width, coarse
    interval and fine-line length at the actual tap load. Bound the
    continuous span of the combined code map across coarse/fine rollover
    at every C27+skew corner, including end effects and capture ambiguity.
    The fine line covers the coarse interval; the combined span must cover
    the required DCO period.
- For each sizing check both row 6a limits at its tap load. A resolution
  miss requires the delay's lower bound to exceed the applicable limit.
  A power miss requires a whole-block lower bound above the power limit
  at a required operating point. Include all installed taps, capture and
  readout, any coarse counter, the DCO, digital logic and output driver at
  the declared load and activity (0003 §2). Each admissible split needs
  this assessment or a bound that covers it.
- Worked case, from 0003 §6's check: a 26.6 ps lower bound on the
  fastest-corner tap delay suggests 251 taps, but "a 35 ps minimum" there
  would need only 191 (before allowances). While the bounds allow that 35 ps,
  a power miss at 251 taps alone does not exclude the line. This 35 ps is a
  possible fastest-corner minimum, not the typical-point 35 ps of §3.2 and
  0003 §2. If the fastest corner is known to reach 26.6 ps, 191 taps span only
  191 × 26.6 ps = 5,080.6 ps of the 6,666.7 ps period, so that sizing is
  inadmissible.
- Hybrid coverage example: at 26.6 ps per usable tap, 64 fine taps span
  1,702.4 ps. A counter resolving four contiguous 1,680 ps intervals could
  cover 6,720 ps with that fine line. If the continuous span is established
  through rollover at all required corners, it meets the example's
  6,666.7 ps range with fewer than 251 fine taps. The full-line power
  estimate cannot exclude this hybrid. Its resolution and whole-block
  power remain to be checked.
- Otherwise the exclusion is inconclusive and the placeholder is retained.

O7 accordingly gains a release condition. The round trip's tolerance is
declared before the round trip is run and recorded with it; a round trip
without a declared tolerance has not passed. No tolerance value is set here.
0003 §6's check already asks for the same discipline ("a power miss at 251
alone leaves the full line unresolved"). Both full-line and hybrid exclusion
must be established before the bang-bang branch opens.

### 3.7 Row 11: the Fallback allowance (M1)

**Supersedes** the Fallback clause "≤ 2 %" of `spec.md` row 11 at `3c5d332`,
and the sentence of 0003 §1 F that asks how "its proposed 200 ps RMS
allowance fits the receiver timing budget".

The market key's finding stands: 2 % of a 100 MHz period is 200 ps rms,
against a 3 ps maximum for the 25 → 100 MHz part it cites. The allowance now
reads:

> ≤ 1 % at every corner. Fallback ≤ 1 % of the 100 MHz output period
> (≤ 100 ps rms). Stretch ≤ 0.5 %.

**Basis.** This repository names no receiver of `clk_out`; 0003 §1 C and §1 F
ask for the intended receiver's load and timing requirement as things still
to identify. No sourced receiver budget therefore exists for either tier, and
none is offered. What the spec can do is stop carrying an allowance it never
derived. The former 2 % was the middle step of a 1 % / 2 % / 0.5 % tier
ladder, not a receiver's requirement. The Fallback now takes the Target's
relative allowance, 1 % of its own period:

- [D] A Fallback output divided from a 200 MHz ring (÷2) inherits the ring's
  period jitter. With consecutive ring periods independent [A], the divided
  period carries √2 × 50 ps = 70.7 ps rms, which is 0.71 % of 10 ns: inside
  1 % and outside 0.5 %. The margin rests on that assumption. A correlated
  component (flicker, supply) with coefficient ρ between consecutive periods
  gives √(2(1 + ρ)) × 50 ps, which reaches 100 ps at ρ = 1: the whole
  allowance. So with a ring at the Target's limit the divider route cannot
  exceed 100 ps from the ring's periods, but may have no margin, before the
  divider's own jitter. ρ has not been bounded and no margin is claimed; row 11
  grades the measured output, not this estimate. The DCO screen makes the divider the likely route,
  since its sampled minimum is 236.3 MHz (§5). For a direct 100 MHz ring the
  screen gives no evidence: no sampled code runs that slowly.
- [D] A 0.5 % Fallback would be 50 ps rms, which the divider route gets only
  from a ring at 50 / √2 = 35.4 ps rms: tighter than the Target asks of the
  same ring, which is not what a fallback is. Positive correlation only
  tightens that figure, to 25 ps at ρ = 1.

Tags as in 0002: [D] derived by arithmetic from a spec row, [A] an assumption
of this record.

This is a tightening. It makes no result pass and no finding pass. It is a
Proposed number like every other, for the operator to accept or replace. The
Target's own 1 % is likewise not derived from a receiver, so 0003 §1 F's hold
on row 11 stands unchanged for both tiers: before release, identify the clock
consumer's timing requirement, and show how each tier's allowance fits its
budget, or propose a different limit. A receiver budget may move this number
either way; that decision is the operator's.

The comparison the market key drew is not withdrawn: 100 ps rms remains far
from the cited 3 ps maximum, and the block stays a digital-core clock, not a
link or converter clock.

The README table still shows ≤ 2 % for the Fallback. It is the draft summary
(`README.md` is content-hashed in the T1 item 10 record) and is brought into
line with `spec.md` when the operator ratifies (0001, Consequences). Until
then `spec.md` row 11 is the reference.

### 3.8 Row 11l: the observation interval (M4)

0003 §1 F already requires each row 11l result "in ps with its 100-cycle
observation interval". The row and the jitter method now say it where they
live: every reported value carries its interval, 100 cycles being 500 ns at
200 MHz, 1 µs at 100 MHz and 250 ns at 400 MHz, and is compared only with a
figure taken over the same interval. The market key found no comparable at
exactly 100 cycles; the interval beside each value is what makes a later
comparison honest.

### 3.9 Row 13: whole-block power at each output and load (M5)

**Rebutted.** 0003 §1 C already requires what the finding asks: "Measure
whole-block supply power with the loop locked at the corresponding output
frequency over C27, including the selected detector and any output divider",
at an external `clk_out` load fixed in fF before V1, with the external load
and rail reported with each result. 0003 §3 claims no performance, so there
is no power advantage to withdraw.

**Clarified.** So that the requirement is visible where the row lives, the
grading condition of `spec.md` row 13 now reads:

> Average supply current × VDD with the loop locked at the tier's frequency:
> the whole block (DCO + detector + digital, including any output divider),
> at the external `clk_out` load declared under 0003 §1 C, with output
> frequency, load and rail reported beside each value.

### 3.10 Market review of this record at `fe372d1`: claims narrowed

The market key read this record at `fe372d1` as
[`uncompetitive`](https://github.com/2AMLogic/sky130-adpll/pull/247#issuecomment-8004339490).
`spec.md` § "Claim boundaries" answers it by narrowing what the rows may be
read to offer. No limit moves, no evidence is added, and no finding below is
called passed. Its findings are numbered P1–P8 here (F1–F8 in the review).

| ID | Finding | Answer | Still needed |
|---|---|---|---|
| P1 | Row 11: 100 ps rms against a 3 ps part, with no receiver | No receiver compatibility is claimed. The finding stands | A named receiver and its timing budget, per tier (operator) |
| P2 | Rows 1/1f/1s: no locked output | No output frequency is claimed | Loaded, locked output across each row's corners |
| P3 | Rows 4/5: no source tolerance | Ideal stimulus only; the pairs to be verified are listed and none is supported | O9 |
| P4 | Row 5s: `k` open | No fractional step or range is claimed | O11 |
| P5 | Rows 7/9/10: bandwidth, window and lock time not published together | Claimed only together, at a stated reference. Row 9 gives the accepted TDC codes. The physical window stays held | Both window edges at each operating point and the joint decision of 0003 §1 D (§4.5) |
| P6 | Row 11l: no comparable | No comparison is claimed; the interval stays beside each value (§3.8) | A figure over the same interval |
| P7 | Row 12 and temperature | Die temperature, no ambient rating; no 1.98 V operation while held | 0003 §1 E |
| P8 | Row 13: power boundary differs | No advantage is claimed (§3.9) | Total locked power per tier with output, rail and load |

The operator's 2026-12-23
[ruling](https://github.com/2AMLogic/sky130-adpll/pull/247#issuecomment-8016387897)
keeps the hold until a named receiver's timing budget justifies the 100 ps
limit. Narrowing the claim does not release it.

## 4. Holds

Each finding here stands. The change it needs is a circuit change, a
measurement or an operator decision, none of which this record makes. The
DCO screen figures are from §5.

### 4.1 Row 3 and the fine step (E5)

`design/dco.v` puts 63 `einvp_1` units in parallel with an `inv_2` stage for
each bank, so one fine-code increment adds one unit of drive to one of five
stages. The netlist fixes that nominal drive increment. It does not fix the
frequency increment, which varies across corners, and row 3 grades the step
after dither over the whole fine range.

The screen tests eight static code pairs at 30 of the 45 C27+skew points,
without dither. At its 20 ps timestep the adjacent fine step
(32,31)→(32,32) is positive at 29 points, at 1.5–5.1× the numerical 0.1 %
threshold of row 3. At the thirtieth (sf/1.62 V/−40 °C) it is −0.0140 %,
but its sign depends on the timestep: local repeats in
[`sim/dco/README.md`](../../sim/dco/README.md) give +0.2353 % at 10 ps and
+0.2347 % at 5 ps. The endpoint-derived mean step is +0.55 % to +1.16 %,
5.5–11.6× that numerical threshold. An endpoint mean cannot show
monotonicity, DNL or dither behaviour over the fine range. The full
after-dither grade is O3's.

- **Held under:** the topology decision of 0003 §1 C, which is the
  operator's.
- **Releases on:** either a ring, revised or not, whose full-code O3 sweep
  over C27+skew, pre- then post-layout, meets row 3 after dither; or a new
  record in which the operator revises row 3.
- **Until then:** row 3 is Proposed. Sampled static steps exceed its
  numerical threshold and the after-dither grade remains open. Changing
  the unit weight is a circuit change to `design/dco.v`: separate work,
  not filed by this record.

The screen bears on rows 1, 1f and 2 the same way. Its sampled range is
236.3–1326.2 MHz: the proposed 160–240 MHz margin window is inside the sampled
range at none of the 30 points, and 100 MHz at none. The ring is too fast,
not too slow. Those rows stay held under 0003 §1 C and no number changes.

### 4.2 The code map at carries (E6)

Both banks switch the same 63 cells with the same binary weights. At a carry
(C,63)→(C+1,0) the fine word drops 63 units of drive while the coarse word
adds one. The screen shows the (32,63)→(33,0) frequency falling by 36.24 % to
51.45 % of its starting value at all 30 points, and at 21 of 30 points the
fine bank's whole span exceeds the coarse bank's. The PI drives one monotone
12-bit word; the netlist's frequency does not follow it across carries.

- **Held under:** the same topology decision. It must name a code map that is
  monotonic over its declared usable range.
- **Releases on:** the O3 sweep's minimum signed frequency step across each
  carry, including the fractional codes where dither clips at fine code 63,
  and the usable monotonic code range it establishes.
- **Until then:** V3 and B1's O4 bit-accurate check consume O3's local gain
  and usable monotonic code range. They may not treat the present map as
  monotonic. Re-weighting the banks or changing the code map is a change to
  `design/` or `rtl/`: separate work, not filed by this record.

### 4.3 Row 6a and the PVT spread (E7)

Row 6a's two limits, ≤ 40 ps typical (TT/1.80 V/25 °C) and ≤ 60 ps at every
C27+skew corner, are inequalities and are jointly satisfiable. Each is applied
to the measured delay on its own, as 0003 §2 requires. The worst-to-typical
delay ratio r is a diagnostic, not a third limit: a 30 ps typical tap with a
54 ps worst tap has r = 1.8 and meets both, while 41 ps and 55 ps have r below
1.5 and miss the typical limit. r only says which limit binds: above
60 / 40 = 1.5 a typical delay must be at most 60 / r ps.

The concern behind the finding is 0002 §2's estimate of a 2–3× spread across
C27+skew (an assumption there, unquantified). That is a slowest-to-fastest
spread, not r, which is slowest-to-typical. No tap delay has been measured.

The screen does give an indication of r. At each of its eight codes, the ring's
frequency at TT/1.80 V/25 °C divided by its lowest sampled frequency
(ss/1.62 V/−40 °C at every code) is 1.66 to 1.99, and 1.81 at (32,32). All
eight exceed 60 / 40 = 1.5. If a tap's delay tracked the ring's stage delay
across PVT, the 60 ps limit would bind: the typical delay would have to be at
most 60 / r, about 30 to 36 ps, not 40. This is a planning expectation [A], not
a measurement of r. The ring is a NAND2 and inverters loaded by tri-state banks,
pre-layout with ideal wires; a tap is a different cell and load, post-layout.
It changes neither limit and grades nothing.

- **Held under:** V1, which 0003 §2 already requires to check both limits at
  the sized tap load and to report r.
- **Releases on:** V1's typical and worst delays meeting both limits. A
  demonstrated miss of either fails the row 6a screen, and any amendment to
  row 6a or 0001 decision 3 goes to the operator with the V1 data. If V1
  cannot bound the delay with the DCO running, that limit is inconclusive and
  carries to the separately authorized stage 2 test (0003 §2).
- **Until then:** row 6a is Proposed (group B). No number is changed here.

### 4.4 Row 4 and source tolerance (M2)

Row 4's 50 % duty and ≤ 1 ps rms describe the stimulus the testbench
supplies, not a tolerance the block is claimed to meet. 0003 §1 A says so
already: "Duty-cycle tolerance and the jitter a locked loop can tolerate from
a real source are open." The row's condition now says "test stimulus".

- **Held under:** open item **O9** of `spec.md` — the duty range and the
  reference-jitter statistic and interval under which each claimed
  reference/output pair acquires and stays locked — decided with rows 9 and
  10 in the joint decision of 0003 §1 D.
- **Releases on:** a source-compatibility bench per pair, with acquisition and
  sustained-lock evidence at those limits, as 0003 §1 A specifies.
- **Until then:** no source-compatibility claim is made.

### 4.5 Rows 9 and 10 (M3)

**Held under 0003 §1 D.** The operator considers the detector-specific
predicate, each tier's reference and its deadline together. For a multi-bit
TDC, row 9 accepts signed codes −4 through +4 inclusive. Row 6a limits the
mean tap delay. To obtain the physical window, use the signed code map of the
extracted TDC and sweep phase at each operating point as in 0003 §2. Bound
the transitions into and out of the accepted codes relative to zero phase,
including sweep resolution and capture ambiguity. Report the lower and upper
edges in ps separately. If either edge is unresolved, the window stays held.

**Proposed row 10 grading.** This supersedes the “over fref 10–50 MHz”
condition at `3c5d332`. Independently count consecutive reference cycles
from reset release with a fresh valid result satisfying row 9's in-window
predicate. A missing, invalid or stale result, or an out-of-window sample,
restarts that count. Apply the physical edge and frequency criteria of
0003 §2 to detector-selection evidence.

At the first `lock` assertion the independent count must be at least 64,
including the asserting cycle. Reject any assertion before qualification,
even if a later run qualifies. Record elapsed cycles and accepted samples
at first assertion, and elapsed time from reset release to the end of the
first independently qualified 64-cycle window. Both the first assertion
and independent qualification must occur by the tier's deadline. A missing
assertion or a qualification timeout also fails. Grade the worst elapsed
time from reset release to the qualified first assertion over the specified
starting codes at every C27 corner for each pair below, including pipeline
fill as in 0003 §2.

| Tier | Reference (MHz) | N | Output (MHz) | Deadline |
|---|---|---|---|---|
| Target | 200/N | Every integer from 4 to 20 | 200 | ≤ 20 µs |
| Fallback | 25 | 4 | 100 | ≤ 100 µs |
| Stretch | 25 | 16 | 400 | ≤ 5 µs |
| Stretch | 50 | 8 | 400 | ≤ 5 µs |

Qualification alone takes 64 / fref with a valid in-window sample every
reference cycle. This consumes 2.56 and 1.28 µs at the two Stretch references.
At 10 MHz it would take 6.4 µs, already longer than the 5 µs Stretch deadline.
The joint decision requires acquisition evidence from reset for each pair
with its physical lock window and elapsed time to qualified lock. Report
phase-step recovery separately.

### 4.6 Random tap-mismatch DNL (E8, the half row 6b no longer claims)

Over a line of minimum-drive cells, device mismatch can be the larger part of
DNL, and corners at nominal local devices do not see it. No size for it is
given here: none has been simulated.

- **Held under:** open item **O10** of `spec.md`. Its owner is the operator's
  detector selection (0003 §2, option B1), under which 0003 already leaves
  "random tap mismatch and yield" open.
- **Releases on:** Monte Carlo mismatch DNL of the extracted delay line over
  C27+skew, combined with the corners rather than replacing them, with the
  sample count, seeds, estimator, confidence level, acceptance limit and a
  deterministic negative control (a seeded degradation of DNL that the
  campaign must detect) all declared before the run, and graded in a
  `klt yield` JSON report (T1 item 6).
- **Until then:** no mismatch-DNL or yield claim is made, and B1 does not close
  on row 6b's systematic figure alone as linearity evidence for silicon.
- **Under B2:** void with rows 6a and 6b.

## 5. Evidence used: the pre-layout DCO screen

[`sim/dco/README.md`](../../sim/dco/README.md) screens the provisional ring of
`design/dco.v` (revision `7a2bb5b`, unchanged since). It postdates the key
reviews and is cited here with its limits:

- Pre-layout, simulated, ideal wires, a 10 fF load on `clk_out`.
- 30 of the 45 C27+skew points: the 15 points at 1.98 V are held under 0003
  §1 E and were not run.
- Eight code pairs per point: (0,0), (0,63), (63,0), (63,63), (32,31), (32,32),
  (32,63), (33,0). It is not a sweep of the full code.
- Frequency is the reciprocal of the mean interval between rising VDD/2
  crossings of `clk` from 10 ns to 60 ns, at a 20 ps timestep.
- Partial screen: row 2 is graded post-layout, row 3 after dither, and
  O3 stays open.

Figures cited in this record, recomputed on 2026-12-23 from the committed
reports with `python3 sim/dco/summarize.py` (exit 0, all 240 units usable,
one worker build), and independently from the crossing timestamps in
`sim/dco/records.json` and `sim/dco/records-rest/*.json`:

| Quantity | Value | Where used |
|---|---|---|
| Sampled frequency range | 236.3 MHz (ss/1.62 V/−40 °C, code (0,0)) to 1326.2 MHz (ff/1.80 V/125 °C, code (63,63)) | §3.7, §4.1, §4.2 |
| Adjacent fine step (32,31)→(32,32) | −0.014 % to +0.515 % of f; 29 positive, 1 negative at a 20 ps timestep (the negative one, −0.0140 %, is +0.2347 % at 5 ps); the positive static steps are 1.5–5.1× row 3's numerical 0.1 % threshold | §4.1 |
| Endpoint-derived mean fine step | +0.55 % to +1.16 % of f, 5.5–11.6× that numerical threshold | §4.1 |
| Coarse carry (32,63)→(33,0) | −36.24 % to −51.45 % of the starting frequency; −44.264 % to −69.269 % of the midpoint frequency | §4.2 |
| Typical / slowest frequency at one code (TT/1.80 V/25 °C over ss/1.62 V/−40 °C) | 1.66 to 1.99 over the eight codes; 1.81 at (32,32) | §4.3 |
| Banks not ordered as named | Fine span exceeds coarse span at 21 of 30 points | §4.2 |

The screen measures ring frequency. It measures no tap delay, so it grades
nothing in row 6a; its slowest-to-typical ratio is used only as the indication
of §4.3. It measures no jitter or power, so it transfers nothing to rows 11 or
13.

## 6. What this record does not do

It is not ratified, and merging this PR does not ratify it.

Key approval at a PR head is a review verdict. The operator ratifies on #2,
by instructing that each `Status` line flip and the README marker come off;
until then every record in `spec/` reads **Proposed**.

- Chooses no phase detector. The multi-bit TDC stays the placeholder
  (0003 §2, option A).
- Relaxes no limit. One number moves, and it tightens: row 11's Fallback
  clause, 2 % to 1 % (§3.7). The conditions of rows 4, 6b, 11l and 13 are
  narrowed to what the cited method measures. §3.10 narrows the claims made
  from the rows and adds open item O11; it changes no limit. Row 10 grades
  each tier's deadline at the reference/output pairs in §4.5.
- Touches no file under `design/` or `rtl/` and runs no simulation.
- Rewrites nothing in 0003, 0002 or 0001 beyond what §3 lists: an amendment
  note at the top of 0003, decision 6 of 0001, and the sizing note and
  covering-count arithmetic in 0002.
- Files no issue. The circuit work that would release §4.1 and §4.2, and the
  V1–V3 plan that would release §4.3, await the operator's direction on #2
  (ROADMAP, open questions 2 and 3).
- Changes no hold of 0003 §1 E: the 1.98 V endpoint and the grading grids
  stay as they were.

## 7. Return to the operator

After this record merges, final ratification returns to the operator on #2.
The decisions waiting there:

1. Whether the scope 0003 §1 names, as amended here, is ratified.
2. Which detector option to take: A, B1 or B2 (0003 §2).
3. Whether row 11's Fallback allowance stands at 1 % (§3.7) or a named
   receiver's timing budget replaces it.
4. Whether the next step on the DCO is a redesigned ring against rows 2 and 3,
   or a revision of those targets (§4.1, §4.2).

The operator names the scope ratified so that the text approved and the text
merged agree. The `Status` lines and the README marker then change on the
operator's instruction.

Fresh EE and market key verdicts at this record's head are requested through
the ratification lane. No agent posts them.

## 8. Validation of this record (what a reviewer should check)

- **0003 is unchanged but for its amendment note, and `design/dco.v` is
  unchanged.** `git diff --stat 3aa3348b HEAD --
  spec/decisions/0003-spec-ratification.md design/dco.v` lists 0003 with
  insertions only, at its top, and does not list `design/dco.v`.
- **No status moved.** `grep -rn 'Status:' spec/ | grep -vc Proposed`
  prints `0`. `README.md` is untouched: `git diff --stat 3c5d332 HEAD --
  README.md` prints nothing.
- **The screen reproduces.** `python3 sim/dco/summarize.py` exits 0, and its
  tables equal the committed block of `sim/dco/README.md` apart from heading
  level. The figures of §5 follow from the crossing timestamps: frequency is
  the reciprocal of the mean interval between consecutive
  `clk_rise_xings.crossings.times` from 10 ns to 60 ns. Each fine-step
  percentage divides the signed step by the midpoint of its two frequencies.
  The carry has two series: 36.24–51.45 % divides the drop by the starting
  frequency, (32,63); 44.264–69.269 % divides it by the midpoint.
- **Tap counts.** 1 / 150 MHz ≈ 6,666.7 ps. Divide by 60, 40, 35 and
  26.6 ps and round up: 112, 167, 191, 251. 111 × 60 = 6,660 ps, short of one
  period. 251 / 167 = 1.50. 191 × 26.6 = 5,080.6 ps, also short of one period.
- **V1 hybrid exclusion (§3.6).** With usable taps of 26.6 ps, four contiguous
  coarse intervals of 1,680 ps and 64 fine taps give 6,720 ps combined span
  and 1,702.4 ps fine span, enough to cover one 150 MHz period through
  rollover in this idealized example. Reject an exclusion based only on
  the full line's 251-tap power miss. As negative controls, 63 taps span
  1,675.8 ps and leave a rollover gap, while three intervals cover only
  5,040 ps. The span check must reject either. A power bound straddling the
  limit for an otherwise admissible hybrid leaves exclusion inconclusive.
- **C5.** Of its five points (`spec.md`, corner sets), exactly TT/1.80 V/25 °C,
  SS/1.62 V/125 °C and SS/1.62 V/−40 °C are at or below 1.80 V.
- **Smoke provenance.** `jq -r '.environment.remote.worker_environment.pdk.stamp_text,
  .environment.remote.worker_environment.pdk_stamp_comparison.status'
  sim/pdk-smoke/records.json` prints `open_pdks c6d73a35…` and `mismatch`;
  `scripts/pdk-pin.sh` sets `CIEL_SKY130_VERSION` to `f6eeac7dad08…`.
- **Row 6a.** 60 / 40 = 1.5; for r = 1.8, 60 / r = 33.3 ps, the figure 0003 §2
  already works. 30 / 54 ps (r = 1.8) meets both limits; 41 / 55 ps
  (r = 1.34) misses the typical one.
- **Row 11.** 1 % of 10 ns is 100 ps; √2 × 50 ps = 70.7 ps is 0.71 % of
  10 ns; 50 / √2 = 35.4 ps. At ρ = 1, √(2 × 2) × 50 = 100 ps and
  50 / 2 = 25 ps.
- **Ring ratio.** For each code column of the frequency table that
  `python3 sim/dco/summarize.py` prints, divide the tt/1.80/25 value by the
  column minimum: 1.66 to 1.99. 60 / 1.99 = 30 ps; 60 / 1.66 = 36 ps.
- **TDC lock-window check (§4.5).** Put the transition from code −1 to 0 at
  zero phase. Give codes −4 through −1 widths of 50 ps each and codes 0
  through +3 widths of 30 ps each, with 40 ps bins elsewhere. The mean is
  40 ps and each bin is within ±0.25 LSB DNL, yet the lower lock edge is
  −200 ps. Repeat with widths of 75, 45 and 60 ps respectively. The mean is
  60 ps and the lower edge is −300 ps. A window derived from four mean tap
  delays misses the accepted edge in both cases.
- **Row 11l.** 100 cycles is 500 ns at 200 MHz, 1 µs at 100 MHz and 250 ns at
  400 MHz.
- **Row 10 test points (§4.5).** Check each pair using fout = N × fref.
  All 17 Target ratios give 200 MHz, the sole Fallback pair gives 100 MHz,
  and both Stretch pairs give 400 MHz. As negative controls for Fallback,
  10 and 50 MHz at fixed N = 4 give 40 and 200 MHz. Exclude both from the
  100 µs grade. At 10, 25 and 50 MHz the 64-cycle qualification intervals
  are 6.4, 2.56 and 1.28 µs respectively.
- **Row 10 qualification (§4.5).** At the 25 MHz Stretch reference, use
  63 fresh valid in-window samples, one invalid cycle, then at least
  64 fresh valid in-window samples, with all other acquisition criteria
  satisfied. For this cycle-aligned example the present RTL's held counter
  can first assert at cycle 65 (2.60 µs), when the independent count is one.
  Reject that assertion and report the first uninterrupted window ending
  at cycle 128 (5.12 µs), also beyond 5 µs. Repeat at 50 MHz. Both the
  assertion and independent qualification times (1.30 and 2.56 µs) meet
  the 5 µs deadline, yet the early assertion still fails. As a positive
  control, a contiguous 64-sample run with assertion at cycle 64 at
  25 MHz (2.56 µs) qualifies.
  As another negative control, a qualifying window by cycle 64 with no
  assertion until cycle 126 (5.04 µs) misses the deadline.
- **Every disposition points somewhere.** For each row of the §2 table, the
  section named exists and quotes the passage it supersedes.
- **Links resolve.** Every relative link in this record and in the files it
  names.
- **The one test that reads `spec.md` still passes.**
  `python3 -m unittest discover -s verification -p 'test_dco_screen.py'`.
