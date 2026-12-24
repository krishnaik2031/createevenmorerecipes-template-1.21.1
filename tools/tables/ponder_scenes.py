"""Every scene of ponder_table.py plus one per machine of machines_table.py, with the defaults filled in (used by gen_machine_ponder.py
and tools/ponder/generated_machines.py)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from generators_table import GENERATORS  # noqa: E402
from machines_table import MACHINES  # noqa: E402
from ponder_table import SCENES  # noqa: E402
from sensors_table import SENSORS  # noqa: E402
from scenes_table import SCENES as STEPS  # noqa: E402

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


def of_engine(e):
    name = e.get("name") or " ".join(w.capitalize() for w in e["id"].split("_"))
    fuels = e["fuel"] if isinstance(e["fuel"], list) else [e["fuel"]]
    items = [f[0] for f in fuels if isinstance(f, tuple) and f[0] != "fluid"]
    item = next(("minecraft:coal" if i == "any" else i for i in items if not i.startswith("#")), "minecraft:coal" if "#minecraft:coals" in items else None)
    fluid = next((f[1] for f in fuels if isinstance(f, tuple) and f[0] == "fluid" and not f[1].startswith("#")), None)
    return {"id": e["id"], "title": "Making power with the %s" % name, "name": name, "info": e["info"], "rpm": e["rpm"], "su": e["su"],
            "item": item, "fluid": fluid, "free": next((f for f in fuels if isinstance(f, str)), None),
            "exhaust": e["exhaust"][0] if "exhaust" in e else None, "ash": e["ash"][0] if "ash" in e else None}


def all_engines():
    return [of_engine(e) for e in GENERATORS if e.get("ponder", True)]


ACTS = {"show": (1, 2), "hide": (1, 2), "text": (2, 3), "wait": (1, 1), "spin": (2, 2), "click": (2, 3), "set": (2, 2), "swap": (2, 3),
        "tank": (2, 2), "drop": (2, 2), "signal": (1, 1)}


def all_steps():
    """The entries of scenes_table.py, checked."""
    for e in STEPS:
        uid = e.get("id")
        if not {"id", "title", "for", "build", "steps"} <= set(e) or set(e) - {"id", "title", "for", "build", "steps", "size"}:
            sys.exit("%s: a scene has id, title, for, build, steps and maybe size (tools/tables/scenes_table.py)" % uid)
        size = e.setdefault("size", 5)
        if not 3 <= size <= 9:
            sys.exit("%s: size is 3 to 9" % uid)
        for at in e["build"]:
            if not (0 <= at[0] < size and 0 <= at[1] < 12 and 0 <= at[2] < size):
                sys.exit("%s: %s is outside the plate" % (uid, at))
        for kind, *args in e["steps"]:
            if kind not in ACTS or not ACTS[kind][0] <= len(args) <= ACTS[kind][1]:
                sys.exit("%s: bad step %r" % (uid, (kind, *args)))
            if kind in ("click", "set", "swap", "tank") and args[0] not in e["build"]:
                sys.exit("%s: %r works on %s, where nothing is built" % (uid, kind, args[0]))
    ids = [e["id"] for e in STEPS] + [s["id"] for s in SCENES] + [m["id"] for m in MACHINES] + [e["id"] for e in GENERATORS] + [e["id"] for e in SENSORS]
    if len(set(ids)) != len(ids):
        sys.exit("two Ponder scenes with one id: %s" % sorted({i for i in ids if ids.count(i) > 1}))
    return STEPS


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
