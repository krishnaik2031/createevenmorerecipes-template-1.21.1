#!/usr/bin/env python3
"""Checks the Culinary II update (farm, orchard, kitchen, feasts; `guide/systems/culinary-2.md`) is registered and wired correctly,
standard library only.

Usage (repo root):  python3 tools/check_food2.py [--only s] [--changed] [--no-warn]

The table in tools/culinary2/culinary2_table.py is the source of the generated assets; this script compares it with the Java holders in
`culinary2/`. The shared rules (no infinite food: seeds and produce only from loot, grass drops and trades; nothing turns food back into
an ingredient; nutrition caps) are `check_food.py`'s (`food-source`, `food-loop`, `food-cap`, `food-kitchen`): the Culinary II foods,
ingredients, seeds and ranks are part of its tables through the hook in `culinary_table.py`.

Errors:
  food2-table    FarmCrops / FarmBushes / FarmSpices / FarmPieces disagree with culinary2_table.py (ids, seed, produce, nutrition,
                 saturation, slowdown, height, boxes), a plant class is not a CropBlock / SweetBerryBushBlock, or the hub misses a hook
  food2-assets   a crop or bush lacks a blockstate age, stage model or texture, an item model or lang key, a loot table that drops its
                 produce (and seed or cuttings), its place in `minecraft:crops` / `maintains_farmland`, or its item tags
  food2-decor    a farm decor block or the Large Spice Rack lacks its blockstate, model, item model, loot table, recipe, lang name or
                 `mineable/axe` entry, has a box outside 0..16, or the Large Spice Rack has the wrong slot count
  food2-spice    a Culinary II spice or staple is made by no recipe, or a herb / spice is missing from the item tag culinary_spices
Later chats add their machines and foods here.
"""

import re
import sys
from pathlib import Path

from _check_common import ASSETS, DATA, MOD, RES, ROOT, cli, own, walk  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parent / "culinary"))
sys.path.insert(0, str(Path(__file__).resolve().parent / "culinary2"))
from culinary2_table import (BERRY_FOOD2, CROPS2, DECOR2, DECOR_RECIPES2, INGREDIENTS2, LARGE_RACK_SLOTS, PERENNIALS2,  # noqa: E402
                             SPICES2, edible_ids2, seed_ids2, spice_tag_ids2)
from check_food import read, recipe_io, tag_values  # noqa: E402

NAME = "check_food2"
PREFIXES = ("food2-",)

JAVA2 = "src/main/java/com/more_recipes/even_more_recipes/culinary2/"
CROP_ROW = re.compile(r'CulinaryCrops\.crop\("(\w+)",\s*"(\w+)",\s*"(\w+)",\s*(\d+),\s*([\d.]+)f,\s*(\d+),\s*(\d+),')
BUSH_ROW = re.compile(r'\bbush\("(\w+)",\s*"(\w+)",\s*"(\w+)",\s*(\d+),\s*([\d.]+)f\)')
SPICE_ROW = re.compile(r'\bspice\("(\w+)"\)')
PIECE_ROW = re.compile(r'new DiningPieces\.Piece\("(\w+)",\s*(true|false),\s*(true|false),\s*new double\[\]\[\] \{(.*?)\}\)', re.S)
HOOKS = ("Culinary2.init()", "Culinary2.commonSetup()", "Culinary2.registerCapabilities(event)", "Culinary2.tabItems()")


