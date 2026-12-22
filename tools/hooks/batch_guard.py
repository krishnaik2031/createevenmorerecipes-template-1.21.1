#!/usr/bin/env python3
"""PreToolUse hook: steer tool calls toward the token-saving batched forms (CLAUDE.md "Batch calls").

Reads the hook JSON on stdin and, for a call it wants to redirect, prints a PreToolUse "deny" decision whose reason
tells the model what to do instead. Anything else exits 0 silently (allowed). Standard library only.

Rules (Bash command, or Read/Edit/Write file_path):
  1. A lone `git add` / `git commit` / `git push` (no `&&`, `;` or pipe)        -> chain them in one call, or use /finish
  2. A lone `grep -n ...` / `sed -n 'A,Bp' ...` on a file                      -> tools/grep_ctx.py REGEX PATH [-C N]
  3. Raw `./gradlew build|compileJava|classes|jar`                             -> tools/build_quiet.py [task]
  4. Reading/editing en_us.json, fabrication/yields.json, mineable/pickaxe.json -> lang_find/lang_add, the generator, tag_find/tag_add
  5. An Agent brief without the batching block of guide/workflow.md            -> paste the block (measured: about half the requests)
     Read-only agent types and forks are exempt, `#no-batch-block` in the prompt skips it for a small lookup, and a brief kept in a
     .md/.txt file that the prompt names by absolute path is read too. The block is taken from the guide, so there is no second copy.
  6. `cat` of more than 8 KB of .java / .md / .py files (guides, memory)        -> outline + Read a range, guide_section.py, plan_section.py
Escape hatch: put `#single` anywhere in a Bash command to skip rules 1-3 and 6 when one lone call is really what is needed.
Wired up in .claude/settings.json; documented in guide/testing.md ("Batching hooks").
"""
import glob
import json
import os
import re
import shlex
import sys
from pathlib import Path

BIG_FILES = [
    (re.compile(r"createevenmorerecipes/lang/en_us\.json$"),
     "en_us.json is 1.7 MB: search with `python3 tools/lang_find.py <regex>`, add keys with `python3 tools/lang_add.py KEY=VALUE ...`."),
    (re.compile(r"fabrication/yields\.json$"),
     "yields.json is generated: read the generator script instead (`python3 tools/which_gen.py yields.json`)."),
    (re.compile(r"mineable/pickaxe\.json$"),
     "pickaxe.json is huge: use `python3 tools/tag_find.py <id>` / `python3 tools/tag_add.py <tag> <id> ...`."),
]
BIG_CMD = re.compile(r"\b(cat|head|tail|less|more|sed|awk|nl|bat)\b[^|;&]*(en_us\.json|fabrication/yields\.json|mineable/pickaxe\.json)")

CAT_LIMIT = 8000  # bytes, about 2k tokens: what one `cat` may leave in the context for the rest of a session
CAT_TYPES = (".java", ".md", ".py")
CAT_SPLIT = re.compile(r"&&|\|\||;|\n")

GIT_LONE = re.compile(r"^\s*git\s+(add|commit|push)\b")
GREP_N = re.compile(r"^\s*grep\s+(?:-\S*\s+)*-\S*n\S*\s")
SED_N = re.compile(r"^\s*sed\s+-n\s+['\"]?\d+(,\d+)?p")
GRADLE_RAW = re.compile(r"(^|[\s;&|])(\./)?gradlew\s+(?:-\S+\s+)*(build|compileJava|classes|jar)\b")
CHAINED = re.compile(r"&&|;|\|\||\||\n")

WORKFLOW = Path(__file__).resolve().parents[2] / "guide" / "workflow.md"
BLOCK = re.compile(r"^## Batching block for subagent briefs$.*?^```markdown\n(.*?)^```", re.S | re.M)
PLACEHOLDER = "<NAME THE"
BLOCK_SHARE = 0.8  # share of the block's lines a brief must hold: allows small edits, not a summary
EXEMPT_AGENTS = {"Explore", "Plan", "claude-code-guide", "web-fetch", "statusline-setup", "fork"}
BRIEF_FILE = re.compile(r"/[^\s`'\"()<>]+\.(?:md|txt)\b")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def cat_bytes(cmd, cwd):
    """Bytes of source and notes that the command's plain `cat`s print (piped or redirected ones don't count).
    Follows `cd` and `VAR=path` steps and globs; a path it cannot resolve counts as nothing."""
    env = {"HOME": str(Path.home())}
    here = Path(cwd or ".")

    def expand(text):
        return os.path.expanduser(re.sub(r"\$\{?(\w+)\}?", lambda m: env.get(m.group(1), m.group(0)), text))

    total = 0
    for seg in CAT_SPLIT.split(cmd):
        seg = re.sub(r"2>\s*(/dev/null|&1)", "", seg)
        try:
            words = shlex.split(seg)
        except ValueError:
            continue
        if not words:
            continue
        if words[0] == "cd" and len(words) > 1:
            here = here / expand(words[1])
        elif len(words) == 1 and re.match(r"\w+=", words[0]):
            name, value = words[0].split("=", 1)
            env[name] = expand(value)
        elif words[0] == "cat" and not any(c in seg for c in "|<>"):
            for word in words[1:]:
                for path in glob.glob(str(here / expand(word))):
                    if path.endswith(CAT_TYPES) and os.path.isfile(path):
                        total += os.path.getsize(path)
    return total


