#!/usr/bin/env bash
# Publish finished work from a cloud session: check that it may be merged, give it a version, push the session branch, open (or
# update) its PR, wait for CI, merge it.
#
#   tools/cloud_finish.sh --sync                          before the checks: full history, merge origin/main, print both versions
#   tools/cloud_finish.sh "<PR title>" <body file>        after the commit: verify, bump, push, create or update the PR, wait, merge
#
# The version: nobody bumps mod_version by hand. When it is not above main's, this script commits main's patch number + 1 just before
# the push (tools/tree_stamp.py ignores that value, so the check stamp stays good) and appends "(v<version>)" to the PR title.
# For a new minor or major version commit the higher number yourself: it is kept.
# CI takes about 2 minutes, 3-5 when tools/ changed: run this in the background (it gives up after 20 minutes).
#
# The cloud counterpart of tools/finish_merge.sh (same guards; the PR is merged on GitHub without asking the user).
# `gh pr` is refused in cloud sessions, so this uses `gh api`.
#
# Exit codes: 0 PR merged into main | 2 usage | 4 on main, or uncommitted changes | 5 main moved: run --sync,
# rerun the full check | 6 --sync hit merge conflicts (resolve them here, on the branch) | 7 push or PR failed |
# 8 no full check_all pass for this exact code (`python3 tools/precommit.py --check`) | 9 merge conflict markers | 10 the version
# could not be raised | 11 PR open but GitHub refused the merge | 12 PR open but CI failed or did not finish
set -u
cd "$(dirname "$0")/.." || exit 1
branch=$(git branch --show-current)
version_of() { git show "$1:gradle.properties" | sed -n 's/^mod_version *= *//p' | tr -d '\r'; }

# A conflict about nothing but the version number: take main's (the script gives a new one later). Fails if anything else conflicts.
resolve_version() {
  git diff --name-only --diff-filter=U | grep -qx gradle.properties || return 1
  local tmp side; tmp=$(mktemp -d)
  for side in 1 2 3; do
    git show ":$side:gradle.properties" | sed "s/^mod_version *=.*/mod_version=$(version_of origin/main)/" >"$tmp/$side" || return 1
  done
  git merge-file -p "$tmp/2" "$tmp/1" "$tmp/3" >"$tmp/out" && cat "$tmp/out" >gradle.properties && git add gradle.properties
  rm -r "$tmp"
  [ -z "$(git diff --name-only --diff-filter=U)" ] && git commit -q --no-edit && echo "only the version number was in conflict: settled, merged"
}

main_moved() {
  git fetch -q origin main || { sleep 5; git fetch -q origin main; } || { echo "could not fetch origin/main (exit 7)"; exit 7; }
  git merge-base --is-ancestor origin/main HEAD && return
  echo "SYNC (exit 5): main moved. Run tools/cloud_finish.sh --sync, rerun the FULL check, then this script."; exit 5
}

# Wait until every check run of the pushed commit has finished. Stops early on a failure, or when main moves (a new check is needed then).
wait_for_ci() {
  local sha want runs bad open name start=$SECONDS
  sha=$(git rev-parse HEAD); want="build"
  git diff --name-only origin/main HEAD -- tools/ | grep -q . && want="build generated-and-boot"
  echo "waiting for CI ($want) ..."
  while [ $((SECONDS - start)) -lt 1200 ]; do
    sleep 15
    main_moved
    runs=$(gh api "repos/$repo/commits/$sha/check-runs?per_page=100" --jq '.check_runs[] | [.name, .status, .conclusion // "-", .html_url] | @tsv') || continue
    bad=$(awk -F'\t' '$2 == "completed" && $3 !~ /^(success|skipped|neutral)$/' <<<"$runs")
    [ -n "$bad" ] && { echo "CI FAILED (exit 12); the PR is open, not merged:"; echo "$bad"; exit 12; }
    open=$(awk -F'\t' 'NF && $2 != "completed"' <<<"$runs")
    for name in $want; do cut -f1 <<<"$runs" | grep -qx "$name" || open="$name has not started"; done
    [ -z "$open" ] && { echo "CI passed in $((SECONDS - start))s"; return; }
  done
  echo "CI NOT FINISHED after 20 min (exit 12); the PR is open, run this script again later:"; echo "$open"; exit 12
}

