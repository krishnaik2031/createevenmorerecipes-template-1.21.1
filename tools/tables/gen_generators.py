#!/usr/bin/env python3
"""Writes the power sources of generators_table.py (format there) on workshop/generator/GeneratorKit."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from generators_table import GENERATORS  # noqa: E402
from tables_common import Owned, check_fluid, check_keys, g, names, one, shown, title, write_text  # noqa: E402
import art  # noqa: E402  (tools/art.py; tables_common puts tools/ on the path)

JAVA = g.ROOT / "src/main/java/com/more_recipes/even_more_recipes/workshop/generator/GeneratedGenerators.java"
TEX = "block/generators/"
FACTOR = 4  # GeneratorSpec.COMPRESSED_FACTOR
BODY = [((0, 0, 0), (16, 4, 16), "#side"), ((1, 4, 2), (15, 14, 15), "#drum"), ((0, 14, 0), (16, 16, 16), "#side"),
        ((3, 4, 0), (13, 14, 2), "#front")]
METALS = {"cast_iron": (92, 95, 102), "bronze": (176, 122, 62), "steel": (128, 138, 150)}


def fuels(e):
    return e["fuel"] if isinstance(e["fuel"], list) else [e["fuel"]]


def front(metal, accent, lit):
    """A fire door: a dark window behind three bars, glowing when it runs."""
    img = art.casing(metal, accent, False)
    for y in range(4, 12):
        for x in range(4, 12):
            glow = ((255, 190, 80), (240, 130, 40), (200, 80, 30))[(x * 3 + y * 5) % 3] if lit else (28, 26, 28)
            img.putpixel((x, y), (art.shade(metal, 0.5) if x in (5, 8, 10) else glow) + (255,))
    return img


def assets(owned, e, name, compressed):
    metal, accent = METALS[e["look"][0]], e["look"][1]
    images = {"side": art.casing(metal, accent, compressed), "drum": art.ribbed(metal, accent, compressed),
              "front": front(metal, accent, False), "front_lit": front(metal, accent, True)}
    for part, img in images.items():
        g.save_texture("%s%s_%s" % (TEX, name, part), img)
        owned.file(g.ASSETS / ("textures/%s%s_%s.png" % (TEX, name, part)))
    for model in ("block", "lit"):
        ref = {p: "%s:%s%s_%s" % (g.MOD, TEX, name, "front_lit" if p == "front" and model == "lit" else p) for p in ("side", "drum", "front")}
        g.write_model("block/%s/%s" % (name, model), {"parent": "minecraft:block/block", "textures": {**ref, "particle": ref["side"]},
                                                      "elements": [g.box(*b) for b in BODY]})
        owned.file(g.ASSETS / ("models/block/%s/%s.json" % (name, model)))
    g.write_json(g.ASSETS / ("blockstates/%s.json" % name), {"variants": {
        "facing=%s,lit=%s" % (side, lit): {"model": "%s:block/%s/%s" % (g.MOD, name, "lit" if lit == "true" else "block"), **({"y": y} if y else {})}
        for side, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)) for lit in ("false", "true")}})
    g.block_item(name)
    g.loot(name)
    owned.file(g.ASSETS / ("blockstates/%s.json" % name), g.ASSETS / ("models/item/%s.json" % name),
               g.DATA / ("loot_table/blocks/%s.json" % name))
    owned.tag("minecraft:block/mineable/pickaxe", name)


def crafting(owned, e):
    uid, metal = e["id"], e["look"][0]
    pattern, key = e["craft"]
    g.shaped("crafting/generators/" + uid, pattern, {k: one(v) for k, v in key.items()}, uid)
    g.shaped("crafting/generators/compressed_" + uid, ["GMG", "SBS", "GSG"], {
        "G": "#%s:gated/gears/%s" % (g.MOD, metal), "M": one(e.get("mechanism", "thermal_mechanism")), "S": metal + "_sheet_block",
        "B": uid}, "compressed_" + uid)
    owned.file(*(g.RECIPES / ("crafting/generators/%s%s.json" % (p, uid)) for p in ("", "compressed_")))


def spec(e):
    out = "GeneratorSpec.of(%d, %g)" % (e["rpm"], e["su"])
    for fuel in fuels(e):
        if fuel == "heat":
            out += ".runsOnHeat()"
        elif fuel[0] == "any":
            out += ".burnsAnyFuel(%d)" % fuel[1]
        elif fuel[0] == "fluid":
            out += '.burnsFluid("%s", %d)' % (ref(fuel[1]), fuel[2])
        else:
            out += '.burnsItem("%s", %d)' % (ref(fuel[0]), fuel[1])
    return out + (".withTank(%d)" % e["tank"] if "tank" in e else "")


def ref(name):
    return "#" + g.ref(name[1:]) if name.startswith("#") else g.ref(name)


def info(e, factor, known):
    said = []
    for fuel in fuels(e):
        if fuel == "heat":
            said.append("the heat of a burner below (superheated: twice the speed)")
        elif fuel[0] == "any":
            said.append("any furnace fuel, for 1/%d of its burn time" % (fuel[1] * factor))
        elif fuel[0] == "fluid":
            said.append("%s a second" % shown((fuel[1], fuel[2] * factor), known))
        else:
            said.append("%s (%g seconds each)" % (shown(fuel[0], known), fuel[1] / factor / 20))
    return ("%s Runs on %s. Gives %s SU at %d RPM (%g SU per RPM), from the shaft at the back. A redstone signal stops it."
            % (e["info"], " or ".join(said), format(int(e["su"] * factor * e["rpm"]), ","), e["rpm"], e["su"] * factor))


def java():
    rows = "".join('        GeneratorKit.generator("%s", %s, MapColor.%s);\n' % (e["id"], spec(e), e.get("map", "METAL")) for e in GENERATORS)
    return """package com.more_recipes.even_more_recipes.workshop.generator;
