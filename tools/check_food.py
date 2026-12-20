#!/usr/bin/env python3
"""Checks the Culinary update (crops, foods, spices) is registered and wired correctly, standard library only.

Usage (repo root):  python3 tools/check_food.py [--only s] [--changed] [--no-warn]

The table in tools/culinary/culinary_table.py is the source of the generated assets; this script compares it with the Java
holders and checks what the machines and the game need from every crop.

Errors:
  food-table      CulinaryCrops.java / Spices.java / Perennials.java disagree with tools/culinary/culinary_table.py (ids, seed,
                  produce, nutrition, saturation, slowdown, height)
  food-block      a plant block class is not a CropBlock (crops) or SweetBerryBushBlock (Tea Bush, Grape Trellis): Create's
                  harvester and the Nature Crop Harvester / Planter would ignore it
  food-assets     a plant is missing a blockstate age (0..3), a stage model or texture, an item model or lang key, a loot table
                  that drops its produce (and seed), or a place in `minecraft:crops` / `maintains_farmland`
  food-tag        a seed, a food or a spice is missing from culinary_seeds / culinary_foods / culinary_spices
  food-cap        a food's nutrition is above 20 or its saturation modifier above 1.2 (balance cap)
  food-source     a recipe makes a seed, cuttings or a crop produce (they only come from loot tables, grass drops and trades)
  food-loop       a recipe turns a higher-rank culinary item into a lower one (seed 0, produce 1, spice 2, prepared food 3), or the
                  recipes of culinary items form a cycle: nothing may turn food back into an ingredient
Later chats extend the Java and table checks as they add machines and foods.
"""

import re
import sys
from pathlib import Path

from _check_common import ASSETS, DATA, MOD, RES, ROOT, cli, own, walk

sys.path.insert(0, str(Path(__file__).resolve().parent / "culinary"))
from culinary_table import CROPS, PERENNIALS, SPICES, edible_ids, seed_ids  # noqa: E402

NAME = "check_food"
PREFIXES = ("food-",)

JAVA = "src/main/java/com/more_recipes/even_more_recipes/culinary/"
CROP_ROW = re.compile(r'crop\("(\w+)",\s*"(\w+)",\s*"(\w+)",\s*(\d+),\s*([\d.]+)f,\s*(\d+),\s*(\d+),')
SPICE_ROW = re.compile(r'spice\("(\w+)"\)')


def read(path):
    p = ROOT / path
    return p.read_text(encoding="utf-8") if p.exists() else ""


def tag_values(name):
    path = DATA / "tags/item" / (name + ".json")
    import json
    return set(json.loads(path.read_text(encoding="utf-8")).get("values", [])) if path.exists() else None


