#!/usr/bin/env python3
"""Print only what one chat needs from a saved update plan (memory/<plan>-plan.md), not the whole file and its as-built notes.

    python3 tools/plan_section.py                        list the plans
    python3 tools/plan_section.py <plan> [N]             the plan with other chats cut to a title; N defaults to the first not DONE
    python3 tools/plan_section.py <plan> [N] --built 3 5 also the as-built notes of chats 3 and 5 (`--built all` for every one)

Line numbers are the file's own, so a later Read/Edit can target one chat's entry. Standard library only.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE_CHARS = 70
ENTRY = re.compile(r"^(\d+)\.\s")


def memory_dir():
    """Claude Code's auto-memory folder of the main checkout (worktrees share it): the path with non-alphanumerics as `-`."""
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True, check=True).stdout.strip()
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(Path(common).parent))
    return Path.home() / ".claude" / "projects" / slug / "memory"


def chat_entries(lines):
    """{chat number: (first line index, end index)} of the numbered list under the heading that names the chats."""
    found, inside, number = {}, False, None
    for i, line in enumerate(lines):
        if line.startswith("## "):
            if number:
                found[number][1] = i
                number = None
            inside = "chats" in line.lower() and "per chat" not in line.lower()
        elif inside and (m := ENTRY.match(line)):
            if number:
                found[number][1] = i
            number = int(m.group(1))
            found[number] = [i, len(lines)]
    return found


def built_sections(path, wanted):
    """The `## Chat N as built` sections of the as-built file; returns (all chat numbers, printed text)."""
    numbers, out, show = [], [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            m = re.match(r"## Chat (\d+)", line)
            if m:
                numbers.append(m.group(1))
            show = bool(m) and ("all" in wanted or m.group(1) in wanted)
        if show:
            out.append(line)
    return numbers, "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", nargs="?")
    ap.add_argument("chat", nargs="?", type=int)
    ap.add_argument("--built", nargs="+", default=[])
    args = ap.parse_args()
    mem = memory_dir()
    plans = sorted(p.name[:-len("-plan.md")] for p in mem.glob("*-plan.md"))
    name = (args.plan or "").removesuffix(".md").removesuffix("-plan")
    if name not in plans:
        sys.exit(f"Plans in {mem}: {', '.join(plans) or 'none'}")
    path = mem / f"{name}-plan.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    entries = chat_entries(lines)
    if not entries:
        sys.exit(f"No numbered chat list found; Read {path}")
    chat = args.chat or next((n for n, (a, _) in sorted(entries.items()) if "DONE" not in lines[a]), None)
    if args.chat and chat not in entries:
        sys.exit(f"{name} has chats {', '.join(map(str, sorted(entries)))}, not {chat}")
    skip, heads = set(), {}
    for n, (a, b) in entries.items():
        if n != chat:
            skip.update(range(a, b))
            heads[a] = lines[a] if len(lines[a]) <= TITLE_CHARS else lines[a][:TITLE_CHARS] + " ..."
    print(f"{path}\nchat {chat or '-: every chat is DONE'}" + (f" (line {entries[chat][0] + 1})" if chat else ""))
    for i, line in enumerate(lines):
        if i in heads:
            print(heads[i])
        elif i not in skip:
            print(line)
    built = mem / f"{name}-as-built.md"
    if built.exists():
        numbers, text = built_sections(built, args.built)
        print(f"\nAs-built notes ({built}): chats {', '.join(numbers)}; add `--built N ...` for the ones this chat builds on.")
        if text:
            print(text)


if __name__ == "__main__":
    main()
