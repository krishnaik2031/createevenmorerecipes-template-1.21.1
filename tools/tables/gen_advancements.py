#!/usr/bin/env python3
"""Writes the advancements of advancements_table.py (format there)."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from advancements_table import ADVANCEMENTS  # noqa: E402
from tables_common import Owned, g, names  # noqa: E402

OPTIONS = {"get", "every", "place", "effect", "frame", "xp", "hidden", "background"}


def main():
    owned, known = Owned(HERE / "generated_advancements.json", __file__), names()
    ids = {a[0] for a in ADVANCEMENTS}
    for path, icon, parent, title, description, *rest in ADVANCEMENTS:
        o = rest[0] if rest else {}
        if set(o) - OPTIONS or len(set(o) & {"get", "place", "effect"}) > 1 or "every" in o and "get" not in o:
            sys.exit("%s: bad options %s (see advancements_table.py)" % (path, o))
        if (parent is None) != ("background" in o):
            sys.exit("%s: a root has no parent and a background, the others a parent and none" % path)
        if parent and parent not in ids and not (g.DATA / ("advancement/%s.json" % parent)).exists():
            sys.exit("%s: no advancement %s" % (path, parent))
        file = g.DATA / ("advancement/%s.json" % path)
        owned.new(path.replace("/", "_"), (path, icon, parent, title, description, o), "advancements.%s.%s.title" % (g.MOD, path.replace("/", ".")))
        for spec in [icon, *o.get("get", []), *([o["place"]] if "place" in o else [])]:
            ns, name = g.ref(spec).split(":") if not spec.startswith("#") else ("", "")
            if ns == g.MOD and not {"item.%s.%s" % (ns, name), "block.%s.%s" % (ns, name)} & set(known):
                sys.exit("%s: no item or block %s" % (path, spec))
        lang = g.advancement(path, icon, parent or "root", title, description, o.get("get"), o.get("every", False), o.get("frame", "task"))
        data = json.loads(file.read_text(encoding="utf-8"))
        if parent is None:
            del data["parent"]
            data["display"]["background"] = o["background"]
        if "place" in o:
            data["criteria"] = {"done": {"trigger": "minecraft:placed_block", "conditions": {
                "location": [{"condition": "minecraft:block_state_property", "block": g.ref(o["place"])}]}}}
            data["requirements"] = [["done"]]
        if "effect" in o:
            data["criteria"] = {"done": {"trigger": "minecraft:effects_changed", "conditions": {"effects": {g.ref(o["effect"]): {}}}}}
            data["requirements"] = [["done"]]
        if "xp" in o:
            data["rewards"] = {"experience": o["xp"]}
        data["display"]["hidden"] = bool(o.get("hidden"))
        g.write_json(file, data)
        owned.file(file)
        owned.lang(lang)
    print("%d advancements, %d removed" % (len(ADVANCEMENTS), owned.finish()))


if __name__ == "__main__":
    main()
