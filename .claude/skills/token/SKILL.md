---
name: token
description: Audit this repo for ways to cut Claude token usage (trim CLAUDE.md and memory, add read/search tools for big files like en_us.json, fix expensive habits seen in past transcripts). Use when the user types /token or asks to reduce token usage or context cost.
---

The user typed `/token`. Audit the whole project for token waste and report ranked, concrete savings. Measure first, then judge; do not guess from file names. Report first, change things only after the user picks (CLAUDE.md edits change behaviour, so never trim it unasked).

Optional argument: `context`, `files`, `guides` or `sessions` limits the audit to that part. No argument means all four.

## 1. Measure

```bash
python3 tools/token_audit.py [context|files|guides|sessions|batching|all] [-n ROWS] [--sessions K]
# batching only: before/after the reminder, verdict vs baseline, weak spots: add [--since ISO_UTC] [--before K]
```

It prints estimates (bytes / 4), so it ranks well but does not bill. Four parts:

- **context**: what every session and every subagent pays before doing anything (CLAUDE.md by section, MEMORY.md index, skill descriptions, deny rules, worktrees).
- **files**: biggest tracked files and whether a tool already covers each (`!!` and `NO TOOL` mean a whole-file Read costs over 6k tokens with no helper), dirs of thousands of generated JSONs, Java files over 800 lines.
- **guides**: guide sizes, big guides with no contents block, finished `*_plan.md` files still at the top level.
- **sessions**: a `Cadence:` line (sessions per calendar day / active day / week over all transcripts: the multipliers for the savings estimate), then the last K transcripts of this project: turns per session, model mix and cache-read tokens (every turn re-reads the whole context, so this is the real volume), results by tool, the costliest single calls ranked by *carry* (result tokens x later turns, because a result stays in context), whole-file Reads of big files, files Read 3+ times, Bash commands with big output. Bash `cat`/`sed` of whole files is invisible to the "Read" lists, so look at the Bash rows too. The **Batchable candidates** block lists runs of consecutive requests whose calls did not need each other's results (session, first turn, calls, cache-read tokens the extra requests re-read) and the most common mixes: it is an upper bound (the model often picked the next call after seeing a result), so read the mixes for repeated habits (e.g. `check_all` then `check_boot` in two requests) and propose a CLAUDE.md line or a combined tool for the recurring ones.

Then go beyond the script. These need your own reading:

