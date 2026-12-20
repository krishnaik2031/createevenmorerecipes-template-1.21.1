---
name: checks
description: Decide whether this repo needs new tools/check_*.py safety scripts, from bugs that already slipped through and rules nothing enforces. Recommends concrete new checks (or extensions of existing ones) or says no more are needed. Use when the user types /checks or asks which checks to add, whether the checks are enough, or what the checks miss.
---

The user typed `/checks`. Decide whether the safety scripts in `tools/` (`check_all.py` runs them) still have a gap worth closing, and report either concrete new checks or "no new checks needed". Report first, write nothing until the user picks.

Optional argument: a topic (`recipes`, `java`, `assets`, `rules`, `history`) narrows step 2 to that source. No argument means all sources.

**Default answer is "no new checks needed".** A check costs run time on every `check_all.py`, a docstring, a `testing.md` row and false positives to maintain. Recommend one only when all three hold:

1. **Evidence**: a bug that really shipped or got caught late (a `fix` commit, a "NOT verified" note, a leftover in memory), or a rule in CLAUDE.md / `guide/rules.md` that a mistake could break silently. "It might be nice" is not evidence. Every existing check was born from a fix (`check_occlusion` from the Hot Blast Stove, `check_tabs` from the 1.0.50 JEI wipe, `check_filter_items` from the Assembly Station): that is the bar.
2. **Static**: it can be decided by reading files (JSON, lang, Java source, `javap`), not only by running the game. Things only the client shows (textures that look wrong, renderer glitches) are the smoke test's or a screenshot's job, not a check's.
3. **Cheap and quiet**: under about 1 s on the cached `Ctx` (`ctx.java_files()`, `ctx.recipes()`, `ctx.lang()`), and a trial run over the current tree gives zero false positives (real hits are fine: they are fixes to make).

## 1. Inventory what is covered

One call:

```bash
python3 tools/check_all.py --list; git log --format='%h %ad %s' --date=short -- 'tools/check_*.py' | head -15; ls tools/check_*.py | wc -l
```

The table in `guide/testing.md` ("Safety scripts") says what each check catches, and each module docstring lists its error ids (`python3 tools/py_outline.py check_<name> -n` or read the first 25 lines). Do not read every check whole.

## 2. Look for gaps (batch these reads in one message)

- **Escaped bugs.** `git log -i --grep='^fix' --format='%h %ad %s' --date=short -n 60`. Skip the ones that already added a check (`feat`/`fix` commits that also touch `tools/check_*.py`: `git log --name-only` or `git show --stat <sha>`), tooling fixes (`fix(tools)`) and pure balance or lang edits. For each remaining fix ask: what was the mistake as a *pattern* (not the one instance), and would a check have caught the whole class? Group fixes of one class: two fixes of the same class is strong evidence.
- **Rules with no enforcement.** Read the bullets of `guide/rules.md` (Blazesteel, Thermal, gated tags, pre-Bronze, no infinite metal, hand-copied numbers, Sable, generated files...) and name the check that enforces each. A rule that only prose enforces is a candidate. Known soft spots to look at first: the Sable rule (a position mixed with a global check outside `SableCompat`), the "mixin must also load with Sable" step, hand-copied numbers outside `en_us.json` and `guide/systems/`.
- **Gotchas the docs already name.** `grep -n -i 'gotcha\|crash\|only show\|silently\|never' guide/adding_blocks.md guide/architecture.md guide/testing.md | head -40`: each "this only shows in the client log" line is a check candidate if it is greppable.
- **Leftovers.** Memory `finished-updates.md` (leftovers, "visuals never checked") and `grep -rn 'NOT verified' guide | head`: gaps the earlier chats could not verify; keep only the ones a script could decide.
- **Log noise.** If `run/logs/latest.log` exists, `python3 tools/check_log.py 2>&1 | tail -30`: recurring warnings that a static check could catch earlier (skip when there is no log; do not start a client run just for this).
- **Existing checks' blind spots.** Each docstring ends with "Not seen: ..." or lists what it skips. A named blind spot that a fix commit then hit is the best evidence of all; extending that check beats a new file.

Prefer **extending an existing check** (same inputs, same error-id family) over a new `check_*.py`. A new file is for a new input or a new family of rules.

## 3. Validate each candidate before recommending it

Never recommend from the idea alone. For each survivor, write a throwaway scan in the scratchpad (not in `tools/`) over the real tree and report:

- the **hit count** now and 2-3 example hits (real bug, false positive, or intended exception). Zero hits is fine if the evidence is a real shipped bug (the check guards the future); say so.
- whether it **fires on the broken version**: `git show <fix-sha>^:<path>` into the scratchpad and run the scan on it. A check that cannot flag the bug it was born from is worthless.
- whether an existing check already catches it: `grep -n -i '<pattern or id>' tools/check_*.py`.
- an **estimated runtime** (what it reads: JSON tree, Java sources, jars via `javap`; `javap` and generator reruns are the slow ones).

Drop candidates that fail: no evidence, not static, false positives you cannot cut with a narrow pattern, or already covered.

## 4. Report

Under 25 lines for the verdict. Either:

**No new checks needed.** One sentence why, then what you examined: number of fix commits reviewed, rules mapped to their check, gotchas and leftovers read, and the closest-to-a-gap items you rejected with the reason (so the user can overrule you).

or a ranked table, most valuable first:

| # | Proposed check | New file or extend | Bug class and evidence (commit / rule / note) | What it scans | Hits now | False-positive risk | Runtime | Rec. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Rules for the table:
- Name the file (`tools/check_<name>.py`), its error ids and the one-line rule, in the style of the module docstrings.
- Say which of the three bars each item clears and how you measured the hit count.
- Mark each row **Rec.** yes or no; a "no" row is a candidate you validated but would leave alone (cost over value), with the reason.
- Add one line for what the checks still cannot see on purpose (client visuals etc.), so the user does not read "no gaps" as "no bugs".

Then ask which to build (name the recommended set as the default). End that question in its own paragraph.

## 5. Build (only what the user picks)

- **Template**: copy the closest sibling (`check_filter_items.py` for a Java regex scan, `check_tabs.py` for registration shape, `check_gates.py` for recipe/loot JSON). Same layout: docstring with usage, `Errors:` list and `Not seen:` line; `NAME`, `PREFIXES`, `run(ctx)`; `sys.exit(cli(NAME, run))`; stdlib only; reads go through `Ctx` caches. Findings through `ctx.error(id, msg)` / `ctx.warn(...)` (see `tools/_check_common.py`). Use a warning, not an error, while false positives are possible.
- **Wire it**: a line in `CHECKS` in `tools/check_all.py` (add to `LONGEST_FIRST` only if it is slow), a row in the `guide/testing.md` table, and the extra word in the CLAUDE.md "Validation & assets" line only if it enforces a cross-system rule. Deliberate exceptions go in `tools/check_allow.json`, never as a loosened pattern.
- **Prove it** (one Bash call): the check passes on the tree (fix real hits first, in the generator if the file is generated: `python3 tools/which_gen.py <path>`), fires on the pre-fix file from step 3, then `python3 tools/check_all.py --no-warn 2>&1 | tail -40; python3 tools/check_boot.py 2>&1 | tail -15` and `python3 tools/gen_guide_toc.py` if a guide changed.
- Commit as `feat(tools): check_<name> - <what it catches>`. If it needed a fix to the tree first, commit that separately as `fix(...)`.
- Finish by saying, per new check, what it flagged on the pre-fix file and how many findings the tree had.
