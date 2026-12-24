---
name: finish
description: Close out finished work in this repo - sync with main, bump the version, run the full checks and the jar build, update the guide, commit, then push the branch, open a PR and merge it (cloud) or merge into main and delete the worktree (local). Use when the user types /finish, and invoke it yourself as soon as a task or plan chat is built and compiles (no need to wait to be asked).
---

The work is built. Bump the version, verify it, build the jar, record it, commit it, publish it. Stop at the first failing step and report it with the output; never publish on red, never weaken a check to get green.

Steps 1-4 are the same everywhere; step 5 depends on where you run:

- **Cloud** (`CLAUDE_CODE_REMOTE=true`, the normal case, `guide/cloud.md`): everything on the session branch, then step **5A**: `tools/cloud_finish.sh` pushes it, opens a pull request to `main` and merges it, without asking the user. Never push `main` directly, never run `tools/finish_merge.sh`.
- **Local:** the work is in a worktree; step **5B**: `tools/finish_merge.sh` merges it into `main`, pushes and cleans up.

Optional argument: a version number to force, or (local) `--no-merge` (commit and push the branch only) or `--no-push`.

## 1. Orient (one Bash call)

```bash
python3 tools/precommit.py
```

Local only: the last section (`main checkout`) is the main checkout's state: if it has uncommitted changes you did not make (another session), do not merge into it; commit on the branch and tell the user.

## 2. Sync and bump the version

- **Cloud:** commit what you have, then `tools/cloud_finish.sh --sync` (fetches the full history, merges `origin/main`, prints both versions). **Local:** `git merge main` in the worktree. Resolve conflicts yourself, here on the branch (ask the user only if you have no idea how); regenerate generated files instead of hand-merging them (`en_us.json`: take main's, then rerun the system's lang generators). If anything non-trivial merged, the checks in step 3 must run again.
- **Every `/finish` bumps `mod_version`** in `gradle.properties`, unless a version number was passed as the argument. Set it to the next patch above the larger of `main`'s and the branch's version. Parallel branches and open PRs collide on the number, so take it after the merge. If the planned number was taken, say so in the commit (`chore: bump to X (Y took ...)`).
- The bump is committed with the work in step 5, so the jar name matches the merged version.

## 3. Verify and build (one Bash call, never two requests)

Write step 4's guide, tag and plan edits first: the pass is stamped for the exact tree, so any later edit means a second full run.

```bash
python3 tools/token_audit.py record; python3 tools/build_quiet.py build; python3 tools/precommit.py --check --boot; ls -l build/libs/createevenmorerecipes-*.jar
```

- `token_audit.py record` saves this machine's chat numbers (no text) to `tools/token_history.jsonl`: commit it with the work. Don't run it again after the check (it changes the stamped tree); the next `/finish` updates the line.
- `build_quiet.py build` runs `./gradlew build` (the hook denies it raw), which compiles and writes `build/libs/createevenmorerecipes-<mod_version>.jar` (what CI runs). The jar listed by `ls` must carry the version from step 2; if it is missing or stale, the build failed: stop and report. Build first: in a fresh worktree `check_mixins` finds no Minecraft classes until `build/moddev` exists.
- Mixins touched: also `python3 tools/check_boot.py --sable 2>&1 | tail -15` (rule in `guide/systems/sable.md`).
- Generators touched: `check_generated` is in `check_all`; a generator run must leave `git status` clean.
- Assets, models, renderers, client code or client mixins touched: also `python3 tools/check_client.py` (cloud; after the call above, not beside it) and look at the findings that name your blocks. It loads the client but no world, so still say "visuals/renderers not seen in game" in the report; do not claim they work.
- Fix real errors in the code or the generator (never hand-edit generated files, never loosen a gate). Then rerun the whole step.

## 4. Record

