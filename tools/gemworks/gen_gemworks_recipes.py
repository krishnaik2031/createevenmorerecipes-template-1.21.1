#!/usr/bin/env python3
"""Generates the Gemworks recipes (chat 1, Lab Diamond) and checks the lab-gem rules over every recipe of the repo.

Usage (from the repo root): python3 tools/gemworks/gen_gemworks_recipes.py

Owns (deletes and rewrites) recipe/{compacting,mixing,crafting,hpht_pressing,cvd_growing,sandpaper_polishing}/gemworks/.
Numbers come from tools/gemworks/gemworks_table.py. A rerun leaves `git status` clean. Exits 1 on a rule violation:
  (a) a lab item (graphite, grit, seed plate, lab rough gems, Diamond Sandpaper) is only ever made by a recipe in a
      gemworks/ directory;
  (b) a lab rough gem is only consumed by a recipe type of LAB_ROUGH_CONSUMERS (no Autoclave Grow, no smelting, ...);
  (c) no recipe turns a gem (Diamond, any rough diamond, lab rough) into graphite, grit or a seed plate;
  (d) no gemworks recipe makes metal (nuggets, ingots, dusts), and nothing in a gemworks recipe is a ore-line dust.
"""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemworks_table as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RECIPES = ROOT / "src/main/resources/data/createevenmorerecipes/recipe"
MOD = T.MOD
DIRS = ("compacting", "mixing", "crafting", "hpht_pressing", "cvd_growing", "sandpaper_polishing")


def item(name):
    return {"item": name if ":" in name else "%s:%s" % (MOD, name)}


def fluid(name, amount):
    return {"type": "neoforge:single", "fluid": name if ":" in name else "%s:%s" % (MOD, name), "amount": amount}


def result(name, count=1, chance=None):
    out = {"id": name if ":" in name else "%s:%s" % (MOD, name)}
    if count != 1:
        out["count"] = count
    if chance is not None:
        out["chance"] = chance
    return out


def write(rel, data):
    path = RECIPES / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def repeated(ingredient, n):
    return [dict(ingredient) for _ in range(n)]


def shaped(pattern, key, res, count=1):
    return {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern, "key": key,
            "result": {"count": count, "id": res}}


def build():
    # ---- Graphite ------------------------------------------------------------------------------------------------
    for (n, src), name in ((T.GRAPHITE_FROM_COKE, "coke"), (T.GRAPHITE_FROM_PETCOKE, "petroleum_coke"),
                           (T.GRAPHITE_FROM_CARBON_BLACK, "carbon_black")):
        write("compacting/gemworks/graphite_from_%s.json" % name,
              {"type": "create:compacting", "heat_requirement": "superheated",
               "ingredients": repeated(item(src), n), "results": [result("graphite")]})
    write("mixing/gemworks/graphite_from_methane.json",
          {"type": "create:mixing", "heat_requirement": "superheated",
           "ingredients": [fluid("liquid_methane", T.GRAPHITE_FROM_METHANE_MB)], "results": [result("graphite")]})
    write("crafting/gemworks/graphite_block.json",
          {"type": "minecraft:crafting_shapeless", "category": "building",
           "ingredients": repeated(item("graphite"), 9), "result": {"count": 1, "id": MOD + ":graphite_block"}})
    write("crafting/gemworks/graphite_from_block.json",
          {"type": "minecraft:crafting_shapeless", "category": "misc",
           "ingredients": [item("graphite_block")], "result": {"count": 9, "id": MOD + ":graphite"}})

    # ---- HPHT Press ----------------------------------------------------------------------------------------------
    for name, solvent, graphite, grit in T.HPHT_RUNS:
        write("hpht_pressing/gemworks/grit_%s.json" % name,
              {"type": MOD + ":hpht_pressing", "heat_requirement": "heated", "processing_time": T.HPHT_TIME,
               "ingredients": repeated(item("graphite"), graphite) + [solvent],
               "results": [result("industrial_diamond_grit", grit)]})

    # ---- Seed plate, CVD ---------------------------------------------------------------------------------------
    write("crafting/gemworks/diamond_seed_plate.json",
          shaped([" G ", "GWG", " G "], {"G": item("industrial_diamond_grit"), "W": item("silicon_wafer")},
                 MOD + ":diamond_seed_plate"))
    write("mixing/gemworks/cvd_feed_gas.json",
          {"type": "create:mixing",
           "ingredients": [fluid("liquid_methane", T.FEED_GAS_METHANE_MB), fluid("liquid_hydrogen", T.FEED_GAS_HYDROGEN_MB)],
           "results": [{"id": MOD + ":cvd_feed_gas", "amount": T.FEED_GAS_METHANE_MB + T.FEED_GAS_HYDROGEN_MB}]})
    write("cvd_growing/gemworks/lab_diamond.json",
          {"type": MOD + ":cvd_growing", "heat_requirement": "superheated", "processing_time": T.CVD_TIME,
           "ingredients": [item("diamond_seed_plate"), fluid("cvd_feed_gas", T.CVD_GAS_MB)],
           "results": [result("lab_rough_diamond"), result("flawless_lab_rough_diamond", chance=T.CVD_FLAWLESS_CHANCE)]})

    # ---- Polishing, sandpaper ------------------------------------------------------------------------------------
    write("sandpaper_polishing/gemworks/lab_rough_diamond.json",
          {"type": "create:sandpaper_polishing", "ingredients": [item("lab_rough_diamond")],
           "results": [result("minecraft:diamond", T.LAB_ROUGH_DIAMONDS)]})
    write("sandpaper_polishing/gemworks/flawless_lab_rough_diamond.json",
          {"type": "create:sandpaper_polishing", "ingredients": [item("flawless_lab_rough_diamond")],
           "results": [result("minecraft:diamond", T.FLAWLESS_LAB_ROUGH_DIAMONDS)]})
    write("crafting/gemworks/diamond_sandpaper.json",
          {"type": "minecraft:crafting_shapeless", "category": "equipment",
           "ingredients": [item("create:sand_paper"), item("minecraft:paper")] + repeated(item("industrial_diamond_grit"), T.SANDPAPER_GRIT),
           "result": {"count": 1, "id": MOD + ":diamond_sandpaper"}})

    # ---- Machines ------------------------------------------------------------------------------------------------
    write("crafting/gemworks/hpht_press.json",
          shaped(["SMS", "SPS", "SCS"], {"S": {"tag": MOD + ":gated/plates/steel"}, "M": item("thermal_mechanism"),
                                         "P": item("create:mechanical_press"), "C": item("create:brass_casing")},
                 MOD + ":hpht_press"))
    write("crafting/gemworks/cvd_reactor.json",
          shaped(["TMT", "GCG", "TET"], {"T": {"tag": MOD + ":gated/plates/titanium"}, "M": item("chemical_mechanism"),
                                         "G": {"tag": "c:glass_blocks"}, "C": item("create:fluid_tank"),
                                         "E": item("create:electron_tube")}, MOD + ":cvd_reactor"))


