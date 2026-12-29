# Digital pre-layout timing

OpenROAD 26Q4-4932-g463a21e510, OpenSTA 3.2.0, klt 0.10.10.
PDK sky130A, `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.
Netlist `flow/adpll/records/adpll_top_synth.v`, `sha256:57c1ec13c9a8296b2f47af53c223254f751a8ef701228e2a69940b6ecd3f5716`.

Ideal clocks, Liberty `Small` wire-load estimate in `top` mode. [Constraints and method](../README.md#digital-static-timing).

## Baseline worst slack (ns)

- `ref_clk` at 20 ns, 50% duty.
- `dco_clk` at 5 ns, 50% duty.

| Liberty corner | Ref setup | Ref hold | Ref pulse | Divider setup | Divider hold | Divider pulse | Unconstrained endpoints | Unclocked registers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ss_n40C_1v60 | 11.44774 | 0.83200 | 9.47293 | 1.60484 | 1.01407 | 1.97296 | 14 | 0 |
| ss_n40C_1v76 | 13.77614 | 0.64085 | 9.64207 | 2.48952 | 0.74825 | 2.14212 | 14 | 0 |
| ss_100C_1v60 | 12.59034 | 0.82828 | 9.56062 | 1.91990 | 0.92729 | 2.06066 | 14 | 0 |
| tt_025C_1v80 | 16.18777 | 0.42550 | 9.80460 | 3.43236 | 0.46587 | 2.30464 | 14 | 0 |
| tt_100C_1v80 | 16.24718 | 0.43006 | 9.81021 | 3.43206 | 0.46143 | 2.31026 | 14 | 0 |
| ff_n40C_1v65 | 16.61680 | 0.36425 | 9.88306 | 3.65121 | 0.40141 | 2.38309 | 14 | 0 |
| ff_n40C_1v76 | 17.07453 | 0.32551 | 9.89989 | 3.82648 | 0.35392 | 2.39994 | 14 | 0 |
| ff_n40C_1v95 | 17.59849 | 0.27827 | 9.91781 | 4.02723 | 0.29732 | 2.41785 | 14 | 0 |
| ff_100C_1v65 | 16.96181 | 0.35069 | 9.89089 | 3.75637 | 0.37007 | 2.39092 | 14 | 0 |
| ff_100C_1v95 | 17.62822 | 0.28198 | 9.91669 | 4.02633 | 0.29699 | 2.41672 | 14 | 0 |

## Divider limit on a 1 MHz grid

Proposed row 1 targets 200 MHz, with a 100 MHz fallback (1f) and a 400 MHz stretch (1s). Row 2 proposes a DCO tuning range from 150 to at least 300 MHz with ≥20% margin on either side of 200 MHz. [Proposed specification](../../../spec/spec.md)

| Liberty corner | Highest passing MHz | Setup (ns) | Hold (ns) | Pulse (ns) | First failing MHz | Violated check | Slack at failure (ns) |
|---|---:|---:|---:|---:|---:|---|---:|
| ss_n40C_1v60 | 294 | 0.006203 | 1.014069 | 1.173644 | 295 | setup | -0.005327 |
| ss_n40C_1v76 | 398 | 0.002084 | 0.748251 | 0.898402 | 399 | setup | -0.004213 |
| ss_100C_1v60 | 324 | 0.006317 | 0.927290 | 1.103865 | 325 | setup | -0.003179 |
| tt_025C_1v80 | 637 | 0.002223 | 0.465867 | 0.589574 | 638 | setup | -0.000238 |
| tt_100C_1v80 | 637 | 0.001922 | 0.461433 | 0.595185 | 638 | setup | -0.000538 |
| ff_n40C_1v65 | 741 | 0.000735 | 0.401408 | 0.557859 | 742 | setup | -0.001084 |
| ff_n40C_1v76 | 852 | 0.000188 | 0.353919 | 0.486797 | 853 | setup | -0.001188 |
| ff_n40C_1v95 | 1027 | 0.000941 | 0.297317 | 0.404708 | 1028 | setup | -0.000007 |
| ff_100C_1v65 | 804 | 0.000149 | 0.370067 | 0.512807 | 805 | setup | -0.001396 |
| ff_100C_1v95 | 1027 | 0.000043 | 0.296987 | 0.403577 | 1028 | setup | -0.000904 |