def check_java(ctx):
    crops = read(JAVA + "crops/CulinaryCrops.java")
    rows = {m.group(1): m.groups() for m in CROP_ROW.finditer(crops)}
    for spec in CROPS:
        cid, seed, produce, nutrition, saturation, slowdown, height = spec[:7]
        row = rows.get(cid)
        want = (cid, seed, produce, str(nutrition), "%s" % saturation, str(slowdown), str(height))
        if row is None:
            ctx.error("food-table", "crop %s is in culinary_table.py but not in CulinaryCrops.java" % cid, file=JAVA + "crops/CulinaryCrops.java")
        elif tuple(row[:3]) + (row[3], str(float(row[4])), row[5], row[6]) != tuple(want[:3]) + (want[3], str(float(want[4])), want[5], want[6]):
            ctx.error("food-table", "crop %s differs: Java %s, table %s" % (cid, row, want), file=JAVA + "crops/CulinaryCrops.java")
    for cid in rows:
        if cid not in {c[0] for c in CROPS}:
            ctx.error("food-table", "crop %s is in CulinaryCrops.java but not in culinary_table.py" % cid, file=JAVA + "crops/CulinaryCrops.java")
    spices = set(SPICE_ROW.findall(read(JAVA + "spices/Spices.java")))
    if spices != {s[0] for s in SPICES}:
        ctx.error("food-table", "Spices.java and culinary_table.py differ: %s" % sorted(spices ^ {s[0] for s in SPICES}),
                  file=JAVA + "spices/Spices.java")
    perennials = read(JAVA + "crops/Perennials.java")
    for bid, cuttings, produce, _ in PERENNIALS:
        for ident in (bid, cuttings, produce):
            if '"%s"' % ident not in perennials:
                ctx.error("food-table", "%s is in culinary_table.py but not registered in Perennials.java" % ident,
                          file=JAVA + "crops/Perennials.java")
    if not re.search(r"class\s+CulinaryCropBlock\s+extends\s+CropBlock\b", read(JAVA + "crops/CulinaryCropBlock.java")):
        ctx.error("food-block", "CulinaryCropBlock must extend CropBlock (the crop machines rely on it)", file=JAVA + "crops/CulinaryCropBlock.java")
    if not re.search(r"class\s+PerennialBlock\s+extends\s+SweetBerryBushBlock\b", read(JAVA + "crops/PerennialBlock.java")):
        ctx.error("food-block", "PerennialBlock must extend SweetBerryBushBlock (the crop machines rely on it)", file=JAVA + "crops/PerennialBlock.java")
    for spec in CROPS:
        if spec[3] > 20 or spec[4] > 1.2:
            ctx.error("food-cap", "%s: nutrition %s / saturation %s is above the cap (20 / 1.2)" % (spec[2], spec[3], spec[4]))


def check_assets(ctx):
    lang = ctx.lang()
    crops_tag = set((ctx.load(RES / "data/minecraft/tags/block/crops.json") or {}).get("values", []))
    farmland = set((ctx.load(RES / "data/minecraft/tags/block/maintains_farmland.json") or {}).get("values", []))
    plants = [("%s_plant" % c[0], c[2], None if c[1] == c[2] else c[1], True) for c in CROPS]
    plants += [(p[0], p[2], p[1], False) for p in PERENNIALS]
    for plant, produce, seed, farmland_crop in plants:
        where = "blockstates/%s.json" % plant
        state = ctx.load(ASSETS / where)
        if state is None:
            ctx.error("food-assets", "%s: missing blockstate" % plant, file="src/main/resources/assets/%s/%s" % (MOD, where))
        else:
            for age in range(4):
                variant = state.get("variants", {}).get("age=%d" % age)
                model = variant.get("model") if isinstance(variant, dict) else None
                if not model:
                    ctx.error("food-assets", "%s: blockstate has no model for age=%d" % (plant, age))
                    continue
                model_path = ASSETS / "models" / (own(model) + ".json") if own(model) else None
                data = ctx.load(model_path) if model_path and model_path.exists() else None
                if data is None:
                    ctx.error("food-assets", "%s: age=%d model %s does not exist" % (plant, age, model))
                    continue
                tex = own(data.get("textures", {}).get("crop", ""))
                if not tex or not (ASSETS / "textures" / (tex + ".png")).exists():
                    ctx.error("food-assets", "%s: age=%d texture is missing (%s)" % (plant, age, tex))
        loot = DATA / "loot_table/blocks" / (plant + ".json")
        text = loot.read_text(encoding="utf-8") if loot.exists() else ""
        for needed in (produce, seed):
            if needed and "%s:%s" % (MOD, needed) not in text:
                ctx.error("food-assets", "%s: loot table does not drop %s" % (plant, needed))
        if "%s:%s" % (MOD, plant) not in crops_tag:
            ctx.error("food-assets", "%s is not in minecraft:crops" % plant)
        if farmland_crop and "%s:%s" % (MOD, plant) not in farmland:
            ctx.error("food-assets", "%s is not in minecraft:maintains_farmland (farmland would dry out under it)" % plant)
        if "block.%s.%s" % (MOD, plant) not in lang:
            ctx.error("food-assets", "%s: lang key block.%s.%s is missing" % (plant, MOD, plant))
        for item in (produce, seed):
            if item and item not in ctx.item_models():
                ctx.error("food-assets", "%s: item model %s is missing" % (plant, item))
            if item and "item.%s.%s" % (MOD, item) not in lang:
                ctx.error("food-assets", "%s: lang key item.%s.%s is missing" % (plant, MOD, item))
    for spice in SPICES:
        if spice[0] not in ctx.item_models() or "item.%s.%s" % (MOD, spice[0]) not in lang:
            ctx.error("food-assets", "spice %s has no item model or lang key" % spice[0])
    if "spice_rack" not in ctx.blockstates():
        ctx.error("food-assets", "the Spice Rack has no blockstate")


