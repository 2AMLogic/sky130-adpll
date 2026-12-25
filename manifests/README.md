# Block manifest and tier-verdict record

`klt signoff` input and committed output for T1 of
[`klayout-tools` `docs/design-evidence-tiers.md`](https://github.com/2AMLogic/klayout-tools/blob/v0.10.10/docs/design-evidence-tiers.md).
The committed record is the verdict of record; it is graded, not hand-read.

## Files

- `sky130-adpll.json`: block manifest (`block: sky130-adpll`, `kind: mixed-signal`
  with a `partition_boundary`: analog = the DCO and TDC cells, graded by SPICE
  over PVT; digital = the synthesizable loop under `rtl/`). A `digital` kind
  would satisfy the Digital column only and never ask for the analog-column
  evidence (PVT corner SPICE, post-layout `pex`) the DCO and TDC are graded by,
  so the manifest declares the block as `CLAUDE.md` classifies it. The boundary
  text is reported, not graded. It cites item 1 under `1.digital` (the digital
  partition only) and items 9 and 10 under their bare keys, which apply to both
  partitions' rows; every other item stays uncited
  until its evidence lands.
- `sky130-adpll.signoff.json`: tool-produced verdict of record (`--format json`).
  Each T1 item renders once per partition (22 rows). Items 9 and 10 are met in both
  partitions, item 1 only in the digital partition (5/22 met); every other item
  is unmet in both partitions. CI gates drift, not tier.
- `item1.inventory.json`: item 1 (design sources) attestation inventory. It lists
  the RTL under `rtl/`, `design/dco.v` (structural, cells only), the
  `flow/adpll/synthesize.json` request, and the synthesized netlist
  `flow/adpll/records/adpll_top_synth.v` as the derived artifact.
- `item1.attestation.json`: tool-produced envelope from `klt signoff --attest 1`.
  The grade rests on file presence plus a freshness check of the derived netlist
  (`klt synthesize --check`, cheap mode: re-hash the request sources and
  liberty). That check is `local_only`: it needs the sky130 PDK, so CI skips it
  and carries the committed outcome; re-run it locally when you regenerate. It
  attests design sources and a pre-layout synthesized netlist only. It does not
  claim DCO frequency, tuning, timing or any post-layout behaviour, and the phase
  detector is not inventoried (its choice waits on decision 0002). It is cited
  only for the digital partition (`1.digital`): `design/dco.v` is inventoried as a
  source, but the only derived netlist is the synthesized digital `adpll_top`, so
  the analog partition's item 1 stays unmet until a DCO/TDC netlist derived from
  its sources exists (the TDC has no netlist yet).
- `item9.inventory.json`: item 9 (testbenches shipped) attestation inventory. It
  lists the five RTL cocotb suites, the runner/checker, `sim/pdk-smoke/` and the
  `sim/dco/` screen bench (deck, request, reducer and its tests), the cold-start
  command, and the PDK revision and tool versions. The committed DCO reports and
  worker-digest records are bound as `depends_on` files; a new report or record
  must be added to that list by hand. `sim/dco/README.md` and `spec/spec.md`,
  which the DCO tests also read, are not bound. The DCO screen is pre-layout and
  partial and reported sampled misses on rows 2 and 3, so its presence here is
  not a pass of those rows. TDC benches are not in it (#52); regenerate when
  they land.
- `item9.attestation.json`: tool-produced envelope from `klt signoff --attest 9`.
  The cold start is `local_only` (needs iverilog/verilator), so CI skips it and
  carries the committed outcome; re-run it locally when you regenerate. It
  attests that the listed benches exist and run, with pins recorded. Results are
  simulated, none measured.
- `item10.inventory.json`: item 10 (repo hygiene) attestation inventory. It lists
  the README, the licence, both CI workflows (`ci.yml`, `signoff.yml`), both
  hygiene checkers (`check-signoff.sh`, `check-reuse-lock.sh`), the ci.yml
  path-gate base selector (`scripts/loom-path-gate-base.sh`) and its selftest
  (`scripts/selftest_loom_path_gate.sh`), the klt release pin
  (`scripts/klt-pin.sh`) and its selftest (`scripts/selftest_klt_pin.sh`),
  the RTL lint script (`scripts/lint-rtl.sh`) and the sibling-reuse lock
  (`reuse.lock.json`).
  The selector is attested because it decides which CI jobs run on a diff: an
  unattested edit to it could silently change the gate's behaviour, the same
  reason the workflows themselves are attested. The pin is attested for the
  same reason: it decides which grader CI installs and asserts, and which
  `setup-env.sh` and the recipe below install, so an unattested edit to it
  could change the grader without a record.
  Attesting the lock means any edit to it — dropping a pinned entry, stripping a
  `sha256`, emptying `files[]` — fails `check-signoff.sh` until item 10 is
  re-recorded in the same PR, so the lock cannot be hollowed silently. The
  verification suite's own files are item 9's inventory, not this one.
- `item10.attestation.json`: tool-produced envelope from
  `klt signoff --attest 10`. The grade rests on file presence plus one command
  check (no placeholder scripts in `package.json`); it does not show that every
  result is reproducible from the README.
- `check-signoff.sh`: what CI and `npm run check:ci` run. It resolves `klt`
  from `.venv/bin` first (the pin that `scripts/setup-env.sh` installs), then
  falls back to `klt` on PATH. It fails if neither is present or a record has
  drifted.
- `check-reuse-lock.sh`: what CI and `npm run check:ci` run. It re-hashes every
  `reuse.lock.json` entry that carries a `sha256` against the committed file
  content (`HEAD`, not the working tree) and fails on any mismatch; entries
  with no hashes (`mode: "referenced"`) are skipped. When a pinned script
  changes, re-record its hash in `reuse.lock.json` in the same PR
  (`git cat-file blob HEAD:<path> | sha256sum` after committing, or
  `sha256sum <path>` in a clean checkout). `reuse.lock.json` itself is attested
  under item 10 (see `item10.inventory.json` above): a lock edit also requires
  an item-10 re-record in the same PR.

## klt pin

`klayout-tools==0.10.10` from PyPI (`klt 0.10.10`), pinned once in
`scripts/klt-pin.sh`. `scripts/setup-env.sh` installs that release, CI
(`.github/workflows/signoff.yml`) installs it and fails if `klt --version`
does not print `klt 0.10.10`, and the recipe below derives its `uvx --from`
requirement from the same file. All three source the pin and none scrapes
it, so a re-pin is one edit there plus the records that file names; a
missing, empty or malformed pin fails the install rather than running
unpinned (`scripts/selftest_klt_pin.sh` holds the three to that, and CI
runs it before the install).

The grader reads the checklist bundled in this wheel. The v0.10.10 link at the
top of this page shows the same checklist.

0.10.10 was the newest release on PyPI when the pin moved
(2AMLogic/sky130-adpll#251), and the repository's checks passed with it, so no
older 0.10.x was tried. The two placement features it was needed for are
checked in [`flow/placement-features/`](../flow/placement-features/README.md).

## Regenerate the evidence and report

Regenerate the affected records in the same PR as a change to a cited file,
the manifest or the grader pin. The grade command clears `KLT_TIERS_DOC` so
an inherited override cannot change which checklist is read.

```sh
(
  # Load the pin before any command can open an evidence file.
  unset KLT_VERSION
  . ./scripts/klt-pin.sh || exit 1
  K="klayout-tools==${KLT_VERSION:?scripts/klt-pin.sh must set KLT_VERSION}"
  PDK=sky130A PDK_ROOT=$HOME/.ciel uvx --from "$K" klt signoff --attest 1 \
      --inventory manifests/item1.inventory.json -o manifests/item1.attestation.json
  uvx --from "$K" klt signoff --attest 9 --inventory manifests/item9.inventory.json \
      -o manifests/item9.attestation.json
  uvx --from "$K" klt signoff --attest 10 --inventory manifests/item10.inventory.json \
      -o manifests/item10.attestation.json
)
```

Copy each refreshed envelope’s `provenance.input.content_hash` into the matching
`evidence.<item>.content_hash` in `sky130-adpll.json`. For item 1 this digest
covers the inventory, sources and derived netlist. Then grade the manifest.

```sh
(
  unset KLT_VERSION
  . ./scripts/klt-pin.sh || exit 1
  K="klayout-tools==${KLT_VERSION:?scripts/klt-pin.sh must set KLT_VERSION}"
  KLT_TIERS_DOC='' uvx --from "$K" klt signoff --manifest manifests/sky130-adpll.json \
      --format json \
      > manifests/sky130-adpll.signoff.json   # exit 3 = some item unmet; expected
  sh manifests/check-signoff.sh
)
```

CI uses `--check` to compare the graded results and citations. If it
reports drift, regenerate the affected record with the pinned tool. A change
to `check-signoff.sh`, `.github/workflows/signoff.yml`, `scripts/klt-pin.sh`
or its selftest requires a fresh item 10 envelope before re-grading. Link
predecessor records by commit and record their digests when publishing
successors.
