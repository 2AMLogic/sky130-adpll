# sim/dco

DCO cell-level bench for spec rows 2 (tuning range) and 3 (fine LSB) and open
item O3. **Pre-layout, simulated, partial coverage.** It screens the
provisional ring in `design/dco.v` — its structural netlist, ideal wires, a
10 fF load on `clk_out` — at the 30 C27+skew points decision 0003 §1 E leaves
runnable today. The numbers below are early row 2/3 evidence for the topology
decision under #2, not a grade: row 2 is graded post-layout and O3 stays open.

## Bench

`dco_tb.spice` is the electrical netlist of `design/dco.v` (revision
`7a2bb5b`, unchanged since): the same cells and connectivity, with `.param cc`
/ `fc` setting the 6-bit coarse / fine words. Every control level tracks the
`vdd` node that `klt sim` alters per corner, so one deck serves both rails:
the tuning bits are `v(vdd) * bit` (a VCVS gain read from the `.param` word),
the enable is `v(vdd) * ramp` (held low for 1 ns, released over 1.0–1.1 ns),
and the period-crossing threshold is `{"frac_of": "vdd", "fraction": 0.5}`,
resolved per corner. The transient runs with `.tran 20p 60n`. Frequency is
the reciprocal of the mean interval between consecutive rising VDD/2
crossings of `clk` from 10 ns to 60 ns. The request requires four crossings
(three complete periods). This allows a steady 100 MHz or 160 MHz output to
pass at any phase in the 50 ns window. The summary checks edge direction,
order, window, count and period against the recorded timestamps. Zero rising
crossings means no rising edge was observed in the window. One to three
crossings give too few periods for this measurement. Each unit also records
`vdd_mean`, `en_max`, `cc_pins` and `fc_pins` — the word read back at the bank
inputs divided by the rail — so the rail, enable level and codes the deck
actually applied are in the record rather than assumed.

## Request and how it ran

`request.json` is one `klt sim` corners request: process {tt ss ff sf fs} x
VDD {1.62, 1.80} x T {−40, 25, 125} °C = 30 PVT points, each at eight exact
code pairs (`corners.params` zips `cc`/`fc` by index, so there is no Cartesian
duplication): the four endpoints (0,0) (0,63) (63,0) (63,63), the midpoint
neighbours (32,31) (32,32), and one coarse carry (32,63) (33,0). 240 units.
`klt sim request.json --dry-run` expands to 240 unique ids and no 1.98 V point.

The archived batch used a ten-crossing minimum in the same window.
All 240 passing traces contain 12–67 rising crossings. The four-crossing
minimum in the current request therefore preserves every archived result.

**Deferred — held under 0003 §1 E, not run:** the 15 points at VDD 1.98 V,
{tt ss ff sf fs} x {−40, 25, 125} °C, which include both FF/1.98 V points of
C5. No 1.98 V SPICE run, debug probe included, is permitted until O1 has
device-bias evidence or the operator revises the endpoint (#2). This is a
screen of 30 of the 45 C27+skew points.

At the time of this screen the fleet runner was klt 0.10.0 and refused a 0.9.2 client outright (exit 87,
`batch_runner_version_mismatch`, job `klt-sim-ba13d007a639`), so every submit
went through a throwaway client of the runner's release, not the repo's pinned
venv (which then pinned 0.9.2). The submit as it was run:

```bash
PDK_ROOT=$HOME/.ciel uvx --from "klayout-tools==0.10.0" klt sim sim/dco/request.json \
  --backend batch -o sim/dco/build --resume --wait-for-capacity 600 \
  --format json --report-out sim/dco/records.json
```

**Future submits** use the repo's pinned client (`scripts/klt-pin.sh`,
installed by `./scripts/setup-env.sh`), with no throwaway client. The runner
check compares klt **major.minor** only, so any 0.10.x client passes against a
0.10.x runner:

```bash
PDK_ROOT=$HOME/.ciel .venv/bin/klt sim sim/dco/request.json \
  --backend batch -o sim/dco/build --wait-for-capacity 600 \
  --format json --report-out sim/dco/build/records.json
```

Write a new run's report beside the committed records, not over them. Only
`--dry-run` has been run with the current pin (240 units); no job was
submitted with it.

