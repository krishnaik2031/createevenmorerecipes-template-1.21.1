"""Every scene of ponder_table.py plus one per machine of machines_table.py, with the defaults filled in (used by gen_machine_ponder.py
and tools/ponder/generated_machines.py)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from machines_table import MACHINES  # noqa: E402
from ponder_table import SCENES  # noqa: E402

KEYS = {"id", "title", "intro", "stress", "item", "result", "fluid", "fluid_result", "extra", "compressed", "second_fluid", "heat", "cold"}


def first(specs, fluid):
    return next((s for s in specs if isinstance(s, tuple) == fluid), None)


def of_machine(m):
    name = m.get("name") or " ".join(w.capitalize() for w in m["id"].split("_"))
    _, ins, outs, *_ = m["recipes"][0]
    fluids = [i for i in ins if isinstance(i, tuple)]
    heat = ".withHeat()" in m["layout"]
    ultra = heat and any(line[3].get("heat") == "ultra" for line in m["recipes"][:1] if len(line) > 3)
    return {"id": m["id"], "title": "%s with the %s" % (m["type"][1], name), "intro": "The %s: %s It is powered by a shaft from %s."
            % (name, m["info"], "above" if heat else "below"), "stress": m["stress"], "item": first(ins, False), "result": first(outs, False),
            "fluid": first(ins, True), "fluid_result": first(outs, True), "heat": "ultra" if ultra else heat, "cold": ".withCold()" in m["layout"],
            "second_fluid": fluids[1] if len(fluids) > 1 else None, **(m.get("ponder") or {})}


def all_scenes():
    scenes = list(SCENES) + [of_machine(m) for m in MACHINES if m.get("ponder") is not False]
    for s in scenes:
        if set(s) - KEYS or not {"id", "title", "intro", "stress"} <= set(s):
            sys.exit("%s: a Ponder entry has the keys of tools/tables/ponder_table.py" % s.get("id"))
        for key in ("item", "result", "fluid", "second_fluid", "fluid_result"):
            spec = s.setdefault(key, None)
            if "#" in str(spec[0] if isinstance(spec, tuple) else spec):
                sys.exit("%s: the scene cannot show the tag %r: set \"%s\" (\"ponder\": {...} in machines_table.py)" % (s["id"], spec, key))
    ids = [s["id"] for s in scenes]
    if len(set(ids)) != len(ids):
        sys.exit("two Ponder entries for one machine: %s" % sorted(i for i in ids if ids.count(i) > 1))
    return scenes
