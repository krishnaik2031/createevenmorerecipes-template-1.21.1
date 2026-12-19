---
name: token
description: Audit this repo for ways to cut Claude token usage (trim CLAUDE.md and memory, add read/search tools for big files like en_us.json, fix expensive habits seen in past transcripts). Use when the user types /token or asks to reduce token usage or context cost.
---

The user typed `/token`. Audit the whole project for token waste and report ranked, concrete savings. Measure first, then judge; do not guess from file names. Report first, change things only after the user picks (CLAUDE.md edits change behaviour, so never trim it unasked).

Optional argument: `context`, `files`, `guides` or `sessions` limits the audit to that part. No argument means all four.

## 1. Measure

```bash
python3 tools/token_audit.py [context|files|guides|sessions|all] [-n ROWS] [--sessions K]
```

It prints estimates (bytes / 4), so it ranks well but does not bill. Four parts:

- **context**: what every session and every subagent pays before doing anything (CLAUDE.md by section, MEMORY.md index, skill descriptions, deny rules, worktrees).
- **files**: biggest tracked files and whether a tool already covers each (`!!` and `NO TOOL` mean a whole-file Read costs over 6k tokens with no helper), dirs of thousands of generated JSONs, Java files over 800 lines.
- **guides**: guide sizes, big guides with no contents block, finished `*_plan.md` files still at the top level.
- **sessions**: the last K transcripts of this project: results by tool, the costliest single calls ranked by *carry* (result tokens x later turns, because a result stays in context), whole-file Reads of big files, files Read 3+ times, Bash commands with big output. Bash `cat`/`sed` of whole files is invisible to the "Read" lists, so look at the Bash rows too.

Then go beyond the script. These need your own reading:

1. **CLAUDE.md** (`python3 tools/guide_find.py <term>` to see if a guide already holds a rule): for each section ask "does every session need this, or only the sessions touching one system?". Candidates: lists that duplicate `guide/rules.md`, the long Planning/Models text that `guide/workflow.md` already holds in full, the token-tools line, per-system numbers. Keep what prevents an expensive mistake (generated files, gates, Sable, validation commands). Propose a before/after token count per cut and what pointer replaces the text.
2. **Memory** (`~/.claude/projects/<slug>/memory/`): index lines over about 200 chars, finished plans (everything in the index marked merged) that could shrink to a few lines or move to an `archive/` folder, memories that duplicate CLAUDE.md or `git log`.
3. **Files with no tool.** For each `!!` file, decide whether a small helper like `tools/lang_find.py` (search by regex, print matches only) or `tools/lang_add.py` (edit by key) would pay for itself: large JSON that is searched or appended to (tag files such as `mineable/pickaxe.json`, `fabrication/yields.json`), and generated files better read through their generator (`tools/which_gen.py`). Check `guide/generated-files.md` first: a generated file should be changed via its script, so the fix may be "tell the session to read the script, not the output". Also consider a deny rule in `.claude/settings.local.json` (like the existing one for `en_us.json`) for files nobody should read whole.
4. **Search traps.** Directories with thousands of tiny JSONs and `.claude/worktrees/` (full repo copies) can make an unscoped Grep/Glob print hundreds of lines. Check CLAUDE.md or a guide tells sessions to scope searches or use `tools/reg_find.py`; consider an ignore or deny rule for `build/`, `.gradle/`, `run/` and the worktrees dir.
5. **Noisy commands.** Anything the sessions list shows with big output and no quiet wrapper: long build/test/check output (`build_quiet.py`, `check_all.py --fast --changed --no-warn` exist), `git log`/`git diff` without `--stat` or `-n`, `ls -R`, `find` without a depth. Propose `| tail`, `-q`, or a new wrapper in `tools/`.
6. **Guides.** Big guides need a contents block (`python3 tools/gen_guide_toc.py`) so `guide_find.py` / `guide_section.py` work; a guide past about 20k tokens should be split as CLAUDE.md describes (hub plus parts). Finished one-off plans belong in `guide/archive/` (already excluded from `guide_find.py`).
7. **Workflow habits** seen in the transcripts: whole-file Reads where `java_outline.py` + a line range would do, the same file Read many times in one session (a note in the guide or a tool would remove it), subagents spawned for small work (each re-pays CLAUDE.md and the brief), reading generated output instead of the generator, re-running the full 40 s check where `--fast --changed` was enough.
8. **Model and effort**: check `guide/model-choice.md` against what the sessions actually used; a cheaper model or lower effort for recipe/lang/Ponder passes is a saving, but only suggest it where the guide already allows it.

Skip anything the project rules forbid trimming, and never suggest weakening a gate, validation, or the "generated files: never hand-edit" rule to save tokens.

## 2. Report

Reply with a ranked table, biggest saving first:

| # | Finding | Est. tokens saved (per session, or one-off) | Effort | Proposed change |
| --- | --- | --- | --- | --- |

Rules for the table:
- Say which measurement each number comes from (script section or your own count) and mark rough numbers as rough.
- Separate **per-session** savings (CLAUDE.md, memory index, skill descriptions: paid every time) from **per-use** savings (a tool that avoids a 20k-token Read) and **one-off** cleanups.
- Include things you checked that were already fine in one line, so the user knows they were covered.
- If a cut would need a new tool, name its file, its CLI (copy the style of `lang_find.py`) and what it prints.
- Add a **Rec.** column marking each item you recommend (yes) or would leave alone (no, e.g. it changes CLAUDE.md behaviour wording, or costs more than it saves).
- Under the table give a **savings estimate**, three rows by kind, two columns: your recommended items, and all items. Format:

  | Kind | Recommended | All items |
  | --- | --- | --- |
  | Per session (paid every session) | ~Nk tokens | ~Nk tokens |
  | Per use (each avoided big Read, say how many uses you assume) | ~Nk tokens | ~Nk tokens |
  | One-off | ~Nk tokens | ~Nk tokens |
  | **Total** | ~Nk | ~Nk |

  Sum only numbers shown in the table, mark rough ones with `~`, and state the assumption for per-use rows (e.g. "one avoided Read per 5 sessions"). Per-session numbers should also be given as a percentage of the always-loaded context.
- Then ask which items to apply (name the recommended set as the default). End that question in its own paragraph.

## 3. Apply (only what the user picks)

- New helper script: put it in `tools/`, stdlib only, usage in the module docstring, print only what is needed. Test it on a real file. Add it to the token-tools line in CLAUDE.md (keep that line short) and the tool list in `guide/testing.md`.
- CLAUDE.md or guide cuts: move the full text into the guide that should hold it before deleting it from CLAUDE.md, leave a one-line pointer, then run `python3 tools/gen_guide_toc.py` and `python3 tools/check_all.py --checks guide`.
- Memory cuts: edit or delete the memory file and fix its index line.
- Settings: edit `.claude/settings.local.json` only for the rule the user chose.
- Finish by re-running `python3 tools/token_audit.py context` and reporting the before/after token numbers.
  Also report the realised total next to the estimate you gave (recommended vs all), so the user can see how close it was.
