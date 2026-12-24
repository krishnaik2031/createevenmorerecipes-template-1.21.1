#!/usr/bin/env python3
"""Plain processing machines from one entry each. Add an entry to MACHINES in machines_table.py (format there), run, done.

    python3 tools/tables/gen_machines.py             (needs Pillow)
    python3 tools/tables/gen_machines.py --art OUT   (a picture of the textures, nothing else)

Writes the registration (workshop/machine/kit/GeneratedMachines.java) and for the plain and Compressed machine textures, models,
blockstates, loot, crafting, processing recipes (recipe/<type>/machines/), tags and lang. When an entry changed it also runs
gen_supercompressed.py (the Supercompressed machine) and gen_machine_ponder.py (the Ponder scenes). A deleted entry removes
everything it wrote (machines_manifest.json).
"""

import re
import subprocess
import sys

from PIL import Image

from tables_common import HERE, Owned, g, inputs, names, one, parse, results, shade, shown, title, write_text
from machines_table import MACHINES

MANIFEST = HERE / "machines_manifest.json"
JAVA = g.JAVA / "workshop/machine/kit/GeneratedMachines.java"
TEX = "block/machines/"
METALS = {"cast_iron": (92, 95, 102), "bronze": (176, 122, 62), "steel": (128, 138, 150)}
# The frame gen_supercompressed.py recognises by its exact colours and recasts in the upgrade metal (its GOLD_FRAME)
GOLD_LIGHT, GOLD_DARK, GOLD_RIVET = (0xF2, 0xCC, 0x6A), (0x8E, 0x62, 0x18), (0xFF, 0xEE, 0xA0)
SHAPES = {
    "press": [((0, 0, 0), (16, 6, 16), "#side"), ((1, 6, 1), (3, 14, 3), "#drum"), ((13, 6, 13), (15, 14, 15), "#drum"),
              ((1, 6, 13), (3, 14, 15), "#drum"), ((13, 6, 1), (15, 14, 3), "#drum"), ((4, 7, 4), (12, 11, 12), "#drum"),
              ((0, 13, 0), (16, 16, 16), "#side")],
    "drum": [((0, 0, 0), (16, 5, 16), "#side"), ((1, 5, 3), (15, 15, 13), "#drum"), ((0, 5, 5), (1, 12, 11), "#side"),
             ((15, 5, 5), (16, 12, 11), "#side")],
    "hood": [((0, 0, 0), (16, 7, 16), "#side"), ((2, 7, 2), (14, 9, 14), "#drum"), ((0, 7, 14), (16, 13, 16), "#side"),
             ((0, 13, 0), (16, 16, 16), "#side")],
    "hopper": [((0, 0, 0), (16, 9, 16), "#side"), ((2, 9, 2), (14, 12, 14), "#drum"), ((0, 12, 0), (16, 16, 3), "#side"),
               ((0, 12, 13), (16, 16, 16), "#side"), ((0, 12, 3), (3, 16, 13), "#side"), ((13, 12, 3), (16, 16, 13), "#side")],
    "tank": [((0, 0, 0), (16, 4, 16), "#side"), ((1, 4, 1), (15, 14, 15), "#drum"), ((0, 14, 0), (16, 16, 16), "#side")],
    "tower": [((0, 0, 0), (16, 4, 16), "#side"), ((3, 4, 3), (13, 13, 13), "#drum"), ((1, 7, 1), (15, 9, 15), "#side"),
              ((5, 13, 5), (11, 16, 11), "#side")],
    "bed": [((0, 0, 0), (16, 8, 16), "#side"), ((1, 8, 5), (15, 11, 11), "#drum"), ((0, 8, 1), (2, 14, 15), "#side"),
            ((14, 8, 1), (16, 14, 15), "#side")],
}


def grain(x, y):
    return 0.95 + 0.025 * ((x * 5 + y * 11) % 5)


def side(metal, accent, compressed):
    """Bolted casing with a band in the machine's colour; the Compressed one has the gold frame."""
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            edge_light, edge_dark = x == 0 or y == 0, x == 15 or y == 15
            if x in (0, 15) and y in (0, 15) and compressed:
                c = GOLD_RIVET
            elif edge_dark:
                c = GOLD_DARK if compressed else shade(metal, 0.55)
            elif edge_light:
                c = GOLD_LIGHT if compressed else shade(metal, 1.35)
            elif y in (6, 7, 8, 9):
                c = shade(accent, {6: 1.25, 9: 0.65}.get(y, 1.0) * grain(x, y) if y != 6 else 1.25)
            elif x in (2, 13) and y in (3, 12):
                c = shade(metal, 1.5)
            elif x in (2, 13) and y in (4, 13):
                c = shade(metal, 0.6)
            else:
                c = shade(metal, grain(x, y))
            img.putpixel((x, y), c + (255,))
    return img


