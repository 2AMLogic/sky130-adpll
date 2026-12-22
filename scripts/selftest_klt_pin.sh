#!/bin/sh
# Self-test for scripts/klt-pin.sh, the one home of the klt release pin.
# For two distinct pin values it drives the three real consumers with a stub
# pip and klt and asserts they derive the same exact wheel requirement:
#
#   .github/workflows/signoff.yml   the "Install pinned klt" step's run:
#                                   block, lifted out of the workflow text
#                                   and run under bash -e as the runner does
#   scripts/setup-env.sh            the real script, through a stub python
#                                   that fakes the venv; step 2 is as far as
#                                   the stub lets it get
#   manifests/README.md             the full regeneration recipe, with stub uvx
#
# and the fail-closed cases: a missing pin file, an empty pin and a pin that
# carries anything but a dotted release stop the ci step and setup before pip
# runs; a klt whose --version is not the pin fails the ci assertion. Run by
# signoff.yml before the pinned install; needs sh, awk and bash.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
PIN="scripts/klt-pin.sh"
WORKFLOW=".github/workflows/signoff.yml"
# A caller's exported release must never substitute for the pin file.
export KLT_VERSION=0.10.0

pass=0
fail=0
ok()  { pass=$((pass + 1)); echo "ok: $1"; }
bad() { fail=$((fail + 1)); echo "FAIL: $1"; }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# --- harness ----------------------------------------------------------------

# make_repo <dir> <pin> -- a throwaway copy of the files the consumers read,
# with scripts/klt-pin.sh set to <pin>: a release, MISSING (file removed),
# EMPTY (empty assignment), ZERO_BYTE (empty file), or RAW:<text>.
make_repo() {
  mkdir -p "$1/scripts" "$1/verification" "$1/.github/workflows"
  cp "$ROOT/scripts/klt-pin.sh" "$ROOT/scripts/pdk-pin.sh" "$ROOT/scripts/setup-env.sh" "$1/scripts/"
  cp "$ROOT/verification/requirements.txt" "$1/verification/"
  cp "$ROOT/$WORKFLOW" "$1/.github/workflows/"
  case "$2" in
    MISSING) rm "$1/$PIN" ;;
    EMPTY)   set_pin "$1" "" ;;
    ZERO_BYTE) : > "$1/$PIN" ;;
    RAW:*)   set_pin "$1" "${2#RAW:}" ;;
    *)       set_pin "$1" "$2" ;;
  esac
}

# set_pin <dir> <value> -- the real pin file with its one assignment replaced.
set_pin() {
  awk -v v="$2" '/^KLT_VERSION=/ { printf "KLT_VERSION=\"%s\"\n", v; next } { print }' \
    "$ROOT/$PIN" > "$1/$PIN"
}

# The stub python is installed under every interpreter name setup-env.sh
# probes (python3.13 .. python3) so it wins over a host python, and -m venv
# copies it into the venv it fakes as bin/python3 and bin/pip. Every call is
# appended to $STUB_LOG as "<name>: [arg] [arg] ...". The faked venv reports
# $STUB_KLT_VERSION for `klt --version` and has no yowasp_yosys, so
# setup-env.sh stops (exit 1) at its step 3 -- after the step-2 install this
# self-test reads.
mkdir -p "$TMP/stub" "$TMP/stub-ci"
cat > "$TMP/stub/python3" <<'EOF'
#!/bin/sh
name="${0##*/}"
printf '%s:' "$name" >> "$STUB_LOG"
for a in "$@"; do printf ' [%s]' "$a" >> "$STUB_LOG"; done
printf '\n' >> "$STUB_LOG"
case "$name:$1" in
  python3:-c) echo "3.12.0" ;;
  python3:-m)
    case "$2" in
      venv)
        mkdir -p "$3/bin"
        cp "$0" "$3/bin/python3" && cp "$0" "$3/bin/pip"
        chmod +x "$3/bin/python3" "$3/bin/pip"
        ;;
      pip) [ "$3" = "--version" ] && echo "pip 24.0 from /stub" ;;
      klayout_tools.cli) echo "klt ${STUB_KLT_VERSION}" ;;
    esac
    ;;
  python3:-) cat >/dev/null; printf 'ERROR\tselftest stub: no yowasp_yosys module\n' ;;
  *) echo "Python 3.12.0" ;;
