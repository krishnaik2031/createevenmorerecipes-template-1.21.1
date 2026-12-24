---
name: optimize
description: One-shot repo optimizer. Triages token usage, tick-time performance, missing safety checks, duplicated code and how long the checks take, skips any area that is already fine (with a one-line reason), audits the rest in depth, and reports one ranked plan. Use when the user types /optimize or asks to optimize or tidy the repo.
---

The user typed `/optimize`. This one skill replaced the separate `/token`, `/checks` and `/efficiency` audits: **triage all five areas cheaply, skip the ones that need nothing, audit the rest, report once, apply only what the user picks.** Measure before judging; never guess from file names. Write nothing before the user picks (CLAUDE.md edits change behaviour, so never trim it unasked).

Arguments (all optional):
- `token`, `perf`, `checks`, `efficiency` or `speed`: run only that area (still triaged, so it can still skip).
- `force`: skip the triage gate and audit every selected area in depth.
- anything else is a path regex or system name (`ponder`, `redstone/`) passed to the efficiency scan.

Area IDs used in the report: **T** (token), **P** (perf), **C** (checks), **E** (efficiency), **S** (check speed: how long `check_all.py` takes; **P** is the mod's own tick time). Items are numbered `T1`, `P1`, `C2`, `E3`, ...

**Default answer per area is "nothing to do".** An audit that invents work is a regression: a new check costs run time on every `check_all.py`, a perf "fix" on a cold path only adds risk, a wrong abstraction costs more than copy-paste, and a trimmed CLAUDE.md that loses a rule costs a bug. Only recommend what clears that area's bar (below).

## 1. Triage (ONE Bash call, all five areas)

```bash
cd <repo root>; [ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch -q --unshallow origin   # cloud clones are shallow: the baselines below need the history
echo '== TOKEN'; python3 tools/token_audit.py context 2>&1 | head -60; python3 tools/token_audit.py files -n 8 2>&1 | grep -E '!!|NO TOOL' | head -12; python3 tools/token_audit.py guides -n 6 2>&1 | head -20; python3 tools/token_audit.py sessions --sessions 5 -n 6 --full 2>&1 | grep -E 'Cadence|Models|Failed calls|batch_guard: |Output tokens|by kind|[Ww]hole-file|3\+ times|USD' | head -20
python3 tools/token_audit.py window 2>&1 | grep -E '^  claude|window now|verdict' | head -12; python3 tools/token_audit.py batching 2>&1 | grep -E 'Verdict|no sessions|could have been merged'
echo '== PERF'; python3 tools/check_perf.py 2>&1 | sed 's#src/main/java/com/more_recipes/even_more_recipes/#~/#' | tail -15
echo '== CHECKS'; C=$(git log -1 --no-merges --format=%h -i -E --grep='^feat\(tools\): check_|^[a-z]+\(optimize\)'); echo "last check commit: $C ($(git log --oneline $C..HEAD | wc -l) commits ago)"; echo "fixes since:"; git log $C..HEAD -i --grep='^fix' --format='%h %s' | grep -v -i 'fix(tools)' | head -12; echo "rule edits since:"; git log $C..HEAD --format='%h %s' -- guide/rules.md | head -8; echo "NOT verified notes: $(grep -rn 'NOT verified' guide --include='*.md' --exclude-dir=archive | wc -l)"; ls tools/check_*.py | wc -l
echo '== EFFICIENCY'; python3 tools/dup_find.py -n 8 --min-files 2 2>&1 | sed 's#src/main/java/com/more_recipes/even_more_recipes/#~/#' | head -45; E=$(git log -1 --no-merges --format=%h -i -E --grep='efficiency|dedup|^refactor\(optimize\)'); echo "last dedup commit: $E"; git diff --shortstat $E..HEAD -- src/main/java | tail -1
echo '== SPEED'; python3 tools/check_times.py -n 5 || python3 tools/check_times.py -n 5 --run   # reads the last full run; about 45 s when there is none
```

**Speed numbers**: `check_times.py` names what to run first when the build is missing (a fresh cloud VM); do that, never time a run without it (a run with failing generators takes minutes). On `verdict: not comparable`, or `slower` from a stored run (something may have run beside it), run it once more with `--run` and use that. Nothing else may run beside a measurement.

The baselines are commit-message searches, not "last commit touching `tools/check_*.py`": feature chats edit check files all the time, and a path baseline resets on every one of them. `token_audit.py` section names and flags may drift: if a grep above prints nothing, run that part unfiltered once before concluding "no signal". Confirm flags with `<tool> -h`, never guess.

**Cloud sessions** have no older transcripts and no memory folder: `sessions`, `window`, `batching`, `cost` and the skill-use count see only the chats of this container. Judge Token by the always-loaded context (the MEASURED first request too: what is not recorded there is mostly tool definitions, which the user shrinks by turning off unused connectors), the `!!` files and the guides, give savings in tokens only (no per-week or dollar tables), and say so; the transcript parts need a local run.

### Verdict per area

**Token needs work** if ANY of these shows (otherwise skip):
- always-loaded context (CLAUDE.md + MEMORY.md + skill descriptions) grew past ~4k tokens, or a CLAUDE.md line over 600 chars is a list a guide already holds (`guide_find.py <term>`);
- a `!!` / `NO TOOL` big file, a guide with no contents block, or a guide past ~20k tokens that is not split;
- an index line over ~200 chars, a finished plan still big in memory, or a memory line the git log contradicts (says "not built" while the merge exists);
- the `window` verdict for a model you use says "consider" (window reached by under 5% or over 25% of sessions, with over 3% of reads above the suggestion);
- the `batching` verdict is anything but "too early" / "no sessions" and the batching-baseline memory has no conclusion recorded yet (report the numbers, then record them there);
- the sessions sample shows a whole-file Read of a file over 6k tokens, the same file Read 3+ times in one session, a Bash command with big output and no quiet wrapper, or a Batchable mix repeated across 3+ sessions.

**Perf needs work** if `check_perf.py` prints at least one warning (each is unthrottled work in a `tick` / `serverTick` / `randomTick` method with no `// perf-ok`). Zero warnings: skip, say so.

**Checks need work** if ANY of these shows:
- 2+ non-tooling `fix` commits since the last check commit that look like one *pattern* (same mistake class), or one that shipped a gate/rule break;
- an edit to `guide/rules.md` or a new gate/rule line in CLAUDE.md since the last check commit with no check named for it;
- a new `NOT verified` note a script could decide.

If there are zero fix commits and zero rule edits since the last check commit, skip: say how many commits ago the last check landed.

**Efficiency needs work** if the top clusters contain at least one that clears the bar: **3+ copies, or 2 copies of 30+ lines**, differing only in names/ids/numbers/textures, with one obvious home and **over ~40 net lines saved**, and not in a "leave alone" category (section 4E). Skip if every top cluster is a mixin, Ponder scene, renderer/Flywheel visual, generated file, separate-`BlockEntityType` pair, or already diverged in numbers/gates; also skip if `git diff --shortstat` since the last dedup shows under ~300 changed Java lines (little new code to duplicate) and the top clusters are all ones the guide `architecture.md` "Shared bases and kits" already judged (its folded bullets, and its "Looked at and left" line for rejects: never re-propose a reject unless its reason no longer holds).

**Speed needs work** if ANY of these shows (otherwise skip, quoting the wall time and the baseline):
- `verdict: slower`, unless every line of it is a new check or generator that costs what it should;
- a check other than `generated` over ~8 s of CPU, or one generator over ~8 s;
- `timing:` lines (`--run` only) with plain reruns over ~3 s, or `copies` + `comparison` over ~10 s.

`no baseline` for this machine is not a reason to audit: offer `--save` in the report. Skip whatever the "Looked at and left (check speed)" line of `guide/testing.md` already judged.

### Print the triage as this table before going deeper

| Area | Verdict | Evidence (numbers from the run above) |
| --- | --- | --- |
| Token | audit / skip | one line |
| Perf | audit / skip | one line |
| Checks | audit / skip | one line |
| Efficiency | audit / skip | one line |
| Speed | audit / skip | one line |

A skipped area gets its row and **nothing else**: no deep scan, no recommendations. One sentence of reason with a number ("always-loaded context 3.4k, no `!!` files, no repeated session habits: nothing worth cutting"). If all five skip, the run ends here with that table and "Nothing to optimize."; offer `/optimize force` in one line.

## 2. Deep passes (only audited areas; batch independent reads in one message)

Do the audited areas in order **E, P, C, T** in your head, but issue their reads together. Main agent only: each subagent re-pays CLAUDE.md and the brief, and these passes are mostly measurement.

### 2T. Token audit

Per-session cost is what matters most (CLAUDE.md, MEMORY.md index, skill descriptions are paid every session and every subagent); then per-use (a tool that avoids a 20k-token Read); then one-offs. Check, with your own reading beyond the script:

1. **CLAUDE.md**: for each section, "does every session need this, or only sessions touching one system?". Candidates: lists duplicating `guide/rules.md`, per-system numbers, the token-tools line. A **procedure** only some sessions run belongs in a skill with a one-line pointer left; plain reference text belongs in a guide. Keep what prevents an expensive mistake (generated files, gates, Sable, validation commands). Give a before/after token count per cut and the replacing pointer.
2. **Memory** (`~/.claude/projects/<slug>/memory/`): index lines over ~200 chars; finished plans (all chats merged) that shrink to a few lines or move to `archive/`; memories duplicating CLAUDE.md or `git log`; stale index lines (verify with `git log --grep`). Memory files are shared by concurrent sessions: re-read right before each edit, replace small spans, re-check `MEMORY.md` afterwards.
3. **Files with no tool** (`!!`): would a helper like `lang_find.py` / `tag_find.py` pay for itself, or is the fix "read the generator" (`which_gen.py`, `guide/generated-files.md`)? Consider a deny rule for files nobody should read whole.
4. **Search traps**: dirs of thousands of tiny JSONs, `.claude/worktrees/`. Does CLAUDE.md or a guide say to scope searches / use `reg_find.py`?
5. **Noisy commands** in the sessions sample with no quiet wrapper (`build_quiet.py`, `check_all.py --fast --changed --no-warn`, `git log -n`, `git diff --stat`, `-q` on `git worktree add`). Confirm a flag exists with `<cmd> -h`.
6. **Guides**: contents blocks (`gen_guide_toc.py`), splits past ~20k tokens, finished one-off plans to `guide/archive/`.
7. **Habits** in transcripts: whole-file Reads where `java_outline.py` / `py_outline.py` + a range would do, subagents for small work, reading generated output instead of the generator, full check where `--fast --changed` was enough.
8. **Model/effort**: compare the `Models:` line with `guide/model-choice.md`; only suggest what the guide already allows.
9. **Auto-compact window** (`token_audit.py window`): per model, peak context percentiles vs the `autoCompactWindow` in settings (per-model entries in `~/.claude/settings.json` `modelSettings`, top-level key, or the ~400k auto default). Report the numbers and the script's verdict (it replays the sessions with smaller windows and prints net USD); say the trade-off (a lower window cuts cache reads, but compacting mid-feature loses exact file contents). The saving is a best case (files read again are not counted): label it. Apply only if the user picks it, by editing that model's `autoCompactWindow` (or `/autocompact <n>`); never edit settings unasked.
10. **Skills**: count real use (`grep -oh '<command-name>/[a-z-]*' ~/.claude/projects/<slug>/*.jsonl | sort | uniq -c | sort -rn`, and the `"name":"Skill"` calls). Add a skill only for a repeated sequence whose body would exceed ~500 tokens and run in several sessions; remove or shorten one with no use in ~20 transcripts (rare audits excepted) or a description over ~80 tokens.

Never suggest weakening a gate, a validation or "generated files: never hand-edit" to save tokens.

### 2P. Perf audit

Per warning, read only the flagged method (`java_outline.py <Class> -g tick`, then that range) and decide:
- **Cache**: a lookup whose answer never changes (`BuiltInRegistries.X.get(ID)`, a tag, a recipe type) moves to a `static final` / lazily-filled field, or is resolved once in `onLoad` / `lazyTick`.
- **Throttle**: a scan (`getEntities`, `betweenClosed`, `getRecipeManager`) runs every N ticks (`level.getGameTime() % N`, a cooldown field) or moves to `lazyTick`, when N ticks of delay cannot change behaviour players see (recipe start, item pickup range). Say the delay.
- **Leave** with `// perf-ok` and a reason: client-only ticks that must run every frame, code already behind an early return the regex missed, work whose result depends on the tick. A false positive goes in the report as "check blind spot" (fix the regex in `check_perf.py` instead of sprinkling `perf-ok`).

Also look once, by grep, at the hot paths `check_perf` cannot see (its docstring): renderer `renderSafe` / Flywheel `beginFrame` allocations, and `getBlockEntity` neighbour loops in tick. Recommend only with a concrete per-tick cost (calls per tick x block entities likely placed). Never change timings, recipe durations or numbers JEI/lang quote.

### 2C. Checks audit

A new check must clear all three bars, or it is not recommended:
1. **Evidence**: a bug that really shipped or got caught late (a `fix` commit, a "NOT verified" note, a memory leftover), or a CLAUDE.md / `guide/rules.md` rule a mistake could break silently. "It might be nice" is not evidence.
2. **Static**: decidable by reading files (JSON, lang, Java source, `javap`), not only by running the game. Client-only visuals are the smoke test's or a screenshot's job.
3. **Cheap and quiet**: under ~1 s on the cached `Ctx` (`ctx.java_files()`, `ctx.recipes()`, `ctx.lang()`), zero false positives on the current tree (real hits are fine: they are fixes).

Look in one batched message:
- **Escaped bugs**: `git log -i --grep='^fix' --format='%h %ad %s' --date=short -n 60`; drop fixes that already added a check, `fix(tools)`, pure balance/lang edits. For each remaining fix name the mistake as a *pattern*; two fixes of one class is strong evidence.
- **Rules with no enforcement**: read the bullets of `guide/rules.md` and name the check enforcing each (`python3 tools/check_all.py --list`, `guide/testing.md` "Safety scripts"). Known soft spots: the Sable rule outside `SableCompat`, "mixin must also load with Sable", hand-copied numbers outside `en_us.json` and `guide/systems/`.
- **Gotchas the docs name**: `grep -n -i 'gotcha\|crash\|only show\|silently\|never' guide/adding_blocks.md guide/architecture.md guide/testing.md | head -40`; each greppable "only shows in the client log" line is a candidate.
- **Leftovers**: `guide/plans/finished-updates.md`, `grep -rn 'NOT verified' guide`.
- **Log noise**: if `run/logs/latest.log` exists, `python3 tools/check_log.py 2>&1 | tail -30` (never start a client run just for this).
- **Existing checks' blind spots**: each docstring ends with "Not seen: ..."; a blind spot that a fix then hit is the best evidence. Prefer **extending** a check over a new file.

**Validate every candidate before recommending it**: write a throwaway scan in the scratchpad (not `tools/`) over the real tree and report hit count with 2-3 examples; run it on the pre-fix file (`git show <fix-sha>^:<path>`) to prove it fires on the bug it was born from; `grep -n -i '<pattern>' tools/check_*.py` to confirm nothing covers it; estimate runtime. Drop anything with no evidence, not static, unfixable false positives, or already covered.

### 2E. Efficiency audit

Read at most 2 copies per cluster, by range; `diff <(sed -n A,Bp x) <(sed -n C,Dp y)` against one other copy. Classify:
- **Extract** (shared base class or helper): identical logic differing in a class name, BE type or constant. Homes: an abstract `...Block` superclass taking the type via an abstract getter, a static helper, a generic helper taking a `Supplier`/lambda.
- **Soft-code** (data or generator): copies differ only in a list of ids, textures, numbers, recipes. Prefer for per-metal/per-tier families (casing clients, decor sets).
- **Leave alone**, always (say so in the report so the user can overrule): separate `BlockEntityType`s per Create subclass (the distinct type is the point: share logic through a helper, never merge types); mixin bodies (`mixin/`: no helper classes there, `remap = false`); Ponder scenes written for timing and renderers/Flywheel visuals that only look alike; code in `tools/`-generated files (fix the generator, `guide/generated-files.md`); copies that already diverge on numbers, gates or balance (Thermal, Blazesteel, pre-Bronze): flag, do not merge.

Blast radius for each Extract/Soft-code candidate: `python3 tools/reg_find.py <class>` or `grep -rn "extends <Class>" src/main/java | wc -l`. Clusters of one family overlap (same files, different slices): merge them into one candidate.

### 2S. Check speed audit

What decides the wait: `generated` is most of a full run and its generators already fill every core, so the full run gets shorter by about (seconds saved in generators) / (cores); a faster ordinary check mostly helps `--fast`, which every iteration uses. **Bar: ~3 s of wall time off the full run or ~2 s off `--fast`**, one candidate or several with the same fix. Below that, leave it.

1. **Find the cost, do not guess**: profile the slow ones alone, `python3 -m cProfile -s cumtime tools/check_<name>.py --no-warn 2>&1 | head -40`. A generator writes files, so profile it only on a clean `git status` and look at `git status` again afterwards (a run must leave it clean).
2. **Usual causes, best first**: the same files read, globbed or parsed again instead of through the `Ctx` caches (`ctx.load`, `ctx.json_text`, `ctx.files`, `ctx.java_files()`); a subprocess per file (`javap`, `git`) that could be one call or a cache in `build/` keyed by the jar or file; a regex compiled or a whole-tree scan repeated inside a loop; an image drawn or re-encoded again for each copy; one long script that could be two independent ones (the pool cannot split a single generator); a slow name missing from `LONGEST_FIRST`; a cost shared by all generators (imports in `genlib.py`), where 0.05 s each counts hundreds of times.
3. **Boot, client and compile** (`check_boot.py`, `check_client.py`, `build_quiet.py`) print their own seconds: compare with the table in `guide/cloud.md` when this session ran them anyway; run `check_boot.py` for its time only if the user asked for `speed`.

**Never** make a check faster by checking less: no skipped files, sampled input, raised thresholds, moving a check out of the full run, `--fast` where the full run is required, or more workers than cores. A cache needs a key that changes with everything the result depends on; if you cannot name that key, do not cache.

## 3. Report (one message)

1. The triage table (every row, skipped ones included).
2. For each **audited** area only, a ranked table, biggest value first, with IDs. Name files by package, not every copy. Mark **Rec.** yes/no (a "no" row is validated but left alone, with the reason). Include things you checked that were already fine in one line.

   **T**: `| # | Finding | Tokens saved (per session / per use / one-off, say which and the source) | Effort | Proposed change | Rec. |` A new helper names its file, CLI (style of `lang_find.py`) and what it prints.

   **P**: `| # | Class.method:line | Work per tick | Verdict (cache / throttle / leave) | Fix | Risk | Rec. |` Risk `low` for a cache, `medium` for a throttle (needs `check_boot.py`, say what a player could notice).

   **C**: `| # | Proposed check | New file or extend | Bug class + evidence | Scans | Hits now | FP risk | Runtime | Rec. |` Say which of the three bars each clears; if none are recommended, write "No new checks needed" plus what you examined (fix commits reviewed, rules mapped to their check, closest rejects) and one line on what checks cannot see on purpose (client visuals).

   **E**: `| # | Cluster (family, copies x lines) | Verdict | Proposed home | Net lines saved | Risk | Check after |` Risk: `low` (compiles = correct), `medium` (needs `check_boot.py` or a game test), `high` (client rendering or Sable: "NOT verified by eye").

   **S**: `| # | Check or generator | Seconds now (wall / CPU) | Cause (from the profile) | Fix | Saved (full run / --fast, estimate) | Risk | Rec. |` Above it one line: wall time of the full run now vs the baseline. Risk `low` (same work done once), `medium` (a cache: name its key).
3. If T was audited: one savings table with columns Recommended / All items and rows Per session, Per use (number of uses assumed), One-off, **Per week** (session x sessions/week from the `Cadence:` line + uses + one-offs). One line under it: the per-session saving as a % of always-loaded context and as cache-read tokens (context saved x turns/session) vs an average session's cache-read volume. Sum only numbers shown, mark rough ones `~`; money goes in item 4.
4. If T was audited: **tokens and dollars saved per token family.** Run `python3 tools/token_audit.py cost` once (prices come from `tools/token_prices.json`; it prints their date, the per-session and per-request averages, and the effective $ per million tokens of each family at the model mix of the sampled sessions). Then:
   - **Split every estimated saving into the three families** (the script prints the same rules): **cached input** = cache reads, **input** = fresh input plus cache writes, **output**.
     - Cut of S tokens from always-loaded context (CLAUDE.md, MEMORY.md index, skill descriptions; each subagent pays them again): input S (written to cache once) and cached input S x (requests per session - 1). Output 0.
     - Tool result or file read that gets smaller or disappears, R tokens per use: input R and cached input R x the requests that still follow it (half the session's requests on average; `token_audit.py sessions` prints the USD of the biggest calls with this already counted). Output: only the tokens of calls added or removed.
     - Requests avoided (batching, merged lookups): per request, one average request of each family from the script's "Per request (average)" line. An upper bound.
     - Auto-compact window change: cached input only, from the `window` figures.
     - One-offs (moving a finished plan, a one-time rewrite): input only, unless the text is re-read each session.
   - **Price with the script, not by hand**: one call with one `--saved` entry per column, e.g. `python3 tools/token_audit.py cost --saved rec-session:cached=2.4M,input=60k,output=0 rec-week:... all-session:... all-week:...` (`k` / `M` suffixes; rows print tokens and USD per family plus the total).
   - **Print two tables, Recommended and All items**: rows Cached input, Input, Output, **Total**; for each of 1 session and 1 week (the `Cadence:` line turns session into week, as in item 3) the columns `tokens saved | $ saved`; the Total row's dollars are the **total cost saved**. Under them: the effective rates used, the price date, and the saving as a % of an average session's cost (the script's "$X in all" per session).
   - Label it an estimate (`~` on rough token counts); say so if the script lists a model as NOT PRICED or the price date is over 90 days old (refresh `tools/token_prices.json` from the current pricing page before quoting dollars).
5. **Cross-area conflicts** in one line each, if any (e.g. an E extraction edits a guide section that a T cut also trims; a new C check adds a word to the CLAUDE.md validation line that a T cut removes).
6. End with the question in its own paragraph: "Apply which? (IDs, e.g. `T1 P1 C1 E2`; default = every Rec. yes)". Then stop.

## 4. Apply (only what the user picks)

**First, before any edit, whatever was picked:** cloud: stay on the session branch; local: a worktree (`git worktree add -q ../optimize-<topic> -b optimize-<topic>`, tell the user; CLAUDE.md: every file-changing task, memory-only edits excepted).

**Order: E, then P, then C, then S, then T.** Refactors change what perf and the new checks see; new checks add time, so speed comes after them; token numbers must be measured last because E and C edit guides and CLAUDE.md.

**E (refactor).** One cluster family per commit-sized step. Main agent; subagents only for 2+ independent families of 10+ files each (`sonnet`; the brief names the cluster ranges and the target helper). After each step `python3 tools/build_quiet.py`. Registry ids, block/item names, lang keys and recipe JSON stay byte-identical. Update the guide section of every touched system.

**P (perf).** One class per edit, behaviour unchanged (same ids, timings players see, saved NBT). A throttle that delays something visible is noted in the system's guide. After all P edits: `python3 tools/check_perf.py` shows the warning gone, `build_quiet.py`.

**C (new check).** Copy the closest sibling (`check_filter_items.py` for a Java regex scan, `check_tabs.py` for registration shape, `check_gates.py` for recipe/loot JSON): docstring with usage, `Errors:` list and `Not seen:` line; `NAME`, `PREFIXES`, `run(ctx)`; `sys.exit(cli(NAME, run))`; stdlib only; reads through `Ctx` caches; findings via `ctx.error(id, msg)` / `ctx.warn(...)` (warning while false positives are possible). Wire it: a line in `CHECKS` in `tools/check_all.py` (`LONGEST_FIRST` only if slow), a row in the `guide/testing.md` table, and a word in the CLAUDE.md "Validation & assets" line only for a cross-system rule. Deliberate exceptions go in `tools/check_allow.json`, never as a loosened pattern. Fix real hits first (in the generator if generated: `which_gen.py <path>`). Prove it fires on the pre-fix file.

**S (check speed).** One check or generator per edit; its findings must stay exactly the same. Before the edit save `python3 tools/check_<name>.py --allow-report > <scratchpad>/before.txt`, after it `diff` the same command's output (empty). Then prove it still catches its error: break one file on purpose, see the finding, undo it. For a generator: `python3 tools/check_generated.py --script <name>` passes and `git status` shows only the script.

**T (token).** New helper: `tools/`, stdlib only, usage in the module docstring, tested on a real file, added to the token-tools line in CLAUDE.md (keep it short) and the tool list in `guide/testing.md`. CLAUDE.md/guide cuts: move the full text into the guide that should hold it *before* deleting it from CLAUDE.md, leave a one-line pointer. Memory cuts: edit or delete the file and fix its index line. Settings: only the rule the user chose.

**Then, once, in one Bash call**: `python3 tools/gen_guide_toc.py; python3 tools/check_all.py --no-warn 2>&1 | tail -40; python3 tools/check_boot.py 2>&1 | tail -15` (add `python3 tools/check_all.py --checks guide` after guide edits; `check_boot.py --sable` only if a mixin changed). `git status` must show no stray generated-file changes.

**Close out.**
- E: re-run `python3 tools/dup_find.py -n 25 --min-files 2` and quote the "~N duplicated lines" header before and after. Every cluster you validated and left alone (Rec. no, or not picked for a lasting reason) gets added to the "Looked at and left" line of `guide/architecture.md` "Shared bases and kits", with the reason, so the next run skips it.
- P: warnings before/after.
- S: `python3 tools/check_times.py --run` with nothing else running: wall time and the changed checks before/after. Then `--save` the new baseline (only on a passing run, and also when a slowdown is accepted: say which), refresh the table in `guide/cloud.md` if a number there moved, and add every rejected candidate with its reason to "Looked at and left (check speed)" in `guide/testing.md`.
- C: per new check, what it flagged on the pre-fix file and how many findings the tree had.
- T: re-run `python3 tools/token_audit.py context`; report before/after tokens and the realised total next to your estimate (recommended vs all) per session, day and week, and the realised dollars for the measured items (`token_audit.py cost --saved ...` with the measured cached input / input / output). Measured numbers (file sizes, always-loaded context) are realised; per-use numbers stay assumptions until sessions have run, so label them.
- Commit per area with the `(optimize)` scope where there is no better one, so the triage baselines find the run: `refactor(optimize): ...`, `perf(optimize): ...`, `feat(tools): check_<name> - <what it catches>`, `perf(tools): ...` for S (not `(optimize)`, which would reset the Checks baseline), `chore(token): ...`). Then run `/finish` yourself (CLAUDE.md: do not wait to be asked). If the user picked nothing, change nothing and do not run `/finish`.
