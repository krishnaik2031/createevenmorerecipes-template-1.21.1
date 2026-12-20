---
name: efficiency
description: Find copy-pasted or boilerplate Java in this repo that a shared base class, helper, template or data file could replace, and report ranked clusters with a verdict each (extract, soft-code, leave alone). Use when the user types /efficiency or asks about duplicated, redundant or boilerplate code, or whether something used in several places should be a template.
---

The user typed `/efficiency`. Find duplicated code worth merging and report; **write nothing until the user picks clusters**. Optional argument: a path regex or system name (`ponder`, `redstone/`, `casing`) to narrow the scan.

**Default answer is "leave it alone".** Duplication is cheap; a wrong abstraction is not. Recommend a merge only when all hold:

1. **3+ copies, or 2 copies of 30+ lines**, and the copies differ only in names, ids, numbers or texture paths (what `dup_find.py` normalizes away).
2. **One obvious home**: an existing base class, a new `abstract` class or static helper in the same package, or a data/generator file. Not a new framework.
3. **Saves more than it costs**: lines removed minus the base class and the call-site glue. Under about 40 net lines, skip it.

## 1. Scan (one call)

```bash
python3 tools/dup_find.py -n 25 --min-files 2 <path-regex?> | sed 's#src/main/java/com/more_recipes/even_more_recipes/#~/#'
```

`python3 tools/dup_find.py -h` lists the options (`--exact` strict copies only, `-k`/`-l` window and length, `--show M` prints normalized lines). The output is clusters with `file:start-end` per copy. Clusters of one family overlap (same files, different slices): treat them as one candidate and merge the numbers by eye.

## 2. Judge each top cluster (read at most 2 copies per cluster, by range)

Read the first copy by range and `diff <(sed -n A,Bp x) <(sed -n C,Dp y)` against one other copy. Classify:

- **Extract** (shared base class or helper): identical logic, differing in a class name, a block-entity type, a constant. Typical homes: an abstract `...Block` superclass that takes the type through an abstract getter, a static `XUtil` method, a generic helper taking a `Supplier`/lambda.
- **Soft-code** (move to data or a generator): the copies differ only in a list of ids, textures, numbers or recipes: a registration table loop, a record/enum, a `tools/` generator, a JSON file. Prefer this for per-metal or per-tier families (casing clients, decor sets).
- **Leave alone**, always, for these (say so in the report so the user can overrule):
  - separate `BlockEntityType`s per Create subclass: the distinct type is the point (`CLAUDE.md`, Pattern for extending Create blocks). Share the *logic* through a helper, never merge the types;
  - mixin bodies (`mixin/`): no helper classes in that package, `remap = false` targets;
  - Ponder scenes written for timing, and renderers or Flywheel visuals whose copies only look alike;
  - code in `tools/`-generated files (`guide/generated-files.md`): the fix is in the generator;
  - copies that already diverge on numbers, gates or balance: merging them would silently change a rule (Thermal, Blazesteel, pre-Bronze). Flag, do not merge.

For each Extract/Soft-code candidate also check the blast radius: `python3 tools/reg_find.py <class>` or `grep -rn "extends <Class>" src/main/java | wc -l`.

## 3. Report (under 30 lines)

A ranked table, most valuable first:

| # | Cluster (family, copies × lines) | Verdict | Proposed home | Net lines saved | Risk | Check after |
| --- | --- | --- | --- | --- | --- | --- |

- Name the files by package (`revolution/*Block`), not all copies.
- **Risk**: `low` (pure refactor, compiles = correct), `medium` (behaviour must match: needs `check_boot.py` or a game test), `high` (client rendering or Sable: cannot be verified headless; say "NOT verified by eye").
- End with the total saved if all are applied and "Apply which? (numbers)". Then stop.

## 4. Applying (only after the user picks)

- One cluster family per commit-sized step, on a worktree if it touches 5+ files (CLAUDE.md worktree rule). Main agent; subagents only if 2+ independent families of 10+ files each (`sonnet`, brief names the cluster ranges and the target helper).
- After each step: `python3 tools/build_quiet.py`, then once at the end `python3 tools/check_all.py --no-warn 2>&1 | tail -40; python3 tools/check_boot.py 2>&1 | tail -15` in one call, and `python3 tools/dup_find.py -n 25 --min-files 2` again to show the clusters are gone (quote the "~N duplicated lines" header before and after).
- Registry ids, block/item names, lang keys and recipe JSON must stay byte-identical: `python3 tools/check_all.py` plus `git status` for stray generated-file changes.
- Update the guide section of every touched system and run `python3 tools/gen_guide_toc.py`.