esac
EOF
for name in python3.13 python3.12 python3.11 python3.10; do
  cp "$TMP/stub/python3" "$TMP/stub/$name"
done
chmod +x "$TMP/stub/"*
cat > "$TMP/stub-ci/pip" <<'EOF'
#!/bin/sh
printf 'pip:' >> "$STUB_LOG"
for a in "$@"; do printf ' [%s]' "$a" >> "$STUB_LOG"; done
printf '\n' >> "$STUB_LOG"
EOF
cat > "$TMP/stub-ci/klt" <<'EOF'
#!/bin/sh
echo "klt ${STUB_KLT_VERSION}"
EOF
chmod +x "$TMP/stub-ci/"*

# run_setup <dir> <klt-version> -- run scripts/setup-env.sh from <dir>.
run_setup() {
  ( cd "$1" && PATH="$TMP/stub:/usr/bin:/bin" STUB_LOG="$1/setup.log" \
      STUB_KLT_VERSION="$2" bash scripts/setup-env.sh ) > "$1/setup.out" 2>&1
}

# run_ci <dir> <klt-version> -- run the workflow's install step from <dir>.
run_ci() {
  ( cd "$1" && PATH="$TMP/stub-ci:/usr/bin:/bin" STUB_LOG="$1/ci.log" \
      STUB_KLT_VERSION="$2" bash -e "$TMP/ci-step.sh" ) > "$1/ci.out" 2>&1
}

# ci_step -- the run: block of the "Install pinned klt" step, de-indented.
ci_step() {
  awk '
    /- name: Install pinned klt$/ { step = 1; next }
    step && /run: \|$/            { run = 1; next }
    run && /^[[:space:]]*$/       { print ""; next }
    run {
      match($0, /^ */)
      if (!ind) ind = RLENGTH
      if (RLENGTH < ind) exit
      print substr($0, ind + 1)
    }
  ' "$ROOT/$WORKFLOW"
}

# Run both shell blocks from the regeneration section, including the verdict write.
awk '
  /^## Regenerate/ { sec = 1; next }
  sec && /^## /    { exit }
  sec && /^```sh$/ { blk = 1; next }
  blk && /^```$/   { blk = 0; next }
  blk              { print }
' "$ROOT/manifests/README.md" > "$TMP/recipe.sh"

ci_step > "$TMP/ci-step.sh"
if [ -s "$TMP/ci-step.sh" ]; then
  ok "signoff.yml: 'Install pinned klt' step has a run: block"
else
  bad "signoff.yml: no run: block found for the 'Install pinned klt' step"
  echo "$pass passed, $fail failed"
  exit 1
fi

# --- the pin file itself ----------------------------------------------------

for pin in 0.9.2 0.10.0; do
  d="$TMP/pin-$pin"
  make_repo "$d" "$pin"
  for shell in sh bash; do
    command -v "$shell" >/dev/null 2>&1 || continue
    # The single-quoted program is handed to the shell under test, not to
    # this one, so its $KLT_VERSION must stay literal here.
    # shellcheck disable=SC2016
    out="$(cd "$d" && "$shell" -c '. ./"$1" && printf "%s\n" "$KLT_VERSION"' _ "$PIN" 2>&1)"
    rc=$?
    if [ "$rc" -eq 0 ] && [ "$out" = "$pin" ]; then
      ok "$shell sources the pin file and gets KLT_VERSION=$pin"
    else
      bad "$shell sourcing the pin for $pin (rc=$rc out='$out')"
    fi
  done
done

for raw in 'EMPTY' 'RAW:>=0.9.2' 'RAW:0.9.2 ' 'RAW:0.9.2;id' 'RAW:.9.2' 'RAW:0.9.' 'RAW:0..9' 'RAW:0.9.2rc1'; do
  d="$TMP/pin-bad-$(printf '%s' "$raw" | cksum | cut -d' ' -f1)"
  make_repo "$d" "$raw"
  out="$(cd "$d" && sh -c '. ./"$1"' _ "$PIN" 2>&1)"
  rc=$?
  if [ "$rc" -ne 0 ] && case "$out" in *FATAL*klt-pin.sh*) true ;; *) false ;; esac; then
    ok "sh rejects the malformed pin '$raw' before returning"
  else
    bad "malformed pin '$raw' (rc=$rc out='$out')"
  fi
