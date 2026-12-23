# DCO and TDC placement constraints — approach

Status: Proposed (part of decision 0001; amended by decision
[`0004`](decisions/0004-key-review-reconciliation.md) §3.1 and §3.6). This
records the approach and how it is checked. Nothing here has been run; the
exact `klt` and OpenROAD commands are open until the first attempt, and every
gap found is filed against `2AMLogic/klayout-tools` as generic tool friction.

## Scope of this file

This file is the **approach**. It contains no region rectangle coordinates,
no tap order, no expected pitch value and no enforcing command, so none of
those is put forward for approval: decision 0003 §1 A puts forward the
approach and its check only. The values and the mechanism are open item O8 of
[`spec.md`](spec.md), settled by the first constrained placement (#29) and
its passing check. Once they exist they are hashed inputs to the check, and a
change to them is a spec change.

## Why

DCO frequency and TDC resolution depend on cell delays and wire loads. A
placement that moves between runs moves those numbers, so the spec rows that
depend on them (2, 3, 6a, 6b, 11) are only valid for a constrained placement.

## Constraint

Two clauses, in the groups decision 0003 keeps them in.

**DCO ring and tuning banks (0003 §1 A).** The ring cells and both tuning
banks are grouped, and each group is placed in an explicit region (a
rectangle in the floorplan), in ring order. This clause serves rows 2, 3 and
11 and does not depend on the phase-detector choice.

**TDC delay line (0003 §1 B).** The delay-line cells are grouped in their own
region with a fixed order along one axis, so adjacent taps are adjacent
cells. This clause serves rows 6a and 6b, which are held with the
phase-detector choice: as a production constraint it binds only if the
operator selects the multi-bit TDC (B1) and is void under B2.

A TDC candidate layout authorized before that selection (0003 §5 step 2) must
still be constrained and placement-checked: its region, tap order and pitch
are declared before the run, the check below runs against them, and the
passing check is archived with the candidate's evidence. Those values are not
the production values, which stay open (O8).

Mechanism for either clause: OpenROAD placement regions/groups, or pre-placed
instances with FIXED status, driven through `klt`. Which is available and how
`klt` expresses it is the first thing to find out (O8).

Routing of the ring and delay-line nets is kept inside the region (no
detours) where the router allows it.

## Check, not trust

After placement, and again after routing, a script reads the placed design
(DEF/ODB) and fails if any group instance is outside its region, if tap order
differs from the netlist order, or if instance pitch deviates from the
expectation. The region rectangles, the order and the expected pitch it
checks against are the O8 values (for a TDC candidate layout, the values
declared for that candidate), hashed as inputs to the check. The check
output is stored with the result it supports. A result whose placement check
is missing or failed is not recorded.

## Extraction hand-off (open item O7)

Route: placed-and-routed block → parasitic extraction (SPEF from OpenROAD, or
layout extraction through `klt`) → conversion to an ngspice netlist with the
DCO/TDC cells as SPICE subcircuits and the parasitics annotated → transient.
The path is accepted only after a round trip on a small ring: the frequency
from the extracted netlist must agree with a second extraction route (or hand
estimate) within a tolerance **declared before the round trip is run** and
recorded with it. A round trip without a declared tolerance has not passed.
The gap found is filed as tool friction if it is awkward.

Until then the path is uncharacterized, and what a result taken through it
may conclude is bounded (0004 §3.6). A V1 result may **size** a detector: a
lower bound on usable tap delay gives a sufficient tap count. It may not yet
**exclude** one, because an extraction error can manufacture a resolution or
power miss. A V1 result may exclude an architecture only after the round trip
passes on the same route, or with a stated extraction-accuracy bound for tap
delay, the exclusion holding at the end of the bound that favours the
architecture. Either way every admissible sizing must miss a limit, including
the smallest one, with the fewest taps, that the delay bounds, resolution
limits and row 6b's span allow: the count must cover the required DCO period
at every C27+skew corner, so it is set by the fastest corner's tap delay
(0004 §3.6).
