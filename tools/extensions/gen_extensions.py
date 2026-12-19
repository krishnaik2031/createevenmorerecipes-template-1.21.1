#!/usr/bin/env python3
"""Generates the Extensions update's blocks (guide/systems/extensions.md): the Press, Mixer, Millstone, Deployer and Saw
and Drill Extensions (chat 1) and the Crushing Wheel, Mechanical Arm, Pump, Burner Bellows, Mechanical Crafter and
Workshop Machine Extensions (chat 2), each in a base and a Thermal tier.

Usage (repo root, needs Pillow):

    python3 tools/extensions/gen_extensions.py

Writes, for the 22 blocks `<kind>_extension` and `thermal_<kind>_extension`:
  * textures/block/extension/<id>_front.png (a plate with the host's symbol; brass frame, bronze frame for Thermal);
  * models/block/extension/block.json (the Fan Extension's body with a plain front) and one child model per block,
    blockstates (facing, as the Fan Extension), item models;
  * loot tables, crafting recipes (host + Brass Casing + Thermal Mechanism; Thermal = base + Thermal Mechanism + Forged
    Bronze Sheet Block, as the Thermal Fan Extension), the mineable/pickaxe tag entries;
  * the lang block of the update (names, tooltips, goggles, Display Source), through tools/lang_add.py.
The Fan Extension and Thermal Fan Extension keep their own hand-written assets. Everything is deterministic: a rerun
leaves `git status` clean. The numbers in the lang texts (boost 1.5 / 2 / 3, Thermal 2.25 / 3 / 4.5, stress 2 / 4 / 6,
Thermal 4 / 8 / 12) are copied from ExtensionBlockEntity, the Bellows' fuel economy (1.25 / 1.5 / 2, Thermal 1.625 / 2 /
2.75) and the Crushing Wheel's bonus-output chance (1.1 / 1.2 / 1.4, Thermal 1.25 / 1.4 / 1.5) from MachineBuffs: change
them together.
"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "src/main/resources/assets/createevenmorerecipes"
DATA = ROOT / "src/main/resources/data"
MOD = "createevenmorerecipes"

# ---------------------------------------------------------------------------------------------------------------------
# What each kind is (host item(s), lang texts)
# ---------------------------------------------------------------------------------------------------------------------

KINDS = [
    # key, display name, host items, host name, where (condition text), what it speeds up
    ("press", "Press Extension", ["create:mechanical_press"], "Mechanical Press",
     "On the top or a side of a Mechanical Press (not a shaft end or the underside)", "the press's strokes"),
    ("mixer", "Mixer Extension", ["create:mechanical_mixer"], "Mechanical Mixer",
     "On the top or a side of a Mechanical Mixer (not its underside)", "the mixer's stirring"),
    ("millstone", "Millstone Extension", ["create:millstone"], "Millstone",
     "On a side of a Millstone (not the top or the bottom)", "the millstone's grinding"),
    ("deployer", "Deployer Extension", ["create:deployer"], "Deployer",
     "On any face of a Deployer except its shaft ends and its pole", "the deployer's work cycle"),
    ("cutter", "Saw and Drill Extension", ["create:mechanical_saw", "create:mechanical_drill"], "Mechanical Saw or Drill",
     "On any face of a Mechanical Saw or Drill except its shaft ends and its working end", "the saw's cutting and the drill's breaking"),
    # Chat 2: the specialty hosts. The optional last element overrides lang text (see write_lang).
    ("crusher", "Crushing Wheel Extension", ["create:crushing_wheel"], "Crushing Wheel",
     "On the rim of a Crushing Wheel (not its axle ends)", "the wheel's crushing",
     {"label3": "Bonus output",
      "b3": "Also raises the chance of every bonus output _1.1x / 1.2x / 1.4x_ (capped at 1.5x with other buffs). Never on a recipe with a metal output.",
      "tb3": "Also raises the chance of every bonus output _1.25x / 1.4x / 1.5x_. Never on a recipe with a metal output."}),
    ("arm", "Mechanical Arm Extension", ["create:mechanical_arm"], "Mechanical Arm",
     "On a side of a Mechanical Arm (not its top or its mounting face). Also fits the Advanced Mechanical Arm, not the Dual arms",
     "the arm's movements between its interaction points"),
    ("pump", "Pump Extension", ["create:mechanical_pump"], "Mechanical Pump",
     "On a side of a Mechanical Pump (not the pipe ends). Also fits the Bronze, Steel and Compressed pumps",
     "the pump's pressure, and so how much fluid it moves"),
    ("bellows", "Burner Bellows Extension", ["create:blaze_burner"], "Blaze Burner or other heater",
     "On any face of a heater (Blaze Burner, Lava Heater, Coke Firebox, ...) except the top of a Blaze Burner",
     "its fuel lasting longer",
     {"summary": "Bolts onto a _Blaze Burner or other heater_ and makes its fuel last longer using extra kinetic stress. Shaft input on the back.",
      "tsummary": "A _forged_ Burner Bellows Extension: it stretches the fuel _1.5x_ further than the plain one, for _twice_ the stress.",
      "b1": "Fuel lasts _1.25x_ longer below 128 RPM, _1.5x_ from 128 and _2x_ from 256 RPM. It multiplies with Fuel Economy, but fuel never lasts more than _4x_ as long (the Ember Lining counts).",
      "tb1": "Fuel lasts _1.625x_ longer below 128 RPM, _2x_ from 128 and _2.75x_ from 256 RPM, never more than _4x_ with Fuel Economy and the Ember Lining.",
      "label3": "Heat",
      "b3": "Never changes the heat level: Superheated and Ultra still come only from the fuel itself.",
      "tb3": "Never changes the heat level: Superheated and Ultra still come only from the fuel itself."}),
    ("crafter", "Mechanical Crafter Extension", ["create:mechanical_crafter"], "Mechanical Crafter",
     "On a side of a Mechanical Crafter (not its front or its shaft end)", "the crafter's countdown"),
    ("machine", "Workshop Machine Extension", ["createevenmorerecipes:bellows"], "machine of this mod",
     "On any face of a kinetic machine of this mod (Centrifuge, Autoclave, Reactor, Stamping Press, Trip Hammer, ...) except its shaft ends. Not on Parallel row machines",
     "the machine's work"),
]

# 8x8 symbols drawn in the middle of the front plate ('#' = symbol).
SYMBOLS = {
    "press": ["########", "########", "..####..", "...##...", "...##...", "...##...", "########", "########"],
    "mixer": [".#.##.#.", ".#.##.#.", ".#.##.#.", ".#.##.#.", "..####..", "...##...", "...##...", "...##..."],
    "millstone": ["..####..", ".######.", "###..###", "###..###", "###..###", "###..###", ".######.", "..####.."],
    "deployer": ["...##...", "...##...", "...##...", ".######.", ".######.", "...##...", "...##...", "...##..."],
    "cutter": [".#.##.#.", "#.####.#", ".######.", "###..###", "###..###", ".######.", "#.####.#", ".#.##.#."],
    "crusher": ["#..##..#", ".#.##.#.", "..####..", "########", "########", "..####..", ".#.##.#.", "#..##..#"],
    "arm": ["......##", ".....##.", "....##..", "...##...", "..##....", ".##.....", "##......", "########"],
    "pump": ["........", "########", "##....##", "#..##..#", "#..##..#", "##....##", "########", "........"],
    "bellows": ["...##...", "..####..", "...##...", "########", ".######.", "########", ".######.", "..####.."],
    "crafter": ["##.##.##", "##.##.##", "........", "##.##.##", "##.##.##", "........", "##.##.##", "##.##.##"],
    "machine": ["..#..#..", ".######.", "########", "###..###", "###..###", "########", ".######.", "..#..#.."],
}

FRAME = {
    False: [(0x6b, 0x4f, 0x12), (0x9c, 0x7a, 0x22), (0xd1, 0xa9, 0x3a), (0xec, 0xca, 0x58)],
    True: [(0x4a, 0x1e, 0x0c), (0x7e, 0x3a, 0x14), (0xb8, 0x62, 0x24), (0xe8, 0x90, 0x3c)],
}
PANEL = {False: (0x24, 0x22, 0x1c), True: (0x2c, 0x1a, 0x12)}
ICON = {False: (0xf6, 0xe2, 0x9a), True: (0xff, 0xcf, 0x8a)}


def front(kind, thermal):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    px = img.load()
    frame = FRAME[thermal]
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0:
                c = frame[0]
            elif edge == 1:
                c = frame[3] if (x + y) < 15 else frame[1]
            elif edge == 2:
                c = frame[2] if (x + y) < 15 else frame[1]
            else:
                c = PANEL[thermal]
            px[x, y] = c + (255,)
    for r, row in enumerate(SYMBOLS[kind]):
        for c, ch in enumerate(row):
            if ch == "#":
                px[4 + c, 4 + r] = ICON[thermal] + (255,)
    # four rivets in the frame corners
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
        px[x, y] = frame[0] + (255,)
    return img


def block_id(kind, thermal):
    return ("thermal_" if thermal else "") + kind + "_extension"


# ---------------------------------------------------------------------------------------------------------------------
# File writers
# ---------------------------------------------------------------------------------------------------------------------

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def write_assets():
    base_model = json.loads((ASSETS / "models/block/fan_extension/block.json").read_text(encoding="utf-8"))
    elements = base_model["elements"][2:]  # drop the grille and its backing plate
    for element in elements:
        if element["name"] == "Body":
            element["name"] = "Body (plain front plate)"
            element["faces"]["north"] = {"uv": [0, 0, 16, 16], "texture": "#front", "cullface": "north"}
    write_json(ASSETS / "models/block/extension/block.json", {
        "parent": "block/block",
        "render_type": "minecraft:cutout",
        "textures": {"casing": "create:block/brass_casing", "front": "create:block/brass_casing",
                     "opening": "create:block/brass_gearbox", "particle": "create:block/brass_casing"},
        "elements": elements,
    })
    rot = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
    for kind, *_ in KINDS:
        for thermal in (False, True):
            bid = block_id(kind, thermal)
            tex = front(kind, thermal)
            dest = ASSETS / ("textures/block/extension/%s_front.png" % bid)
            dest.parent.mkdir(parents=True, exist_ok=True)
            tex.save(dest)
            casing = "%s:block/thermal_fan_extension/casing" % MOD if thermal else "create:block/brass_casing"
            opening = "%s:block/thermal_fan_extension/opening" % MOD if thermal else "create:block/brass_gearbox"
            write_json(ASSETS / ("models/block/extension/%s.json" % bid), {
                "parent": "%s:block/extension/block" % MOD,
                "textures": {"casing": casing, "front": "%s:block/extension/%s_front" % (MOD, bid),
                             "opening": opening, "particle": casing},
            })
            write_json(ASSETS / ("blockstates/%s.json" % bid), {"variants": {
                "facing=%s" % f: dict({"model": "%s:block/extension/%s" % (MOD, bid)}, **r) for f, r in rot.items()}})
            write_json(ASSETS / ("models/item/%s.json" % bid), {"parent": "%s:block/extension/%s" % (MOD, bid)})
            write_json(DATA / MOD / ("loot_table/blocks/%s.json" % bid), {
                "type": "minecraft:block",
                "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
                           "entries": [{"type": "minecraft:item", "name": "%s:%s" % (MOD, bid)}],
                           "conditions": [{"condition": "minecraft:survives_explosion"}]}],
                "random_sequence": "%s:blocks/%s" % (MOD, bid),
            })


def item(i):
    return {"item": i}


def write_recipes():
    folder = DATA / MOD / "recipe/crafting/extensions"
    mech = item("%s:thermal_mechanism" % MOD)
    for kind, _, hosts, *_ in KINDS:
        for n, host in enumerate(hosts):
            name = "%s_extension" % kind + ("" if n == 0 else "_from_%s" % host.split(":")[1])
            write_json(folder / ("%s.json" % name), {
                "type": "minecraft:crafting_shapeless", "category": "misc",
                "ingredients": [item(host), item("create:brass_casing"), mech],
                "result": {"id": "%s:%s_extension" % (MOD, kind), "count": 1},
            })
        write_json(folder / ("thermal_%s_extension.json" % kind), {
            "type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": [item("%s:%s_extension" % (MOD, kind)), mech, item("%s:forged_bronze_sheet_block" % MOD)],
            "result": {"id": "%s:thermal_%s_extension" % (MOD, kind), "count": 1},
        })


def write_tags():
    path = DATA / "minecraft/tags/block/mineable/pickaxe.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for kind, *_ in KINDS:
        for thermal in (False, True):
            entry = "%s:%s" % (MOD, block_id(kind, thermal))
            if entry not in data["values"]:
                data["values"].append(entry)
    data["values"].sort()  # the Industry II generator sorts this file too: stay a fixed point of both
    write_json(path, data)


def write_lang():
    lang = {}
    for kind, name, _, host, where, what, *rest in KINDS:
        extra = rest[0] if rest else {}
        for thermal in (False, True):
            k = "block.%s.%s" % (MOD, block_id(kind, thermal))
            lang[k] = ("Thermal " if thermal else "") + name
            if thermal:
                lang[k + ".tooltip.summary"] = extra.get("tsummary", (
                    "A _forged_ %s: it speeds up %s _1.5x harder_ than the plain one, for _twice_ the stress." % (name, what)))
                lang[k + ".tooltip.behaviour1"] = extra.get("tb1", (
                    "Boosts the host _2.25x_ below 128 RPM, _3x_ from 128 and _4.5x_ from 256 RPM, inside the machine's speed cap."))
                lang[k + ".tooltip.behaviour2"] = "Costs _4 / 8 / 12_ stress per RPM, in the same speed tiers."
                if "tb3" in extra:
                    lang[k + ".tooltip.behaviour3"] = extra["tb3"]
            else:
                lang[k + ".tooltip.summary"] = extra.get("summary", (
                    "Bolts onto a _%s_ and speeds up %s using extra kinetic stress. Shaft input on the back." % (host, what)))
                lang[k + ".tooltip.behaviour1"] = extra.get("b1", (
                    "Boosts the host _1.5x_ below 128 RPM, _2x_ from 128 and _3x_ from 256 RPM. It multiplies with Lubrication "
                    "and the other Maintenance buffs, but never past the machine's speed cap."))
                lang[k + ".tooltip.behaviour2"] = "Costs _2 / 4 / 6_ stress per RPM, in the same speed tiers."
                if "b3" in extra:
                    lang[k + ".tooltip.behaviour3"] = extra["b3"]
            lang[k + ".tooltip.condition1"] = where
            lang[k + ".tooltip.condition2"] = "Stress"
            if "label3" in extra:
                lang[k + ".tooltip.condition3"] = extra["label3"]
    lang.update({
        "tooltip.createevenmorerecipes.extension.speedup": "%s speed: x%s",
        "tooltip.createevenmorerecipes.extension.cap": "Counts inside the machine's speed cap",
        "tooltip.createevenmorerecipes.extension.not_attached": "Not attached to %s",
        "tooltip.createevenmorerecipes.extension.host.fan": "the side of an Encased Fan",
        "tooltip.createevenmorerecipes.extension.host.press": "a Mechanical Press",
        "tooltip.createevenmorerecipes.extension.host.mixer": "a Mechanical Mixer",
        "tooltip.createevenmorerecipes.extension.host.millstone": "a Millstone",
        "tooltip.createevenmorerecipes.extension.host.deployer": "a Deployer",
        "tooltip.createevenmorerecipes.extension.host.cutter": "a Mechanical Saw or Drill",
        "tooltip.createevenmorerecipes.extension.host.crusher": "a Crushing Wheel",
        "tooltip.createevenmorerecipes.extension.host.arm": "a Mechanical Arm",
        "tooltip.createevenmorerecipes.extension.host.pump": "a Mechanical Pump",
        "tooltip.createevenmorerecipes.extension.host.bellows": "a heater (Blaze Burner, Lava Heater, ...)",
        "tooltip.createevenmorerecipes.extension.host.crafter": "a Mechanical Crafter",
        "tooltip.createevenmorerecipes.extension.host.machine": "a machine of this mod",
        "tooltip.createevenmorerecipes.extension.burn": "%s fuel lasts: x%s longer",
        "tooltip.createevenmorerecipes.extension.heat": "Never changes the heat level",
        "tooltip.createevenmorerecipes.extension.chance": "Bonus output chance: x%s (not on metal recipes)",
        "createevenmorerecipes.maintenance.goggles.extension.burn": "Bellows: fuel lasts x%s longer",
        "createevenmorerecipes.maintenance.goggles.extension.chance": "Extension: bonus outputs x%s (no metal)",
        "createevenmorerecipes.maintenance.goggles.extension": "Extension: x%s speed",
        "createevenmorerecipes.display_source.extension": "Extension",
        "createevenmorerecipes.display_source.extension.mode": "Show",
        "createevenmorerecipes.display_source.extension.mode.all": "Everything",
        "createevenmorerecipes.display_source.extension.mode.boost": "Boost only",
        "createevenmorerecipes.display_source.extension.mode.status": "Status only",
        "createevenmorerecipes.display_source.extension.boost": "Boost x%s",
        "createevenmorerecipes.display_source.extension.host": "On: %s",
        "createevenmorerecipes.display_source.extension.stage": "Stage %s / %s",
        "createevenmorerecipes.display_source.extension.boosting": "Boosting",
        "createevenmorerecipes.display_source.extension.stopped": "Stopped",
        "createevenmorerecipes.display_source.extension.not_attached": "Not attached",
    })
    subprocess.run([sys.executable, str(ROOT / "tools/lang_add.py"), "--after", "tooltip.createevenmorerecipes.fan_extension",
                    "-f", "-"], input=json.dumps(lang), text=True, check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    write_assets()
    write_recipes()
    write_tags()
    write_lang()
    print("Extensions: %d blocks written" % (len(KINDS) * 2))
