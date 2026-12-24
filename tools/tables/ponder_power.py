"""Ponder scenes of the power sources (generators_table.py) and redstone devices (sensors_table.py): the Java method and the
structure of each, filled in from the table entry alone. Standard library only. An entry may say "ponder": False (write the scene by
hand) or "ponder": {"title": "...", "extra": ["More text."]}. Used by gen_machine_ponder.py and tools/ponder/generated_machines.py.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from generators_table import GENERATORS  # noqa: E402
from sensors_table import SENSORS  # noqa: E402


def camel(name):
    head, *rest = name.split("_")
    return head + "".join(w.capitalize() for w in rest)


def title(uid):
    return " ".join(w.capitalize() for w in uid.split("_"))


def entries(table):
    """(entry, its "ponder" overrides) of every entry that gets a scene."""
    out = []
    for e in table:
        over = e.get("ponder", {})
        if over is False:
            continue
        if set(over) - {"title", "extra"}:
            sys.exit('%s: "ponder" takes "title" and "extra", or False' % e["id"])
        out.append((e, over))
    return out


def scene_ids():
    """The blocks that get a scene here."""
    return [n for e, _ in entries(GENERATORS) for n in (e["id"], "compressed_" + e["id"])] + [e["id"] for e, _ in entries(SENSORS)]


def fuels(e):
    return e["fuel"] if isinstance(e["fuel"], list) else [e["fuel"]]


# --- structures (s is a gen_ponder_structures.Structure; h holds its helpers) ---------------------------------------

def generator_structure(e, h):
    used = fuels(e)
    y = 2 if "heat" in used else 1
    s = h.Structure(e["id"], 5, 4 if "heat" in used else 3, 5)
    if "heat" in used:
        h.burner(s, 2, 1, 2)
        s.put(3, 1, 2, "create:andesite_casing")
    s.put(2, y, 2, h.ours(e["id"]), facing="west", lit="false")
    s.put(3, y, 2, "create:shaft", axis="x")
    if any(f != "heat" and f[0] == "fluid" for f in used):
        h.pipe(s, 2, y, 3, "north", "south")
        h.tank(s, 2, y, 4)
        if "heat" in used:
            s.put(2, 1, 4, "create:andesite_casing")
    return s


def sensor_structure(e, h):
    s = h.Structure(e["id"], 5, 3, 5)
    s.put(2, 1, 2, h.ours(e["id"]), facing="south", power="0")
    s.put(1, 1, 2, "minecraft:redstone_lamp", lit="false")
    reads = e["reads"]
    if reads == "fluid":
        h.tank(s, 2, 1, 3)
    elif reads in ("speed", "stress"):
        s.put(2, 1, 3, "create:shaft", axis="y")
        h.motor(s, 2, 0, 3, "up")
    elif reads == "heat":
        h.burner(s, 2, 1, 3)
    elif reads == "cold":
        s.put(2, 1, 3, h.ours("cold_plate"), cold="frozen")
    elif reads == "running":
        s.put(2, 1, 3, h.ours("ingot_rolling_mill"))
        h.motor(s, 2, 0, 3, "up")
    elif reads == "items":
        s.put(2, 1, 3, "minecraft:barrel", facing="up")
    else:
        s.put(2, 1, 3, {"signal": "minecraft:redstone_block", "light": "minecraft:glowstone"}.get(reads, "minecraft:smooth_stone"))
    return s


def structures(h):
    """One builder per scene, as gen_ponder_structures.py wants them."""
    return ([lambda e=e: generator_structure(e, h) for e, _ in entries(GENERATORS)]
            + [lambda e=e: sensor_structure(e, h) for e, _ in entries(SENSORS)])


# --- scene methods --------------------------------------------------------------------------------------------------

def head(uid, heading, y):
    return """    public static void %s(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("%s", %s);
        scene.configureBasePlate(0, 0, 5);
        scene.world().showSection(util.select().layer(0), Direction.UP);
        BlockPos pos = util.grid().at(2, %d, 2);
        scene.idle(10);
""" % (camel(uid), uid, heading, y)


def show(selection, side="DOWN"):
    return "        scene.world().showSection(%s, Direction.%s);\n        scene.idle(10);\n" % (selection, side)


def at(x, y, z):
    return "util.select().position(%d, %d, %d)" % (x, y, z)


def generator(e, over, h):
    """h: q, text, stack, fluid and ref of gen_machine_ponder.py."""
    uid, used, rpm, su = e["id"], fuels(e), e["rpm"], e["su"]
    name = e.get("name") or title(uid)
    heat = "heat" in used
    y = 2 if heat else 1
    top, shaft = "util.vector().topOf(pos)", "util.vector().topOf(3, %d, 2)" % y
    out = head(uid, h.q(over.get("title") or "Making power with the " + name), y)
    if heat:
        out += show(at(2, 1, 2))
    out += show("util.select().position(pos)") + h.text(top, "The %s: %s" % (name, e["info"]))
    for fuel in used:
        if fuel == "heat":
            out += h.text("util.vector().blockSurface(util.grid().at(2, 1, 2), Direction.WEST)",
                          "It runs on the heat of the burner below. A superheated burner gives twice the speed.")
        elif fuel[0] == "fluid":
            out += show("util.select().fromTo(2, 1, 4, 2, %d, 4)" % y if heat else at(2, y, 4)) + show(at(2, y, 3), "NORTH")
            out += "        WorkshopSceneKit.tank(scene, util.grid().at(2, %d, 4), %s);\n" % (y, h.fluid((h.ref(fuel[1]), 4000)))
            out += h.text("util.vector().centerOf(2, %d, 3)" % y, "Pipe its fuel in, or fill it with a bucket.")
        else:
            if fuel[0] == "any":
                shown, words = "minecraft:coal", "Any furnace fuel drives it. Right-click it in, or feed it with hoppers and funnels."
            else:
                tag = fuel[0].startswith("#")
                shown = "minecraft:coal" if fuel[0] == "#minecraft:coals" else None if tag else fuel[0]
                words = "Right-click its fuel in, or feed it with hoppers and funnels."
            if shown:
                out += "        scene.overlay().showControls(%s, Pointing.DOWN, 40).rightClick().withItem(%s);\n        scene.idle(10);\n" % (
                    top, h.stack(shown))
            out += h.text(top, words)
    out += show(at(3, y, 2), "WEST")
    out += """        scene.world().setKineticSpeed(util.select().position(pos).add(util.select().position(3, %d, 2)), %d);
        scene.world().modifyBlock(pos, s -> s.setValue(BlockStateProperties.LIT, true), false);
        scene.effects().rotationSpeedIndicator(pos);
        scene.idle(20);
""" % (y, rpm)
    out += h.text(shaft, "It turns a shaft at its back at %d RPM, with %s stress units of capacity." % (rpm, format(int(su * rpm), ",")),
                  colour="FAST")
    out += h.text(top, "A redstone signal stops it. A comparator reads its fuel, and goggles show it.", colour="RED")
    for words in over.get("extra") or ():
        out += h.text(top, words)
    out += """        scene.world().setBlock(pos, block("%s").defaultBlockState()
            .setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.WEST)
            .setValue(BlockStateProperties.LIT, true), true);
        scene.world().setKineticSpeed(util.select().position(pos), %d);
        scene.idle(10);
