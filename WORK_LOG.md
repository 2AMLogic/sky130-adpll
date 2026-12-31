# Work Log

Chronological record of merged PRs and closed issues, maintained by the Guide role (newest first).

## Archives

- [2026-10](work_log/WORK_LOG_2026-10.md)

## Entries

### 2026-12-31

- **PR #247**: docs(spec): add record 0004 reconciling the key reviews on 0003

### 2026-12-29

- **PR #273**: feat: report digital pre-layout timing across ten Liberty corners
- **PR #272**: chore(loom): resync installed Loom to v0.20.203
- **PR #269**: chore(loom): resync installed Loom to v0.20.200
- **PR #267**: chore(loom): resync installed Loom to v0.20.199
- **Issue #270** (closed): Report pre-layout timing of the digital part at every corner

### 2026-12-28

- **PR #266**: test(top): count fb_clk rises over exactly 80 DCO intervals
- **PR #264**: chore(loom): resync installed Loom to v0.20.196
- **Issue #265** (closed): test_top: fb_clk edge count treats an already-high first sample as a rising edge

### 2026-12-26

- **PR #261**: chore(loom): resync installed Loom to v0.20.187
- **Issue #253** (closed): Remove the unused ad-hoc DUT flags from run_tests.py and select tests only by --suite
- **PR #260**: chore(loom): resync installed Loom to v0.20.186

### 2026-12-25

- **PR #259**: chore(loom): resync installed Loom to v0.20.184
- **PR #257**: Add the DCO screen bench to the T1 item 9 inventory
- **Issue #252** (closed): Add the DCO screen bench to the T1 item 9 inventory and regenerate its attestation
- **PR #255**: chore(deps): pin klayout-tools 0.10.10 and refresh ADPLL signoff evidence
- **Issue #251** (closed): Bump the klt pin from 0.9.2 to a 0.10.x release and refresh the netlist, attestations and signoff record

### 2026-12-24

- **PR #249**: chore(loom): resync installed Loom to v0.20.176

### 2026-12-22

- **PR #246**: feat(sim/dco): hash the cell deck on the worker image and record its match with the installed deck
- **PR #244**: fix: verify archived DCO reports against the checked-in bench
- **Issue #51** (closed): Verify the worker-side cell-deck SHA-256 for the archived DCO screen
- **Issue #243** (closed): Detect DCO bench changes that invalidate archived screen results
- **PR #241**: refactor: share one klt release pin across setup, CI and regeneration
- **PR #239**: chore(loom): resync installed Loom to v0.20.165
- **PR #237**: chore(loom): resync installed Loom to v0.20.164
- **PR #235**: feat(sim): screen the provisional DCO ring and record the O1 corner-file mapping
- **Issue #240** (closed): Share a single klt release pin across setup, CI and regeneration

### 2026-12-21

- **PR #236**: docs: refresh the roadmap to 2026-12-21

### 2026-12-17

- **PR #233**: Bump Repo Skills 0.26.1 -> 0.29.20

### 2026-12-16

- **PR #232**: fix(scripts): share one open_pdks pin and follow the openroad symlink
- **PR #230**: chore(loom): resync installed Loom to v0.20.144
- **PR #226**: chore(loom): resync installed Loom to v0.20.136
- **Issue #231** (closed): Remove duplicate open_pdks pin parsing from the verification launchers

### 2026-12-15

- **PR #228**: refactor(verification): select gate-level tests via --suite top
- **Issue #227** (closed): Remove the duplicate top suite definition from the gate-level wrapper

### 2026-12-13

- **PR #225**: chore(loom): resync installed Loom to v0.20.125

### 2026-12-08

- **PR #223**: chore(loom): resync installed Loom to v0.20.112
- **PR #222**: chore(loom): resync installed Loom to v0.20.108

### 2026-12-07

- **PR #221**: chore(loom): resync installed Loom to v0.20.103
- **PR #220**: chore(loom): resync installed Loom to v0.20.101