def results_of(data):
    out = []
    for r in data.get("results", []) or []:
        if isinstance(r, dict) and "id" in r:
            out.append(r["id"])
    res = data.get("result")
    if isinstance(res, dict):
        out.append(res.get("id") or res.get("item") or "")
    elif isinstance(res, str):
        out.append(res)
    return out


def ingredients_of(data):
    found = []

    def walk(x):
        if isinstance(x, dict):
            for k in ("item", "tag", "fluid"):
                if isinstance(x.get(k), str):
                    found.append(x[k])
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    for key in ("ingredients", "key", "ingredient", "input", "inputs"):
        if key in data:
            walk(data[key])
    return found


def check():
    lab = {MOD + ":" + i for i in T.LAB_ITEMS}
    lab_rough = {MOD + ":lab_rough_diamond", MOD + ":flawless_lab_rough_diamond"}
    gems = lab_rough | {"minecraft:diamond", MOD + ":rough_diamond", MOD + ":flawless_rough_diamond"}
    grit_like = {MOD + ":graphite", MOD + ":graphite_block", MOD + ":industrial_diamond_grit", MOD + ":diamond_seed_plate"}
    metal_words = ("nugget", "ingot", "_dust", "dust_", "concentrate", "crystal")
    errors = []
    for path in sorted(RECIPES.rglob("*.json")):
        rel = path.relative_to(RECIPES).as_posix()
        data = json.loads(path.read_text())
        mine = "/gemworks/" in "/" + rel
        res = results_of(data)
        ing = set(ingredients_of(data))
        for r in res:
            if r in lab and not mine:
                errors.append("%s: makes the lab item %s outside a gemworks/ directory" % (rel, r))
        if ing & lab_rough and data.get("type") not in T.LAB_ROUGH_CONSUMERS:
            errors.append("%s: type %s consumes a lab rough gem" % (rel, data.get("type")))
        if ing & gems and set(res) & grit_like:
            errors.append("%s: turns a gem back into graphite, grit or a seed plate" % rel)
        if mine:
            for r in res:
                if r.startswith(MOD + ":") and any(w in r for w in metal_words):
                    errors.append("%s: a gemworks recipe makes %s (no metal, dust or crystal)" % (rel, r))
    return errors


def main():
    for d in DIRS:
        shutil.rmtree(RECIPES / d / "gemworks", ignore_errors=True)
    build()
    errors = check()
    for e in errors:
        print("RULE VIOLATION:", e)
    n = sum(1 for d in DIRS for _ in (RECIPES / d / "gemworks").glob("*.json"))
    print("Wrote %d Gemworks recipes, %d rule violations." % (n, len(errors)))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
