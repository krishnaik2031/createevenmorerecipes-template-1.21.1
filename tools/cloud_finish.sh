#!/usr/bin/env bash
# Publish finished work from a cloud session: check that it may be merged, push the session branch, open (or update) its PR, merge it.
#
#   tools/cloud_finish.sh --sync                          before the checks: full history, merge origin/main, print both versions
#   tools/cloud_finish.sh "<PR title>" <body file>        after the commit: verify, push, create or update the PR, merge it into main
#
# The cloud counterpart of tools/finish_merge.sh (same guards; the PR is merged on GitHub without asking the user).
# `gh pr` is refused in cloud sessions, so this uses `gh api`.
#
# Exit codes: 0 PR merged into main | 2 usage | 4 on main, or uncommitted changes | 5 main moved: run --sync, bump the version if it
# was taken, rerun the full check | 6 --sync hit merge conflicts (resolve them here, on the branch) | 7 push or PR failed |
# 8 no full check_all pass for this exact code (`python3 tools/precommit.py --check`) | 9 merge conflict markers | 10 mod_version is
# not above main's | 11 PR open but GitHub refused the merge
set -u
cd "$(dirname "$0")/.." || exit 1
branch=$(git branch --show-current)
version_of() { git show "$1:gradle.properties" | sed -n 's/^mod_version *= *//p' | tr -d '\r'; }

if [ -z "$branch" ] || [ "$branch" = main ]; then echo "on '${branch:-detached HEAD}': switch to the session branch first"; exit 4; fi
[ -n "$(git status --porcelain)" ] && { echo "uncommitted changes: commit them first"; git status --short | head -10; exit 4; }

if [ "${1:-}" = "--sync" ]; then
  # A cloud clone holds only the last commits: without the rest, merging an older branch fails with "unrelated histories".
  [ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch -q --unshallow origin
  git fetch -q origin main || exit 7
  echo "mod_version: branch $(version_of HEAD), main $(version_of origin/main)"
  git merge --no-edit origin/main || { echo "CONFLICTS (exit 6): resolve them on this branch, never on main; ask the user only if you have no idea how"; exit 6; }
  exit 0
fi

title=${1:-}; body=${2:-}
[ -n "$title" ] && [ -f "$body" ] || { echo "usage: cloud_finish.sh --sync | cloud_finish.sh \"<PR title>\" <body file>"; exit 2; }
git fetch -q origin main || { echo "could not fetch origin/main"; exit 7; }
git merge-base --is-ancestor origin/main HEAD || {
  echo "SYNC (exit 5): main moved. Run tools/cloud_finish.sh --sync, bump the version if it was taken, rerun the FULL check."; exit 5; }
python3 tools/tree_stamp.py verify HEAD || { echo "STALE CHECK (exit 8)"; exit 8; }
if markers=$(git grep -nIE '^(<{7}|>{7}|\|{7})( |$)' HEAD --); then
  echo "CONFLICT MARKERS committed (exit 9):"; echo "$markers" | head -10; exit 9
fi
mine=$(version_of HEAD); theirs=$(version_of origin/main)
if [ "$mine" = "$theirs" ] || [ "$(printf '%s\n%s\n' "$mine" "$theirs" | sort -V | tail -1)" != "$mine" ]; then
  echo "VERSION (exit 10): mod_version $mine is not above main's $theirs"; exit 10
fi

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
# GitHub needs a moment to work out whether a new PR can be merged. `sha` refuses a branch that changed since the checks.
for wait in 2 4 8 16; do
  sleep "$wait"
  git fetch -q origin main || { echo "could not fetch origin/main; the PR is open"; exit 7; }
  git merge-base --is-ancestor origin/main HEAD || {
    echo "SYNC (exit 5): main moved. Run tools/cloud_finish.sh --sync, bump the version if it was taken, rerun the FULL check."; exit 5; }
  if answer=$(gh api -X PUT "repos/$repo/pulls/$number/merge" -f merge_method=merge -f sha="$(git rev-parse HEAD)" 2>&1); then
    echo "MERGED into main"; exit 0
  fi
done
echo "MERGE FAILED (exit 11): the PR is open. GitHub said:"; echo "$answer" | head -10; exit 11