### 2026-12-06

- **PR #218**: chore(loom): resync installed Loom to v0.20.95

### 2026-12-05

- **PR #216**: chore(loom): resync installed Loom to v0.20.92

### 2026-12-04

- **PR #214**: chore(loom): resync installed Loom to v0.20.87
- **PR #149**: docs(spec): add proposed ratification record 0003 and index 0002/0003
- **Issue #19** (closed): Open the spec ratification PR for the numeric and architecture targets, and get both key reviews
- **PR #208**: chore(loom): resync installed Loom to v0.20.84

### 2026-12-03

- **PR #205**: chore(loom): resync installed Loom to v0.20.78
- **PR #200**: chore(loom): resync installed Loom to v0.20.69

### 2026-12-02

- **PR #196**: fix(lint): fail closed on missing or empty rtl/ in lint-rtl.sh
- **Issue #169** (closed): Remove obsolete empty-rtl/ vacuous pass in scripts/lint-rtl.sh
- **Issue #162** (closed): Compile each DUT once for the smoke tests and negative control
- **PR #193**: test(verification): reuse committed gate record in wrapper tests
- **Issue #192** (closed): Reuse the committed gate record in the PDK-root wrapper tests
- **PR #187**: chore(package): remove dangling worktree:return npm script
- **Issue #186** (closed): Remove dangling worktree:return script from package.json

### 2026-12-01

- **PR #183**: chore(gitignore): drop shadowed .loom/account-ranking.codex stopgap
- **Issue #182** (closed): Remove superseded account-ranking.codex stopgap in .gitignore
- **PR #172**: chore(loom): resync installed Loom to v0.20.59
- **Issue #156** (closed): Installed Loom scripts exit 126 on this worker: config-resolver jq "Argument list too long"

### 2026-11-30

- **PR #177**: fix(signoff): declare the block manifest mixed-signal with a partition boundary
- **Issue #178** (closed): Issue #174's condition still holds at main: judge.md references two sibling role files the resync never installed
- **Issue #175** (closed): Block manifests declare kind: "digital" for a mixed-signal block
- **PR #170**: chore: resync installed Loom surfaces
- **Issue #174** (closed): Installed Loom surfaces are 10 patch releases behind (0.20.51 vs 0.20.61), so sibling role files referenced by dispatched prompts are absent

### 2026-11-27

- **PR #167**: fix: grade negative-control rows with the checker's assertion rule
- **Issue #166** (closed): Grade each negative-control row with the checker’s assertion rule
- **PR #164**: fix: take run_tests.py's verdict from check_records.py's content checks
- **Issue #163** (closed): Use the record checker to grade gate runs before reporting success

### 2026-11-26

- **PR #160**: chore: ignore Loom's .loom/account-ranking.codex runtime file
- **Issue #155** (closed): check-main-clean.sh exits 3 on untracked Loom runtime file .loom/account-ranking.codex
- **PR #157**: fix(verification): enforce gate-level provenance checks on schema-1 records
- **Issue #150** (closed): Remove obsolete schema-1 grandfathering in verification/check_records.py

### 2026-11-23

- **PR #141**: chore(deps): pin klayout-tools 0.9.2 and refresh ADPLL signoff evidence
- **Issue #140** (closed): Bump the klayout-tools pin 0.8.0 -> 0.9.2 and regenerate the signoff record and attestations
- **PR #148**: fix: record gate-level cell-model sources as $PDK_ROOT tokens
- **Issue #143** (closed): Gate-level record writes host-specific cell-model source paths instead of $PDK_ROOT-relative ones

### 2026-11-22

- **Issue #18** (closed as not planned): Install the EE-key and market-key ratification reviewer trees (2am#5346 stage 2)

### 2026-11-21

