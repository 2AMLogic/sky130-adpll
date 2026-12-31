# 0005 — Ratification of group A design requirements

**Status: Ratified on merge.** Merging this PR ratifies only the clauses in
the table below. Both the EE and market keys must pass at the PR's current
head. Until merge, these clauses are Proposed. PR #247 reconciled the
earlier reviews at its own head. This PR requires fresh verdicts under the
[2026-12-31 ruling on #2](https://github.com/2AMLogic/sky130-adpll/issues/2#issuecomment-8254611525).

## Scope

The table follows [0003 §1 A](0003-spec-ratification.md) with the
placement and corner amendments in [0004 §3](0004-key-review-reconciliation.md).
Row IDs refer to the [parameter table](../spec.md#parameter-table), and
decision numbers to [0001](0001-target-spec.md). Ratification fixes design
inputs and acceptance criteria. Performance claims still require evidence.

| Source | Clause ratified on merge | Boundary |
|---|---|---|
| Row 4 | Ideal reference at the block boundary, 10–50 MHz, typically 25 MHz, at 50 % duty and ≤ 1 ps rms source jitter | Real-source duty and jitter tolerance for each reference/output pair await O9. |
| Row 8 and decision 4 | Digital PI filter with power-of-two shift gains. Develop integer-N first. | Gain values and word widths await O4. Bandwidth, multiplication ratios and fractional-N stay Proposed. |
| Row 12 and decision 1 | Single shared core rail, 1.62 V minimum and 1.80 V nominal as design inputs. Use −40 to +125 °C die temperature for test planning. | The 1.98 V maximum, grading grids and operating claims at the endpoints stay open. |
| Corner sets (decision 1) | Use C27 and C27+skew for SPICE sweep planning. Use TT/1.80 V/25 °C, SS/1.62 V/125 °C and SS/1.62 V/−40 °C for C5 iteration smoke. | Both FF/1.98 V C5 points and all other 1.98 V points are held. Grading-grid approval awaits O1. |
| Row 14 and decision 1 | Implement the block entirely in `sky130_fd_sc_hd` standard cells. | Whole-block conformance requires a leaf-cell audit of the integrated netlist. |
| Row 15 | Require clean DRC on the assembled routed top and clean LVS covering the partitions and their interconnections, as specified in 0003 §1 A. | STA and post-layout re-verification stay Proposed under 0003 §1 E. |
| Decision 6 | Group the DCO ring and tuning banks in explicit regions in ring order. Check the placed design after placement and again after routing. Archive both passing checks with the result. | O8 holds the actual rectangles, order, pitch and enforcement mechanism. Production TDC placement awaits detector selection. [Placement approach](../placement-constraints.md) |

## Held scope

All other clauses stay **Proposed**, including 0003 §1 B–F and the holds in
0004 §4. Open items O1–O11 retain their evidence or decision gates, including
O6 acceptance of the recorded harness pin and O7's extraction round trip.
The operator still decides the detector, whether to authorize V0–V3 or any
simulation spend, and whether to redesign the DCO or revise its targets.

Record 0003 itself and row 11 remain **Proposed**. The 100 ps rms Fallback
limit still needs a named receiver whose timing budget justifies it. The
December 31 ruling changes who ratifies the named scope. The separate
[receiver-budget ruling of December 23](https://github.com/2AMLogic/sky130-adpll/pull/247#issuecomment-8016387897)
continues to govern 0003 and row 11.
