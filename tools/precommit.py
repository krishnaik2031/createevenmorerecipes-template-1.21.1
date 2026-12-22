#!/usr/bin/env python3
"""One-call pre-commit / pre-finish snapshot: git state, version, main checkout and (optionally) the checks. Standard library only.

Usage (repo root):
    python3 tools/precommit.py [--check] [--fast] [--boot] [--sable]

Always prints, each under its own `== heading ==`:
  branch    current branch and the worktrees
  status    `git status --short` (first 30 lines, with a count) and `git diff --stat` (unstaged and staged, last 5 lines each)
  version   mod_version from gradle.properties
  main      the main checkout's `git status --short` (uncommitted changes there that are not yours: do not merge into it)

    --check   also run `check_all.py --no-warn` (last 40 lines); with --fast: `--fast --changed --no-warn` (about 10 s)
    --boot    also run `check_boot.py` (last 15 lines; ~30 s); --sable adds the Sable run
Replaces the separate `git status`, `git diff --stat`, `git branch`, `grep mod_version` and check calls before a commit
(CLAUDE.md "Batch calls"). Exit 1 if a requested check failed.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def sh(*cmd, cwd=ROOT):
    r = subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, errors="replace")
    return r.returncode, (r.stdout + r.stderr).rstrip("\n")


def head(text, n):
    lines = text.split("\n") if text else []
    if len(lines) > n:
        return "\n".join(lines[:n] + ["[... %d more]" % (len(lines) - n)])
    return "\n".join(lines)


def tail(text, n):
    lines = text.split("\n") if text else []
    return "\n".join(lines[-n:])


def section(title, body):
    print("== %s ==" % title)
    print(body if body.strip() else "(clean)")
    print()


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    rc = 0
    verdicts = []
    section("branch", sh("git", "branch", "--show-current")[1] + "\n" + sh("git", "worktree", "list")[1])
    status = sh("git", "status", "--short")[1]
    n = len([l for l in status.split("\n") if l.strip()])
    stat = tail(sh("git", "diff", "--stat")[1], 5)
    staged = tail(sh("git", "diff", "--cached", "--stat")[1], 5)
    body = "%d changed path(s)\n%s" % (n, head(status, 30))
    if stat.strip():
        body += "\n-- unstaged:\n" + stat
    if staged.strip():
        body += "\n-- staged:\n" + staged
    section("status", body)
    ver = [l for l in (ROOT / "gradle.properties").read_text().split("\n") if l.startswith("mod_version")]
    section("version", "\n".join(ver))
    first = sh("git", "worktree", "list", "--porcelain")[1].split("\n")[0].replace("worktree ", "", 1)
    if first and Path(first) != ROOT:
        section("main checkout (%s)" % first, head(sh("git", "status", "--short", cwd=first)[1], 8))
    if "--check" in argv:
        args = ["--fast", "--changed", "--no-warn"] if "--fast" in argv else ["--no-warn"]
        code, out = sh(PY, "tools/check_all.py", *args)
        rc |= code
        section("check_all.py " + " ".join(args) + (" (exit %d)" % code), tail(out, 40))
        verdicts.append(out.split("\n")[-1] if out.strip() else "CHECK_ALL: no output")
    if "--boot" in argv:
        code, out = sh(PY, "tools/check_boot.py", *(["--sable"] if "--sable" in argv else []))
        rc |= code
        section("check_boot.py (exit %d)" % code, tail(out, 15))
        verdicts.append("CHECK_BOOT: %s" % ("PASS" if code == 0 else "FAIL (exit %d)" % code))
    for v in verdicts:
        print(v)  # the last lines of the output, so a `| tail` keeps them
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
