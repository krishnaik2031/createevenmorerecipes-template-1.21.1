#!/usr/bin/env python3
"""Sifting Industry chat 2: Mesh Loom recipes (weaving / repair / wax / gild, read from the mesh crafting recipes and the
repair map), the Mesh Loom / Mesh Rack / Hand Sieve models, loot, crafting recipes, advancements, tags and lang.

Usage (from the repo root): python3 tools/sifting/gen_mesh_upkeep.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import genlib as g

MESHES = ["string", "netting", "iron", "bronze", "cast_iron", "steel", "titanium", "blazesteel", "cryosteel",
          "coarse", "fine", "magnetic", "silk"]
HAND = ["string", "netting", "iron", "coarse", "fine"]


def crafting(mesh):
    folder = "crafting/foundry" if mesh == "cast_iron" else "crafting"
    return json.loads((g.RECIPES / folder / ("%s_mesh.json" % mesh)).read_text())


def repair_materials():
    source = (g.JAVA / "hardware/HardwareRepairs.java").read_text()
    found = re.findall(r'Map\.entry\(mod\("(\w+_mesh)"\), (mod|ResourceLocation\.withDefaultNamespace)\("(\w+)"\)\)', source)
    return {name: (item if kind == "mod" else "minecraft:" + item) for name, kind, item in found}


def recipes():
    materials = repair_materials()
    for mesh in MESHES:
        name = mesh + "_mesh"
        recipe = crafting(mesh)
        cells = "".join(recipe["pattern"])
        keys = sorted((k for k in recipe["key"]), key=lambda k: -cells.count(k))
        ingredients = []
        for key in keys:
            count = cells.count(key) - (1 if key in keys[:2] else 0)
            ingredients += [recipe["key"][key]] * count
        g.processing("mesh_weaving", "mesh_weaving/%s" % name, ingredients, [name], time=200)
        g.processing("mesh_weaving", "mesh_weaving/repair_%s" % name, [name, materials[name]], [name], time=80)
        g.processing("mesh_weaving", "mesh_weaving/wax_%s" % name, [name] + ["minecraft:honeycomb"] * 4, [name], time=100)
        g.processing("mesh_weaving", "mesh_weaving/gild_%s" % name, [name] + ["create:golden_sheet"] * 4, [name], time=100)


# ---- Models ---------------------------------------------------------------------------------------------------------

CASING, WOOD, PLANKS = "create:block/andesite_casing", "minecraft:block/stripped_spruce_log", "minecraft:block/spruce_planks"
THREAD = "%s:block/mechanical_loom/thread" % g.MOD


def model(name, textures, elements):
    g.write_model(name, {"parent": "minecraft:block/block", "textures": textures, "elements": elements})


def models():
    frame = [g.box([0, 0, 0], [16, 3, 16], "#casing"),
             g.box([1, 3, 6], [3, 14, 10], "#wood"), g.box([13, 3, 6], [15, 14, 10], "#wood"),
             g.box([1, 14, 6], [15, 16, 10], "#wood")]
    frame += [g.box([x, 3, 7.5], [x + 0.5, 14, 8.5], "#thread") for x in (4, 5.5, 7, 8.5, 10, 11.5)]
    beater = [g.box([4, 3.5, 7], [12, 5, 9], "#wood"), g.box([7, 3, 7], [9, 6, 9], "#casing")]
    textures = {"casing": CASING, "wood": WOOD, "thread": THREAD, "particle": CASING}
    model("block/mesh_loom/block", textures, frame)
    model("block/mesh_loom/beater", textures, beater)
    model("block/mesh_loom/item", textures, frame + beater)

    rack = [g.box([0, 0, 14], [16, 16, 16], "#planks"),
            g.box([0, 0, 11], [1, 16, 14], "#wood"), g.box([15, 0, 11], [16, 16, 14], "#wood"),
            g.box([1, 1, 12], [15, 2, 14], "#wood"), g.box([1, 8, 12], [15, 9, 14], "#wood")]
    model("block/mesh_rack/block", {"planks": PLANKS, "wood": WOOD, "particle": PLANKS}, rack)

    sieve = [g.box([x, 0, z], [x + 2, 8, z + 2], "#wood") for x in (1, 13) for z in (1, 13)]
    sieve += [g.box([0, 8, 0], [16, 11, 2], "#planks"), g.box([0, 8, 14], [16, 11, 16], "#planks"),
              g.box([0, 8, 2], [2, 11, 14], "#planks"), g.box([14, 8, 2], [16, 11, 14], "#planks")]
    model("block/hand_sieve/block", {"planks": PLANKS, "wood": WOOD, "particle": PLANKS}, sieve)

    g.cube_blockstate("mesh_loom")
    g.cube_blockstate("hand_sieve")
    g.facing_blockstate("mesh_rack")
    g.block_item("mesh_loom", "%s:block/mesh_loom/item" % g.MOD)
    g.block_item("mesh_rack")
    g.block_item("hand_sieve")


# ---- Data -----------------------------------------------------------------------------------------------------------

def advancement(name, icon, parent, items):
    g.write_json(g.DATA / ("advancement/workshop/%s.json" % name), {
        "display": {"icon": {"id": g.ref(icon)},
                    "title": {"translate": "advancements.%s.workshop.%s.title" % (g.MOD, name)},
                    "description": {"translate": "advancements.%s.workshop.%s.description" % (g.MOD, name)},
                    "frame": "task", "show_toast": True, "announce_to_chat": True, "hidden": False},
        "parent": g.ref(parent),
        "criteria": {key: {"trigger": "minecraft:inventory_changed", "conditions": {"items": [predicate]}}
                     for key, predicate in items.items()},
        "requirements": [list(items)]})


def data():
    for block in ("mesh_loom", "mesh_rack", "hand_sieve"):
        g.loot(block)
    g.shaped("crafting/mesh_loom", ["TTT", "PCP", " M "],
             {"T": "minecraft:string", "P": "#minecraft:planks", "C": "create:andesite_casing", "M": "andesite_mechanism"},
             "mesh_loom")
    g.shaped("crafting/mesh_rack", ["SSS", "PPP", "S S"], {"S": "#c:rods/wooden", "P": "#minecraft:planks"}, "mesh_rack")
    g.shaped("crafting/hand_sieve", ["P P", "PTP", "S S"],
             {"P": "#minecraft:planks", "T": "minecraft:string", "S": "#c:rods/wooden"}, "hand_sieve")
    g.tag("minecraft:block/mineable/axe", ["mesh_loom", "mesh_rack", "hand_sieve"])
    g.own_tag("item/hand_sieve_meshes", [m + "_mesh" for m in HAND])
    advancement("hand_sieve", "hand_sieve", "workshop/root", {"hand_sieve": {"items": g.ref("hand_sieve")}})
    advancement("mesh_loom", "mesh_loom", "workshop/sifter", {"mesh_loom": {"items": g.ref("mesh_loom")}})
    advancement("coated_mesh", "iron_mesh", "workshop/mesh_loom", {
        "%s_%s" % (coating, mesh): {"items": g.ref(mesh + "_mesh"),
                                    "components": {"%s:mesh_coating" % g.MOD: coating}}
        for coating in ("waxed", "gilded") for mesh in MESHES})


def lang():
    key = "block.%s." % g.MOD
    info = "%s.info.workshop." % g.MOD
    adv = "advancements.%s.workshop." % g.MOD
    entries = {key + "mesh_loom": "Mesh Loom", key + "mesh_rack": "Mesh Rack", key + "hand_sieve": "Hand Sieve"}
    entries.update(g.tooltip(key + "mesh_loom", "Weaves, repairs and coats sifter meshes.",
                             ("When powered", "Works on the meshes and materials put into it.")))
    entries.update(g.tooltip(key + "mesh_rack", "Holds six spare meshes.",
                             ("Next to a Kinetic Sifter", "Refits the Sifter when its mesh breaks.")))
    entries.update(g.tooltip(key + "hand_sieve", "Sifting by hand, before Bronze.",
                             ("When clicked", "Shake it with an empty hand to sift.")))
    entries.update({
        g.MOD + ".recipe.mesh_weaving": "Mesh Weaving",
        g.MOD + ".mesh_coating.waxed": "Waxed: wears half as fast",
        g.MOD + ".mesh_coating.gilded": "Gilded: better non-metal finds",
        g.MOD + ".hand_sieve.no_mesh": "Fit a String, Netting, Iron, Coarse or Fine Mesh first",
        g.MOD + ".hand_sieve.no_material": "Load something this mesh can sift",
        info + "mesh_loom": "The Mesh Loom (4 SU/RPM) weaves meshes with one rod and one wire fewer than a crafting table."
            " With a worn mesh and its Trip Anvil repair part it restores half the durability per part. 4 Honeycomb wax"
            " a mesh: half of all wear is skipped. 4 Golden Sheets gild it: non-metal chances are x1.25. A mesh holds one"
            " coating; repairs keep it and its enchantments.",
        info + "mesh_rack": "Click with a mesh to hang it (6 hooks), with an empty hand to take one back. Pipes and"
            " funnels work too. When the mesh of a Sifter touching the rack breaks, the same kind of mesh is taken from"
            " the rack.",
        info + "hand_sieve": "Click with a String, Netting, Iron, Coarse or Fine Mesh, then with gravel, sand, dirt or"
            " another sifting material, then 6 times with an empty hand per item. It uses the dry sifting recipes. Sneak"
            " and click with an empty hand to take everything out.",
        adv + "hand_sieve.title": "Shake It Yourself", adv + "hand_sieve.description": "Make a Hand Sieve",
        adv + "mesh_loom.title": "Weaver's Workshop", adv + "mesh_loom.description": "Make a Mesh Loom",
        adv + "coated_mesh.title": "A Finer Finish", adv + "coated_mesh.description": "Wax or gild a mesh",
    })
    g.lang(entries)


recipes()
models()
data()
lang()