%s
/** Generated by tools/tables/gen_generators.py: never edit by hand, add an entry to tools/tables/generators_table.py instead. */
public final class GeneratedGenerators {

    private GeneratedGenerators() {}

    /** Registers everything; called once by the mod constructor. */
    public static void init() {
%s    }
}
""" % ("\nimport net.minecraft.world.level.material.MapColor;\n" if rows else "", rows)


def main():
    owned = Owned(HERE / "generated_generators.json", __file__, g.TOOLS / "art.py")
    labels = {"block.%s.%s" % (g.MOD, e["id"]): e.get("name", title(e["id"])) for e in GENERATORS}
    known = {**names(), **labels}
    for e in GENERATORS:
        check_keys(e, {"id", "rpm", "su", "fuel", "look", "craft", "info"}, {"name", "tank", "mechanism", "map", "ponder"})
        uid, key = e["id"], "block.%s.%s" % (g.MOD, e["id"])
        if e["look"][0] not in METALS:
            sys.exit("%s: metals are %s" % (uid, " ".join(METALS)))
        fuels = e["fuel"] if isinstance(e["fuel"], list) else [e["fuel"]]
        for fuel in fuels:
            if fuel[0] == "fluid":
                check_fluid(e["id"], ref(fuel[1]))
        owned.new(uid, e, key)
        for name, factor in ((uid, 1), ("compressed_" + uid, FACTOR)):
            assets(owned, e, name, factor > 1)
            owned.lang({"block.%s.%s" % (g.MOD, name): ("Compressed " if factor > 1 else "") + labels[key], **g.info(name, info(e, factor, known))})
        crafting(owned, e)
    write_text(JAVA, java())
    gone = owned.finish()
    subprocess.run([sys.executable, str(HERE / "gen_machine_ponder.py")], check=True)  # their Ponder scenes (ponder_power.py)
    print("%d generators, %d removed" % (len(GENERATORS), gone))


if __name__ == "__main__":
    main()