""" % (h.ref("compressed_" + uid), rpm)
    out += h.text(top, "The Compressed %s has 4x the stress capacity, fuel use and tank." % name)
    return out + "        scene.markAsFinished();\n    }\n"


WATCH = {
    "signal": "It reads the redstone coming out of the block.",
    "fluid": "It reads how full the block's tanks are.",
    "items": "It reads how full the block's inventory is.",
    "speed": "It reads the block's speed: 15 at 256 RPM.",
    "stress": "It reads how much of the network's stress is in use. Overstressed reads 15.",
    "heat": "It reads heat: 5 heated, 10 superheated, 15 Ultra.",
    "cold": "It reads cold: 4 chilled, 8 frozen, 12 cryogenic, 15 absolute.",
    "running": "It gives 15 while the Workshop machine runs.",
    "light": "It reads the light level, 0 to 15.",
    "players": "It counts the players within %d blocks.",
    "monsters": "It counts the monsters within %d blocks.",
    "dropped_items": "It counts the dropped items within %d blocks.",
    "weather": "It reads the weather: 7 rain, 15 thunderstorm.",
}


def happen(e, h):
    """What changes in the world so that there is something to read."""
    reads, watched = e["reads"], "util.grid().at(2, 1, 3)"
    if reads == "fluid":
        return "        WorkshopSceneKit.tank(scene, %s, %s);\n" % (watched, h.fluid(("minecraft:water", 8000)))
    if reads == "items":
        return "        scene.overlay().showControls(util.vector().topOf(%s), Pointing.DOWN, 40).withItem(%s);\n" % (
            watched, h.stack("minecraft:iron_ingot"))
    if reads in ("speed", "stress", "running"):
        out = "        scene.world().setKineticSpeed(util.select().fromTo(2, 0, 3, 2, 1, 3), %d);\n" % (256 if reads == "speed" else 32)
        if reads == "running":
            out += "        WorkshopSceneKit.machineState(scene, %s, State.RUNNING);\n" % watched
        return out
    if reads == "monsters":
        return """        scene.world().createEntity(level -> {
            Zombie zombie = EntityType.ZOMBIE.create(level);
            zombie.setPos(3.5, 1, 1.5);
            return zombie;
        });