def check_bash(cmd, cwd=None):
    m = BIG_CMD.search(cmd)
    if m:
        name = m.group(2)
        for rx, msg in BIG_FILES:
            # BIG_FILES patterns end in the file name; test them against the (possibly shorter) name seen in the command
            if name.endswith(rx.pattern.replace("\\", "").rstrip("$").split("/")[-1]):
                deny("Blocked by batch_guard: " + msg)
    if "#single" in cmd:
        return
    size = cat_bytes(cmd, cwd)
    if size > CAT_LIMIT:
        deny(f"Blocked by batch_guard: this `cat` would keep {size // 1000} KB of whole files in the context for the rest of the "
             "session. Use `java_outline.py` / `py_outline.py` then Read a line range, `guide_section.py` for guides, "
             "`plan_section.py <plan> [N]` for plan memory, or `grep_ctx.py`. If all of it is really needed, add `#single`.")
    if GRADLE_RAW.search(cmd) and "build_quiet" not in cmd:
        deny("Blocked by batch_guard: use `python3 tools/build_quiet.py [task]` (prints OK or only the javac errors; full log in "
             "build/quiet-build.log). If you really need the raw Gradle output, add `#single` to the command.")
    if not CHAINED.search(cmd.strip()):
        if GIT_LONE.search(cmd):
            deny("Blocked by batch_guard: a lone git step costs a full context re-send per call. Chain the steps in ONE Bash call "
                 "(`git add <paths> && git commit -m ... && git push origin main`), or run /finish. For a single deliberate step add `#single`.")
        if GREP_N.search(cmd) or SED_N.search(cmd):
            deny("Blocked by batch_guard: use `python3 tools/grep_ctx.py REGEX PATH [-C N]` (match + context in one call) instead of "
                 "`grep -n` then `sed -n`. For one deliberate lookup add `#single`.")


def squash(text):
    return " ".join(text.split())


def check_agent(inp):
    if (inp.get("subagent_type") or "") in EXEMPT_AGENTS:
        return
    brief = inp.get("prompt") or ""
    if "#no-batch-block" in brief:
        return
    try:
        block = BLOCK.search(WORKFLOW.read_text(encoding="utf-8")).group(1)
    except (OSError, AttributeError):
        return  # guide moved or renamed: never block on our own breakage
    for name in set(BRIEF_FILE.findall(brief)):
        try:
            if Path(name).stat().st_size < 200_000:
                brief += "\n" + Path(name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    text = squash(brief)
    lines = [squash(l) for l in block.splitlines() if l.strip() and PLACEHOLDER not in l]
    how = ("Print it with `python3 tools/guide_section.py workflow \"Batching block for subagent briefs\"` and paste the fenced part at the end "
           "of the brief, with the `<NAME THE ...>` placeholder replaced by this task's class and block names.")
    if sum(l in text for l in lines) < BLOCK_SHARE * len(lines):
        deny("Blocked by batch_guard: this brief lacks the batching block (guide/workflow.md), which roughly halves a subagent's requests. "
             + how + " Only for a small lookup (a few calls, nothing built) add `#no-batch-block` to the prompt instead.")
    if PLACEHOLDER in brief and str(WORKFLOW) not in brief:
        deny("Blocked by batch_guard: the batching block still holds its placeholder. " + how)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tool = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    if tool == "Bash":
        check_bash(inp.get("command", "") or "", data.get("cwd"))
    elif tool == "Agent":
        check_agent(inp)
    elif tool in ("Read", "Edit", "Write", "NotebookEdit"):
        path = inp.get("file_path", "") or ""
        for rx, msg in BIG_FILES:
            if rx.search(path):
                deny("Blocked by batch_guard: " + msg)


if __name__ == "__main__":
    main()
