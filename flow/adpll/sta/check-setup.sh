#!/usr/bin/env bash
# Exercise setup with an empty PDK root so an existing HD library cannot mask a missing dependency.
set -euo pipefail

cd "$(dirname "$0")/../../.."
mkdir -p flow/build
work=$(mktemp -d "$PWD/flow/build/sta-setup.XXXXXXXX")
trap 'rm -rf "$work"' EXIT

export PDK_ROOT="$work/pdk"
scripts/setup-env.sh
source .venv/bin/activate
python flow/adpll/sta/report.py > "$work/timing.md"
diff -u flow/adpll/sta/timing.md "$work/timing.md"
