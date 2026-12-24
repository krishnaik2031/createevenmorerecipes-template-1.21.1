#!/usr/bin/env bash
# The whole end of a cloud /finish in one call: sync with main, jar build, FULL check_all, boot test, publish. When another session
# merges first, it syncs, checks everything again and publishes again by itself (at most 3 rounds). It skips no check: every round
# runs all of them on the exact code that is published.
#
#   tools/finish_all.sh [--sable] "<PR title>" <body file>        after everything is committed
#
# --sable runs the boot test a second time with Sable installed (mixins touched). Run it in the background with a timeout of 2 hours
# (7200000): a round takes the checks plus CI. It prints little on success; the output of a failing step is printed, the full logs are in build/finish/.
#
# Exit codes: those of tools/cloud_finish.sh, plus 1 build or checks failed | 3 not a cloud session | 5 main moved in all 3 rounds
set -u
cd "$(dirname "$0")/.." || exit 1
usage() { echo "usage: finish_all.sh [--sable] \"<PR title>\" <body file>"; exit 2; }
sable=; [ "${1:-}" = "--sable" ] && { sable=--sable; shift; }
[ $# -eq 2 ] && [ -n "$1" ] && [ -f "$2" ] || usage
[ "${CLAUDE_CODE_REMOTE:-}" = true ] || { echo "cloud sessions only; local: tools/finish_merge.sh (exit 3)"; exit 3; }
branch=$(git branch --show-current)
if [ -z "$branch" ] || [ "$branch" = main ]; then echo "on '${branch:-detached HEAD}': switch to the session branch first (exit 4)"; exit 4; fi
[ -n "$(git status --porcelain)" ] && { echo "uncommitted changes (exit 4): commit them first"; git status --short | head -10; exit 4; }
logs=build/finish; mkdir -p "$logs"

for round in 1 2 3; do
  echo "== round $round =="
  before=$(git rev-parse HEAD)
  tools/cloud_finish.sh --sync >"$logs/sync.log" 2>&1; code=$?
  [ $code -eq 0 ] || { tail -30 "$logs/sync.log"; exit $code; }
  if [ "$(git rev-parse HEAD)" != "$before" ]; then
    echo "merged main:"; git log --first-parent --format='  %h %s' "$before..origin/main" | head -8
  fi

  python3 tools/build_quiet.py build >"$logs/build.log" 2>&1 || { echo "BUILD FAILED (exit 1)"; tail -40 "$logs/build.log"; exit 1; }
  version=$(sed -n 's/^mod_version *= *//p' gradle.properties | tr -d '\r')
  [ -f "build/libs/createevenmorerecipes-$version.jar" ] || { echo "NO JAR for $version in build/libs (exit 1)"; exit 1; }
  python3 tools/precommit.py --check --boot >"$logs/checks.log" 2>&1 || { echo "CHECKS FAILED (exit 1)"; cat "$logs/checks.log"; exit 1; }
  echo "build OK (createevenmorerecipes-$version.jar)"; tail -2 "$logs/checks.log"
  if [ -n "$sable" ]; then
    python3 tools/check_boot.py --sable >"$logs/sable.log" 2>&1 || { echo "SABLE BOOT FAILED (exit 1)"; tail -40 "$logs/sable.log"; exit 1; }
    echo "CHECK_BOOT --sable: PASS"
  fi

  tools/cloud_finish.sh "$1" "$2" >"$logs/publish.log" 2>&1; code=$?
  [ $code -eq 5 ] && { echo "main moved: next round"; continue; }
  cat "$logs/publish.log"; exit $code
done
echo "main moved in all 3 rounds (exit 5): the work is committed, run this script again"; exit 5