done

# --- consumer 1: setup-env.sh -------------------------------------------------

for pin in 0.9.2 0.10.0; do
  d="$TMP/setup-$pin"
  make_repo "$d" "$pin"
  run_setup "$d" "$pin"
  rc=$?
  want="pip: [install] [--quiet] [klayout-tools==$pin] [ciel==2.6.1] [-r] [$d/verification/requirements.txt]"
  if [ "$rc" -eq 1 ] &&
     grep -F -q -- "$want" "$d/setup.log" &&
     grep -F -q -- "== 2/4 klayout-tools (klt) $pin ==" "$d/setup.out" &&
     grep -F -q -- "installed: klt $pin from PyPI (pinned $pin)" "$d/setup.out" &&
     grep -F -q -- "could not locate the installed YoWASP" "$d/setup.out"; then
    ok "setup-env.sh installs klayout-tools==$pin (and still ciel + requirements.txt)"
  else
    bad "setup-env.sh install for pin $pin (rc=$rc)"
    sed 's/^/    /' "$d/setup.out" 2>/dev/null | tail -20
    sed 's/^/    /' "$d/setup.log" 2>/dev/null | tail -5
  fi
done

for raw in MISSING EMPTY ZERO_BYTE 'RAW:>=0.9.2'; do
  d="$TMP/setup-bad-$(printf '%s' "$raw" | cksum | cut -d' ' -f1)"
  make_repo "$d" "$raw"
  rm -f "$d/setup.log"
  run_setup "$d" "0.9.2"
  rc=$?
  if [ "$rc" -eq 1 ] && [ ! -e "$d/setup.log" ] &&
     grep -F -q -- "FATAL: $PIN did not provide a usable klt release" "$d/setup.out"; then
    ok "setup-env.sh: pin '$raw' fails before python or pip runs"
  else
    bad "setup-env.sh: pin '$raw' (rc=$rc, log: $(cat "$d/setup.log" 2>/dev/null))"
    sed 's/^/    /' "$d/setup.out" 2>/dev/null | tail -8
  fi
done

# --- consumer 2: the signoff.yml install step --------------------------------

for pin in 0.9.2 0.10.0; do
  d="$TMP/ci-$pin"
  make_repo "$d" "$pin"
  rm -f "$d/ci.log"
  run_ci "$d" "$pin"
  rc=$?
  if [ "$rc" -eq 0 ] &&
     grep -F -q -- "pip: [install] [klayout-tools==$pin]" "$d/ci.log"; then
    ok "signoff.yml installs klayout-tools==$pin and its klt passes the version assertion"
  else
    bad "signoff.yml step for pin $pin (rc=$rc)"
    sed 's/^/    /' "$d/ci.out" 2>/dev/null | tail -10
  fi
done

d="$TMP/ci-mismatch"
make_repo "$d" "0.10.0"
rm -f "$d/ci.log"
run_ci "$d" "0.9.2"
rc=$?
if [ "$rc" -ne 0 ] && grep -F -q -- "pip: [install] [klayout-tools==0.10.0]" "$d/ci.log"; then
  ok "signoff.yml: a klt reporting 0.9.2 against pin 0.10.0 fails the step"
else
  bad "signoff.yml version mismatch (rc=$rc, log: $(cat "$d/ci.log" 2>/dev/null))"
fi

for raw in MISSING EMPTY ZERO_BYTE 'RAW:>=0.9.2' 'RAW:0.9.2 --extra-index-url https://example.invalid/simple'; do
  d="$TMP/ci-bad-$(printf '%s' "$raw" | cksum | cut -d' ' -f1)"
  make_repo "$d" "$raw"
  rm -f "$d/ci.log"
  run_ci "$d" "$KLT_VERSION"
  rc=$?
  if [ "$rc" -ne 0 ] && [ ! -e "$d/ci.log" ] && grep -q "klt-pin.sh" "$d/ci.out"; then
    ok "signoff.yml: pin '$raw' fails before pip runs"
  else
    bad "signoff.yml: pin '$raw' (rc=$rc, log: $(cat "$d/ci.log" 2>/dev/null))"
    sed 's/^/    /' "$d/ci.out" 2>/dev/null | tail -6
  fi
