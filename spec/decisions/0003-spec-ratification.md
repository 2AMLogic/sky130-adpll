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
evidence. Verification cannot record a graded result against a draft, so the
numeric and architecture targets that do not depend on that choice need the
operator's approval now. This record names exactly what is put to the
operator, so that one approval is one auditable act. It restates no number
and alters none: the values are those of the records named above, at the
commit named above.

## 1. Scope proposed for ratification

Five groups. Group A is put forward for ratification as written. Group B is
the phase-detector fork, where the operator chooses (§2). Groups C, D and E
are held: they stay **Proposed** and are not ratified by option A.

### A. Numeric and architecture targets outside the phase-detector fork

| Record | What is put forward |
|---|---|
| `spec/spec.md` corner sets | **C27**, **C27+skew**, **C5** and their uses, as defined there, **for SPICE grading only**; their use as a static-timing grading set is held (§1 E) |
| `spec/spec.md` rows | `1` output frequency (Target); `1f` output frequency (Fallback); `4` reference input frequency; `5` multiplication N (integer-N, Target); `5f` multiplication (Fallback); `7` loop bandwidth; `8` loop filter; `11` period jitter (rms; its Stretch clause is held, §1 E); `11l` long-term jitter (informational); `12` supply; `13` power (its Stretch clause is held, §1 E); `14` implementation; `15` signoff (DRC and LVS clauses; its STA clause is held, §1 E) |
| `spec/spec.md` jitter method | The whole "Jitter method" section as written: basis, simulator and noise, run length, seeds, estimator, convergence check, supply noise |
| `spec/spec.md` open items | O1, O4, O5, O6 and O7 preserved as explicit gates; O2 is held in group B and O3 in group C (table below) |
| `0001-target-spec.md` decisions | 1 library and supply; 4 loop; 5 jitter method; 6 placement |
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

Ratifying O1, O4, O5, O6 and O7 as gates (and, through groups B and C, O2 and
O3 once released) confirms each as an open item that only its named
measurement closes. It settles none of them and authorizes no number.

**Why group A ratifies rows 1, 1f, 11, 13 and the other targets without
evidence.** Group A ratifies *targets to be graded*, not claims of
performance. No locked-loop, extracted or post-layout record exists for
rows 1, 1f, 11 or 13, and none is asserted (§3); the EE key's
`insufficient-evidence` marks on those rows describe the absence of results,
which this record does not dispute and does not need to remove. Ratification
fixes the acceptance criterion in advance, so that later results are graded
against a number no agent can relax (CLAUDE.md, "Spec changes go through
`spec/`"). The tier structure of row 13 and the statistical gate for the
analog partition are not ratified as proven: they are the criteria the
measurements will be held to. If the operator holds that a ratification must
wait for evidence, that is a ruling on what ratification means, and it is the
operator's to make when answering §2; this record does not make it.

For Fallback, rows 1f and 5f require a 100 MHz output at every C27 corner
(25 MHz reference, N = 4). The Fallback jitter and power limits in rows 11
and 13 apply at that frequency. In `design/dco.v`, the ring drives the output
through a buffer. The divider in `rtl/adpll_top.v` feeds only the phase
detector, so the 150 MHz DCO floor in `spec/spec.md` leaves 100 MHz out of
reach on that path. Merging this record therefore obliges the group C
decision record (§1 C) to cover 100 MHz at every C27 corner, either by
extending DCO tuning down to 100 MHz or below, or by adding an output
divider that delivers the specified ratio. Row 2 stays Proposed with its
existing tuning-range and margin requirements.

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

Rows 11 and 13 do not change with the choice; they are the criteria the
choice is graded against (0002 §1, C1 and C2).

### C. DCO-topology-coupled items (held; EE review of `cbf7244`)

`0001` decision 2 selects a variable-stage-count ring with a tap mux for
coarse tuning. The committed `design/dco.v` closes a fixed five-stage ring
and uses binary-weighted parallel `einvp_1` banks for both coarse and fine
tuning. The two give different frequency-versus-code curves, so the operator
cannot be asked to bind rows 2 and 3 against an undetermined circuit. These
stay **Proposed** and out of group A until a new decision record names the
intended topology and characterizes that revision.

| Item | Why it is held |
|---|---|
| `0001-target-spec.md` decision 2 | Text and committed circuit disagree on the coarse-tuning mechanism |
| `spec/spec.md` row `2` | Tuning law depends on the topology |
| `spec/spec.md` row `3` | Fine LSB depends on the topology |
| Open item O3 | Achieved range and LSB are measured on the chosen topology |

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
| `spec/spec.md` row `11` Stretch clause (`Stretch ≤ 0.5 %`) and row `13` Stretch clause (`Stretch ≤ 1 mW`) | Both are defined at the 400 MHz tier that row `1s` holds, so they are approved with it. Group A ratifies rows `11` and `13` for the Target and Fallback tiers only; neither Stretch figure is ratified or relaxed here, and no `spec/spec.md` number changes. The same clause-level hold already applies to row `15`'s STA clause |
| Corner sets C27 / C27+skew / C5 as an STA grading set, and the STA clause of row `15` | The installed `sky130_fd_sc_hd` liberty ships tt/ss/ff at T ∈ {−40, 25, 100} °C, V ∈ {1.28…1.95}: of C27's 27 points one (`tt_025C_1v80`) exists, and there is no SF/FS liberty. O1's answer for STA is therefore a definition change, not a file list |

Group A ratifies C27, C27+skew and C5 for SPICE grading only. It also
ratifies row 15's DRC and LVS clauses. Redefining the STA grading set needs
a new decision record.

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
Agents do not relax the spec.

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
  ratified. Rows 6, 6a, 6b, 8a, 9, 10, O2 and 0001 decision 3 (groups B and D),
  rows 2, 3, O3 and 0001 decision 2 (group C), and all of group E stay
  **Proposed**. Group E holds rows 1s and 5s, the Stretch clauses of rows 11
  and 13, the STA use of the corner sets, and row 15's STA clause. The TDC
  stays the placeholder. V0–V3 are authorized within the cap. The operator
  chooses the detector later in a new decision record, using the measured
  results.
- **B1 — choose the multi-bit TDC now.** Group A plus rows 6, 6a, 6b, 8a, 9
  and 0001 decision 3, ratified as written. O2 stays open as the risk to
  row 13. Row 10 stays held with row 9: it is approved only in the record that
  fixes the lock predicate, the reference frequency per tier and the deadline
  (§1 D), so B1 does not bind it. Groups C and E are unaffected by the choice
  and stay **Proposed**.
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
the fork approves option A only (and groups C, D and E stay held under every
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
  only their own narrow scope. Approving the validation plan (V0–V3) is
  separate from, and does not evidence, those limits; they are acceptance
  criteria to be graded, not results. Device mismatch and yield are not
  covered, and the jitter seeds sample time-domain noise only.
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
- Every row ID of `spec/spec.md` is in §1 (groups A–E, 13 / 5 / 2 / 1 / 2): the 23 IDs `1, 1f, 1s, 2, 3, 4, 5,
  5f, 5s, 6, 6a, 6b, 7, 8, 8a, 9, 10, 11, 11l, 12, 13, 14, 15`; every decision
  of 0001 (1–6); every open item (O1–O7).
- The summary of 0002 §6–7 matches that record, and the cap is not enlarged.