30 shards of 8 units (`batch.max_units_per_job`), at most 6 in flight, 300 s
per unit (serial bound 2520 s, under the fleet's 3600 s ceiling). A small
batch went first as the validation gate: `tt`/1.80 V/25 °C at the eight codes,
job `klt-sim-979d03ae2d18`, 55 s wall, all eight units `pass` at 33–43 s each
— the fleet throughput problem behind the November park is gone.

The fleet was capacity-bound (`batch_no_capacity`): the main request launched
18 of its 30 shards before its capacity budget ran out, and one further shard
of the `fs` set was refused the same way. Those 18 shards, 144 units, are in
`records.json`; the 13 never-launched shards appear in the reports as 104
`lost_shard` errors (`batch_no_capacity`, exit 75 — a fleet-provisioning
failure, not a simulator or circuit result). `--resume` and `--attach <shard
map>` could not relaunch them: the client refuses an unchanged split request
with `resume_fingerprint_mismatch`, so the 13 points were completed by
further requests naming exactly those points (`--batch-set` and single
submits with `--wait-for-capacity 600`), one report each in `records-rest/`
(`ff`, `fs` = all six fs points, `sf` = its three, `ss-n40`, `ss-25`,
`fs-n40`). Every one of the 30 shard jobs that ran finished `done` with exit 0.
`python3 sim/dco/summarize.py` unions the reports, tabulates the executing
provenance, and exits 0 only if all 240 units are present, `pass`,
oscillating and showing the rail, enable level, threshold and codes requested,
and every job ran on one worker build.

`probe-local.json` is the single-corner local probe request (`--backend local`,
tt/1.80 V/25 °C at (32,32)); its report is `local-overlap-report.json`, used
for the deck checks and the overlap check below.

## Results (pre-layout simulated, partial coverage)

Reproduce with `python3 sim/dco/summarize.py` (exit 0 = all 240 units usable,
one worker build). Generated 2026-12-21 from the committed reports.

<!-- summarize:begin -->
### Executing provenance

Per shard job, as the worker reported it (`environment.remote.*.worker_environment`):

| job | state/exit | runner = client | PDK stamp (cmp) | models lib (cmp) | ngspice | instance, cores, AMI |
|---|---|---|---|---|---|---|
| `klt-sim-d1c0cfd99dd4` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-08d57f8c9da7` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-6a5618f647f3` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-c70447751d22` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-91dd78d9040d` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-735b1e067cbb` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-84c9e84c412e` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-c8083e9e6dce` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-d27f373526ce` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-4f937c46810d` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-07f316f924a8` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-03f707cee5f4` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-e3f41daa610e` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-4fbd4984fe18` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-957f678c4e26` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-d72ff88feed3` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.8xlarge, 16 cores, `ami-001472b34c8e75632` |
| `klt-sim-20194fd0d94c` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-00fe9c8030c3` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-fd8ac53ccad4` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-87069073ae57` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-9e1a9a745ed6` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-699fdb0a1e9d` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-61d0e0ecb68a` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-166d09f5f47d` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | c7i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-24acbd3bd019` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-bc52ff6552a6` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-054baf388d22` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-f4dc591d04ec` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-4f2949d5ff3f` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |
| `klt-sim-d59e7e7ab0e4` | done/0 | 0.10.0 = 0.10.0 (match) | `f6eeac7dad08` (match) | `48de7c677e2c` (match) | ngspice-47 `b53a1e335ff2` | m6i.4xlarge, 8 cores, `ami-001472b34c8e75632` |

- **Jobs:** 30 launched shard jobs, all `done` with exit 0: True; shards the fleet never launched (`batch_no_capacity`, reported as `lost_shard` and re-run by the set): 13. Runner klt version = client klt version on every job: True.
- **PDK (executed):** worker stamp `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` on `/opt/pdk`, `pdk_stamp_comparison: match` with the `scripts/pdk-pin.sh` revision on every job: True; distinct worker stamps: 1. Worker model-library sha256 `48de7c677e2c6e7d09b2559279de9f818be71010a4aa933d728eb4db3b133c84`; client digest and reported comparison match on every job: True; distinct: 1.
- **Simulator (executed):** ngspice-47 at `/usr/local/bin/ngspice`, binary sha256 `b53a1e335ff21d2f323fcc433dc74e6d3f28f8e1004ed3525c8511c3cf784c9e`, banner creation date Mon Dec  7 11:16:27 UTC 2026.
  Distinct worker ngspice builds (binary hash, creation date): 1. The worker's banner differs from the submitter's local ngspice (same version, built 2026-11-13, sha256 `39ca1adb…`): `engine_build_comparison: mismatch` on every job is that worker-vs-submit-host comparison, not a worker-vs-worker one.
- **Worker image:** AMI `ami-001472b34c8e75632` (image profile `sim`, spot); distinct AMIs: 1; image manifest reported by the worker: **no** (`image_manifest: null`); instances c7i.4xlarge, c7i.8xlarge, m6i.4xlarge, m7i.4xlarge; CPUs Intel(R) Xeon(R) Platinum 8375C CPU @ 2.90GHz, Intel(R) Xeon(R) Platinum 8488C.
- **Client side:** klt 0.10.0, model library sha256 `48de7c677e2c6e7d09b2559279de9f818be71010a4aa933d728eb4db3b133c84`, bench sha256 `d70701dda878eca1fd7f4dbd60a9e6aa1b39e6c3baa334c77738bdb774b2a797`.
- All 30 launched jobs report the submitted bench SHA-256 at the root of `runner_netlist_closure`.
- **Combining gate (0003 §1 E overlap check):** jobs done: ok; pinned PDK stamp: ok; one model library: ok; one ngspice build: ok; one AMI: ok; runner match: ok; one client env: ok.

### Coverage

Requested: 240 units = 5 processes x 2 supplies x 3 temperatures x 8 code pairs. Reported entries: 344 (104 are `lost_shard` placeholders for shards the fleet never launched, each re-run by the set); usable: 240; missing: 0; excluded: 0.
Unit status counts: {'pass': 240, 'fail': 0, 'error': 104}.

### Settled frequency (MHz) at the eight code pairs

| process | VDD (V) | T (°C) | (0,0) | (0,63) | (63,0) | (63,63) | (32,31) | (32,32) | (32,63) | (33,0) |
|---|---|---|---|---|---|---|---|---|---|---|
| tt | 1.62 | -40 | 301.3 | 444.7 | 484.4 | 750.6 | 712.7 | 715.2 | 747.3 | 469.7 |
| tt | 1.62 | 25 | 313.0 | 514.9 | 512.0 | 854.3 | 781.6 | 784.9 | 828.0 | 491.7 |
| tt | 1.62 | 125 | 317.4 | 570.1 | 525.8 | 999.3 | 863.3 | 867.4 | 934.1 | 498.1 |
| tt | 1.80 | -40 | 399.5 | 626.3 | 633.8 | 1018.7 | 960.7 | 962.1 | 1010.1 | 612.7 |
| tt | 1.80 | 25 | 399.2 | 669.3 | 644.6 | 1126.5 | 1012.1 | 1016.0 | 1080.8 | 617.4 |
| tt | 1.80 | 125 | 387.2 | 679.9 | 629.0 | 1250.6 | 1067.9 | 1072.4 | 1161.3 | 596.4 |
| ss | 1.62 | -40 | 236.3 | 336.1 | 384.9 | 586.0 | 558.6 | 560.1 | 584.6 | 372.7 |
| ss | 1.62 | 25 | 249.8 | 393.8 | 410.8 | 662.1 | 615.5 | 617.0 | 649.8 | 395.2 |
| ss | 1.62 | 125 | 260.3 | 463.7 | 436.4 | 784.1 | 690.6 | 693.0 | 741.8 | 413.7 |
| ss | 1.80 | -40 | 326.2 | 492.2 | 522.8 | 828.7 | 782.8 | 784.0 | 818.2 | 505.8 |
| ss | 1.80 | 25 | 327.6 | 540.1 | 532.4 | 902.3 | 817.9 | 820.2 | 868.9 | 510.4 |
| ss | 1.80 | 125 | 324.9 | 573.8 | 537.1 | 1012.0 | 873.0 | 876.5 | 944.8 | 508.4 |
| ff | 1.62 | -40 | 374.7 | 575.2 | 588.1 | 927.0 | 876.6 | 880.1 | 925.2 | 571.4 |
| ff | 1.62 | 25 | 375.7 | 625.6 | 602.7 | 1034.1 | 938.9 | 942.8 | 999.1 | 579.8 |
| ff | 1.62 | 125 | 346.0 | 605.7 | 557.0 | 1117.1 | 966.5 | 970.4 | 1043.8 | 531.1 |
| ff | 1.80 | -40 | 475.9 | 752.1 | 736.3 | 1216.5 | 1135.9 | 1139.5 | 1193.6 | 713.9 |
| ff | 1.80 | 25 | 461.0 | 762.3 | 726.3 | 1304.8 | 1168.9 | 1173.3 | 1253.3 | 699.4 |
| ff | 1.80 | 125 | 405.5 | 692.1 | 637.4 | 1326.2 | 1145.1 | 1147.9 | 1233.4 | 609.5 |
| sf | 1.62 | -40 | 270.1 | 386.6 | 434.6 | 663.0 | 648.5 | 648.4 | 674.8 | 423.3 |
| sf | 1.62 | 25 | 306.6 | 476.8 | 488.1 | 796.2 | 748.7 | 750.6 | 787.9 | 471.1 |
| sf | 1.62 | 125 | 329.6 | 553.0 | 541.1 | 972.4 | 865.5 | 868.8 | 930.8 | 516.0 |
| sf | 1.80 | -40 | 375.6 | 568.4 | 590.4 | 931.3 | 902.9 | 905.1 | 945.3 | 572.9 |
| sf | 1.80 | 25 | 398.7 | 634.4 | 624.7 | 1072.7 | 983.5 | 987.7 | 1045.7 | 601.9 |
| sf | 1.80 | 125 | 402.9 | 666.4 | 649.5 | 1224.4 | 1070.8 | 1075.5 | 1154.9 | 620.0 |
| fs | 1.62 | -40 | 306.4 | 500.1 | 497.4 | 825.7 | 765.7 | 767.9 | 806.1 | 481.2 |
| fs | 1.62 | 25 | 305.0 | 544.3 | 505.4 | 901.4 | 802.8 | 805.2 | 858.6 | 482.7 |
| fs | 1.62 | 125 | 295.9 | 538.6 | 496.6 | 1016.5 | 856.3 | 860.0 | 934.8 | 468.6 |
| fs | 1.80 | -40 | 399.8 | 677.7 | 641.4 | 1114.3 | 1010.3 | 1012.4 | 1071.5 | 617.5 |
| fs | 1.80 | 25 | 387.7 | 693.3 | 634.4 | 1183.4 | 1035.4 | 1040.4 | 1108.8 | 603.6 |
| fs | 1.80 | 125 | 362.8 | 648.5 | 595.0 | 1280.1 | 1061.7 | 1067.1 | 1158.5 | 562.4 |

### Row 2 screen: sampled tuning range

| process | VDD (V) | T (°C) | f min (MHz) at | f max (MHz) at | 160–240 MHz inside sampled range | 100 MHz inside sampled range |
|---|---|---|---|---|---|---|
| tt | 1.62 | -40 | 301.3 | 750.6 | **no** | **no** |
| tt | 1.62 | 25 | 313.0 | 854.3 | **no** | **no** |
| tt | 1.62 | 125 | 317.4 | 999.3 | **no** | **no** |
| tt | 1.80 | -40 | 399.5 | 1018.7 | **no** | **no** |
| tt | 1.80 | 25 | 399.2 | 1126.5 | **no** | **no** |
| tt | 1.80 | 125 | 387.2 | 1250.6 | **no** | **no** |
| ss | 1.62 | -40 | 236.3 | 586.0 | **no** | **no** |
| ss | 1.62 | 25 | 249.8 | 662.1 | **no** | **no** |
| ss | 1.62 | 125 | 260.3 | 784.1 | **no** | **no** |
| ss | 1.80 | -40 | 326.2 | 828.7 | **no** | **no** |
| ss | 1.80 | 25 | 327.6 | 902.3 | **no** | **no** |
| ss | 1.80 | 125 | 324.9 | 1012.0 | **no** | **no** |
| ff | 1.62 | -40 | 374.7 | 927.0 | **no** | **no** |
| ff | 1.62 | 25 | 375.7 | 1034.1 | **no** | **no** |
| ff | 1.62 | 125 | 346.0 | 1117.1 | **no** | **no** |
| ff | 1.80 | -40 | 475.9 | 1216.5 | **no** | **no** |
| ff | 1.80 | 25 | 461.0 | 1304.8 | **no** | **no** |
| ff | 1.80 | 125 | 405.5 | 1326.2 | **no** | **no** |
| sf | 1.62 | -40 | 270.1 | 674.8 | **no** | **no** |
| sf | 1.62 | 25 | 306.6 | 796.2 | **no** | **no** |
| sf | 1.62 | 125 | 329.6 | 972.4 | **no** | **no** |
| sf | 1.80 | -40 | 375.6 | 945.3 | **no** | **no** |
| sf | 1.80 | 25 | 398.7 | 1072.7 | **no** | **no** |
| sf | 1.80 | 125 | 402.9 | 1224.4 | **no** | **no** |
| fs | 1.62 | -40 | 306.4 | 825.7 | **no** | **no** |
| fs | 1.62 | 25 | 305.0 | 901.4 | **no** | **no** |
| fs | 1.62 | 125 | 295.9 | 1016.5 | **no** | **no** |
| fs | 1.80 | -40 | 399.8 | 1114.3 | **no** | **no** |
| fs | 1.80 | 25 | 387.7 | 1183.4 | **no** | **no** |
| fs | 1.80 | 125 | 362.8 | 1280.1 | **no** | **no** |

Sampled minimum 236.3 MHz (ss/1.62 V/-40 °C, cc=0,fc=0); sampled maximum 1326.2 MHz (ff/1.80 V/125 °C, cc=63,fc=63).
Proposed 200 MHz margin window 160–240 MHz inside the sampled range at every screened point: **no**. The sampled minimum at a point is at or below the window's 240 MHz top at 1 of 30 points (ss/1.62 V/-40 °C) and below its 160 MHz bottom at 0 points. 100 MHz Fallback inside the sampled range at every screened point: **no** (0 of 30 points).

### Row 3 screen: fine step and coarse carry at each point

Each percentage divides the signed MHz step by the midpoint of the two endpoint frequencies. The endpoint mean step divides the full span by 63 first.

| process | VDD (V) | T (°C) | adjacent step (32,31)→(32,32) | endpoint mean step at cc=0 (0,0)→(0,63) | endpoint mean step at cc=63 (63,0)→(63,63) | coarse carry (32,63)→(33,0) |
|---|---|---|---|---|---|---|
| tt | 1.62 | -40 | +2.46 MHz (+0.345 %) | +2.28 MHz (+0.610 %) | +4.23 MHz (+0.684 %) | -277.57 MHz (-45.617 %) |
| tt | 1.62 | 25 | +3.36 MHz (+0.428 %) | +3.20 MHz (+0.774 %) | +5.43 MHz (+0.795 %) | -336.23 MHz (-50.956 %) |
| tt | 1.62 | 125 | +4.10 MHz (+0.474 %) | +4.01 MHz (+0.904 %) | +7.52 MHz (+0.985 %) | -436.02 MHz (-60.891 %) |
| tt | 1.80 | -40 | +1.45 MHz (+0.151 %) | +3.60 MHz (+0.702 %) | +6.11 MHz (+0.739 %) | -397.39 MHz (-48.977 %) |
| tt | 1.80 | 25 | +3.95 MHz (+0.389 %) | +4.29 MHz (+0.803 %) | +7.65 MHz (+0.864 %) | -463.36 MHz (-54.571 %) |
| tt | 1.80 | 125 | +4.45 MHz (+0.415 %) | +4.65 MHz (+0.871 %) | +9.87 MHz (+1.050 %) | -564.86 MHz (-64.273 %) |
| ss | 1.62 | -40 | +1.46 MHz (+0.261 %) | +1.58 MHz (+0.554 %) | +3.19 MHz (+0.658 %) | -211.88 MHz (-44.264 %) |
| ss | 1.62 | 25 | +1.45 MHz (+0.236 %) | +2.29 MHz (+0.710 %) | +3.99 MHz (+0.744 %) | -254.59 MHz (-48.722 %) |
| ss | 1.62 | 125 | +2.37 MHz (+0.343 %) | +3.23 MHz (+0.892 %) | +5.52 MHz (+0.904 %) | -328.13 MHz (-56.793 %) |
| ss | 1.80 | -40 | +1.21 MHz (+0.155 %) | +2.63 MHz (+0.644 %) | +4.85 MHz (+0.718 %) | -312.39 MHz (-47.190 %) |
| ss | 1.80 | 25 | +2.34 MHz (+0.285 %) | +3.37 MHz (+0.777 %) | +5.87 MHz (+0.818 %) | -358.48 MHz (-51.980 %) |
| ss | 1.80 | 125 | +3.42 MHz (+0.391 %) | +3.95 MHz (+0.879 %) | +7.54 MHz (+0.973 %) | -436.41 MHz (-60.063 %) |
| ff | 1.62 | -40 | +3.50 MHz (+0.398 %) | +3.18 MHz (+0.670 %) | +5.38 MHz (+0.710 %) | -353.81 MHz (-47.280 %) |
| ff | 1.62 | 25 | +3.93 MHz (+0.418 %) | +3.97 MHz (+0.792 %) | +6.85 MHz (+0.837 %) | -419.29 MHz (-53.112 %) |
| ff | 1.62 | 125 | +3.82 MHz (+0.394 %) | +4.12 MHz (+0.866 %) | +8.89 MHz (+1.062 %) | -512.70 MHz (-65.109 %) |
| ff | 1.80 | -40 | +3.63 MHz (+0.319 %) | +4.39 MHz (+0.714 %) | +7.62 MHz (+0.781 %) | -479.71 MHz (-50.296 %) |
| ff | 1.80 | 25 | +4.35 MHz (+0.372 %) | +4.78 MHz (+0.782 %) | +9.18 MHz (+0.904 %) | -553.90 MHz (-56.734 %) |
| ff | 1.80 | 125 | +2.81 MHz (+0.245 %) | +4.55 MHz (+0.829 %) | +10.93 MHz (+1.114 %) | -623.85 MHz (-67.703 %) |
| sf | 1.62 | -40 | -0.09 MHz (-0.014 %) | +1.85 MHz (+0.563 %) | +3.62 MHz (+0.661 %) | -251.52 MHz (-45.812 %) |
| sf | 1.62 | 25 | +1.93 MHz (+0.258 %) | +2.70 MHz (+0.690 %) | +4.89 MHz (+0.762 %) | -316.88 MHz (-50.338 %) |
| sf | 1.62 | 125 | +3.38 MHz (+0.390 %) | +3.55 MHz (+0.804 %) | +6.85 MHz (+0.905 %) | -414.80 MHz (-57.340 %) |
| sf | 1.80 | -40 | +2.24 MHz (+0.248 %) | +3.06 MHz (+0.648 %) | +5.41 MHz (+0.711 %) | -372.39 MHz (-49.056 %) |
| sf | 1.80 | 25 | +4.19 MHz (+0.425 %) | +3.74 MHz (+0.724 %) | +7.11 MHz (+0.838 %) | -443.85 MHz (-53.876 %) |
| sf | 1.80 | 125 | +4.63 MHz (+0.431 %) | +4.18 MHz (+0.782 %) | +9.13 MHz (+0.974 %) | -534.96 MHz (-60.282 %) |
| fs | 1.62 | -40 | +2.27 MHz (+0.296 %) | +3.07 MHz (+0.763 %) | +5.21 MHz (+0.788 %) | -324.95 MHz (-50.487 %) |
| fs | 1.62 | 25 | +2.40 MHz (+0.299 %) | +3.80 MHz (+0.895 %) | +6.28 MHz (+0.893 %) | -375.87 MHz (-56.044 %) |
| fs | 1.62 | 125 | +3.68 MHz (+0.429 %) | +3.85 MHz (+0.923 %) | +8.25 MHz (+1.091 %) | -466.28 MHz (-66.451 %) |
| fs | 1.80 | -40 | +2.04 MHz (+0.202 %) | +4.41 MHz (+0.819 %) | +7.51 MHz (+0.855 %) | -453.95 MHz (-53.754 %) |
| fs | 1.80 | 25 | +5.07 MHz (+0.488 %) | +4.85 MHz (+0.897 %) | +8.71 MHz (+0.959 %) | -505.19 MHz (-59.002 %) |
| fs | 1.80 | 125 | +5.48 MHz (+0.515 %) | +4.54 MHz (+0.897 %) | +10.87 MHz (+1.160 %) | -596.02 MHz (-69.269 %) |

Largest |adjacent fine step| sampled: 0.515 % of f (row 3: typ 0.05 %, max 0.1 %); largest |endpoint-derived mean fine step|: 1.160 % of f.
Row 3 limit 0.1 % met by the sampled adjacent steps: **no**; by the endpoint-derived means: **no**.
Adjacent fine steps at the screen timestep: 29 positive, 0 zero, 1 negative.
Negative at sf/1.62 V/-40 °C (-0.014 %). A physical reversal requires confirmation at finer timesteps.
At 21 of 30 points (0,63) is faster than (63,0): both banks switch the same 63 cells, and the fine bank's whole span exceeds the coarse bank's.

Verdict: every requested unit is a usable settled result.
<!-- summarize:end -->

## What the screen shows

- **Row 2 miss (sampled).** The ring's sampled range is 236 MHz to 1326 MHz.
  The proposed 200 MHz margin window (160–240 MHz) is inside the sampled range
  at none of the 30 points: the slowest sampled code reaches only the window's
  top edge at one point (ss/1.62 V/−40 °C, 236.3 MHz at code (0,0)), nothing
  comes within 76 MHz of its 160 MHz bottom, and 100 MHz is nowhere in range.
  The provisional ring in `design/dco.v` therefore tunes above the Target and
  the Fallback with every screened code at every screened point — it is too
  fast, not too slow. That is a topology/target finding for #2, not a spec
  change.
- **Row 3 miss (sampled).** At the archived 20 ps timestep the adjacent fine
  step (32,31)→(32,32) ranges from −0.014 % to +0.515 % of f. The 29 positive
  steps are 1.5–5.1x the proposed 0.1 % maximum (0.05 % typical). The only negative step,
  at sf/1.62 V/−40 °C, changes sign with timestep. Local ngspice-47 repeats
  of those two codes gave −0.0140 % at 20 ps, +0.2353 % at 10 ps and
  +0.2347 % at 5 ps. Each repeat used the same bench, pinned PDK, rising
  crossings from 10–60 ns and `OMP_THREAD_LIMIT=1`. The finer steps agree
  on a local increase in frequency. The endpoint-derived mean
  fine step is +0.55 % to +1.16 %, 5.5–11.6x the max limit. An
  endpoint-derived mean cannot show the mean absolute adjacent step,
  monotonicity, DNL or dither behaviour over the whole fine range.
- **Coarse carry is not a carry.** Both banks switch the same 63 `einvp_1`
  cells with the same binary weights, so a coarse increment adds one unit of
  drive while the fine word drops from 63 units to none. Across the 30 points,
  the (32,63)→(33,0) frequency drops by 36.24–51.45 % of its starting value.
  At fs/1.80 V/125 °C it goes from 1158.45 to 562.43 MHz, a 51.45 % drop.
  The table expresses the same step as −69.269 % of the two frequencies’ midpoint.
  The two banks are not ordered as
  their names say either — at 21 of the 30 points the fine bank's whole span
  ((0,0)→(0,63)) is faster than the coarse bank's ((0,0)→(63,0)). The 12-bit
  code is not a monotonic tuning word across carries, which is the structural
  fact 0003 §1 C anticipated ("one fine-code increment adds the same nominal
  drive as a coarse increment").
- **Process skew.** The process ordering at both rails is `ss` < `sf` < `tt`
  < `fs` < `ff` (mean of the eight codes over the three temperatures; 504 to
  748 MHz at 1.62 V, 668 to 921 MHz at 1.80 V): `sf` is slower than `tt` and
  `fs` faster, which follows the implemented skew parameters rather than the
  library's header labels — see the O1 note in `spec/spec.md`.
- **Rail and temperature.** Every 1.80 V point is faster than its 1.62 V
  twin at all eight codes (per-point sampled minimum 236–376 MHz at 1.62 V,
  325–476 MHz at 1.80 V). The temperature coefficient depends on both rail and
  code: at tt every code rises from −40 °C to 125 °C at 1.62 V (+5 % at (0,0)
  to +33 % at (63,63)), while at 1.80 V the low-drive codes fall ((0,0)
  −3 %) and only the higher-drive codes rise (up to +23 %) — so neither a
  single-rail nor a single-code screen would have shown it.

## Executing provenance and overlap check

The generated "Executing provenance" block above is the record: per shard
job, the worker's own report (`environment.remote.*.worker_environment`) of
runner klt version, PDK stamp, model-library hash, simulator binary hash,
instance and AMI, and the combining gate computed over them. In summary, all
30 jobs ran on one build: runner klt 0.10.0 = client klt 0.10.0; worker PDK
`open_pdks f6eeac7dad08…` at `/opt/pdk`, stamp equal to the
`scripts/pdk-pin.sh` revision; worker model-library sha256 `48de7c67…c84`,
equal to the submitter's pinned copy; worker simulator ngspice-47 at
`/usr/local/bin/ngspice`, binary sha256 `b53a1e33…c9e`, banner creation date
2026-12-07; one AMI, `ami-001472b34c8e75632` (image profile `sim`, spot
`c7i`/`m6i`/`m7i` 4xlarge and one `c7i.8xlarge`, 8–16 cores). The root entry
in every launched job's `runner_netlist_closure` matches the submitted
`dco_tb.spice` SHA-256 (`d70701dd…797`).

Overlap check (0003 §1 E). The 30 jobs report the same simulator binary,
AMI, PDK stamp and model-library hash. As a further check, the same
unit — tt/1.80 V/25 °C at (32,32) — was run locally with the
then-pinned klt 0.9.2 on this host's ngspice-47 (built 2026-11-13, binary sha256
`39ca1adb…ee2`; `local-overlap-report.json`) and on the fleet (ngspice-47
built 2026-12-07, `b53a1e33…c9e`): identical mean period 9.842385839968858e-10
s, 50 settled periods each, 0.0 ppm. The two builds agree on this deck and
quantity; the smoke record's ngspice-46 build is a different minor and is not
combined with these numbers.

### Cell-deck digest on the worker image (#51)

The archived reports cannot supply this hash and are kept as the jobs wrote
them. All 30 jobs identify the image by AMI and report `image_manifest: null`.
In each job's `runner_netlist_closure`, the `$PDK_ROOT` include for
`sky130_fd_sc_hd.spice` has `sha256: null` and `unhashed_reason: env_var`:
klt 0.10.0 leaves a `$PDK_ROOT` include to the executing host and does not
hash it. The worker's `sources-sha256` stamp covers the `SOURCES` file only.

The digest was therefore read from the image those jobs ran on. On 2026-12-22
the fleet's `sim` profile still launched `ami-001472b34c8e75632`, so
`worker_deck_digest.py` ran on it as a `repo-script` batch job, twice: once as
first written, and once as committed here, which also records the script's own
hash and when the deck's inode last changed.

```bash
"$(dirname "$KLT_BATCH_PROVISION_SCRIPT")/repo-script-submit.py" --source-dir . \
  --script sim/dco/worker_deck_digest.py --issue 51 --image-profile sim \
  --needs pdk:sky130A --needs tool:ngspice --requirements "" --timeout 300 \
  --max-launch-attempts 2 --output sim/dco/worker-digest/digest.json \
  --wait-for-capacity 600 --wait 1800 --out sim/dco/build/worker-digest-run
```

`--source-dir` archives `HEAD`, so each run executed the script at the commit
in the table (the second run used its own `--out` directory).

| job | script at | instance | AMI | cell-deck SHA-256 |
|---|---|---|---|---|
| `rs-20261222T221707Z-e17ee9ee-s00` | `e17ee9e` | `i-060c171715e0a3955`, c7i.4xlarge, spot | `ami-001472b34c8e75632` | `6dec6626…f2a6badc3` |
| `rs-20261222T222225Z-f409f081-s00` | `f409f08` | `i-0f02ae74475a7808e`, c7i.4xlarge, spot | `ami-001472b34c8e75632` | `6dec6626…f2a6badc3` |

Both finished `done` with exit 0. `worker-digest/<group>/` holds each job's
files as collected: `digest.json` (the script's output), `run.json` (the job
runner's envelope), `status.json` (the fleet harness's state) and `group.json`
(the submitter's summary). The harness log is not archived because it names
the fleet's storage.

**Worker-side digest.**
`$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice`,
which is `/opt/pdk/sky130A/…` on the image, is 926412 bytes with SHA-256
`6dec6626decd1ee15afacafab9925b1a336ab344b7b5e1bec9d7483f2a6badc3` on both
instances.

**Comparison with the submitter: match.** The installed cell deck in the O1
inventory (`spec/spec.md`) has the same SHA-256. The same script, run on
2026-12-22 against the pinned install on the host that submitted these two
jobs (`PDK_ROOT=$HOME/.ciel python3 sim/dco/worker_deck_digest.py
sim/dco/build/local-digest.json`), printed that digest again.

This is a same-image observation, not a hash the 30 jobs computed. It reaches
them through what they did record:

- **Same image.** Every archived job reports `ami_id:
  ami-001472b34c8e75632` in us-east-1. Each digest job's AMI was read by three
  parties (the harness in `status.json`, the runner as `image_id` in
  `run.json`, the script from instance metadata) and all three read that AMI.
  An AMI's root volume is a fixed snapshot, so every instance launched from
  it starts with the same files.
- **Same path, baked into the image.** The archived jobs report `pdk.root:
  /opt/pdk` and leave exactly this include target to the worker. The script
  hashed that target under `PDK_ROOT=/opt/pdk`, which the image's own manifest
  gives as `pdk.root_default` (`/etc/eda-batch-image.json`, SHA-256
  `e327479d…2788006d`, built 2026-12-15T03:25:41Z, `sky130_open_pdks
  f6eeac7d…`). On the second instance the deck is on the root filesystem and
  its inode last changed at 2026-12-15T03:24:51Z, 50 s before the manifest's
  build time and a week before that instance booted (2026-12-22T22:23:03Z).
  The job did not fetch or rewrite it.
- **Same content wherever the jobs did report it.** The three identities every
  archived job recorded reproduce on both instances: the `SOURCES` stamp
  (`open_pdks f6eeac7d…`, stamp SHA-256 `4ca10280…b429ce67`), the model
  library (`48de7c67…3b133c84`) and ngspice-47 at `/usr/local/bin/ngspice`
  (`b53a1e33…cf784c9e`, same banner). The image's `klt` is 0.10.0 on both
  instances, the runner version every archived job reports.

`verification/test_dco_screen.py` checks each of these ties between the
committed records and the 30 archived jobs, that the two records agree, that
the committed script is the one that wrote the second record, and that this
file and `spec/spec.md` state the recorded digest.

A later run of the command above is evidence for these 30 jobs only while the
`sim` profile still resolves to `ami-001472b34c8e75632`. After a rebake it
lands on another image, and a record from it fails the tests on the AMI.

## What this does not establish

The mean absolute adjacent fine step, monotonicity, DNL and dither behaviour
across the full fine range (eight codes per point cannot show them); every
coarse carry; the 15 held 1.98 V points; any post-layout or extracted
behaviour; jitter (rows 11/11l). The row 2 and row 3 numbers are a screen, not
the O3 grade. O3 stays open and the DCO provisional until the full-code
transfer 0003 §1 C requires exists on the cleared grid; the row 2/3 misses
above are recorded for the topology/target decision under #2.

## Friction noted

- klt 0.10.0 client/runner: `--resume` and `--attach <shard map>` refuse an
  unchanged split batch request with `resume_fingerprint_mismatch` (map
  `038c69bd…` vs recomputed `44f7bf48…` with `request.json` and `dco_tb.spice`
  hashes unchanged); `--wait-for-capacity` also changes the fingerprint.
- klt 0.10.0: `corners.units` entries take only `process`/`supply_v`/`temperature_c`
  (`params` is rejected as an unknown key), and a sibling `corners.params` axis
  is silently dropped: a request with four PVT-only `units` and a 3 x 3
  `params` axis dry-runs as 4 units with no `params:` segment — the deck's
  default code — and no warning (reproduced 2026-12-21 with `--dry-run`). A
  code sweep therefore has to go through `corners.params` zipped per PVT point,
  as `request.json` does.
- klt 0.10.0: a shard refused for `batch_no_capacity` after its capacity wait
  is reported as a `lost_shard` error on each of its units and leaves a
  `null` in `environment.remote.fleet`, and the top-level
  `environment.engine_build` then reports `probe: "disagreement"` even when
  every job that ran reported the same banner; the per-job
  `worker_environment` is the reliable record.
- klt 0.10.0 runner: an include the worker resolves itself (`$PDK_ROOT/...`,
  `unhashed_reason: env_var`) is never hashed, so a report cannot say which
  include bytes ran, and `worker_environment.image_manifest` is `null` on an
  image that carries a manifest at a path klt does not read. The cell-deck
  digest above had to come from a separate job on the same image
  (klayout-tools#10544).
