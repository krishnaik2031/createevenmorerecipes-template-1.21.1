"""New Grand Multiblocks, one entry each; run tools/multiblocks/gen_multiblocks.py after editing. The structures from before this table
stay in that script and in MultiblockDef.java.

One entry gives the MultiblockDef constant, the controller and (if new) the shell block with art, loot, tags and crafting, the
grand_multiblock recipes, the texts, the tier advancement's item list, and through the shared code JEI and Ponder.

An entry is a dict:
  id, name     "boiler_shop", "Boiler Shop"
  tier         frontier cast_iron steel titanium carbon_steel blazesteel cryosteel
  size         (width, height, depth), odd width; hollow shell, controller in the middle of the front's bottom row
  wall         a wall block id, or a new one: {"id": "boiler_shop_casing", "base": RGB, "dark": RGB,
               "style": brick slat rib rivet panel truss glass, "craft": (pattern, key[, count 4])}   (glass needs Java by hand)
  time         ticks per run
  summary      what it does, one or two sentences (size and shell are added)
  recipes      [(name, inputs, results[, {"time": ticks, "heat": "heated"}])]   specs: tools/tables/tables_common.py
               or ("copy", "washing/x", name, factor): a single machine's recipe in bulk at the same ratios
Optional:
  stress       SU per RPM; given = it needs a Kinetic Port
  heat         True: needs heat below
  cold         ColdLevel constant, e.g. "ABSOLUTE"
  walls        least number of plain walls in the shell (default half of the shell)
  mechanism    of the controller, default thermal_mechanism (frontier: always the Andesite Mechanism)

Example:
  {"id": "boiler_shop", "name": "Boiler Shop", "tier": "steel", "size": (5, 4, 5), "time": 160, "stress": 24,
   "wall": {"id": "boiler_shop_casing", "base": (120, 124, 130), "dark": (70, 74, 80), "style": "rivet",
            "craft": (["SB", "BS"], {"S": "#gated/plates/steel", "B": "minecraft:bricks"})},
   "summary": "Rolls and rivets boiler plate in bulk.",
   "recipes": [("copy", "plate_rolling/machines/boiler_plate", "boiler_plate_bulk", 4)]},
"""

NEW_MULTIBLOCKS = [
    {"id": "petroleum_complex", "name": "Petroleum Complex", "tier": "steel", "size": (5, 6, 5), "time": 200, "stress": 32,
     "heat": True,
     "wall": {"id": "petroleum_complex_casing", "base": (108, 112, 104), "dark": (58, 60, 54), "style": "rib",
              "craft": (["SP", "PS"], {"S": "#gated/plates/steel", "P": "create:fluid_pipe"})},
     "mechanism": "chemical_mechanism",
     "summary": "Takes four cuts out of crude oil at once. Blended Crude from a Crude Assay Lab yields more.",
     "recipes": [("crude_cuts", [("crude_oil", 1000)],
                  [("gasoline", 250), ("kerosene", 200), ("diesel", 350), ("fuel_oil", 200), "25% paraffin_wax"],
                  {"heat": "heated"}),
                 ("blended_cuts", [("blended_crude", 1000)],
                  [("gasoline", 300), ("kerosene", 230), ("diesel", 400), ("fuel_oil", 220), "25% paraffin_wax"],
                  {"heat": "heated"})]},
]
