#!/usr/bin/env python3
"""PreToolUse hook: steer tool calls toward the token-saving batched forms (CLAUDE.md "Batch calls").

Reads the hook JSON on stdin and, for a call it wants to redirect, prints a PreToolUse "deny" decision whose reason
tells the model what to do instead. Anything else exits 0 silently (allowed). Standard library only.

Rules (Bash command, or Read/Edit/Write file_path):
  1. A lone `git add` / `git commit` / `git push` (no `&&`, `;` or pipe)        -> chain them in one call, or use /finish
  2. A lone `grep -n ...` / `sed -n 'A,Bp' ...` on a file                      -> tools/grep_ctx.py REGEX PATH [-C N]
  3. Raw `./gradlew build|compileJava|classes|jar`                             -> tools/build_quiet.py [task]
  4. Reading/editing en_us.json, fabrication/yields.json, mineable/pickaxe.json -> lang_find/lang_add, the generator, tag_find/tag_add
  5. `cat` / `sed -n A,Bp` / `head` / `tail` printing more than 8 KB of .java / .md / .py text in one command, or a Read of a
     whole such file over 20 KB (no offset/limit)                               -> outline + Read a range, guide_section.py, plan_section.py
  6. Cloud sessions only: a push to `main`, `git worktree add`, tools/finish_merge.sh -> the session branch and tools/cloud_finish.sh
Escape hatch: put `#single` anywhere in a Bash command to skip rules 1-3 when one lone call is really what is needed (and rule 6
when the user asked for exactly that). For rule 5 it only raises the limit to 20 KB: it was on 37% of all commands and those printed
53% of all output (measured 2026-12-24, 8 chats).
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
     "en_us.json is 3.8 MB: search with `python3 tools/lang_find.py <regex>`, add keys with `python3 tools/lang_add.py KEY=VALUE ...`."),
    (re.compile(r"fabrication/yields\.json$"),
     "yields.json is generated: read the generator script instead (`python3 tools/which_gen.py yields.json`)."),
    (re.compile(r"mineable/pickaxe\.json$"),
     "pickaxe.json is huge: use `python3 tools/tag_find.py <id>` / `python3 tools/tag_add.py <tag> <id> ...`."),
]
BIG_CMD = re.compile(r"\b(cat|head|tail|less|more|sed|awk|nl|bat)\b[^|;&]*(en_us\.json|fabrication/yields\.json|mineable/pickaxe\.json)")

CAT_LIMIT = 8000  # bytes, about 3.5k tokens (source runs near 2.2 bytes per token): what one command may leave in the context
SINGLE_LIMIT = 20000  # the same limit for a command with #single
READ_LIMIT = 20000  # a Read without offset/limit of a file larger than this
CAT_TYPES = (".java", ".md", ".py")
CAT_SPLIT = re.compile(r"""((?:'[^']*'|"(?:\\.|[^"\\])*"|\\.|(?!&&|\|\||;|\n).)+)""", re.S)  # one shell step; separators inside quotes don't split

GIT_LONE = re.compile(r"^\s*git\s+(add|commit|push)\b")
GREP_N = re.compile(r"^\s*grep\s+(?:-\S*\s+)*-\S*n\S*\s")
SED_N = re.compile(r"^\s*sed\s+-n\s+['\"]?\d+(,\d+)?p")
GRADLE_RAW = re.compile(r"(^|[\s;&|])(\./)?gradlew\s+(?:-\S+\s+)*(build|compileJava|classes|jar)\b")
CLOUD_ONLY = re.compile(r"(?:^|&&|\|\||[;|(\n])\s*(?:git\s+(?:-\S+\s+(?:[^-\s]\S*\s+)?)*push\b[^;&|\n]*[\s:]main(?=\s|$|[;&|)])"
                        r"|git\s+(?:-\S+\s+(?:[^-\s]\S*\s+)?)*worktree\s+add\b|(?:bash\s+)?(?:\S*/)?finish_merge\.sh\s)")
CHAINED = re.compile(r"&&|;|\|\||\||\n")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def printed_bytes(words, path):
    """Bytes of `path` that one cat / sed -n / head / tail prints; 0 for a form it does not understand."""
    tool = words[0]
    if tool == "cat":
        return os.path.getsize(path)
    with open(path, "rb") as fh:
        lines = fh.read().splitlines(True)
    if tool == "sed":
        if "-n" not in words:
            return 0
        script = next((w for w in words[1:] if not w.startswith("-")), "")
        keep = set()
        for a, _, b in re.findall(r"(?:^|;)\s*(\d+)(,(\d+|\$))?\s*p", script):
            keep.update(range(int(a), (len(lines) if b == "$" else min(int(b), len(lines)) if b else int(a)) + 1))
        return sum(len(lines[i - 1]) for i in keep if 1 <= i <= len(lines))
    m = re.search(r"\s-(?:n\s*)?(\+?)(\d+)(?=\s|$)", " " + " ".join(words[1:]))
    if not m and any(w.startswith("-") for w in words[1:]):
        return 0
    n = int(m.group(2)) if m else 10
    if tool == "head":
        part = lines[:n]
    else:
        part = lines[max(n - 1, 0):] if m and m.group(1) else lines[-n:] if n else []
    return sum(map(len, part))


def cat_bytes(cmd, cwd):
    """Bytes of source and notes that the command's cat, sed -n, head and tail print (piped or redirected ones don't count).
    Follows `cd` and `VAR=path` steps and globs; a path it cannot resolve counts as nothing."""
    env = {"HOME": str(Path.home())}
    here = Path(cwd or ".")

    def expand(text):
        return os.path.expanduser(re.sub(r"\$\{?(\w+)\}?", lambda m: env.get(m.group(1), m.group(0)), text))

    total = 0
    for seg in CAT_SPLIT.findall(cmd):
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
        elif words[0] in ("cat", "sed", "head", "tail") and not any(c in seg for c in "|<>"):
            for word in words[1:]:
                for path in glob.glob(str(here / expand(word))):
                    if path.endswith(CAT_TYPES) and os.path.isfile(path):
                        total += printed_bytes(words, path)
    return total


def check_bash(cmd, cwd=None):
    m = BIG_CMD.search(cmd)
    if m:
        name = m.group(2)
        for rx, msg in BIG_FILES:
            # BIG_FILES patterns end in the file name; test them against the (possibly shorter) name seen in the command
            if name.endswith(rx.pattern.replace("\\", "").rstrip("$").split("/")[-1]):
                deny("Blocked by batch_guard: " + msg)
    single = "#single" in cmd
    size, limit = cat_bytes(cmd, cwd), SINGLE_LIMIT if single else CAT_LIMIT
    if size > limit:
        deny(f"Blocked by batch_guard: this command would keep {size / 1000:.1f} KB of source in the context for the rest of the session "
             f"(limit {limit // 1000} KB). Print only the methods you need: `java_outline.py` / `py_outline.py` then a line range, "
             "`grep_ctx.py`, `guide_section.py` for guides, `plan_section.py <plan> [N]` for plans."
             + ("" if single else f" If all of it is needed, `#single` raises the limit to {SINGLE_LIMIT // 1000} KB."))
    if single:
        return
    if GRADLE_RAW.search(cmd) and "build_quiet" not in cmd:
        deny("Blocked by batch_guard: use `python3 tools/build_quiet.py [task]` (prints OK or only the javac errors; full log in "
             "build/quiet-build.log). If you really need the raw Gradle output, add `#single` to the command.")
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true" and CLOUD_ONLY.search(cmd):
        deny("Blocked by batch_guard: this is a cloud session (guide/cloud.md). Work on the session branch without a worktree and publish "
             "with `tools/cloud_finish.sh \"<title>\" <body file>` (pushes the branch, opens the PR and merges it). "
             "Only if the user asked for exactly this, add `#single`.")
    if not CHAINED.search(cmd.strip()):
        if GIT_LONE.search(cmd):
            deny("Blocked by batch_guard: a lone git step costs a full context re-send per call. Chain the steps in ONE Bash call "
                 "(`git add <paths> && git commit -m ... && git push`), or run /finish. For a single deliberate step add `#single`.")
        if GREP_N.search(cmd) or SED_N.search(cmd):
            deny("Blocked by batch_guard: use `python3 tools/grep_ctx.py REGEX PATH [-C N]` (match + context in one call) instead of "
                 "`grep -n` then `sed -n`. For one deliberate lookup add `#single`.")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tool = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    if tool == "Bash":
        check_bash(inp.get("command", "") or "", data.get("cwd"))
    elif tool in ("Read", "Edit", "Write", "NotebookEdit"):
        path = inp.get("file_path", "") or ""
        for rx, msg in BIG_FILES:
            if rx.search(path):
                deny("Blocked by batch_guard: " + msg)
        if tool == "Read" and path.endswith(CAT_TYPES) and not (inp.get("offset") or inp.get("limit")) and os.path.isfile(path):
            size = os.path.getsize(path)
            if size > READ_LIMIT:
                deny(f"Blocked by batch_guard: a whole Read of this file keeps {size // 1000} KB in the context for the rest of the session. "
                     "Get line ranges from `java_outline.py` / `py_outline.py` (`guide_section.py` for guides), then Read with offset and limit.")


if __name__ == "__main__":
    main()