"""
    if reads == "dropped_items":
        return "        scene.world().createItemEntity(util.vector().centerOf(3, 2, 1), util.vector().of(0, 0, 0), %s);\n" % (
            h.stack("minecraft:iron_ingot"))
    return ""


def gives(e, h):
    how = e["gives"]
    if how == "analog":
        return "It passes the reading on as a signal of the same strength, 0 to 15."
    if how[0] == "switch":
        return "From %d of 15 on, it gives a full signal." % how[1]
    if how[0] == "pulse":
        return "Each time the reading reaches %d of 15, it gives one pulse of %g seconds." % (how[1], how[2] / 20)
    return "From %d of 15 on it gives a full signal, and keeps it for %g seconds after." % (how[1], how[2] / 20)


def sensor(e, over, h):
    uid, reads = e["id"], e["reads"]
    name = e.get("name") or title(uid)
    top, lamp = "util.vector().topOf(pos)", "util.vector().topOf(1, 1, 2)"
    out = head(uid, h.q(over.get("title") or "Watching with the " + name), 1)
    if reads in ("speed", "stress", "running"):
        out += show(at(2, 0, 3))
    out += show(at(2, 1, 3)) + show("util.select().position(pos)", "SOUTH")
    out += h.text(top, "Place the %s against the block it should watch. %s" % (name, e["info"]))
    words = WATCH[reads] % e.get("range", 8) if "%d" in WATCH[reads] else WATCH[reads]
    out += happen(e, h) + h.text("util.vector().topOf(2, 1, 3)", words)
    out += show(at(1, 1, 2), "EAST")
    power = """        scene.world().modifyBlock(pos, s -> s.setValue(BlockStateProperties.POWER, %d), false);
        scene.world().modifyBlock(util.grid().at(1, 1, 2), s -> s.setValue(BlockStateProperties.LIT, %s), false);
"""
    out += power % (15, "true") + "        scene.effects().indicateRedstone(pos);\n        scene.idle(10);\n"
    out += h.text(lamp, gives(e, h), colour="RED") + h.text(lamp, "Every side but the watched one gives the signal.")
    out += "        scene.overlay().showControls(%s, Pointing.DOWN, 40).rightClick();\n        scene.idle(10);\n" % top
    out += power % (0, "false") + h.text(top, "A click with an empty hand turns its signal inside out.")
    for words in over.get("extra") or ():
        out += h.text(top, words)
    return out + "        scene.markAsFinished();\n    }\n"


def scenes(h):
    """(method name, blocks, structure name, Ponder tag, Java method) of every scene."""
    out = [(camel(e["id"]), [e["id"], "compressed_" + e["id"]], e["id"], "KINETIC_SOURCES", generator(e, over, h))
           for e, over in entries(GENERATORS)]
    return out + [(camel(e["id"]), [e["id"]], e["id"], "REDSTONE", sensor(e, over, h)) for e, over in entries(SENSORS)]