def check_java(ctx):
    crops = read(JAVA2 + "farm/FarmCrops.java")
    rows = {m.group(1): m.groups() for m in CROP_ROW.finditer(crops)}
    for spec in CROPS2:
        cid, seed, produce, nutrition, saturation, slowdown, height = spec[:7]
        row = rows.get(cid)
        if row is None:
            ctx.error("food2-table", "crop %s is in culinary2_table.py but not in FarmCrops.java" % cid, file=JAVA2 + "farm/FarmCrops.java")
        elif (row[1], row[2], int(row[3]), float(row[4]), int(row[5]), int(row[6])) != (seed, produce, nutrition, saturation, slowdown, height):
            ctx.error("food2-table", "crop %s differs: Java %s, table %s" % (cid, row, spec[:7]), file=JAVA2 + "farm/FarmCrops.java")
        if nutrition > 20 or saturation > 1.2:
            ctx.error("food2-table", "%s: nutrition %s / saturation %s is above the cap (20 / 1.2)" % (produce, nutrition, saturation))
    for cid in rows:
        if cid not in {c[0] for c in CROPS2}:
            ctx.error("food2-table", "crop %s is in FarmCrops.java but not in culinary2_table.py" % cid, file=JAVA2 + "farm/FarmCrops.java")
    bushes = {m.group(1): m.groups() for m in BUSH_ROW.finditer(read(JAVA2 + "farm/FarmBushes.java"))}
    for bid, cuttings, produce, edible in PERENNIALS2:
        row = bushes.get(bid)
        if row is None:
            ctx.error("food2-table", "bush %s is in culinary2_table.py but not in FarmBushes.java" % bid, file=JAVA2 + "farm/FarmBushes.java")
            continue
        want_n, want_s = BERRY_FOOD2 if edible else (0, 0.0)
        if (row[1], row[2], int(row[3]), float(row[4])) != (cuttings, produce, want_n, want_s):
            ctx.error("food2-table", "bush %s differs: Java %s, table %s" % (bid, row[1:], (cuttings, produce, want_n, want_s)),
                      file=JAVA2 + "farm/FarmBushes.java")
    for bid in bushes:
        if bid not in {p[0] for p in PERENNIALS2}:
            ctx.error("food2-table", "bush %s is in FarmBushes.java but not in culinary2_table.py" % bid, file=JAVA2 + "farm/FarmBushes.java")
    spices = set(SPICE_ROW.findall(read(JAVA2 + "farm/FarmSpices.java")))
    if spices != {s[0] for s in SPICES2}:
        ctx.error("food2-table", "FarmSpices.java and culinary2_table.py spices differ: %s" % sorted(spices ^ {s[0] for s in SPICES2}),
                  file=JAVA2 + "farm/FarmSpices.java")
    pieces = {m.group(1): m.group(4) for m in PIECE_ROW.finditer(read(JAVA2 + "farm/FarmPieces.java"))}
    if set(pieces) != set(DECOR2):
        ctx.error("food2-table", "FarmPieces.java and culinary2_table.py decor differ: %s (run gen_culinary2_farm.py)"
                  % sorted(set(pieces) ^ set(DECOR2)), file=JAVA2 + "farm/FarmPieces.java")
    for pid, text in pieces.items():
        for numbers in re.findall(r"\{([^{}]*)\}", text):
            values = [float(v) for v in numbers.split(",")]
            if len(values) != 6 or min(values) < 0 or max(values) > 16:
                ctx.error("food2-decor", "%s: box {%s} is outside 0..16" % (pid, numbers.strip()), file=JAVA2 + "farm/FarmPieces.java")
    if not re.search(r"class\s+LargeSpiceRackBlockEntity\s+extends\s+SpiceRackBlockEntity\b", read(JAVA2 + "farm/LargeSpiceRackBlockEntity.java")):
        ctx.error("food2-table", "LargeSpiceRackBlockEntity must extend SpiceRackBlockEntity", file=JAVA2 + "farm/LargeSpiceRackBlockEntity.java")
    slots = re.search(r"SLOTS\s*=\s*(\d+)", read(JAVA2 + "farm/LargeSpiceRackBlockEntity.java"))
    if not slots or int(slots.group(1)) != LARGE_RACK_SLOTS:
        ctx.error("food2-decor", "the Large Spice Rack must have %d slots (culinary2_table.LARGE_RACK_SLOTS)" % LARGE_RACK_SLOTS,
                  file=JAVA2 + "farm/LargeSpiceRackBlockEntity.java")
    hub = read("src/main/java/com/more_recipes/even_more_recipes/culinary/Culinary.java")
    for hook in HOOKS:
        if hook not in hub:
            ctx.error("food2-table", "Culinary.java does not call %s" % hook, file="src/main/java/com/more_recipes/even_more_recipes/culinary/Culinary.java")


