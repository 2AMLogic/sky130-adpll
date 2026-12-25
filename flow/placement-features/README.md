# flow/placement-features

Checks that the pinned `klt` (`scripts/klt-pin.sh`) can do two things #29's
placement constraints need: **enforce a placement region** and **fix cells in
order at a pitch**. Run with klt 0.10.10 from the PyPI wheel, OpenROAD
`26Q3-1510-g6cb3f2b704`, open_pdks `f6eeac7dad08` (issue #251).

**Scope.** This is a tool capability check, not a layout of the block. It uses
the 10-cell `flow/smoke` netlist, stops at `target_stage: "place"` (no CTS, no
route), and requests no power delivery, so there are no tap cells or rails.
Nothing here is a timing, DRC or post-layout result.

## Results

Both features are **present**.

| request | what it asks | outcome |
|---|---|---|
| `region-enforced.json` | `_10_`, `_11_` fenced into `[4.14, 32.64, 27.14, 48.96]` µm | exit 0, `within_region: true` |
| `region-measured.json` | same cells and box, no `enforce_region` (negative control) | exit 0, `within_region: false` |
| `region-infeasible.json` | fence two sites wide, too small for two flops (negative control) | **refused**, exit 1 |
| `fixed-order.json` | `_06_`, `_04_`, `_05_` in x from `(16.1, 32.64)` µm at 9.2 µm pitch | exit 0, `ordered: true`, `pitch_ok: true` |
| `fixed-order-offsite.json` | same, origin x = 16.2 µm, off the site grid (negative control) | **refused**, exit 1 |

So a violated region has two different behaviours. A measurement-only group
(the only form 0.9.2 had) *reports* the violation and the run passes.
`enforce_region: true` steers the cells, and *fails the run* when it cannot.

## Requests and responses

The request files are complete; the part that differs is `instance_groups`.

Region, enforced. Request:

```json
{"name": "pair", "instances": ["_10_", "_11_"], "region_um": [4.14, 32.64, 27.14, 48.96], "enforce_region": true}
```

Response (`records/region-enforced.out.json`, `.instance_groups[0]`):

```json
{"name": "pair", "matched": 2, "bbox": {"x_min_um": 14.26, "x_max_um": 14.26, "y_min_um": 38.08, "y_max_um": 40.8}, "max_extent_um": null, "within_extent": null, "region_um": [4.14, 32.64, 27.14, 48.96], "within_region": true}
```

Region, measured only. Same request without `enforce_region`; the cells stay
where the placer puts them:

```json
{"name": "pair", "matched": 2, "bbox": {"x_min_um": 21.16, "x_max_um": 31.28, "y_min_um": 13.6, "y_max_um": 13.6}, "max_extent_um": null, "within_extent": null, "region_um": [4.14, 32.64, 27.14, 48.96], "within_region": false}
```

Region, infeasible. Request `region_um: [4.14, 32.64, 5.06, 35.36]` with
`enforce_region: true`. Response (`records/region-infeasible.stderr`):

```text
openroad 'floorplan' stage failed: Error: placement fence 'pair' is too small for its requested cells
```

Fixed order. Request:

```json
{"name": "chain", "instances": ["_06_", "_04_", "_05_"], "order": {"axis": "x", "pitch_um": 9.2, "fixed_origin_um": [16.1, 32.64]}}
```

Response (`records/fixed-order.out.json`, `.instance_groups[0]`):

```json
{"name": "chain", "matched": 3, "bbox": {"x_min_um": 16.1, "x_max_um": 34.5, "y_min_um": 32.64, "y_max_um": 32.64}, "max_extent_um": null, "within_extent": null, "order": {"axis": "x", "members": ["_06_", "_04_", "_05_"], "ordered": true, "pitch_um_measured": [9.2, 9.2], "pitch_ok": true, "pitch_um": 9.2}}
```

`records/fixed-order.place.def` shows the three cells `FIXED` at x = 16100,
25300 and 34500 DBU, y = 32640.

Fixed order, off-site. Response (`records/fixed-order-offsite.stderr`):

```text
openroad 'place' stage failed: Error: pnr_smoke_counter_place.tcl, 102 instance group 'chain', member '_06_': no legal row/site at (16200, 32640) DBU
```

## Limits to carry into #29

- `within_region` tests each cell's placed **origin**, not its full outline
  (DEF `COMPONENTS` carries no cell size).
- Fixed groups need literal instance names (no globs) and an origin on a legal
  row and site, so the floorplan has to be known first.
- Not exercised: either feature through CTS and routing, with power delivery
  and tap cells, or on the DCO netlist.

## Re-run

From the repository root (the OpenROAD wrapper mounts only the working
directory and the PDK, so do not `cd` into this directory):

```bash
./scripts/setup-env.sh && source .venv/bin/activate
for c in region-enforced region-measured region-infeasible fixed-order fixed-order-offsite; do
  PDK=sky130A PDK_ROOT=$HOME/.ciel klt place-and-route "flow/placement-features/$c.json" --format json
done
```

The committed records have local absolute paths rewritten to repo-relative or
`$PDK_ROOT`. The two refused runs write their error to stderr.
