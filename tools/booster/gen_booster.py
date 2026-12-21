#!/usr/bin/env python3
"""Generates the Booster Fluids update's assets and data (stdlib + Pillow).

Usage (from the repo root):

    python3 tools/booster/gen_booster.py

One section per build chat (see guide/systems/booster-fluids.md). Textures, models, blockstates, item models, loot tables,
crafting recipes and the advancement tab `advancement/booster/` are written here; lang goes in with `tools/lang_add.py`,
the pickaxe tag with `tools/tag_add.py`, hand-written recipes (chilling) are not touched. Drawing helpers come from
tools/lubrication/gen_lubrication_assets.py. Deterministic, so a rerun changes nothing.

Chat 1 (Hyper foundation): blocks booster_injector (steel plate, a violet-white cryo sight slot and a ceramic-white nozzle
tip; facing like the Coolant Jacket) and compressed_booster_injector (cube_bottom_top, titanium plating, a frosted cryo
window); crafting recipes of both; loot tables; advancements root, injector, compressed_injector, hyper, assist, catalysis, shield.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lubrication"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "maintenance"))
from gen_lubrication_assets import (MOD, ROOT, STEEL, cube_element, new, oiler_item_display, pick, plate, ramp,  # noqa: E402
                                    rect, save, write_json)
from gen_maintenance_assets import cube_block, facing_blockstate  # noqa: E402

DATA = ROOT / "src/main/resources/data/createevenmorerecipes"

CRYO = ramp("#2a1f6e", "#4e3fb0", "#8f7df0", "#c8bfff", "#f4f1ff")
TITANIUM = ramp("#3a3f4a", "#5f6877", "#8f9aae", "#bcc7da", "#e6edf8")
CERAMIC = ramp("#8d8a86", "#b4b0a8", "#d6d2c8", "#ece8de", "#faf7ef")


def write_data(rel, data):
    path = DATA / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def loot(name):
    write_data("loot_table/blocks/%s.json" % name, {
        "type": "minecraft:block",
        "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
                   "entries": [{"type": "minecraft:item", "name": "%s:%s" % (MOD, name)}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": "%s:blocks/%s" % (MOD, name)})


# --------------------------------------------------------------------------------------------------------------------
# Chat 1: Booster Injector
# --------------------------------------------------------------------------------------------------------------------

def injector_body():
    """Steel body: plate with a cryo-violet band behind a sight slot."""
    img = plate(STEEL, True)
    px = img.load()
    for x in range(4, 12):
        px[x, 6] = pick(STEEL, 0.1)
        px[x, 7] = pick(CRYO, 0.85 if x % 2 else 0.6)
        px[x, 8] = pick(CRYO, 0.7 if x % 2 else 0.9)
        px[x, 9] = pick(STEEL, 0.1)
    return img


def injector_tip():
    """A ceramic-white injector nozzle with a dark violet bore."""
    img = plate(CERAMIC, False)
    px = img.load()
    rect(px, 6, 6, 9, 9, pick(CERAMIC, 0.2))
    rect(px, 7, 7, 8, 8, pick(CRYO, 0.4))
    return img


def injector_collar():
    """The cap ring between body and tip: titanium with a violet line."""
    img = plate(TITANIUM, False)
    px = img.load()
    for x in range(1, 15):
        px[x, 8] = pick(CRYO, 0.5 if x % 3 else 0.8)
    return img


def compressed_side():
    img = plate(TITANIUM, False)
    px = img.load()
    for y in range(3, 10):
        for x in range(4, 12):
            if x in (4, 11) or y in (3, 9):
                px[x, y] = pick(TITANIUM, 0.05)
            else:
                px[x, y] = pick(CRYO, 0.9 - 0.5 * (y - 4) / 5)
    for x, y in ((5, 4), (6, 4), (5, 5), (9, 7)):
        px[x, y] = pick(CRYO, 1.0)
    rect(px, 7, 11, 8, 13, pick(CERAMIC, 0.6))
    for x, y in ((2, 2), (13, 2), (2, 12), (13, 12)):
        px[x, y] = pick(TITANIUM, 0.95)
    return img


def compressed_top():
    img = plate(TITANIUM, True)
    px = img.load()
    for y in range(5, 11):
        for x in range(5, 11):
            d = abs(x - 7.5) + abs(y - 7.5)
            px[x, y] = pick(CERAMIC, 0.9 - d * 0.12) if d < 3.5 else pick(TITANIUM, 0.2)
    rect(px, 7, 7, 8, 8, pick(CRYO, 0.55))
    return img


def gen_injector():
    save(injector_body(), "block/booster/booster_injector_body.png")
    save(injector_tip(), "block/booster/booster_injector_tip.png")
    save(injector_collar(), "block/booster/booster_injector_collar.png")
    save(plate(STEEL, False), "block/booster/booster_injector_steel.png")
    tex = "%s:block/booster/" % MOD
    write_json("models/block/booster_injector.json", {
        "textures": {"body": tex + "booster_injector_body", "steel": tex + "booster_injector_steel",
                     "collar": tex + "booster_injector_collar", "tip": tex + "booster_injector_tip",
                     "particle": tex + "booster_injector_body"},
        "elements": [
            cube_element([3, 0, 3], [13, 2, 13], "steel"),
            cube_element([4, 2, 4], [12, 8, 12], "body"),
            cube_element([6, 8, 6], [10, 10, 10], "collar"),
            cube_element([7, 10, 7], [9, 13, 9], "tip"),
        ],
    })
    write_json("models/item/booster_injector.json", {"parent": "%s:block/booster_injector" % MOD,
                                                     "display": oiler_item_display()})
    facing_blockstate("booster_injector")
    save(compressed_side(), "block/booster/compressed_booster_injector_side.png")
    save(compressed_top(), "block/booster/compressed_booster_injector_top.png")
    name = "compressed_booster_injector"
    write_json("models/block/%s.json" % name, {"parent": "minecraft:block/cube_bottom_top", "textures": {
        "side": tex + name + "_side", "top": tex + name + "_top", "bottom": tex + name + "_top"}})
    write_json("models/item/%s.json" % name, {"parent": "%s:block/%s" % (MOD, name)})
    write_json("blockstates/%s.json" % name, {"variants": {"": {"model": "%s:block/%s" % (MOD, name)}}})
    loot("booster_injector")
    loot("compressed_booster_injector")

    def item(i):
        return {"item": "%s:%s" % (MOD, i)}

    def tag(t):
        return {"tag": "%s:gated/%s" % (MOD, t)}

    # Thermal gate: a Thermal Mechanism and gated Steel; Hyper-capable: a Cryo Mechanism.
    write_data("recipe/crafting/booster/booster_injector.json", {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["STS", "PCP", " N "],
        "key": {"S": tag("plates/steel"), "T": item("thermal_mechanism"), "P": {"item": "create:fluid_pipe"},
                "C": item("cryo_mechanism"), "N": item("ceramic_nozzle")},
        "result": {"count": 1, "id": "%s:booster_injector" % MOD}})
    write_data("recipe/crafting/booster/compressed_booster_injector.json", {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["GMG", "SXS", "SNS"],
        "key": {"G": tag("gears/titanium"), "M": item("thermal_mechanism"), "S": item("titanium_sheet_block"),
                "X": item("booster_injector"), "N": item("ceramic_nozzle")},
        "result": {"count": 1, "id": "%s:compressed_booster_injector" % MOD}})


def advancement(name, icon, parent, criteria, frame="task", background=None):
    adv = {"display": {"icon": {"id": icon}, "title": {"translate": "advancements.%s.booster.%s.title" % (MOD, name)},
                       "description": {"translate": "advancements.%s.booster.%s.description" % (MOD, name)},
                       "frame": frame, "show_toast": True, "announce_to_chat": frame == "challenge", "hidden": False},
           "criteria": criteria, "requirements": [list(criteria)]}
    if background:
        adv["display"]["background"] = background
    if parent:
        adv["parent"] = "%s:booster/%s" % (MOD, parent)
    write_data("advancement/booster/%s.json" % name, adv)


def has(item_id):
    return {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": "%s:%s" % (MOD, item_id)}]}}


def placed(*blocks):
    terms = [{"condition": "minecraft:block_state_property", "block": "%s:%s" % (MOD, b)} for b in blocks]
    return {"trigger": "minecraft:placed_block", "conditions": {"location": [
        {"condition": "minecraft:any_of", "terms": terms}]}}


def gen_advancements():
    advancement("root", "%s:booster_injector" % MOD, None,
                {"injector": has("booster_injector"), "compressed": has("compressed_booster_injector")},
                background="minecraft:textures/block/smooth_stone.png")
    advancement("injector", "%s:booster_injector" % MOD, "root", {"placed": placed("booster_injector")})
    advancement("compressed_injector", "%s:compressed_booster_injector" % MOD, "injector",
                {"placed": placed("compressed_booster_injector")})
    advancement("hyper", "%s:overclock_governor" % MOD, "injector",
                {"got_it": {"trigger": "%s:booster_hyper" % MOD, "conditions": {}}}, frame="challenge")
    # chat 2: signature pairs, each granted by a Booster Injector feeding the grade (BoosterAdvancements.granted)
    advancement("assist", "%s:hydraulic_fluid_bucket" % MOD, "injector",
                {"got_it": {"trigger": "%s:booster_assist" % MOD, "conditions": {}}})
    advancement("catalysis", "%s:hydrogen_peroxide_bucket" % MOD, "injector",
                {"got_it": {"trigger": "%s:booster_catalysis" % MOD, "conditions": {}}})
    advancement("shield", "%s:liquid_argon_bucket" % MOD, "injector",
                {"got_it": {"trigger": "%s:booster_shield" % MOD, "conditions": {}}})


if __name__ == "__main__":
    gen_injector()
    gen_advancements()
