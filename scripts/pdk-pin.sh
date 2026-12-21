# scripts/pdk-pin.sh -- the one home of the sky130A PDK's open_pdks revision.
#
# Source this file; never scrape the assignment out of it (or out of a
# consumer) with sed/grep. Its readers, all of which must agree on the
# revision:
#
#   scripts/setup-env.sh                       fetches it via ciel and checks
#                                              the installed tree's SOURCES
#   verification/gate-level/run-gate-level.sh  grades only against it
#   scripts/openroad-docker.sh                 mounts only it
#
# so a re-pin is one edit, and none of the three can take a known different
# revision for the pin.
#
# Sourcing either sets CIEL_SKY130_VERSION to a 40-hex commit and returns 0,
# or prints a FATAL line and returns non-zero. A consumer treats any non-zero
# return as fatal: an empty pin or an empty line in the pin would match any
# SOURCES file, and a partial pin could match a different revision.
#
# Re-pin by changing the one assignment below. The same revision is recorded
# by hand in flow/smoke/records/environment.json,
# verification/gate-level/README.md and manifests/item9.inventory.json
# (whose attestation must then be re-recorded): update them together.

CIEL_SKY130_VERSION="f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7"

if [[ ! ${CIEL_SKY130_VERSION} =~ ^[0-9a-f]{40}$ ]]; then
  echo "FATAL: scripts/pdk-pin.sh: CIEL_SKY130_VERSION must be a 40-hex open_pdks" >&2
  echo "  commit; found '${CIEL_SKY130_VERSION:-}' (empty or malformed)." >&2
  # `return`, never `exit`: this file is only ever sourced.
  return 1
fi
