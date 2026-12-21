#!/usr/bin/env bash
#
# scripts/openroad-docker.sh -- invoke the pinned openroad/orfs Docker
# image's `openroad` binary as if it were a native `openroad` on $PATH.
#
# Why a container, not a native install: `openroad` has no Homebrew formula
# and no common Linux-distro package as of this writing (see
# the pinned-version note below). OpenROAD-flow-scripts (ORFS)
# publishes an official Docker image with a matched, pinned OpenROAD +
# Yosys + KLayout toolchain -- the route
# `2AMLogic/klayout-tools`'s `docs/design/openroad-invocation-survey.md`
# (issue #397 there) already investigated from this same class of host
# (macOS/arm64 via Docker Desktop's `linux/amd64` emulation) and confirmed
# works; this script reuses that finding rather than re-deriving it.
#
# `scripts/setup-env.sh` symlinks `.venv/bin/openroad` to this script
# whenever a native `openroad` is not already on $PATH and `docker` is
# available, so `source .venv/bin/activate` makes `openroad` resolve the
# same way it does for `iverilog`/`yosys`. It can also be run directly.
# Either way, and from any working directory, it reads the open_pdks pin
# from `scripts/pdk-pin.sh` beside this file (the link is followed first).
#
# Usage (identical to a native `openroad` binary):
#   ./scripts/openroad-docker.sh -version
#   ./scripts/openroad-docker.sh -no_init -exit script.tcl
#
# The current working directory is bind-mounted into the container at the
# *same absolute path* it has on the host (not at a fixed /workspace) --
# both the mount source and target are ${MOUNT_DIR}, and the container's
# working directory is set to that same path. This matters beyond relative
# paths: `klt place-and-route` (klayout-tools) generates its per-stage Tcl
# scripts with **absolute host paths** baked in throughout -- the netlist,
# LEF/liberty deck, and every `-metrics`/`write_db`/`write_def` output path
# are all `os.path.abspath()`-resolved before being written into the script
# or passed as an `openroad` CLI argument. An earlier revision of this
# script bind-mounted the host directory at a container-internal
# `/workspace` instead, which works for relative-path-only scripts but
# silently fails any real `klt place-and-route` run: every absolute host path a stage script
# references (e.g. `/Users/you/.volare/sky130A/...` for the liberty/LEF
# deck, which lives *outside* the repo entirely) resolves to nothing inside
# a container whose filesystem was never given that path. Mounting
# source==target for both the repo tree and the resolved PDK root (below)
# is what makes those absolute paths resolve identically on both sides of
# the container boundary. Set OPENROAD_DOCKER_MOUNT to bind-mount a
# different host directory instead of $(pwd).
#
# -- pinned version -- keep in sync with flow/smoke/records/environment.json --
# `openroad -version` inside this image reports 26Q3-1260-g06a5a02279.
OPENROAD_DOCKER_IMAGE="${OPENROAD_DOCKER_IMAGE:-openroad/orfs:26Q3-296-gda37dce1c}"
OPENROAD_DOCKER_DIGEST="${OPENROAD_DOCKER_DIGEST:-sha256:ebc8142da6d65d1a1e9a528aa2cedcde356243465dd859af8d3ade51075f8cb2}"
# ------------------------------------------------------------------------------

set -euo pipefail

