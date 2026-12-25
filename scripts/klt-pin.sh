# scripts/klt-pin.sh -- the one home of the klayout-tools (klt) release.
#
# Source this file; never scrape the assignment out of it (or out of a
# consumer) with sed/grep. Its readers, all of which must agree on the
# release:
#
#   scripts/setup-env.sh                 installs it into .venv (step 2/4)
#   .github/workflows/signoff.yml        installs it and asserts klt --version
#   manifests/README.md                  the regeneration recipe (uvx --from)
#
# so a re-pin is one edit, and none of the three can install or grade with
# a release different from the pin. POSIX shell, so a /bin/sh consumer can
# source it as well as bash.
#
# Sourcing either sets KLT_VERSION to a dotted release (N, N.N, N.N.N, ...)
# and returns 0, or prints a FATAL line and returns non-zero. A consumer
# treats any non-zero return as fatal: the value is interpolated into a pip
# requirement (`klayout-tools==${KLT_VERSION}`) and into a `klt --version`
# comparison, so an empty pin would install klt unpinned, and a pin carrying
# an operator, a space or a newline could change what pip resolves.
#
# Re-pin by changing the one assignment below, then refresh what records the
# release by hand: flow/smoke/records/environment.json, the checklist link
# and pin note in manifests/README.md, manifests/item9.inventory.json and
# ROADMAP.md, and regenerate the attestations (manifests/README.md).

KLT_VERSION="0.10.10"

case "${KLT_VERSION}" in
  ''|.*|*.|*..*|*[!0-9.]*)
    echo "FATAL: scripts/klt-pin.sh: KLT_VERSION must be a dotted numeric" >&2
    echo "  klayout-tools release such as 0.9.2; found '${KLT_VERSION:-}'" >&2
    echo "  (empty or malformed)." >&2
    # `return`, never `exit`: this file is only ever sourced.
    return 1
    ;;
esac
