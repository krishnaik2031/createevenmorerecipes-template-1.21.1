---
name: finish
description: Close out finished work in this repo - sync with main, bump the version, run the full checks and the jar build, update guide and memory, commit, merge into main, push main and delete the worktree and branch. Use when the user types /finish, and invoke it yourself as soon as a task or plan chat is built and compiles (no need to wait to be asked).
---

The work is built. Bump the version, verify it, build the jar, record it, commit it, merge it into `main`, clean up. Stop at the first failing step and report it with the output; never merge on red, never weaken a check to get green. Once committed (and merged), push `main` to its remote.

All work is done in a worktree (CLAUDE.md), so the normal path is: commit on the branch, merge into `main`, push `main`, remove the worktree and branch. Optional argument: `--no-merge` (commit and push the branch only, leave `main` alone) or a version number to force. `--no-push` skips the push.

## 1. Orient (one Bash call)

```bash
git status --short | head -30; git diff --stat | tail -5; git branch --show-current; git worktree list; grep -n '^mod_version' gradle.properties; git -C "$(git worktree list --porcelain | sed -n '1s/^worktree //p')" status --short | head -5
```

The last command is the main checkout's state: if it has uncommitted changes you did not make (another session), do not merge into it; commit on the branch and tell the user.

## 2. Sync and bump the version

- On a branch or worktree: `git merge main` into it first (resolve conflicts; if anything non-trivial merged, the checks in step 3 must run again).
- **Every `/finish` bumps `mod_version`** in `gradle.properties`, unless a version number was passed as the argument. Set it to the next patch above the larger of `main`'s and the branch's version. Parallel branches collide on the number, so take the number after the merge. If the planned number was taken, say so in the commit (`chore: bump to X (Y took ...)`).
- The bump is committed with the work in step 5, so the jar name matches the merged version.

## 3. Verify and build (one Bash call, never two requests)

```bash
python3 tools/check_all.py --no-warn 2>&1 | tail -40; python3 tools/check_boot.py 2>&1 | tail -15; ./gradlew build 2>&1 | tail -15; ls -l build/libs/createevenmorerecipes-*.jar
```

- `./gradlew build` compiles and writes `build/libs/createevenmorerecipes-<mod_version>.jar` (what CI runs). The jar listed by `ls` must carry the version from step 2; if it is missing or stale, the build failed: stop and report.
- Mixins touched: also `python3 tools/check_boot.py --sable 2>&1 | tail -15` (rule in `guide/systems/sable.md`).
- Generators touched: `check_generated` is in `check_all`; a generator run must leave `git status` clean.
- Java changed and no client run this session: say "visuals/renderers not seen in game" in the report; do not claim they work.
- Fix real errors in the code or the generator (never hand-edit generated files, never loosen a gate). Then rerun the whole step.

## 4. Record

- **Guide:** the system's guide in `guide/systems/` (new classes, numbers, recipes, what is NOT done, e.g. "no Ponder"); `guide/generated-files.md` for any new generator output; then `python3 tools/gen_guide_toc.py`. Lang/JEI text that quotes a number must match the code (rule "Hand-copied numbers").
- **Hand-listed tags:** a new metal, alloy or gem needs the advancement item tags updated (`ore_dusts`, `crystals`, ...); a new gated form/metal pair needs its `gated/` tag file.
- **Memory** (`~/.claude/projects/<slug>/memory/`, shared by concurrent sessions: re-read right before each edit, replace small spans, re-check `MEMORY.md` afterwards): in the plan file mark the chat `DONE <date>, merged as vX` plus the facts the guide does not hold (verified hooks, deviations, free parts); in the `MEMORY.md` line update the status and the "next" chat. When the last chat of a plan merges: add the update to `finished-updates.md` and move the plan file to `memory/archive/`. Keep index lines under about 200 chars.

## 5. Commit and merge

1. Stage by name (never `git add -A` blindly; no `run/`, `build/`, screenshots, `.claude/settings.local.json`). `gradle.properties` is staged with the bump.
2. Commit: `feat(<system>): chat N - <features, comma separated>; JEI, advancement, guide, <version>` (small work: `fix(<system>): ...`, `docs(...)`, `chore(...)`). End with the Co-Authored-By line from the system reminder.
3. On a branch or worktree: from the main checkout, `git -C <main-checkout> merge --no-ff <branch> -m "Merge <branch> (v<version>)"`.
4. Clean up: `git worktree remove <path>` then `git branch -d <branch>`; only worktrees and branches you created (never the `kilo/worktree-pool` ones or another chat's).
5. Push: `git -C <main-checkout> push fork main` (with `--no-merge`, push the branch instead: `git push -u fork <branch>`). If the push is rejected, `git pull --rebase` and retry once; never force-push. Report a failed push instead of hiding it.

## 6. Report (under 12 lines)

Version, jar file name, commit and merge hashes, push result, checks and build run and results, what was NOT verified (visuals, Sable run, Ponder), memory and guide files touched, and the next chat of the plan if there is one (`/chat`) with the model + effort the plan memory suggests for it.