1. **CLAUDE.md** (`python3 tools/guide_find.py <term>` to see if a guide already holds a rule): for each section ask "does every session need this, or only the sessions touching one system?". Candidates: lists that duplicate `guide/rules.md`, the token-tools line, per-system numbers. A section that is a **procedure** only some sessions run (finish and merge, planning, starting a plan chat) belongs in a skill (`.claude/skills/<name>/SKILL.md`, loaded on use) with a one-line pointer left in CLAUDE.md; plain reference text belongs in a guide. Keep what prevents an expensive mistake (generated files, gates, Sable, validation commands). Propose a before/after token count per cut and what pointer replaces the text.
2. **Memory** (`~/.claude/projects/<slug>/memory/`): index lines over about 200 chars, finished plans (everything in the index marked merged) that could shrink to a few lines or move to an `archive/` folder, memories that duplicate CLAUDE.md or `git log`. Also check the index is not stale: a line saying "not built" or "uncommitted" while `git log --grep` shows the merge misleads every later planning session, and the status paragraphs of finished chats usually duplicate the system's guide (verify with `grep`, then keep only what is not there: remaining chats, free parts, open leftovers). Memory files are shared by concurrent sessions: re-read right before each edit, replace small spans instead of rewriting a file, and check `MEMORY.md` again afterwards (a stale copy can be written back over it).
3. **Files with no tool.** For each `!!` file, decide whether a small helper like `tools/lang_find.py` (search by regex, print matches only) or `tools/lang_add.py` (edit by key) would pay for itself: large JSON that is searched or appended to (tag files such as `mineable/pickaxe.json`, `fabrication/yields.json`), and generated files better read through their generator (`tools/which_gen.py`). Check `guide/generated-files.md` first: a generated file should be changed via its script, so the fix may be "tell the session to read the script, not the output". Also consider a deny rule in `.claude/settings.local.json` (like the existing one for `en_us.json`) for files nobody should read whole.
4. **Search traps.** Directories with thousands of tiny JSONs and `.claude/worktrees/` (full repo copies) can make an unscoped Grep/Glob print hundreds of lines. Check CLAUDE.md or a guide tells sessions to scope searches or use `tools/reg_find.py`; consider an ignore or deny rule for `build/`, `.gradle/`, `run/` and the worktrees dir.
5. **Noisy commands.** Anything the sessions list shows with big output and no quiet wrapper: long build/test/check output (`build_quiet.py`, `check_all.py --fast --changed --no-warn` exist), `git log`/`git diff` without `--stat` or `-n`, `ls -R`, `find` without a depth, and anything that prints a `\r` progress line (`git worktree add` without `-q` is one 1-2k-token line that `| tail` cannot shorten; confirm a flag exists with `<cmd> -h` first). Propose `| tail`, `-q`, or a new wrapper in `tools/`.
6. **Guides.** Big guides need a contents block (`python3 tools/gen_guide_toc.py`) so `guide_find.py` / `guide_section.py` work; a guide past about 20k tokens should be split as CLAUDE.md describes (hub plus parts). Finished one-off plans belong in `guide/archive/` (already excluded from `guide_find.py`).
7. **Workflow habits** seen in the transcripts: whole-file Reads where `java_outline.py` (Java) or `py_outline.py` (generator scripts under `tools/`) + a line range would do, the same file Read many times in one session (a note in the guide or a tool would remove it), subagents spawned for small work (each re-pays CLAUDE.md and the brief), reading generated output instead of the generator, re-running the full 40 s check where `--fast --changed` was enough.
8. **Model and effort**: check `guide/model-choice.md` against the `Models:` line of the sessions part (turn and cache-read share per model) and the first prompts of the sessions on the costlier model; a cheaper model or lower effort for recipe/lang/Ponder passes is a saving, but only suggest it where the guide already allows it.
9. **Skills** (`.claude/skills/`, `~/.claude/skills/`; each description is paid every session, see the context part). Count real use in the transcripts: `grep -oh '<command-name>/[a-z-]*' ~/.claude/projects/<slug>/*.jsonl | sort | uniq -c | sort -rn` (typed) and `grep -oh '"name":"Skill","input":{"skill":"[a-z:-]*"' ~/.claude/projects/<slug>/*.jsonl | sort | uniq -c` (called by the model). Report: **candidates to add**: a command sequence that repeats across transcripts (the Batchable-candidates mixes, the same Bash chain run by hand, a CLAUDE.md procedure from point 1); **candidates to remove or shorten**: a skill with no use in the last ~20 transcripts (unless it is a rare audit like `/checks`), or a description over about 80 tokens. A skill pays off when its body is over about 500 tokens and runs in several sessions; a 3-line recipe belongs in CLAUDE.md or a guide instead. Which skills the project needs beyond token cost is a separate question: report it as a one-line note, do not audit it here.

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
- Under the table give a **savings estimate** in two tables, each with the same two columns: your recommended items, and all items.

  **By kind** (what the saving is):

  | Kind | Recommended | All items |
  | --- | --- | --- |
  | Per session (paid every session) | ~Nk tokens | ~Nk tokens |
  | Per use (each avoided big Read, say how many uses you assume) | ~Nk tokens | ~Nk tokens |
  | One-off | ~Nk tokens | ~Nk tokens |
  | **Total** | ~Nk | ~Nk |

  **By horizon** (what the user usually wants to know), one session, one day, one week:

  | Horizon | Recommended | All items |
  | --- | --- | --- |
  | 1 session (average) | ~Nk tokens | ~Nk tokens |
  | 1 day | ~Nk tokens | ~Nk tokens |
  | 1 week | ~Nk tokens | ~Nk tokens |

  How to fill the horizon table: **session** = the per-session items + each per-use item x the uses per session you saw in the sample (e.g. "one avoided Read per 3 sessions" = x 0.33). **Day** = session x the `Cadence:` line's sessions per calendar day. **Week** = session x its sessions per week, plus the one-offs. An item that can only happen a fixed number of times (e.g. "3 chats left on this plan") goes into the week as that many uses, not multiplied by the cadence. Name the cadence numbers and rates you used.

  Sum only numbers shown in the tables, mark rough ones with `~`, and state the assumption for per-use rows. Give the per-session context saving as a percentage of the always-loaded context. Add one line for scale: the same saving as cache-read tokens (context tokens saved x turns per session, from the sessions part) and its share of an average session's cache-read volume, so the user sees how big it is next to the whole bill (do not turn it into money).
- Then ask which items to apply (name the recommended set as the default). End that question in its own paragraph.

## 3. Apply (only what the user picks)

- New helper script: put it in `tools/`, stdlib only, usage in the module docstring, print only what is needed. Test it on a real file. Add it to the token-tools line in CLAUDE.md (keep that line short) and the tool list in `guide/testing.md`.
- CLAUDE.md or guide cuts: move the full text into the guide that should hold it before deleting it from CLAUDE.md, leave a one-line pointer, then run `python3 tools/gen_guide_toc.py` and `python3 tools/check_all.py --checks guide`.
- Memory cuts: edit or delete the memory file and fix its index line.
- Settings: edit `.claude/settings.local.json` only for the rule the user chose.
- Finish by re-running `python3 tools/token_audit.py context` and reporting the before/after token numbers.
  Also report the realised total next to the estimate you gave (recommended vs all), per session, day and week, so the user can see how close it was. Measured numbers (file sizes, always-loaded context) are realised; per-use numbers stay assumptions until sessions have run, so label them that way.