def drum(metal, accent, compressed):
    """Ribbed inner body, a darker cut of the same metal with thin seams in the machine's colour."""
    img = Image.new("RGBA", (16, 16))
    body = shade(metal, 0.72 if not compressed else 0.6)
    for y in range(16):
        for x in range(16):
            rib = x % 4
            c = shade(accent, 0.8) if y in (2, 13) else shade(body, (1.18, 1.0, 0.92, 0.7)[rib])
            img.putpixel((x, y), c + (255,))
    return img


def block(owned, name, shape, metal, accent, compressed):
    tex = {"side": side(METALS[metal], accent, compressed), "drum": drum(METALS[metal], accent, compressed)}
    for part, img in tex.items():
        g.save_texture("%s%s_%s" % (TEX, name, part), img)
        owned.file(g.ASSETS / ("textures/%s%s_%s.png" % (TEX, name, part)))
    ref = {part: "%s:%s%s_%s" % (g.MOD, TEX, name, part) for part in tex}
    g.write_model("block/%s/block" % name, {
        "parent": "minecraft:block/block", "textures": {**ref, "particle": ref["side"]},
        "elements": [g.box(*b) for b in SHAPES[shape]]})
    g.block_item(name)
    g.loot(name)
    g.cube_blockstate(name)
    owned.file(g.ASSETS / ("models/block/%s/block.json" % name), g.ASSETS / ("models/item/%s.json" % name),
               g.ASSETS / ("blockstates/%s.json" % name), g.DATA / ("loot_table/blocks/%s.json" % name))
    owned.tag("minecraft:block/mineable/pickaxe", name)


def crafting(owned, m):
    uid, metal, mechanism = m["id"], m["metal"], m.get("mechanism", "thermal_mechanism")
    plate, gear = "#%s:gated/plates/%s" % (g.MOD, metal), "#%s:gated/gears/%s" % (g.MOD, metal)
    first, second = m["craft"]
    if isinstance(first, list):
        pattern, key = first, {k: one(v) for k, v in second.items()}
    else:
        pattern = ["CTC", "PMP", "CKC"]
        key = {"C": plate, "T": one(first), "P": one(second), "M": one(mechanism), "K": "create:shaft"}
    g.shaped("crafting/machines/" + uid, pattern, key, uid)
    g.shaped("crafting/machines/compressed_" + uid, ["GMG", "SBS", "GSG"],
             {"G": gear, "M": one(mechanism), "S": metal + "_sheet_block", "B": uid}, "compressed_" + uid)
    owned.file(*(g.RECIPES / ("crafting/machines/%s%s.json" % (p, uid)) for p in ("", "compressed_")))


def heated(m):
    return ".withHeat()" in m["layout"]


def info(m, known):
    """The JEI text: numbers and recipes come from the entry, so they cannot drift from the code."""
    text = "%s Kinetic (%g SU/RPM, shaft %s)." % (m["info"], m["stress"], "on top, heat from the block below" if heated(m) else "below")
    if len(m["recipes"]) <= 6:
        text += " Recipes: %s." % "; ".join("%s into %s" % (" and ".join(shown(i, known) for i in line[1]),
                                                             " and ".join(shown(r, known) for r in line[2]))
                                             for line in m["recipes"])
    return text


def java(machines):
    rows = ['    public static final MachineKit.Tiers %s =\n        MachineKit.machine("%s", "%s", MachineLayout.%s, %s, MapColor.%s);'
            % (m["id"].upper(), m["id"], m["type"][0], m["layout"], m["stress"], m.get("map", "METAL")) for m in machines]
    imports = """import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;

import net.minecraft.world.level.material.MapColor;

""" if machines else ""
    return """package com.more_recipes.even_more_recipes.workshop.machine.kit;

%s/** Generated by tools/tables/gen_machines.py: never edit by hand, add an entry to tools/tables/machines_table.py instead. */
public final class GeneratedMachines {

%s    private GeneratedMachines() {}

    /** Loading the class registers everything above. */
    public static void init() {}
}
""" % (imports, "".join(r + "\n\n" for r in rows))


