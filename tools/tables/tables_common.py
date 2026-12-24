"""Shared by the one-line-each tables in tools/tables/ and tools/multiblocks/multiblocks_table.py.

Specs, the same in every table (a bare id is ours, "ns:id" is kept):
  item input    "plastic_sheet", "4x minecraft:sand", "#c:ingots/iron", "2x #gated/plates/steel" (a bare tag is ours)
  item result   "slag", "4x plastic_bottle", "25% slag", "2x 50% slag"
  fluid         ("minecraft:water", 250) as an input or a result; an input may be a tag: ("#c:creosote", 100)
"""

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
import genlib as g  # noqa: E402
import tag_add  # noqa: E402

LANG = g.ASSETS / "lang/en_us.json"
SPEC = re.compile(r"(?:(\d+)x )?(?:(\d+(?:\.\d+)?)% )?(#?[a-z0-9_:/.\-]+)$")
SMALL_WORDS = ("of", "and", "the", "with", "in", "on")


def parse(spec):
    """(count, chance or None, id) of an item spec."""
    m = SPEC.match(spec)
    if not m:
        sys.exit("bad item spec %r (see tools/tables/tables_common.py)" % (spec,))
    name = m.group(3)
    if name.startswith("#") and ":" not in name:
        name = "#%s:%s" % (g.MOD, name[1:])
    return int(m.group(1) or 1), float(m.group(2)) / 100 if m.group(2) else None, name


def one(spec):
    """The ingredient of a crafting key (no count)."""
    count, chance, name = parse(spec)
    if count != 1 or chance is not None:
        sys.exit("%r: a crafting key takes one item or tag, without a count" % spec)
    return name


def inputs(specs):
    out = []
    for spec in specs:
        if isinstance(spec, tuple):
            out.append(g.fluid(*spec))
            continue
        count, chance, name = parse(spec)
        if chance is not None:
            sys.exit("%r: an input has no chance" % spec)
        out += [g.ing(name)] * count
    return out


def results(specs):
    out = []
    for spec in specs:
        if isinstance(spec, tuple):
            out.append(g.fluid_out(*spec))
        else:
            count, chance, name = parse(spec)
            out.append(g.out(name, count, chance))
    return out


def title(name):
    words = name.split(":")[-1].split("/")[-1].split("_")
    return " ".join(w if n and w in SMALL_WORDS else w.capitalize() for n, w in enumerate(words))


def shown(spec, names):
    """A spec in words for a text: "2 Plastic Sheet", "250 mB Water", "Slag (25%)"."""
    if isinstance(spec, tuple):
        name, amount = spec
        path = name.lstrip("#")
        key = "fluid_type.%s.%s" % (g.MOD, path.split(":")[-1])
        return "%s mB %s" % (format(amount, ","), names.get(key) if ":" not in path or path.startswith(g.MOD) else title(path))
    count, chance, name = parse(spec)
    path = name.lstrip("#").split(":")[-1]
    if name.startswith("#"):
        parts = path.split("/")
        word = title(parts[-1])
        if len(parts) > 1:
            word += " " + title(parts[-2][:-1] if parts[-2].endswith("s") else parts[-2])
    else:
        ours = g.ref(name).startswith(g.MOD + ":")
        word = ours and (names.get("item.%s.%s" % (g.MOD, path)) or names.get("block.%s.%s" % (g.MOD, path))) or title(path)
    return ("%d " % count if count > 1 else "") + word + (" (%g%%%%)" % (chance * 100) if chance is not None else "")


def names():
    return json.loads(LANG.read_text(encoding="utf-8"))


def shade(colour, factor):
    """factor < 1 darkens, > 1 lightens towards white."""
    if factor <= 1:
        return tuple(int(c * factor) for c in colour)
    return tuple(int(c + (255 - c) * (factor - 1)) for c in colour)


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


class Owned:
    """What each line of a table wrote, kept in a manifest beside it, so a deleted or renamed line takes its files, tag entries
    and lang keys along. Use: new(id, line) per line, then file() / tag() / lang(), then finish()."""

    def __init__(self, manifest, *sources):
        self.manifest = manifest
        self.old = json.loads(manifest.read_text()) if manifest.exists() else {}
        self.sources = b"".join(Path(s).read_bytes() for s in (__file__, *sources))
        self.new_entries, self.lang_entries, self.current = {}, {}, None
        self.paths = set()  # recipes written so far (recipe_lines.py)

    def new(self, name, line, key):
        """Starts a line. `key`: its lang key, which must not exist yet when the line is new (None: it has no name)."""
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            sys.exit("%r: ids are lowercase with underscores" % name)
        if name in self.new_entries:
            sys.exit("%s is listed twice" % name)
        if name not in self.old and key in names():
            sys.exit("%s already exists in the mod (%s); pick another id" % (name, key))
        digest = hashlib.sha1(repr(line).encode() + self.sources).hexdigest()[:12]
        self.current = self.new_entries[name] = {"hash": digest, "files": [], "tags": [], "lang": []}

    def file(self, *paths):
        self.current["files"] += [str(Path(p).relative_to(g.ROOT)) for p in paths]

    def tag(self, path, name):
        self.current["tags"].append([path, g.ref(name)])

    def lang(self, entries):
        self.current["lang"] += list(entries)
        self.lang_entries.update(entries)

    def changed(self):
        """True when a line was added, edited or removed since the last run (or the generator itself changed)."""
        return {k: v["hash"] for k, v in self.old.items()} != {k: v["hash"] for k, v in self.new_entries.items()}

    def finish(self):
        def every(entries, field):
            return {tuple(x) if isinstance(x, list) else x for e in entries.values() for x in e[field]}
        for f in every(self.old, "files") - every(self.new_entries, "files"):
            path = g.ROOT / f
            path.unlink(missing_ok=True)
            folder = path.parent
            while folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
                folder = folder.parent
        wanted = every(self.new_entries, "tags")
        for path, name in sorted(every(self.old, "tags") - wanted):
            target = g._tag_path(path)
            tag_add.main(["--rm", str(target), name])
            if not json.loads(target.read_text(encoding="utf-8"))["values"]:
                target.unlink()
        for path in sorted({p for p, _ in wanted}):
            g.tag(path, sorted(n for p, n in wanted if p == path))
        g.lang(self.lang_entries, remove=sorted(every(self.old, "lang") - set(self.lang_entries)))
        gone = len(set(self.old) - set(self.new_entries))
        if self.new_entries:
            self.manifest.write_text(json.dumps(self.new_entries, indent=1) + "\n")
        else:
            self.manifest.unlink(missing_ok=True)
        return gone