- **Guide:** the system's guide in `guide/systems/` (new classes, numbers, recipes, what is NOT done, e.g. "no Ponder"); `guide/generated-files.md` for any new generator output; then `python3 tools/gen_guide_toc.py`. Lang/JEI text that quotes a number must match the code (rule "Hand-copied numbers").
- **Hand-listed tags:** a new metal, alloy or gem needs the advancement item tags updated (`ore_dusts`, `crystals`, ...); a new gated form/metal pair needs its `gated/` tag file.
- **Plan** (`guide/plans/`, committed with the work, never in Claude's memory folder, which cloud sessions do not have): find the chat's line with `python3 tools/plan_section.py <plan> <N>`, Read only that range and mark it `DONE <date>, vX` **on the numbered line itself** (that is what `plan_section.py` reads), plus the facts the guide does not hold (verified hooks, deviations, free parts). When the last chat of a plan is done: add the update to `guide/plans/finished-updates.md` and `git mv` the plan to `guide/plans/archive/`. The repo is public: no personal details or local paths.

## 5. Commit and publish

1. Stage by name (never `git add -A` blindly; no `run/`, `build/`, screenshots, `.claude/settings.local.json`). `gradle.properties` is staged with the bump.
2. Commit: `feat(<system>): chat N - <features, comma separated>; JEI, advancement, guide, <version>` (small work: `fix(<system>): ...`, `docs(...)`, `chore(...)`). End with the Co-Authored-By line from the system reminder.

### 5A. Cloud: push, open the PR and merge it

The stamp of step 3 is for exact code, so commit everything (guide and plan too) and make sure the full check ran on that code. Write the PR text to a file in the scratchpad (what changed, checks with results, what was NOT verified, then the attribution lines from the system reminder), and run:

```bash
tools/cloud_finish.sh "<system>: <features> (v<version>)" <body file>
```

It refuses dirty or unchecked code, pushes the branch, creates the PR or updates the one that is open, and merges it into `main`. Exit codes: `0` merged; `4` uncommitted changes or on `main`; `5` `main` moved: `tools/cloud_finish.sh --sync`, version, full check, commit, again; `8` no full `check_all` pass for this exact code: run `python3 tools/precommit.py --check`, fix, again; `9` conflict markers; `10` version not above `main`'s; `7` push or PR failed: report it, never force-push; `11` GitHub refused the merge: fix the cause it prints (a conflict: `--sync` and resolve it) and run the script again.

Do not ask the user before merging. Say in the report that the PR was merged.

### 5B. Local: merge, push and clean up

**The main checkout is shared by every concurrent chat: never leave it half-merged.** Conflicts, version bumps, `en_us.json` regeneration and every re-check happen in the branch's worktree; `main` only ever receives a conflict-free `--no-ff` merge made by `tools/finish_merge.sh`. Never run `git merge <branch>` in the main checkout by hand, never resolve conflicts or run checks, `check_boot` or `gradlew` there, and never use `git worktree remove --force` or `branch -D` to get past a failed merge.

1. **Merge, push and clean up with one script**, run from the branch's worktree (it does the merge, the push and the cleanup, and never leaves `main` mid-merge; your shell cwd disappears with the worktree, so `cd` into the main checkout afterwards):

   ```bash
   tools/finish_merge.sh <branch> "Merge <branch> (v<version>)"        # add --no-push to skip the push
   ```

   It takes the lock `.git/finish.lock` (other finishers queue; stale after 20 min), refuses if the main checkout is dirty, mid-merge or off `main` (not yours: leave it alone, tell the user), checks that `main` is an ancestor of the branch, runs `git merge --no-ff` in `main`, pushes `main` (one `pull --rebase=merges` retry; never force), then copies the jar into the main checkout's `build/libs/` and removes the worktree and branch (no `--force`; a dirty worktree is kept and reported). Exit codes:
   - `0` merged (and pushed).
   - `5` **main moved while you were verifying** (the usual case with parallel chats): in the worktree run `git merge main`, redo the version bump if the number was taken (`chore: bump to X (Y took ...)`), regenerate generated files instead of hand-merging them (`en_us.json`: take main's, then rerun the system's lang generators), rerun the FULL check on the merged code (`python3 tools/precommit.py --check`, plus `build_quiet.py build`, so the kept jar matches; add `--boot` when the merge brought Java, mixin or registry changes) and read its last `CHECK_ALL:` line, commit, then rerun the script. Do not hold the lock while re-checking: the script only locks for the merge itself.
   - `8` **no full `check_all` pass recorded for this exact code** (`tools/tree_stamp.py`: the stamp is written only by a full pass and goes stale on any later edit or merge): run `python3 tools/precommit.py --check`, fix what fails, rerun it in full, then the script. Only if the merge of `main` brought nothing but the version and lang files may you set `FINISH_ALLOW_STALE_CHECK=1` for one run, and say so in the report.
   - `3` lock busy for 10 min, `4` main checkout not clean/mid-merge, `6` merge failed and was aborted, `7` merge done locally but the push failed (report it): stop and tell the user; do not work around it in the main checkout.
   - `9` **the branch holds committed merge conflict markers**: fix the listed lines in the worktree, commit, rerun the full check, then the script.
2. With `--no-merge` instead push the branch: `git push -u fork <branch>`.

## 6. Report (under 12 lines)

Version, jar file name, commit hash and the PR link (local: merge hash and push result), checks and build run and results, what was NOT verified (visuals, Sable run, Ponder), plan and guide files touched, and the next chat of the plan if there is one (`/chat`) with the model + effort the plan file suggests for it.
