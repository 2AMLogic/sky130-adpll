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
  line in the records above, and the README draft status. No simulation was
  run to write it.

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
| `spec/spec.md` corner sets | C27 for SPICE grading, C27+skew for cell-level SPICE, and C5 for iteration smoke only. Section 1 E holds their STA use. |
| `spec/spec.md` rows | `4` reference input frequency, `7` loop bandwidth, `8` loop filter, `12` supply, `14` implementation, `15` signoff (DRC and LVS clauses only, with STA held in §1 E) |
| `spec/spec.md` open items | O1, O4, O6 and O7 as gates. O2 belongs to §1 B, O3 to §1 C and O5 to §1 F. |
| `0001-target-spec.md` decisions | 1 library and supply, 4 loop, 6 placement |
| `placement-constraints.md` | The DCO/TDC placement-constraint approach; the "Check, not trust" verification (a result whose placement check is missing or failed is not recorded); the extraction hand-off (O7) |

| Open item | Question it leaves open |
|---|---|
| O1 | Which PDK corner files implement C27 / C27+skew for `sky130_fd_sc_hd` |
| O2 | Whether a ≈170-tap delay line is affordable in the power budget and area *(phase-detector-coupled; §2)* |
| O3 | DCO tuning range and fine LSB actually achieved at each corner *(DCO-topology-coupled; §1 C)* |
| O4 | PI gains and word widths |
| O5 | Calibration of equivalent noise injection to device thermal noise |
| O6 | Pinned harness reference from a sibling |
| O7 | Path from extracted placed-block parasitics into ngspice |

Group A sets design requirements. Row 4 describes the source at the block
boundary. Row 7 still needs the O4 model and the closed-loop step response.
Row 12 defines the intended supply range. A graded SPICE result needs the
O1 model-file mapping and support for its operating point, including model
validity at 1.98 V for the high-supply corners. Record the PDK revision and
simulator build used for the run.

### B. Phase-detector-coupled rows

These are written in multi-bit TDC terms and wait on the operator's choice in
§2; group A does not ratify them.

| Item | Why it is coupled |
|---|---|
| `spec/spec.md` row `6` | Phase detector: names the multi-bit TDC |
| `spec/spec.md` row `6a` | TDC resolution: one delay-line LSB |
| `spec/spec.md` row `6b` | TDC range: delay-line length |
| `spec/spec.md` row `8a` | Word widths: the 9-bit signed phase error assumes a multi-bit detector |
| `spec/spec.md` row `9` | Lock definition: written in TDC LSBs |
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
clock feeds the phase detector. Under row 2's proposed 150 MHz floor, this
path cannot deliver the 100 MHz Fallback output.

| Item | Evidence for the operator's next decision |
|---|---|
| `0001-target-spec.md` decision 2, `spec/spec.md` rows `2` and `3`, O3 | Name the implemented topology and revision. Sweep its full tuning code over C27+skew before and after layout, including row 2's ≥ 20 % margin on both sides of 200 MHz and row 3's fine step. |
| Rows `1` and `5` (Target) | Show 200 MHz within the characterized range and verify the locked post-layout output with the specified reference and integer ratios over C27. The inverter smoke record does not characterize the loaded ring. |
| Rows `1f` and `5f` (Fallback) | Show how the implemented circuit reaches 100 MHz, through extended DCO tuning or an output divider. Identify the feedback and output ratios separately and verify a locked 100 MHz **at the output** after layout from 25 MHz (`fout/fref = 4`) at every C27 corner. |
| Row `13` (Target and Fallback clauses) | Measure whole-block supply power with the loop locked at the corresponding output frequency over C27, including the selected detector and any output divider. Section 1 E also holds the Stretch clause. |

The proposed frequencies, ratios and power limits stay available for design
comparisons. The operator can release each tier in a subsequent decision
record citing its implementation and provisional results. Releasing an output
tier also leaves its jitter clause subject to §1 F.

### D. Lock time stays with its lock definition

Row `10` ends at the first `lock` assertion, which row `9` defines in TDC LSBs
(group B). The committed RTL requires 64 consecutive in-window samples, so at
10 MHz qualification alone takes about 6.4 µs, above the 5 µs Stretch limit if
the 10–50 MHz grading range applies to that tier. Row `10` is therefore held
with row `9`: the lock predicate, the reference frequency for each tier, and
the deadline are approved together, in the record that resolves §2. Row 10 is
not ratified by option A.

### E. Items bound to something not yet runnable (held; EE review of `772f178`)

| Item | Why it is held |
|---|---|
| `spec/spec.md` row `1s` | Binds 400 MHz at every corner; its implementing row `5s` reads "Not designed until integer-N closes" with no evidence column |
| `spec/spec.md` row `5s` | Held with `1s`: the Stretch pair is approved together once integer-N closes |
| Stretch clauses of rows `11` (≤ 0.5 % jitter) and `13` (≤ 1 mW power) | Both require the locked 400 MHz output. Row 11 also requires the method in §1 F. Row 13 needs a whole-block power measurement at that operating point. |
| Corner sets C27 / C27+skew / C5 as an STA grading set, and the STA clause of row `15` | The installed `sky130_fd_sc_hd` liberty ships tt/ss/ff at T ∈ {−40, 25, 100} °C, V ∈ {1.28…1.95}: of C27's 27 points one (`tt_025C_1v80`) exists, and there is no SF/FS liberty. O1's answer for STA is therefore a definition change, not a file list |

