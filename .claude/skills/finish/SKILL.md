---
name: finish
description: Close out finished work in this repo - run the full checks, update guide and memory, bump the version, commit, merge into main and delete the worktree and branch. Use when the user types /finish, and invoke it yourself as soon as a task or plan chat is built and compiles (no need to wait to be asked).
---

The work is built. Verify it, record it, commit it, merge it into `main`, clean up. Stop at the first failing step and report it with the output; never merge on red, never weaken a check to get green. Do not push (nobody asked for that).

Optional argument: `--no-merge` (commit only, e.g. a small task on `main` already) or a version number to force.

## 1. Orient (one Bash call)

```bash
git status --short | head -30; git diff --stat | tail -5; git branch --show-current; git worktree list; grep -n '^mod_version' gradle.properties; git -C "$(git worktree list --porcelain | sed -n '1s/^worktree //p')" status --short | head -5
```

The last command is the main checkout's state: if it has uncommitted changes you did not make (another session), do not merge into it; commit on the branch and tell the user.

## 2. Verify (one Bash call, never two requests)

```bash
python3 tools/check_all.py --no-warn 2>&1 | tail -40; python3 tools/check_boot.py 2>&1 | tail -15
```

- Mixins touched: also `python3 tools/check_boot.py --sable 2>&1 | tail -15` (rule in `guide/systems/sable.md`).
- Generators touched: `check_generated` is in `check_all`; a generator run must leave `git status` clean.
- Java changed and no client run this session: say "visuals/renderers not seen in game" in the report; do not claim they work.
- Fix real errors in the code or the generator (never hand-edit generated files, never loosen a gate).

## 3. Record

- **Guide:** the system's guide in `guide/systems/` (new classes, numbers, recipes, what is NOT done, e.g. "no Ponder"); `guide/generated-files.md` for any new generator output; then `python3 tools/gen_guide_toc.py`. Lang/JEI text that quotes a number must match the code (rule "Hand-copied numbers").
- **Hand-listed tags:** a new metal, alloy or gem needs the advancement item tags updated (`ore_dusts`, `crystals`, ...); a new gated form/metal pair needs its `gated/` tag file.
- **Version:** parallel branches collide on the number. Merge `main` into the branch first (step 4), then set `mod_version` in `gradle.properties` to the next patch above the larger of `main`'s and the branch's version. Say so in the commit if the planned number was taken (`chore: bump to X (Y took ...)`).
- **Memory** (`~/.claude/projects/<slug>/memory/`, shared by concurrent sessions: re-read right before each edit, replace small spans, re-check `MEMORY.md` afterwards): in the plan file mark the chat `DONE <date>, merged as vX` plus the facts the guide does not hold (verified hooks, deviations, free parts); in the `MEMORY.md` line update the status and the "next" chat. When the last chat of a plan merges: add the update to `finished-updates.md` and move the plan file to `memory/archive/`. Keep index lines under about 200 chars.

## 4. Commit and merge

1. Stage by name (never `git add -A` blindly; no `run/`, screenshots, `.claude/settings.local.json`).
2. Commit: `feat(<system>): chat N - <features, comma separated>; JEI, advancement, guide, <version>` (small work: `fix(<system>): ...`, `docs(...)`, `chore(...)`). End with the Co-Authored-By line from the system reminder.
3. On a branch or worktree: `git merge main` into it first (resolve conflicts; if anything non-trivial merged, rerun step 2), then from the main checkout: `git -C <main-checkout> merge --no-ff <branch> -m "Merge <branch> (v<version>)"`.
4. Clean up: `git worktree remove <path>` then `git branch -d <branch>`; only worktrees and branches you created (never the `kilo/worktree-pool` ones or another chat's).

## 5. Report (under 12 lines)

Version, commit and merge hashes, checks run and results, what was NOT verified (visuals, Sable run, Ponder), memory and guide files touched, and the next chat of the plan if there is one (`/chat`).
