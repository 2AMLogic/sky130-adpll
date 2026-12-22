# design

Structural netlists (library cells only, spec row 14). `dco.v` is the DCO ring with
coarse/fine tuning banks; provisional until DCO cell SPICE (O3). Its pre-layout
cell screen at the 30 runnable C27+skew points (`sim/dco/`, partial coverage)
finds a sampled row 2 miss (236–1326 MHz, nothing near 200 MHz) and a sampled
row 3 miss (adjacent fine step up to 0.52 % of f against a 0.1 % limit), with
coarse carries that are not carries; see `sim/dco/README.md` — a finding for
the topology/target decision under #2, not a grade. The phase detector
is pending decision 0002 and has no netlist yet.
