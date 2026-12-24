#!/usr/bin/env python3
"""Git merge driver for the big JSON files parallel chats all add to: en_us.json and the tag files.

    git config merge.cemr-json.driver "python3 tools/merge_json.py %O %A %B"      (set by tools/cloud_setup.sh and cloud_finish.sh --sync)

.gitattributes gives these files `merge=cemr-json`. A line merge conflicts whenever two branches add keys at the same spot; this
merges by key (lang file) and by entry (`values` of a tag): what either branch added, changed or removed since the base is kept, in the
branch's own order (as the generators and earlier hand merges left it).
A real conflict (both branches changed the same key to different values), or a file that is not in the canonical 2-space format,
falls back to git's normal line merge with its conflict markers. Without the git config git also uses the normal line merge.

%O base, %A ours (the result is written there), %B theirs. Exit 0 merged, 1 conflict (markers in the file). Stdlib only.
"""
import json
import subprocess
import sys
from pathlib import Path

GONE = object()


class Conflict(Exception):
    pass


def load(path):
    """-> (data, escaped): the parsed file and whether it writes non-ASCII characters as escapes; Conflict if not canonical"""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except ValueError:
        raise Conflict("not valid JSON")
    if isinstance(data, dict):
        for escaped in (True, False):
            if json.dumps(data, indent=2, ensure_ascii=escaped) + "\n" == raw:
                return data, escaped
    raise Conflict("not in the canonical format")


def pick(base, ours, theirs, what):
    if ours == theirs or theirs == base:
        return ours
    if ours == base:
        return theirs
    raise Conflict("both sides changed " + what)


def insert_new(order, other, wanted):
    """Put the keys of `other` that `order` lacks after the key they follow there."""
    have, after, prev = set(order), {}, None
    for k in other:
        if k in have:
            prev = k
        elif k in wanted:
            after.setdefault(prev, []).append(k)
    out = list(after.get(None, []))
    for k in order:
        out.append(k)
        out += after.get(k, [])
    return out


def merge_list(base, ours, theirs):
    def key(v):
        return json.dumps(v, sort_keys=True)
    b, o, t = ({key(v): v for v in side} for side in (base, ours, theirs))
    if any(len(d) != len(side) for d, side in ((b, base), (o, ours), (t, theirs))):
        raise Conflict("duplicate list entries")
    keep = {k for k in {**o, **t} if (k in o and k in t) or k not in b}
    values = {**t, **o}
    order = [k for k in insert_new(list(o), list(t), keep) if k in keep]
    out = [values[k] for k in order]
    if all(isinstance(v, str) for v in out) and ours == sorted(ours) and theirs == sorted(theirs):
        out.sort()
    return out


def merge_dict(base, ours, theirs):
    merged = {}
    for k in {**ours, **theirs}:
        b, o, t = (side.get(k, GONE) for side in (base, ours, theirs))
        if k == "values" and all(isinstance(v, list) for v in (o, t)):
            merged[k] = merge_list(b if isinstance(b, list) else [], o, t)
        else:
            merged[k] = pick(b, o, t, repr(k))
    keep = {k for k, v in merged.items() if v is not GONE}
    return {k: merged[k] for k in insert_new(list(ours), list(theirs), keep) if k in keep}


def main(argv):
    if len(argv) != 3 or "-h" in argv:
        print(__doc__)
        return 2
    base, ours, theirs = argv
    try:
        (o, escaped), (t, other) = load(ours), load(theirs)
        b = load(base)[0] if Path(base).stat().st_size else {}
        text = json.dumps(merge_dict(b, o, t), indent=2, ensure_ascii=escaped and other) + "\n"
    except Conflict as e:
        print("merge_json: %s; using the normal line merge" % e, file=sys.stderr)
        return 1 if subprocess.run(["git", "merge-file", "-L", "ours", "-L", "base", "-L", "theirs", ours, base, theirs]).returncode else 0
    Path(ours).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