def check_assets(ctx):
    lang = ctx.lang()
    crops_tag = set((ctx.load(RES / "data/minecraft/tags/block/crops.json") or {}).get("values", []))
    farmland = set((ctx.load(RES / "data/minecraft/tags/block/maintains_farmland.json") or {}).get("values", []))
    plants = [("%s_plant" % c[0], c[2], None if c[1] == c[2] else c[1], True) for c in CROPS2]
    plants += [(p[0], p[2], p[1], False) for p in PERENNIALS2]
    for plant, produce, seed, farmland_crop in plants:
        state = ctx.load(ASSETS / ("blockstates/%s.json" % plant))
        if state is None:
            ctx.error("food2-assets", "%s: missing blockstate" % plant)
        else:
            for age in range(4):
                variant = state.get("variants", {}).get("age=%d" % age)
                model = variant.get("model") if isinstance(variant, dict) else None
                model_path = ASSETS / "models" / (own(model) + ".json") if model and own(model) else None
                data = ctx.load(model_path) if model_path and model_path.exists() else None
                if data is None:
                    ctx.error("food2-assets", "%s: age=%d has no model" % (plant, age))
                    continue
                tex = own(data.get("textures", {}).get("crop", ""))
                if not tex or not (ASSETS / "textures" / (tex + ".png")).exists():
                    ctx.error("food2-assets", "%s: age=%d texture is missing (%s)" % (plant, age, tex))
        loot = DATA / "loot_table/blocks" / (plant + ".json")
        text = loot.read_text(encoding="utf-8") if loot.exists() else ""
        for needed in (produce, seed):
            if needed and "%s:%s" % (MOD, needed) not in text:
                ctx.error("food2-assets", "%s: loot table does not drop %s" % (plant, needed))
        if "%s:%s" % (MOD, plant) not in crops_tag:
            ctx.error("food2-assets", "%s is not in minecraft:crops" % plant)
        if farmland_crop and "%s:%s" % (MOD, plant) not in farmland:
            ctx.error("food2-assets", "%s is not in minecraft:maintains_farmland" % plant)
        if "block.%s.%s" % (MOD, plant) not in lang:
            ctx.error("food2-assets", "%s: lang key block.%s.%s is missing" % (plant, MOD, plant))
        for item in (produce, seed):
            if item and item not in ctx.item_models():
                ctx.error("food2-assets", "%s: item model %s is missing" % (plant, item))
            if item and "item.%s.%s" % (MOD, item) not in lang:
                ctx.error("food2-assets", "%s: lang key item.%s.%s is missing" % (plant, MOD, item))
            if item and not (ASSETS / ("textures/item/culinary/%s.png" % item)).exists():
                ctx.error("food2-assets", "%s: item texture %s is missing" % (plant, item))
    for name, want in (("culinary_seeds", seed_ids2()), ("culinary_foods", edible_ids2()), ("culinary_spices", spice_tag_ids2()),
                       ("culinary_ingredients", [i[0] for i in INGREDIENTS2])):
        have = tag_values(name)
        for ident in want:
            if have is None or "%s:%s" % (MOD, ident) not in have:
                ctx.error("food2-assets", "%s is not in the item tag %s (run gen_culinary_core.py / gen_culinary_kitchen.py)" % (ident, name))
    for spice in SPICES2:
        if spice[0] not in ctx.item_models() or "item.%s.%s" % (MOD, spice[0]) not in lang:
            ctx.error("food2-assets", "spice %s has no item model or lang key" % spice[0])


def check_decor(ctx):
    lang = ctx.lang()
    axe = set((ctx.load(RES / "data/minecraft/tags/block/mineable/axe.json") or {}).get("values", []))
    blocks = ["large_spice_rack"] + list(DECOR2)
    for block in blocks:
        for rel, what in (("blockstates/%s.json" % block, "blockstate"), ("models/item/%s.json" % block, "item model")):
            if not (ASSETS / rel).exists():
                ctx.error("food2-decor", "%s has no %s" % (block, what))
        if not (DATA / "loot_table/blocks" / (block + ".json")).exists():
            ctx.error("food2-decor", "%s has no loot table" % block)
        if not (DATA / "recipe/crafting/culinary2" / (block + ".json")).exists():
            ctx.error("food2-decor", "%s has no crafting recipe" % block)
        if "%s:%s" % (MOD, block) not in axe:
            ctx.error("food2-decor", "%s is not in mineable/axe" % block)
        for key in ("block.%s.%s" % (MOD, block), "block.%s.%s.tooltip.summary" % (MOD, block)):
            if key not in lang:
                ctx.error("food2-decor", "%s: lang key %s is missing" % (block, key))
    for pid in DECOR2:
        if not (ASSETS / ("models/block/culinary/decor/%s.json" % pid)).exists():
            ctx.error("food2-decor", "%s has no block model" % pid)
        if pid not in DECOR_RECIPES2:
            ctx.error("food2-decor", "%s has no row in DECOR_RECIPES2" % pid)
    if not (ASSETS / "models/block/culinary/large_spice_rack.json").exists():
        ctx.error("food2-decor", "the Large Spice Rack has no block model")
    for key in ("createevenmorerecipes.info.culinary2.berry_bush", "createevenmorerecipes.info.culinary2.herb_bush",
                "createevenmorerecipes.info.culinary2.spices", "createevenmorerecipes.info.culinary2.large_spice_rack",
                "createevenmorerecipes.info.culinary2.staples", "createevenmorerecipes.info.culinary2.farm_decor"):
        if key not in lang:
            ctx.error("food2-decor", "lang key %s (a JEI info page) is missing" % key)


def check_spices(ctx):
    made = set()
    for _, data in ctx.recipes():
        made |= recipe_io(data)[1]
    for ident in [s[0] for s in SPICES2] + [i[0] for i in INGREDIENTS2]:
        if ident not in made:
            ctx.error("food2-spice", "%s is made by no recipe" % ident)


def run(ctx):
    check_java(ctx)
    check_assets(ctx)
    check_decor(ctx)
    check_spices(ctx)


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
