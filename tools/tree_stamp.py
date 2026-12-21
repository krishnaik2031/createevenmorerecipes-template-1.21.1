#!/usr/bin/env python3
"""Proof that the FULL `check_all.py` passed on exactly the code that is about to be merged.

  python3 tools/tree_stamp.py write           record the working tree's hash (check_all.py calls this after a full pass)
  python3 tools/tree_stamp.py clear           forget the stamp (a full run failed)
  python3 tools/tree_stamp.py verify <ref>    exit 0 only if <ref>'s tree is the stamped tree (tools/finish_merge.sh)

The stamp lives in this worktree's git dir (never committed, one per worktree). The hash is the tree git would commit if
everything (tracked, changed and new, not ignored) were staged, so it equals `<branch>^{tree}` once the same files are
committed: any later edit, merge of `main` or generator run changes it and the stamp no longer matches.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args, env=None):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, env=env)
    if r.returncode:
        raise SystemExit("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout.strip()


def stamp_path():
    return Path(git("rev-parse", "--path-format=absolute", "--git-dir")) / "check_all_full.stamp"


def working_tree_hash():
    index = Path(git("rev-parse", "--path-format=absolute", "--git-path", "index"))
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "index"
        if index.exists():
            shutil.copy(index, copy)
        env = dict(os.environ, GIT_INDEX_FILE=str(copy))
        git("add", "-A", env=env)
        return git("write-tree", env=env)


def write():
    stamp_path().write_text(working_tree_hash() + "\n")


def clear():
    stamp_path().unlink(missing_ok=True)


def verify(ref):
    path = stamp_path()
    if not path.exists():
        print("no full check_all stamp in this worktree: run `python3 tools/precommit.py --check` (full) on the final code")
        return 1
    want = git("rev-parse", ref + "^{tree}")
    if path.read_text().strip() != want:
        print("the full check_all stamp is for different code than %s: something changed after it (merge of main, edit, generator run); "
              "rerun `python3 tools/precommit.py --check` (full)" % ref)
        return 1
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "write":
        write()
    elif cmd == "clear":
        clear()
    elif cmd == "verify" and len(sys.argv) > 2:
        sys.exit(verify(sys.argv[2]))
    else:
        sys.exit(__doc__)