# Where this script really lives. setup-env.sh installs it as the relative
# link .venv/bin/openroad -> ../../scripts/openroad-docker.sh, so an activated
# venv runs it with BASH_SOURCE[0] inside .venv/bin, where the pin file beside
# the real script is not. Following the link to an absolute path first makes
# that lookup independent of the caller's working directory too. No
# `readlink -f` / `realpath`: older macOS has neither, and a plain readlink
# is all POSIX guarantees.
SELF="${BASH_SOURCE[0]}"
while [ -L "${SELF}" ]; do
  TARGET="$(readlink "${SELF}")"
  case "${TARGET}" in
    /*) SELF="${TARGET}" ;;
    *) SELF="$(dirname "${SELF}")/${TARGET}" ;;
  esac
done
# Follow directory symlinks before collapsing .. in a relative link target.
SCRIPT_DIR="$(CDPATH='' cd -P -- "$(dirname "${SELF}")" && pwd)"

# The open_pdks revision this launcher may mount is the one every consumer
# shares: scripts/pdk-pin.sh, sourced rather than scraped out of a consumer,
# so a re-pin there is one edit for setup-env.sh, the gate-level rerun and
# this script. The file refuses a malformed pin itself, and the PDK check
# below relies on that: a non-zero return is fatal whether or not a PDK
# resolves.
# shellcheck source=scripts/pdk-pin.sh
if ! . "${SCRIPT_DIR}/pdk-pin.sh"; then
  echo "FATAL: ${SCRIPT_DIR}/pdk-pin.sh did not provide a usable open_pdks pin" >&2
  echo "  (see its message above); refusing to mount a PDK against no pin." >&2
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "FATAL: docker not found on \$PATH." >&2
  echo "  openroad is provisioned on this host only via the pinned" >&2
  echo "  ${OPENROAD_DOCKER_IMAGE} Docker image -- install Docker (or Docker" >&2
  echo "  Desktop) and re-run. See the pinned-version note in this script." >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "FATAL: docker daemon is not reachable (is Docker Desktop running?)." >&2
  exit 1
fi

MOUNT_DIR="${OPENROAD_DOCKER_MOUNT:-$(pwd)}"

# Resolve the PDK root by *asking* klayout-tools rather than re-deriving its
# answer (CLAUDE.md: drive the engines through `klt`) -- `klt pdk find` is
# variant-aware, picking the root that actually *contains* the requested
# variant, whereas an existence-only ladder can stop at an unrelated PDK
# family (e.g. a `~/.ciel` install of some other variant) before ever
# reaching the `~/.volare` root that holds sky130A
# (2AMLogic/sky130-modexp#90). That resolved root
# gets bind-mounted too -- `klt place-and-route`/`klt synthesize` resolve
# liberty/LEF paths under there, and those absolute host paths need to exist
# inside the container at the identical path (see comment block above).
#
# `klt pdk find` (invoked here with no `--pdk-root` override) honours an
# explicit `$PDK_ROOT` first, same as this script's caller-set `PDK_ROOT`
# always took precedence -- so an explicit `PDK_ROOT` continues to win over
# both this resolution and the fallback ladder below without any extra
# handling here.
#
# Falls back to the previous existence-only ladder (klayout_tools/pdk.py resolution order: $PDK_ROOT env var, then ~/.ciel,
# then ~/.volare) only when `klt`/`python3` are not invocable from this
# shell -- this script is documented above as runnable standalone. Best
# effort throughout: if nothing resolves, no extra mount is added and a
# downstream `openroad` "cannot read file" error will point at the same gap
# this comment describes.
PDK_MOUNT_DIR="$(klt pdk find --pdk "${PDK:-sky130A}" --format json 2>/dev/null \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["root"])' 2>/dev/null || true)"
if [ -z "${PDK_MOUNT_DIR}" ]; then
  if [ -n "${PDK_ROOT:-}" ] && [ -d "${PDK_ROOT}" ]; then
    PDK_MOUNT_DIR="${PDK_ROOT}"
  elif [ -d "${HOME}/.ciel" ]; then
    PDK_MOUNT_DIR="${HOME}/.ciel"
  elif [ -d "${HOME}/.volare" ]; then
    PDK_MOUNT_DIR="${HOME}/.volare"
  fi
fi

# Check the resolved PDK tree is the pinned open_pdks revision (its
# sky130A/SOURCES file names the revision it was built from) before mounting
# it, so a stray tree -- e.g. a leftover ~/.volare at a previous pin -- cannot
# be used silently. A resolved tree with no SOURCES file is mounted with a
# warning (the revision cannot be known), a known mismatch is refused.
PIN_REV="${CIEL_SKY130_VERSION}"
if [ -n "${PDK_MOUNT_DIR}" ]; then
  SOURCES_FILE="${PDK_MOUNT_DIR}/${PDK:-sky130A}/SOURCES"
  if [ ! -f "${SOURCES_FILE}" ]; then
    echo "WARNING: ${SOURCES_FILE} not found; cannot verify the PDK revision" \
         "against the pin ${PIN_REV}." >&2
  elif ! grep -q "${PIN_REV}" "${SOURCES_FILE}"; then
    echo "FATAL: PDK revision mismatch: the resolved PDK root ${PDK_MOUNT_DIR}" >&2
    echo "  is not open_pdks ${PIN_REV} (the pin in scripts/pdk-pin.sh)." >&2
    echo "  Its SOURCES says:" >&2
    sed 's/^/    /' "${SOURCES_FILE}" >&2
    echo "  Set PDK_ROOT to a ciel tree at the pinned revision (~/.ciel)." >&2
    exit 1
  fi
fi

VOLUME_ARGS=(-v "${MOUNT_DIR}:${MOUNT_DIR}")
if [ -n "${PDK_MOUNT_DIR}" ] && [ "${PDK_MOUNT_DIR}" != "${MOUNT_DIR}" ]; then
  VOLUME_ARGS+=(-v "${PDK_MOUNT_DIR}:${PDK_MOUNT_DIR}")
fi

# Forward a small allowlist of ORFS/OpenROAD-relevant env vars from the host
# shell into the container, if set there -- e.g. PLATFORM_DIR (callers set
# it to point at the image's bundled sky130hd platform data). `docker run -e VAR`
# with VAR unset in the calling shell is a harmless no-op, not an error.
ENV_ARGS=(-e PLATFORM_DIR -e PDK_ROOT)

exec docker run --rm --platform linux/amd64 \
  "${VOLUME_ARGS[@]}" \
  -w "${MOUNT_DIR}" \
  "${ENV_ARGS[@]}" \
  "${OPENROAD_DOCKER_IMAGE}@${OPENROAD_DOCKER_DIGEST}" \
  bash -lc 'source /OpenROAD-flow-scripts/env.sh >/dev/null 2>&1 && exec openroad "$@"' bash "$@"
