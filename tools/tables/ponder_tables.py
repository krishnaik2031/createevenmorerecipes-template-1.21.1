"""Ponder scenes of the trolley, plate, network, instrument, farm and drive tables, as entries of scenes_table.py, so that
those tables need no scene by hand (ponder_scenes.all_steps adds them). An entry may say "ponder": False. Standard library only.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from attachments_table import ATTACHMENTS  # noqa: E402
from drives_table import DRIVES  # noqa: E402
from farm_table import FARMS  # noqa: E402
from instruments_table import INSTRUMENTS  # noqa: E402
from networks_table import NETWORKS  # noqa: E402
from trolleys_table import TROLLEYS  # noqa: E402

MOTOR = "create:creative_motor"


def name_of(e, key="name", uid="id"):
    return e.get(key) or " ".join(w.capitalize() for w in e[uid].split("_"))


def scene(uid, heading, build, steps, of=None):
    return {"id": uid, "title": heading, "for": of or [uid], "build": build, "steps": steps}


def rail(*sides):
    return ("overhead_rail", {side: True for side in sides})


def said(e, at):
    return ("text", at, e["info"])


def trolley(e):
    uid, kind, name = e["id"], e["kind"], name_of(e)
    if kind == "trolley":
        build = {(0, 1, 2): ("minecraft:chest", {"facing": "east"}), (1, 1, 2): ("loading_station", {"facing": "west", "mode": "load", "east": True}),
                 (2, 1, 2): rail("west", "east"), (3, 1, 2): rail("west")}
        return scene(uid, "Running the " + name, build, [
            ("show", ((0, 1, 2), (3, 1, 2))), ("wait", 10),
            ("click", (2, 1, 2), uid), ("text", (2, 1, 2), e["info"]),
            ("text", (1, 1, 2), "A Loading Station fills it on the way; it carries %d slots." % e["slots"])])
    if kind == "station":
        part = (uid, {"facing": "west", "mode": "load", "east": True})
        build = {(0, 1, 2): ("minecraft:chest", {"facing": "east"}), (1, 1, 2): part, (2, 1, 2): rail("west", "east"), (3, 1, 2): rail("west")}
        steps = [("show", ((0, 1, 2), (3, 1, 2))), ("wait", 10), said(e, (1, 1, 2)),
                 ("text", (1, 1, 2), "It loads %d stacks every %g seconds." % (e["stacks"], e["interval"] / 20), "input"),
                 ("set", (1, 1, 2), {"mode": "unload"}), ("text", (1, 1, 2), "A wrench turns it to unloading.", "output")]
        return scene(uid, "Loading with the " + name, build, steps)
    sides = ("west", "east", "south") if kind == "sorter" else ("west", "east")
    part = (uid, {side: True for side in sides})
    build = {(1, 1, 2): rail("east"), (2, 1, 2): part, (3, 1, 2): rail("west")}
    if kind == "sorter":
        part[1]["output"] = "south"
        build[(2, 1, 3)] = rail("north")
    steps = [("show", ((1, 1, 2), (3, 1, 3 if kind == "sorter" else 2))), ("wait", 10), said(e, (2, 1, 2)),
             ("text", (2, 1, 3) if kind == "sorter" else (2, 1, 2),
              "Matching trolleys leave by the marked side; mark it with a wrench." if kind == "sorter"
              else "It sits in the rail and acts on the trolleys that match its rule.", "output")]
    return scene(uid, "Routing with the " + name if kind == "sorter" else "Controlling a rail with the " + name, build, steps)


# gauge: a casing stands in, an empty Factory Gauge is invisible
HOSTS = {"vault": ("create:item_vault", {"axis": "x"}), "link": ("create:stock_link", {"face": "floor", "facing": "north"}),
         "gauge": "create:andesite_casing",
         "inventory": ("minecraft:barrel", {"facing": "up"}),
         "tank": "create:fluid_tank", "machine": "ingot_rolling_mill"}


def attachment(e):
    uid, name = e["id"], name_of(e)
    build = {(2, 1, 2): HOSTS[e["host"]], (2, 1, 1): (uid, {"facing": "south"})}
    steps = [("show", (2, 1, 2)), ("wait", 10), ("show", (2, 1, 1), "south"), ("text", (2, 1, 1), e["info"]),
             ("text", (2, 1, 2), ("The casing stands for a Factory Gauge. " if e["host"] == "gauge" else "")
              + "It is placed against its host, and shows the fill on a comparator and in goggles."),
             ("text", (2, 1, 1), "A redstone signal %s." % ("throws a stack out" if "eject" in e["does"] else "pauses it"), "red")]
    return scene(uid, "Extending storage with the " + name if e["host"] != "machine" else "Extending a machine with the " + name, build, steps)


def network(e):
    uid, carries, name = e["id"], e["carries"], name_of(e)
    if carries == "cold":
        build = {(0, 1, 2): ("cold_plate", {"cold": "frozen"})}
        build.update({(x, 1, 2): (uid, {"cold": "frozen"}) for x in (1, 2, 3)})
        return scene(uid, "Carrying cold with the " + name, build, [
            ("show", (0, 1, 2)), ("text", (0, 1, 2), "A cold source starts the line."), ("show", ((1, 1, 2), (3, 1, 2)), "west"),
            ("text", (2, 1, 2), e["info"]),
            ("text", (3, 1, 2), "Machines beside it are cooled, up to %d blocks from the source." % e["reach"], "blue")])
    port = e["port"]
    if carries == "heat":
        build = {(1, 1, 2): ("create:blaze_burner", {"blaze": "kindled"}), (1, 2, 2): (uid, {"down": True, "east": True}),
                 (2, 2, 2): (uid, {"west": True, "east": True}), (3, 2, 2): (uid, {"west": True, "up": True}),
                 (3, 3, 2): (port, {"blaze": "kindled"})}
        return scene(uid, "Carrying heat with the " + name, build, [
            ("show", (1, 1, 2)), ("show", ((1, 2, 2), (3, 2, 2))), ("text", (2, 2, 2), e["info"]), ("show", (3, 3, 2)),
            ("text", (3, 3, 2), "The vent heats what stands on it like the burner does.", "green"),
            ("text", (2, 2, 2), "The line reaches %d pieces." % e["reach"])], [uid, port])
    host = ("minecraft:barrel", {"facing": "up"}) if carries != "redstone" else "minecraft:redstone_block"
    sink = host if carries != "redstone" else ("minecraft:redstone_lamp", {"lit": False})
    if carries != "redstone" and carries[0] == "fluid":
        host = sink = "create:fluid_tank"
    build = {(0, 1, 2): host, (1, 1, 2): (port, {"facing": "west", "out": False, "east": True}),
             (2, 1, 2): (uid, {"west": True, "east": True}), (3, 1, 2): (port, {"facing": "east", "out": True, "west": True}), (4, 1, 2): sink}
    return scene(uid, "Connecting with the " + name, build, [
        ("show", ((0, 1, 2), (4, 1, 2))), ("wait", 10), ("text", (2, 1, 2), e["info"]),
        ("text", (1, 1, 2), "A port takes from the block it is placed against.", "input"),
        ("text", (3, 1, 2), "A wrench turns a port into a giving one.", "output")], [uid, port])


def instrument(e):
    uid, name = e["id"], name_of(e)
    if e["mount"] == "wall":
        build = {(2, 1, 2): "minecraft:barrel", (2, 1, 1): (uid, {"facing": "north"})}
        return scene(uid, "Reading with the " + name, build, [
            ("show", (2, 1, 2)), ("show", (2, 1, 1), "south"), ("text", (2, 1, 1), e["info"]),
            ("text", (2, 1, 1), "It drives a comparator, goggles and Display Links.", "red")])
    build = {(1, 1, 2): (MOTOR, {"facing": "east"}), (2, 1, 2): (uid, {"axis": "x", "lit": False}), (3, 1, 2): ("create:shaft", {"axis": "x"})}
    line = ((1, 1, 2), (3, 1, 2))
    return scene(uid, "Reading a shaft with the " + name, build, [
        ("show", line), ("spin", line, 64), ("text", (2, 1, 2), e["info"]),
        ("text", (2, 1, 2), "It drives a comparator, goggles and Display Links.", "red")])


def farm(e):
    uid, name, kind = e["id"], name_of(e), e["works"][0]
    build = {(2, 0, 2): (MOTOR, {"facing": "up"}), (2, 1, 2): uid}
    steps = [("show", (2, 1, 2)), ("spin", ((2, 0, 2), (2, 1, 2)), 64), ("text", (2, 1, 2), e["info"])]
    if kind == "harvest":
        build.update({(3, 0, 2): "minecraft:farmland", (3, 1, 2): ("minecraft:wheat", {"age": "7"})})
        steps += [("show", (3, 1, 2)), ("text", (3, 1, 2), "Ripe plants in reach give their drops and start over.", "green")]
    elif kind == "stalks":
        build.update({(3, 0, 2): "minecraft:sand", (3, 1, 2): "minecraft:sugar_cane", (3, 2, 2): "minecraft:sugar_cane"})
        steps += [("show", ((3, 1, 2), (3, 2, 2))), ("hide", (3, 2, 2)), ("text", (3, 1, 2), "The lowest block stays to grow again.", "green")]
    elif kind == "plant":
        soil = e["works"][1]
        build[(3, 0, 2)] = "minecraft:farmland" if soil.startswith("#") else soil
        steps += [("click", (2, 1, 2), "minecraft:wheat_seeds"), ("text", (3, 0, 2), "It plants its seeds on free spots above this soil.", "green")]
    else:
        steps += [("text", (2, 1, 2), "Every adult in reach gives its product from time to time.", "green")]
    steps.append(("text", (2, 1, 2), "A shaft drives it from below; a faster one reaches further."))
    return scene(uid, "Farming with the " + name, build, steps, [uid, "compressed_" + uid])


def drive(e):
    uid, mode, name = e["id"], e["mode"], name_of(e)
    first = e.get("values", [1])[0]
    rule = e.get("rule")
    rule = rule[0] if isinstance(rule, tuple) else rule
    out = max(-256, min(256, int(64 * first))) if mode == "ratio" else min(64, int(first)) if mode == "governor" else 64
    build = {(0, 1, 2): (MOTOR, {"facing": "east"}), (1, 1, 2): ("create:shaft", {"axis": "x"}),
             (2, 1, 2): (uid, {"axis": "x", "powered": False, "active": False}), (3, 1, 2): ("create:shaft", {"axis": "x"}),
             (4, 1, 2): ("create:cogwheel", {"axis": "x"})}
    before, after = ((0, 1, 2), (2, 1, 2)), ((3, 1, 2), (4, 1, 2))
    steps = [("show", ((0, 1, 2), (4, 1, 2))), ("wait", 10), ("spin", before, 64), ("spin", after, out), ("text", (2, 1, 2), e["info"])]
    if mode == "ratio":
        steps.append(("text", (3, 1, 2), "Here 64 RPM goes in and %d RPM comes out." % out, "output"))
        if e.get("redstone", "reverse") != "none":
            stop = e.get("redstone") == "stop"
            steps += [("set", (2, 1, 2), {"powered": True, "active": True}), ("spin", after, 0 if stop else -out),
                      ("text", (2, 1, 2), "A redstone signal %s." % ("stops the output" if stop else "reverses it"), "red")]
    elif mode == "governor":
        steps.append(("text", (3, 1, 2), "A faster input is held down to the limit on its value box.", "output"))
    else:
        limit = e["rule"][1] if isinstance(e["rule"], tuple) else 0
        opens = {"powered": "It opens on a redstone signal.", "!powered": "It stays open until it has a redstone signal.",
                 "faster": "It opens while the input runs above %d RPM." % limit, "slower": "It opens while the input runs below %d RPM." % limit,
                 "overloaded": "It opens when the network is stressed to %d%%; a redstone pulse closes it." % limit}[rule]
        steps += [("set", (2, 1, 2), {"active": True}), ("spin", after, 0), ("text", (2, 1, 2), opens, "red")]
    return scene(uid, "Driving shafts with the " + name, build, steps)


TABLES = ((TROLLEYS, trolley), (ATTACHMENTS, attachment), (NETWORKS, network), (INSTRUMENTS, instrument), (FARMS, farm), (DRIVES, drive))


def scenes():
    return [make(e) for table, make in TABLES for e in table if e.get("ponder", True)]