- **PR #145**: docs: correct reuse-lock divergence note and qualify sibling issue citations
- **Issue #146** (closed): Friction protocol: file the two klt gaps measured at the 0.9.2 pin (placement is measurement-only; synthesize timing null under the pinned YoWASP mapper)
- **Issue #142** (closed): reuse.lock.json divergence note understates the local edit to the vendored scripts/setup-env.sh

### 2026-11-19

- **PR #136**: signoff: use the checklist bundled in the pinned klt wheel
- **Issue #135** (closed): Use the pinned wheel checklist for ADPLL signoff

### 2026-11-18

- **PR #132**: ci: schedule workflows on merge_group and extract the path-gate base selection
- **Issue #131** (closed): Merge queue: add the merge_group trigger and adapt the PR-metadata gates

### 2026-11-17

- **PR #127**: ci: widen loom-tooling allowlist with wired merge-pr/spawn-claude suites
- **PR #125**: ci: add loom-tooling job gating vendored Loom suites on .loom/ paths
- **PR #123**: chore(loom): resync installed Loom to v0.19.1306
- **Issue #128** (closed): loom-tooling's path gate skips the suites on the very PR that edits the allowlist
- **Issue #126** (closed): loom-tooling job runs 3 of 334 vendored suites, so a .loom/ diff outside the lease scripts still gets a green that covers nothing
- **Issue #124** (closed): CI gives no signal on .loom/** tooling changes, so resync PRs show a green badge that never ran their diff

### 2026-11-16

- **PR #121**: chore(loom): resync installed Loom to v0.19.1305
- **PR #119**: chore(loom): resync installed Loom to v0.19.1302

### 2026-11-15

- **PR #118**: verification: record the graded netlist's sha256 and check it against the tree
- **Issue #114** (closed): Nothing binds the gate-level record to the netlist it graded: the #92 drift can recur silently
- **PR #115**: manifests: attest reuse.lock.json under T1 item 10
- **PR #108**: test(verification): pin run_tests.py CLI gating with a stdlib self-test
- **PR #112**: fix(verification): regrade gate-level record on the 515-instance netlist
- **PR #111**: fix(manifests): resolve klt venv-first with PATH fallback in check-signoff.sh
- **PR #110**: fix: echo iverilog compile diagnostics and fail the arm rule closed on non-int schema
- **PR #103**: docs: refresh klt environment-record field to observed 0.8.0 and document partial-refresh convention
- **Issue #90** (closed): No automated coverage for run_tests.py's own CLI gating: the --record guard can regress silently
- **Issue #105** (closed): check-reuse-lock.sh passes vacuously when reuse.lock.json carries no hashes
- **Issue #107** (closed): check-signoff.sh resolves bare klt from PATH, so npm run check:ci drifts spuriously under a non-pinned host klt
- **Issue #104** (closed): run_tests.py hides iverilog compile diagnostics in compile.log; check_records.py's arm rule fails open on a non-int schema
- **Issue #96** (closed): environment.json freshness drift: klt_pinned_synth_par still records 0.6.0 while setup-env.sh pins 0.8.0, and recorded_on has no partial-refresh convention
- **Issue #92** (closed): Gate-level record will name a netlist sha256 that no longer exists once #80 and #77 both land
- **PR #109**: fix: fail run_tests when a gated tool exits non-zero instead of recording its stderr as a version
- **PR #106**: fix: derive setup-env.sh --help header from the block itself
- **PR #101**: feat: record the cell-model arm in result records, enforce it for gate level
- **PR #99**: docs: correct spec-ratification and TDC claims in README layout fence
- **PR #97**: fix(setup-env): install cocotb via verification/requirements.txt, not an unpinned resolve
- **PR #94**: manifests: attest scripts/lint-rtl.sh in item 10 hygiene inventory
- **PR #93**: ci: check reuse.lock.json hashes against committed content
- **Issue #98** (closed): tool_versions() records a failing tool's stderr as its version string, and check_records.py certifies it
- **Issue #91** (closed): setup-env.sh --help truncates the last line of its own header block (pre-existing off-by-one in the sed range)
- **Issue #88** (closed): README: two residual claim-vs-reality drifts after #67 ("ratified spec", rtl/ TDC)
- **Issue #83** (closed): A wrong-method gate-level record still validates: check_records.py cannot see which cell-model arm produced it
- **Issue #82** (closed): reuse.lock.json attests a sha256 scripts/setup-env.sh no longer has, and nothing checks it
- **Issue #81** (closed): setup-env.sh resolves its own unpinned cocotb into the harness venv: consolidate on the requirements.txt pin
- **Issue #76** (closed): Item-10 attests ci.yml but not scripts/lint-rtl.sh, the script it invokes
- **PR #95**: chore: drop yosys from the verification tool gate
- **PR #89**: fix(setup-env): probe verilator in the toolchain check and correct the step-4 gate advisory
- **PR #87**: docs: state the actual design status in the READMEs
- **PR #86**: fix: reject --record with multi-suite registry run in run_tests.py
- **PR #80**: rtl: make loop-filter saturation bounds localparams, dropping 64 tie cells
- **PR #77**: feat(verification): run test_top on the synthesized netlist, with a cell-model-arm guard
- **Issue #74** (closed): Drop yosys from the verification tool gate: the RTL/gate-level leg never invokes it
- **Issue #85** (closed): setup-env.sh certifies a clean toolchain on a host that cannot run the gates it recommends: verilator unprobed, plus two dead references
- **Issue #73** (closed): run_tests.py --record silently collapses five suite records into one: reject the combination it cannot express
- **Issue #70** (closed): Gate-level re-run slot is still documentation only: run the top suite on the synthesized ADPLL netlist
- **Issue #69** (closed): Loop filter synthesizes 64 conb_1 tie cells for constants no logic reads: remove them and regenerate the netlist
- **Issue #67** (closed): README status is stale: it says nothing is designed, while RTL, a synthesized netlist and 3 of 11 T1 items are on main

