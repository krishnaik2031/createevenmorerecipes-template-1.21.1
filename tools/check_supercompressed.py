#!/usr/bin/env python3
"""Checks the Supercompressed tier's coverage and recipes, standard library only.

Usage (repo root):  python3 tools/check_supercompressed.py [--only s] [--changed] [--no-warn]

A Supercompressed machine is the upgrade of a Compressed one (guide/systems/compressed.md). Every Compressed block whose
recipe uses a Bronze or Steel Sheet Block (a "candidate") must have a `supercompressed_<rest>` sibling, or be named
below with the reason it does not.

Errors:
  super-missing   a candidate with no Supercompressed sibling that is in none of the lists below (add the sibling, or list
                  it with a reason)
  super-stale     a listed machine that already has a sibling (delete it from the list), or a name that is no candidate
  super-recipe    a Supercompressed crafting recipe that is not: the Compressed machine in the centre, four sheet blocks of
                  the line's metal (Bronze-graded -> Titanium, Steel-graded -> Blazesteel) and the mechanism(s) of the
                  Compressed machine's own recipe (so the Thermal gate is kept)
  super-asset     a Supercompressed block without a loot table, item model or lang name (controllers excepted)
Tiered fluid blocks (pipes, tanks, valves, pumps, steam engines of every metal) are no candidates: they have their own tier
sets and no Supercompressed version.
"""

import re
import sys

from _check_common import ASSETS, DATA, MOD, cli, own

NAME = "check_supercompressed"
PREFIXES = ("super-",)

# Compressed machines of the Compressed Parallel line (Press, Mixer, Deployer, Trip Hammer) and the Steam Hammer already sit on
# Titanium / Blazesteel tiers of their own.
NO_CHANGE = {
    "compressed_mechanical_press", "compressed_mechanical_mixer", "compressed_deployer", "compressed_trip_hammer",
    "compressed_steam_hammer",
}

# Cast Iron-graded: their Supercompressed metal, Fortified Steel, does not exist yet (plan chat 5). Optional.
CAST_IRON = {
    "compressed_concrete_mixer", "compressed_delayed_coker", "compressed_desalter", "compressed_glass_tank_furnace",
    "compressed_mercury_still", "compressed_pyrolysis_retort", "compressed_sewage_digester", "compressed_soul_still",
}

# Not built yet (chats 2-4 of the Supercompressed plan). Delete a name here when its sibling lands.
PENDING = {
        "compressed_acid_etcher", "compressed_algae_bioreactor", "compressed_amalgamator",
        "compressed_amine_treater", "compressed_animal_breeder", "compressed_apiary",
        "compressed_blast_furnace_controller", "compressed_brewing_kettle", "compressed_cane_cutter",
        "compressed_catalytic_reformer", "compressed_centrifuge", "compressed_charge_infuser",
        "compressed_chemical_reactor", "compressed_cinnabar_retort", "compressed_coil_winder",
        "compressed_coke_oven_bricks", "compressed_coke_oven_controller", "compressed_coke_oven_valve",
        "compressed_composter_drum", "compressed_coolant_jacket", "compressed_copper_kettle",
        "compressed_crop_harvester", "compressed_crop_planter", "compressed_cross_breeder",
        "compressed_cryo_chiller", "compressed_cryo_dewar", "compressed_cryo_quench_chamber",
        "compressed_crystal_growth_chamber", "compressed_cutting_fluid_nozzle", "compressed_dairy_churn",
        "compressed_dip_tank", "compressed_drip_oiler", "compressed_egg_collector", "compressed_electrolyzer",
        "compressed_fermentation_vat", "compressed_fertilizer_spreader", "compressed_flotation_cell",
        "compressed_fluid_catalytic_cracker", "compressed_forge_fold_anvil", "compressed_fuel_blending_tank",
        "compressed_furniture_press", "compressed_gas_compressor", "compressed_gas_cylinder",
        "compressed_glassworks", "compressed_horse_gin", "compressed_hydrostatic_press",
        "compressed_injection_molder", "compressed_irrigation_pump", "compressed_irrigation_sprinkler",
        "compressed_item_vacuum", "compressed_jaw_crusher", "compressed_juice_press", "compressed_kelp_tank",
        "compressed_kinetic_sifter", "compressed_mechanical_fisher", "compressed_milker",
        "compressed_mushroom_cellar", "compressed_optics_bench", "compressed_ordnance_filling_station",
        "compressed_oxygen_lance", "compressed_pharmacy_reactor", "compressed_polymerizer", "compressed_pot_still",
        "compressed_pottery_kiln", "compressed_receiver_mill", "compressed_reverse_osmosis_unit",
        "compressed_rifling_bench", "compressed_sawmill", "compressed_seed_oil_press", "compressed_seed_sorter",
        "compressed_service_bay", "compressed_shearer", "compressed_sluice_box", "compressed_smokehouse",
        "compressed_solar_pan", "compressed_solvent_extractor", "compressed_stabilizing_bath",
        "compressed_tree_planter", "compressed_water_tower",
}