Group A retains the SPICE corner definitions and the smoke-only use of C5.
A new decision record must define the STA grading set.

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

A subsequent decision record must close O5 with a reproducible sky130
ring bench on a named ngspice build and PDK revision. Document the injection
sites and amplitudes, their calibration against the reference in O5, the
error from approximating time-varying device noise, and independent,
repeatable noise seeds. State whether the evidence supports an RMS estimate
or a conservative upper bound. If only a bound is defensible, specify its
scope and transfer to the locked block across C27. Include deterministic
period variation and the random contribution in the comparison with row 11.
An upper bound within the limit can establish a pass. One above the limit
leaves the verdict open. Row 11l needs its own 100-cycle evidence. Grading
row 11 awaits operator approval of the method and evidence at the
corresponding locked output (§1 C or E).
Preliminary jitter figures must carry their method and provisional status.

## 2. The phase-detector fork: the operator's choice

**What 0002 §6–7 recommends.** Do not ratify either detector on the present
evidence: jitter and power rank first in the criteria and are gaps for both
alternatives. Carry the multi-bit TDC as the working baseline, explicitly as a
placeholder and not as a result of the comparison. Authorize the bounded
validation plan so that the choice is made on measured numbers. The decision
rule is stated in advance (0002 §6, rule 3): keep the TDC if the extrapolated
block stays within row 13 at every C27 corner with LSB within row 6a's limit;
otherwise propose the bang-bang detector as a spec change if its behavioural
model meets row 11 with at least 20 % jitter margin (0002's exact selection
threshold); otherwise ask the operator to relax a tier.
The V3 comparison is behavioural. If the model lacks the ring-noise evidence
needed to evaluate the margin, that branch of the rule remains undecided.
A V3 comparison cannot release a jitter or power hold.

**The plan and its cap (0002 §7).**

| Step | Work |
|---|---|
| V0 | Resolve O1: list the PDK corner files |
| V1 | One `hd` delay tap and a 16-tap segment, extracted, SPICE over C27+skew: per-tap delay and power, LSB spread, extrapolation to O2 |
| V2 | Hybrid (coarse counter + short line) estimate from V1 |
| V3 | Behavioural loop model, bang-bang vs TDC, parameterised with V1 and O3 |
| V4 | Excluded: ngspice transient-noise confirmation needs its own estimate and approval |

Cap: V0–V3 only — at most one corner grid of V1 (`klt sim` corners request on
the batch fleet) and zero transient-noise campaigns.

**The options.**

- **A — adopt 0002 §6–7 as written (the recommendation).** Group A is
  ratified. Groups B through F stay **Proposed** as enumerated in §1. The TDC
  stays the placeholder. V0–V3 are authorized within the cap. The operator
  chooses the detector later in a new decision record, using the measured
  results.
- **B1 — choose the multi-bit TDC now.** Group A plus rows 6, 6a, 6b, 8a, 9
  and 0001 decision 3, ratified as written. O2 stays open as the risk to
  row 13. Row 10 stays held with row 9: it is approved only in the record that
  fixes the lock predicate, the reference frequency per tier and the deadline
  (§1 D), so B1 does not bind it. Groups C, E and F also stay **Proposed**,
  including the output tiers, their power limits and the jitter method.
- **B2 — choose the bang-bang detector now.** A spec change this record
  cannot encode, because the replacement values do not exist. Per 0002 §3:
  row 6 rewritten; rows 6a and 6b no longer apply; row 8a's 9-bit phase error
  and row 9's lock-in-TDC-LSBs rewritten; 0001 decision 3 rewritten to select
  the bang-bang detector; O2 (the delay line) no longer applies; the 2-bit
  sigma-delta dither of 0001 decision 2 re-examined. It needs a new decision
  record carrying those values before anything is ratified.

**Recording the choice.** The operator names the option in the ratification
comment on this PR. As written, this record is option A. B1 or B2 is a request
to amend it first — B2 through a new decision record carrying the replacement
rows — so that the text approved and the text merged are the same. Silence on
the fork approves option A only (and groups C through F stay held under every
option): B1 and B2 cannot happen by silence, because
both change what rows 6, 6a, 6b, 8a and 9 mean.

## 3. What this ratification does not do

- Settles no open item: O1–O7 all stay open until the measurement named for each
  is recorded.
- Runs nothing: under option A, V0–V3 are authorized, not run; V4 stays
  excluded.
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

Parked on #19 and released by the operator's ruling, each per its own park
record:

- #29 (T1 item 2, layout) — waits on `placement-constraints.md` (§1 A) and on
  the phase-detector choice (§2).
- #52 (TDC cell-level SPICE benches for rows 6a and 6b) — waits on the
  phase-detector choice (§2); its own scope closes it as not planned under
  B2.
- #30, #31, #33 — transitively behind #29.

## 6. Validation of this record (what a reviewer should check)

- The four records and `README.md` are unchanged since `ba95b1c`:
  `git diff --stat ba95b1c HEAD -- spec/spec.md
  spec/decisions/0001-target-spec.md
  spec/decisions/0002-phase-detector-comparison.md spec/placement-constraints.md
  README.md` prints nothing.
- Check the 23 row IDs against §1. Counting each row once in its primary
  group gives A (6), B (5), C (7), D (1), E (2), F (2). For the split rows,
  check the tier clauses of 11 and 13 against their output conditions and
  the STA clause of 15 against group E. Check all six decisions in 0001
  and open items O1–O7.
- The summary of 0002 §6–7 matches that record, and the cap is not enlarged.
