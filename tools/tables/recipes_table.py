"""Recipes, one line each: run tools/tables/gen_recipes.py after editing. No JSON files by hand: a deleted line takes its file along.

A line is (kind, name, inputs, result[, extra]). Specs ("4x minecraft:sand", "25% slag", "#gated/plates/steel", ("minecraft:water", 250)):
tables_common.py; a bare id or tag is ours. `inputs` and `result` are one spec or a list of them.
  Create kind    ("mixing", "wet_slag", ["2x slag", ("minecraft:water", 250)], ["wet_slag", "10% minecraft:flint"], {"heat": "heated"})
                 milling crushing mixing compacting pressing cutting filling emptying splashing haunting deploying item_application
                 sandpaper_polishing; any other bare kind is a type of ours (chem_mixing, a machine table type, ...)
  crafting       ("shaped", "name", (["AB", "BA"], {"A": "slag", "B": "#c:ingots/iron"}), "4x slag_bricks")
                 ("shapeless", "name", ["2x slag", "minecraft:clay_ball"], "slag_bricks"); "mechanical_crafting" is written like "shaped"
  cooking        ("smelting", "name", "raw_thing", "thing", {"xp": 0.35, "time": 200}); also blasting smoking campfire_cooking
  stonecutting   ("stonecutting", "name", "slag_bricks", "2x slag_brick_slab")
  both ways      ("pack", "slag", "slag", "slag_block")                    9 to 1 and 1 to 9
                 ("bottle", "syrup", ("syrup", 250), ("minecraft:glass_bottle", "syrup_bottle"))   Spout and Item Drain
  sequence       ("sequenced_assembly", "name", ("start_item", [("filling", ("minecraft:lava", 250)), ("deploying", "#gated/plates/steel"),
                 ("pressing",)]), "result", {"loops": 2, "via": "incomplete_thing"})
  extra          time (ticks), heat ("heated" | "superheated"), xp, "if": "modid" (only with that mod), "if_tag": "c:ingots/tin" (only when
                 the tag has items), "fields": {...} for any other JSON field of the type ("keep_held_item", "min_temperature", ...)

In bulk: a dict writes its recipes once per row, with {names} filled in anywhere (names, ids, tags, patterns, amounts):
  {"for": {"m": ["iron", "copper", "zinc"]}, "recipes": [
      ("pressing", "{m}_foil", "#c:plates/{m}", "2x {m}_foil"), ("mixing", "{m}_paste", ["{m}_dust", ("minecraft:water", 100)], "{m}_paste")]},
  "for": {"m": [...], "c": COLOURS} gives every combination; "for": [{"m": "iron", "mb": 90}, {"m": "zinc", "mb": 45}] only these rows
  (values that belong together; "{mb}" alone stays a number). COLOURS are the 16 dyes; WOODS has {wood} and {log} for the 11 vanilla woods.
  "skip": ["zinc_foil"] leaves single recipes out.

Files go to recipe/<kind>/table/<name>.json. The rules still hold: gates and "no infinite metal" in guide/rules.md (check_all looks).
"""

from recipe_lines import COLOURS, WOODS  # noqa: F401

RECIPES = [
    # the Compressed Steel chemistry machines (assets: tools/fluids/gen_compressed_fluids.py)
    {"for": {"id": ["steam_cracker", "hydrotreater", "prilling_tower"]}, "recipes": [
        ("shaped", "compressed_{id}", (["GMG", "SXS", "RSR"], {"G": "steel_gear", "M": "chemical_mechanism", "S": "steel_sheet_block",
                                                             "X": "{id}", "R": "steel_bolts"}), "compressed_{id}")]},
    # Away Factory (assets: tools/awayfactory/gen_away_factory.py)
    ("shaped", "factory_ledger", (["EPE", "SCS", "SBS"], {
        "E": "create:electron_tube", "P": "create:precision_mechanism", "S": "#c:plates/brass", "C": "create:brass_casing",
        "B": "minecraft:book"}), "factory_ledger"),
    ("shaped", "factory_input_dock", ([" E ", "SHS"], {
        "E": "create:electron_tube", "S": "#c:plates/brass", "H": "minecraft:hopper"}), "2x factory_input_dock"),
    ("shaped", "factory_output_dock", (["SHS", " E "], {
        "E": "create:electron_tube", "S": "#c:plates/brass", "H": "minecraft:hopper"}), "2x factory_output_dock"),
    ("shaped", "steel_factory_ledger", (["SPS", "TLT", "SCS"], {
        "P": "create:precision_mechanism", "T": "thermal_mechanism", "S": "#gated/plates/steel", "C": "steel_casing",
        "L": "factory_ledger"}), "steel_factory_ledger"),
    ("shaped", "titanium_factory_ledger", (["SPS", "TLT", "SCS"], {
        "P": "create:precision_mechanism", "T": "thermal_mechanism", "S": "#gated/plates/titanium", "C": "titanium_casing",
        "L": "steel_factory_ledger"}), "titanium_factory_ledger"),
    ("shaped", "factory_fluid_input_dock", ([" E ", "SHS"], {
        "E": "create:electron_tube", "S": "#c:plates/brass", "H": "create:fluid_pipe"}), "2x factory_fluid_input_dock"),
    ("shaped", "factory_fluid_output_dock", (["SHS", " E "], {
        "E": "create:electron_tube", "S": "#c:plates/brass", "H": "create:fluid_pipe"}), "2x factory_fluid_output_dock"),
    ("shaped", "factory_harvest_dock", (["SHS", " E "], {
        "E": "create:electron_tube", "S": "#c:plates/brass", "H": "minecraft:composter"}), "2x factory_harvest_dock"),
    ("shaped", "factory_survey_tool", ([" GE", " SG", "S  "], {
        "E": "create:electron_tube", "G": "#c:plates/brass", "S": "minecraft:stick"}), "factory_survey_tool"),
    # Industry V: scrap bales back to ingots (same 12 offcuts = 1 ingot rate as the loose offcuts)
    {"for": [{"m": "iron", "ingot": "minecraft:iron_ingot"}, {"m": "copper", "ingot": "minecraft:copper_ingot"},
             {"m": "gold", "ingot": "minecraft:gold_ingot"}, {"m": "brass", "ingot": "create:brass_ingot"},
             {"m": "cast_iron", "ingot": "cast_iron_ingot"}, {"m": "titanium", "ingot": "titanium_ingot"}], "recipes": [
        ("compacting", "{m}_bales", ["4x {m}_scrap_bale"], "3x {ingot}", {"heat": "heated"})]},
    # Fluid Expansion V: Quench Polymer goes further than the other quench media
    ("quench_tempering", "carbon_steel_ingot_polymer", ["blister_steel_bar", ("quench_polymer", 25)], "carbon_steel_ingot"),
    ("cryo_quenching", "hardened_steel_quench_polymer", ["red_hot_steel_sheet", ("quench_polymer", 50)], "hardened_steel_sheet"),
]