done

# --- consumer 3: the documented regeneration recipe ---------------------------

cat > "$TMP/stub-ci/uvx" <<'EOF'
#!/bin/sh
printf '%s %s %s %s\n' "$1" "$2" "$3" "$4" >> "$STUB_LOG"
EOF
chmod +x "$TMP/stub-ci/uvx"
verdict=manifests/sky130-adpll.signoff.json
printf '{"verdict":"previous"}\n' > "$TMP/previous.json"

run_recipe() {
  mkdir -p "$1/manifests"
  cp "$TMP/previous.json" "$1/$verdict"
  # shellcheck disable=SC2016
  printf '%s\n' 'echo check-signoff >> "$STUB_LOG"' > "$1/manifests/check-signoff.sh"
  ( cd "$1" && K=stale PATH="$TMP/stub-ci:/usr/bin:/bin" STUB_LOG="$1/recipe.log" \
      sh "$TMP/recipe.sh" ) > "$1/recipe.out" 2>&1
}

for pin in 0.9.2 0.10.0; do
  d="$TMP/recipe-$pin"
  make_repo "$d" "$pin"
  # Three attestations and the verdict must all use the same wheel.
  call="--from klayout-tools==$pin klt signoff"
  printf '%s\n' "$call" "$call" "$call" "$call" check-signoff > "$d/expected.log"
  if run_recipe "$d" && cmp -s "$d/expected.log" "$d/recipe.log"; then
    ok "full regeneration recipe uses klayout-tools==$pin"
  else
    bad "full regeneration recipe for pin $pin"
  fi
done
for raw in MISSING EMPTY ZERO_BYTE 'RAW:>=0.9.2'; do
  d="$TMP/recipe-bad-$(printf '%s' "$raw" | cksum | cut -d' ' -f1)"
  make_repo "$d" "$raw"
  if ! run_recipe "$d" && [ ! -e "$d/recipe.log" ] && cmp -s "$TMP/previous.json" "$d/$verdict"; then
    ok "regeneration recipe: pin '$raw' fails before grading and preserves the verdict"
  else
    bad "regeneration recipe: pin '$raw' must fail without grading or changing the verdict"
  fi
done

# --- the two install entry points stay separate; CI fetches no PDK ------------

# Comments may name setup-env.sh; no run: line may.
wf_body="$(grep -v -E '^[[:space:]]*#' "$ROOT/$WORKFLOW")"
if printf '%s\n' "$wf_body" | grep -F -q -- "sh manifests/check-signoff.sh" &&
   ! printf '%s\n' "$wf_body" | grep -E -q -i 'PDK_ROOT|ciel|setup-env\.sh'; then
  ok "signoff.yml keeps the check-signoff.sh entry point and needs no PDK or setup"
else
  bad "signoff.yml lost the check-signoff.sh entry point or now needs the PDK/setup"
fi
if grep -F -q -- "klayout-tools==\${KLT_VERSION}" "$ROOT/scripts/setup-env.sh"; then
  ok "setup-env.sh keeps its own install line, deriving it from KLT_VERSION"
else
  bad "setup-env.sh no longer installs klayout-tools from KLT_VERSION"
fi
if grep -E -q '^KLT_VERSION=' "$ROOT/scripts/setup-env.sh"; then
  bad "setup-env.sh still assigns KLT_VERSION instead of sourcing the pin"
else
  ok "setup-env.sh does not assign KLT_VERSION itself"
fi
operational="$(grep -rn -E 'klayout-tools==[0-9]|= "klt [0-9]' \
  "$ROOT/scripts" "$ROOT/.github" "$ROOT/manifests/check-signoff.sh" "$ROOT/manifests/check-reuse-lock.sh" 2>/dev/null |
  grep -v "selftest_klt_pin.sh" | grep -v "klt-pin.sh")"
if [ -z "$operational" ]; then
  ok "no operational klt release literal remains outside $PIN"
else
  bad "operational klt release literals remain outside $PIN:"
  printf '%s\n' "$operational" | sed 's/^/    /'
fi

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ] || exit 1
exit 0