### 2026-11-14

- **PR #84**: ci: upload the per-suite verification records instead of a path that matches nothing
- **PR #78**: refactor: drop unused to_signed, trigger re-exports and __all__ from test helpers
- **PR #75**: chore: attest .github/workflows/ci.yml in the item-10 hygiene inventory
- **PR #66**: docs: roadmap as of 2026-11-13
- **Issue #72** (closed): Remove dead export surface in verification/_common.py: to_signed and the unused trigger re-exports
- **Issue #71** (closed): CI's verification-result artifact uploads nothing: the upload path matches no record the multi-suite runner writes
- **Issue #68** (closed): Item-10 inventory predates the verification CI job: add ci.yml and regenerate the attestation

### 2026-11-12

- **PR #61**: Bump Repo Skills 0.25.10 -> 0.26.1

### 2026-11-07

- **PR #58**: Bump Repo Skills 0.25.1 -> 0.25.10

### 2026-11-06

- **Issue #46** (closed): Remove vendored design-evidence-tiers.md: the pinned klt already ships it

### 2026-11-02

- **PR #53**: feat(manifests): attest T1 item 9 testbench inventory for the RTL benches
- **PR #50**: feat(manifests): attest T1 item 1 design sources and cite it in the block manifest
- **PR #49**: feat(flow): add klt synthesize request and gate-level netlist for ADPLL RTL
- **PR #48**: feat(design): add DCO structural ring netlist (library cells only)
- **Issue #32** (closed): T1 item 9 (testbenches shipped): replace the placeholder DUT with the ADPLL benches and attest item 9
- **Issue #28** (closed): T1 item 1 (design sources): ADPLL RTL (PI loop filter, divider, lock detect, DCO code path) plus synthesized sky130_fd_sc_hd netlist with item-1 attestation

### 2026-11-01

- **PR #45**: Bump Repo Skills 0.24.7 -> 0.25.1