# How long nobody looked at the mod in game: the "Last tested: v<version>" line of guide/playtested.md (/playtest).
playtest_reminder() {
  local now last; now=$(version_of HEAD)
  last=$(sed -n 's/^Last tested: v\([0-9.]*\).*/\1/p' guide/playtested.md 2>/dev/null | head -1)
  if [ -z "$last" ]; then echo "PLAYTEST: none recorded yet (/playtest)"
  elif [ "${last%.*}" = "${now%.*}" ]; then echo "PLAYTEST: $((${now##*.} - ${last##*.})) version(s) since the last one, v$last (/playtest)"
  else echo "PLAYTEST: last one was v$last, now v$now (/playtest)"; fi
}

if [ -z "$branch" ] || [ "$branch" = main ]; then echo "on '${branch:-detached HEAD}': switch to the session branch first"; exit 4; fi
[ -n "$(git status --porcelain)" ] && { echo "uncommitted changes: commit them first"; git status --short | head -10; exit 4; }

if [ "${1:-}" = "--sync" ]; then
  # A cloud clone holds only the last commits: without the rest, merging an older branch fails with "unrelated histories".
  [ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch -q --unshallow origin
  git fetch -q origin main || exit 7
  echo "mod_version: branch $(version_of HEAD), main $(version_of origin/main)"
  git config merge.cemr-json.driver "python3 tools/merge_json.py %O %A %B"
  git merge --no-edit origin/main || resolve_version || { echo "CONFLICTS (exit 6): resolve them on this branch, never on main; ask the user only if you have no idea how"; exit 6; }
  exit 0
fi

title=${1:-}; body=${2:-}
[ -n "$title" ] && [ -f "$body" ] || { echo "usage: cloud_finish.sh --sync | cloud_finish.sh \"<PR title>\" <body file>"; exit 2; }
main_moved
python3 tools/tree_stamp.py verify HEAD || { echo "STALE CHECK (exit 8)"; exit 8; }
if markers=$(git grep -nIE '^(<{7}|>{7}|\|{7})( |$)' HEAD --); then
  echo "CONFLICT MARKERS committed (exit 9):"; echo "$markers" | head -10; exit 9
fi
above_main() {
  local mine theirs; mine=$(version_of HEAD); theirs=$(version_of origin/main)
  [ "$mine" != "$theirs" ] && [ "$(printf '%s\n%s\n' "$mine" "$theirs" | sort -V | tail -1)" = "$mine" ]
}
if ! above_main; then
  theirs=$(version_of origin/main); next="${theirs%.*}.$((${theirs##*.} + 1))"
  sed -i "s/^mod_version *=.*/mod_version=$next/" gradle.properties
  # The attribution lines of the work's own commit go on the bump too.
  git commit -q -m "chore: version $next" -m "$(git log -1 --no-merges --format='%(trailers:only,unfold)')" -- gradle.properties
  above_main || { echo "VERSION (exit 10): could not raise mod_version above main's $theirs"; exit 10; }
fi
mine=$(version_of HEAD)
title="$(sed -E 's/ *\(v[0-9.]+\)$//' <<<"$title") (v$mine)"

pushed=0
for wait in 0 2 4 8 16; do
  sleep "$wait"
  git push -q -u origin "$branch" && { pushed=1; break; }
done
[ "$pushed" -eq 1 ] || { echo "PUSH FAILED (exit 7): report it, never force-push"; exit 7; }

repo=$(git remote get-url origin | sed -E 's#^.*github\.com[:/]##; s#\.git$##')
number=$(gh api -X GET "repos/$repo/pulls" -f state=open -f base=main -f head="${repo%%/*}:$branch" --jq '.[0].number // empty') \
  || { echo "PR LOOKUP FAILED (exit 7); the branch is pushed"; exit 7; }
if [ -n "$number" ]; then
  url=$(gh api -X PATCH "repos/$repo/pulls/$number" -f title="$title" -F body=@"$body" --jq .html_url)
else
  url=$(gh api -X POST "repos/$repo/pulls" -f title="$title" -f head="$branch" -f base=main -F body=@"$body" --jq .html_url)
fi || { echo "PR FAILED (exit 7); the branch is pushed"; exit 7; }
echo "PR: $url (v$mine, $(git rev-parse --short HEAD))"

number=${url##*/}
wait_for_ci
# GitHub needs a moment to work out whether a new PR can be merged. `sha` refuses a branch that changed since the checks.
for wait in 2 4 8 16; do
  sleep "$wait"
  main_moved
  if answer=$(gh api -X PUT "repos/$repo/pulls/$number/merge" -f merge_method=merge -f sha="$(git rev-parse HEAD)" 2>&1); then
    echo "MERGED into main as v$mine"; playtest_reminder; exit 0
  fi
done
echo "MERGE FAILED (exit 11): the PR is open. GitHub said:"; echo "$answer" | head -10; exit 11