FLUID_BLOCK = re.compile(
    r"compressed_(?:(?:bronze|steel|cast_iron)_)?(?:smart_)?(?:fluid_(?:pipe|tank|valve)|mechanical_pump|steam_engine)$")
LINE = {"bronze": "titanium", "steel": "blazesteel"}
SHEETS = {m: "%s:%s_sheet_block" % (MOD, m) for m in ("bronze", "steel", "cast_iron", "titanium", "blazesteel")}


def item_ids(ingredient):
    if isinstance(ingredient, dict):
        return [v for k, v in ingredient.items() if k in ("item", "tag") and isinstance(v, str)]
    if isinstance(ingredient, list):
        return [i for sub in ingredient for i in item_ids(sub)]
    return []


def result_id(data):
    r = data.get("result")
    if isinstance(r, dict):
        return r.get("id") or r.get("item")
    return None


def run(ctx):
    states = ctx.blockstates()
    candidates = {}  # compressed id -> (metal, recipe path, recipe data)
    for path, data in ctx.recipes():
        rid = own(result_id(data))
        if not rid or not rid.startswith("compressed_") or rid not in states or FLUID_BLOCK.match(rid):
            continue
        text = str(data)
        for metal in ("bronze", "steel", "cast_iron"):
            if "'%s'" % SHEETS[metal] in text:
                candidates.setdefault(rid, (metal, path, data))

    listed = {}
    for names, why in ((NO_CHANGE, "NO_CHANGE"), (CAST_IRON, "CAST_IRON"), (PENDING, "PENDING")):
        for n in names:
            listed[n] = why

    for rid, (metal, path, data) in sorted(candidates.items()):
        has = "super" + rid in states
        if metal == "cast_iron":
            if rid not in CAST_IRON and not has:
                ctx.error("super-missing", "%s is Cast Iron-graded: add it to CAST_IRON or build its Supercompressed version" % rid,
                          file=path)
            continue
        if not has and rid not in listed:
            ctx.error("super-missing", "%s has no supercompressed%s: build it, or list it in check_supercompressed.py" %
                      (rid, rid[len("compressed"):]), file=path)
    for name, why in sorted(listed.items()):
        if name not in candidates:
            ctx.error("super-stale", "%s (%s) is not a Bronze/Steel/Cast Iron-graded Compressed machine" % (name, why),
                      file="tools/check_supercompressed.py")
        elif "super" + name in states:
            ctx.error("super-stale", "%s (%s) already has a Supercompressed version: remove it from the list" % (name, why),
                      file="tools/check_supercompressed.py")

    for path, data in ctx.recipes():
        rid = own(result_id(data))
        if not rid or not rid.startswith("supercompressed_"):
            continue
        src = rid[len("super"):]
        if src not in candidates:
            ctx.error("super-recipe", "%s upgrades %s, which is no Compressed machine with a Bronze/Steel recipe" % (rid, src),
                      file=path)
            continue
        metal, _, old = candidates[src]
        if metal not in LINE:
            ctx.error("super-recipe", "%s: %s is %s-graded, which has no Supercompressed line yet" % (rid, src, metal), file=path)
            continue
        key = data.get("key", {})
        pattern = "".join(data.get("pattern", []))
        centre = item_ids(key.get("X"))
        if centre != ["%s:%s" % (MOD, src)]:
            ctx.error("super-recipe", "%s: the centre (X) must be %s:%s, not %s" % (rid, MOD, src, centre), file=path)
        if item_ids(key.get("S")) != [SHEETS[LINE[metal]]] or pattern.count("S") != 4:
            ctx.error("super-recipe", "%s: needs four %s (the %s line)" % (rid, SHEETS[LINE[metal]], LINE[metal]), file=path)
        for k, v in old.get("key", {}).items():
            if k in ("S", "X"):
                continue
            if item_ids(v) != item_ids(key.get(k)):
                ctx.error("super-recipe", "%s: %s must be %s like the Compressed recipe (keeps the Thermal gate)" %
                          (rid, k, item_ids(v)), file=path)

    lang = ctx.lang()
    for state in sorted(states):
        if not state.startswith("supercompressed_"):
            continue
        if state.endswith("_controller"):
            continue
        if not (DATA / "loot_table/blocks" / (state + ".json")).exists():
            ctx.error("super-asset", "%s has no loot table" % state)
        if not (ASSETS / "models/item" / (state + ".json")).exists():
            ctx.error("super-asset", "%s has no item model" % state)
        if "block.%s.%s" % (MOD, state) not in lang:
            ctx.error("super-asset", "%s has no lang name" % state)


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