def check(m):
    uid = m["id"]
    missing = {"type", "layout", "stress", "look", "metal", "craft", "recipes", "info"} - set(m)
    extra = set(m) - {"id", "type", "layout", "stress", "look", "metal", "craft", "recipes", "info", "name", "mechanism", "map",
                      "advancement", "ponder"}
    if missing or extra:
        sys.exit("%s: missing %s, unknown %s" % (uid, sorted(missing), sorted(extra)))
    if m["look"][0] not in SHAPES or m["metal"] not in METALS:
        sys.exit("%s: shapes are %s; metals %s" % (uid, " ".join(SHAPES), " ".join(METALS)))
    if not re.match(r"items\(\d+, \d+\)", m["layout"]):
        sys.exit("%s: the layout starts with items(in, out)" % uid)
    fluids = (".withInputTank(" in m["layout"]) + (".withSecondTank(" in m["layout"])
    if re.search(r"SecondTank.*InputTank", m["layout"]):
        sys.exit("%s: .withSecondTank() comes after .withInputTank()" % uid)
    for name, ins, outs, *extra in m["recipes"]:
        extra = extra[0] if extra else {}
        if set(extra) - {"time", "heat"} or extra.get("heat") not in (None, "heated", "superheated"):
            sys.exit("%s/%s: extra has \"time\" and \"heat\" (heated or superheated)" % (uid, name))
        if extra.get("heat") and not heated(m):
            sys.exit("%s/%s: a recipe with heat needs .withHeat() in the layout" % (uid, name))
        if sum(isinstance(i, tuple) for i in ins) > fluids:
            sys.exit("%s/%s: more fluids than input tanks (.withInputTank(mb), .withSecondTank(mb))" % (uid, name))
    if not m["recipes"]:
        sys.exit("%s: a machine needs at least one recipe" % uid)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--art":
        sheet = Image.new("RGBA", (16 * 12, 16))
        for n, (metal, colour) in enumerate(METALS.items()):
            for k, img in enumerate(f(colour, (70, 140, 190), c) for c in (False, True) for f in (side, drum)):
                sheet.paste(img, (16 * (n * 4 + k), 0))
        sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(sys.argv[2])
        return
    owned = Owned(MANIFEST, __file__)
    for m in MACHINES:
        check(m)
    labels = {"block.%s.%s" % (g.MOD, m["id"]): m.get("name", title(m["id"])) for m in MACHINES}
    known = {**names(), **labels}
    for m in MACHINES:
        uid, (kind, kind_title), key = m["id"], m["type"], "block.%s.%s" % (g.MOD, m["id"])
        owned.new(uid, m, key)
        shape, accent = m["look"]
        for name, compressed in ((uid, False), ("compressed_" + uid, True)):
            block(owned, name, shape, m["metal"], accent, compressed)
        crafting(owned, m)
        for name, ins, outs, *extra in m["recipes"]:
            path = "%s/machines/%s" % (kind, name)
            extra = extra[0] if extra else {}
            g.processing(kind, path, inputs(ins), results(outs), time=extra.get("time", 100), heat=extra.get("heat"))
            owned.file(g.RECIPES / (path + ".json"))
        owned.lang({key: labels[key], "block.%s.compressed_%s" % (g.MOD, uid): "Compressed " + labels[key],
                    "%s.recipe.%s" % (g.MOD, kind): kind_title, "%s.info.machine.%s" % (g.MOD, uid): info(m, known)})
        if "advancement" in m:
            path, parent, head, text, *frame = m["advancement"]
            owned.lang(g.advancement(path, uid, parent, head, text, frame=frame[0] if frame else "task"))
            owned.file(g.DATA / ("advancement/%s.json" % path))
        # gen_supercompressed.py writes these but never deletes: owned here so that they go with the entry
        sup = "supercompressed_" + uid
        metal = {"cast_iron": "fortified_steel", "bronze": "titanium", "steel": "blazesteel"}[m["metal"]]
        owned.file(g.ASSETS / ("models/block/%s/block.json" % sup), g.ASSETS / ("models/item/%s.json" % sup),
                   g.ASSETS / ("blockstates/%s.json" % sup), g.DATA / ("loot_table/blocks/%s.json" % sup),
                   g.RECIPES / ("crafting/%s.json" % sup),
                   *(g.ASSETS / ("textures/block/supercompressed/%s/machines_compressed_%s_%s.png" % (metal, uid, part))
                     for part in ("side", "drum")))
        owned.current["tags"].append(["minecraft:block/mineable/pickaxe", g.ref(sup)])
        owned.current["lang"] += ["block.%s.%s" % (g.MOD, sup), "block.%s.%s.tooltip.summary" % (g.MOD, sup),
                                  "%s.info.supercompressed.%s" % (g.MOD, sup)]
    write_text(JAVA, java(MACHINES))
    changed = owned.changed()
    kept = {k for e in owned.new_entries.values() for k in e["lang"]}
    owned.lang_entries.update({k: v for k, v in known.items() if k in kept and k not in owned.lang_entries})
    gone = owned.finish()
    if changed:
        for script in ("supercompressed/gen_supercompressed.py", "tables/gen_machine_ponder.py"):
            subprocess.run([sys.executable, str(g.TOOLS / script)], check=True)
    print("%d machines, %d removed" % (len(MACHINES), gone))


if __name__ == "__main__":
    main()