def check_tags(ctx):
    for name, want in (("culinary_seeds", seed_ids()), ("culinary_foods", edible_ids()), ("culinary_spices", [s[0] for s in SPICES])):
        have = tag_values(name)
        if have is None:
            ctx.error("food-tag", "tag culinary_foods / culinary_seeds / culinary_spices file %s.json is missing" % name)
            continue
        for ident in want:
            if "%s:%s" % (MOD, ident) not in have:
                ctx.error("food-tag", "%s is not in the item tag %s" % (ident, name))


def culinary_ranks():
    ranks = {}
    for spec in CROPS:
        ranks[spec[1]] = 0
    for spec in CROPS:
        ranks[spec[2]] = max(ranks.get(spec[2], 1), 1) if spec[1] != spec[2] else 1
    for bid, cuttings, produce, _ in PERENNIALS:
        ranks[cuttings] = 0
        ranks[produce] = 1
    for spice in SPICES:
        ranks[spice[0]] = 2
    for have in (tag_values("culinary_foods") or ()):
        ident = have.split(":", 1)[1]
        ranks.setdefault(ident, 3)
    return ranks


def recipe_io(data):
    inputs, outputs = set(), set()
    for path, node in walk(data):
        if not path or not isinstance(node, str):
            continue
        key = path[-1]
        in_result = any(p in ("result", "results") for p in path if isinstance(p, str))
        if key == "id" and in_result:
            outputs.add(own(node) or node)
        elif key == "item" and not in_result:
            inputs.add(own(node) or node)
    return inputs, outputs


def check_recipes(ctx):
    ranks = culinary_ranks()
    graph = {}
    for path, data in ctx.recipes():
        inputs, outputs = recipe_io(data)
        cul_in = {i for i in inputs if i in ranks}
        cul_out = {o for o in outputs if o in ranks}
        for out in cul_out:
            if ranks[out] <= 1:
                ctx.error("food-source", "%s makes %s: seeds, cuttings and crop produce only come from loot tables, grass drops and "
                          "trades" % (path, out), file=path)
            lowest = max((ranks[i] for i in cul_in), default=-1)
            if cul_in and ranks[out] < lowest:
                ctx.error("food-loop", "%s turns a rank-%d item into %s (rank %d): food must not become an ingredient again"
                          % (path, lowest, out, ranks[out]), file=path)
            if out in cul_in:
                ctx.error("food-loop", "%s consumes and makes %s" % (path, out), file=path)
        for i in cul_in:
            graph.setdefault(i, set()).update(cul_out)
    # cycle search over the culinary items
    state = {}

    def visit(node, stack):
        state[node] = 1
        for nxt in sorted(graph.get(node, ())):
            if state.get(nxt) == 1:
                ctx.error("food-loop", "recipes form a cycle: %s" % " -> ".join(stack + [node, nxt]))
            elif nxt not in state:
                visit(nxt, stack + [node])
        state[node] = 2

    for node in sorted(graph):
        if node not in state:
            visit(node, [])


def run(ctx):
    check_java(ctx)
    check_assets(ctx)
    check_tags(ctx)
    check_recipes(ctx)


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
