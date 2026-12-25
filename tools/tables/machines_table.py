"""Plain processing machines (MachineKit), one entry each: run tools/tables/gen_machines.py after editing. One entry gives the plain,
Compressed and Supercompressed machine with recipe type, art, crafting, processing recipes, JEI page and a Ponder scene.

An entry is a dict:
  id, type          "parts_washer", ("parts_washing", "Parts Washing")   the recipe type (its folder) and its JEI title
  layout            "items(3, 9).withInputTank(4000)"    MachineLayout: items(in, out), .withInputTank(mb),
                    .withSecondTank(mb) after it (recipes with two fluids), .withOutputTanks(n, mb), .withMinRpm(rpm),
                    .withHeat() (recipes may need a burner below; the shaft is then on top),
                    .withCold() (recipes may need a Cold Plate on any side: chilled frozen cryogenic absolute). Limits: 9 item entries and 1 fluid
                    in (2 with the second tank), 4 item results, 6 with the fluids out
  stress            SU per RPM (8x Compressed, 32x Supercompressed)
  look              (shape, accent RGB); shapes: press drum hood hopper tank tower bed
  metal             cast_iron | bronze | steel | titanium | carbon_steel | blazesteel | cryosteel: plates, gears, sheet block, casing colour (the
                    Supercompressed upgrade metal is art.SUPER_LINE)
  craft             (top, centre) of the plain recipe CTC/PMP/CKC (C plate, P centre, M mechanism, K shaft), or
                    (pattern, key) for your own. Keep the gates: guide/rules.md
  recipes           [(name, inputs, results[, {"time": ticks, "heat": "heated" | "superheated" | "ultra", "cold": "frozen"}])]   specs: tables_common.py; 100 ticks
                    by default
  info              what it does, in a sentence. Stress and a recipe list are added to the JEI text by the generator
Optional:
  name              shown name (default: the id in words)
  mechanism         default "thermal_mechanism"
  map               MapColor constant (default METAL)
  advancement       (path, parent, title, description[, frame]), done on holding the plain machine
  rows              True: also a Parallel, Routed (per-lane package routes) and Compressed Parallel version, three lanes
                    each, with their art, crafting and JEI (RowKit). Needs a `metal`; no advancements or Ponder for them
  ponder            keys to override in its Ponder scene (format: ponder_table.py), or False for none

Example:
  {"id": "parts_washer", "type": ("parts_washing", "Parts Washing"), "layout": "items(1, 9).withInputTank(4000)", "stress": 8,
   "look": ("tank", (70, 140, 190)), "metal": "steel", "craft": ("create:fluid_pipe", "create:propeller"),
   "recipes": [("clean_gear", ["greasy_gear", ("minecraft:water", 250)], ["steel_gear", "25% slag"])],
   "info": "Washes grease off used parts."},
"""

MACHINES = [
    # Fluid Expansion V: clean water
    {"id": "membrane_press", "type": ("membrane_pressing", "Membrane Pressing"), "layout": "items(3, 3)", "stress": 8,
     "look": ("press", (90, 160, 200)), "metal": "bronze", "craft": ("create:mechanical_press", "#gated/plates/bronze"),
     "recipes": [("membrane", ["4x plastic_sheet", "nylon_bushing"], ["2x membrane"], {"time": 160}),
                 ("membrane_ptfe", ["2x ptfe_resin", "nylon_bushing"], ["3x membrane"], {"time": 160})],
     "info": "Presses polymer film into Reverse Osmosis membranes, more of them for the material than the workbench gives.",
     "advancement": ("fluid5/membrane_press", "createevenmorerecipes:fluids2/root", "Thin Skin", "Press membranes in a Membrane Press")},
    {"id": "ion_exchange_column", "type": ("ion_exchange", "Ion Exchange"), "layout": "items(2, 2).withInputTank(4000).withOutputTanks(1, 4000)",
     "stress": 4, "look": ("tower", (110, 170, 120)), "metal": "bronze", "mechanism": "chemical_mechanism",
     "craft": ("create:fluid_pipe", "create:fluid_tank"),
     "recipes": [("soften", ["ion_exchange_resin", ("createevenmorerecipes:hard_water", 2000)], ["spent_resin", ("createevenmorerecipes:soft_water", 2000)], {"time": 200}),
                 ("desalt_brackish", ["ion_exchange_resin", ("createevenmorerecipes:brackish_water", 1000)], ["spent_resin", ("minecraft:water", 900)], {"time": 200}),
                 ("regenerate", ["spent_resin", "salt", ("minecraft:water", 250)], ["ion_exchange_resin", ("createevenmorerecipes:brine", 250)], {"time": 120})],
     "info": "Softens hard water with resin beads. The beads come out spent, and salt water washes them back to life.",
     "advancement": ("fluid5/ion_exchange_column", "createevenmorerecipes:fluid5/membrane_press", "Swapping Ions", "Soften water in an Ion Exchange Column")},
    {"id": "salt_crystallizer", "type": ("salt_crystallizing", "Salt Crystallizing"), "layout": "items(1, 4).withInputTank(4000).withHeat()",
     "stress": 4, "look": ("hopper", (210, 190, 170)), "metal": "cast_iron", "craft": ("create:basin", "minecraft:iron_bars"),
     "recipes": [("seawater", [("createevenmorerecipes:seawater", 1000)], ["3x salt", "5% halite_crystal"], {"time": 200, "heat": "heated"}),
                 ("brine", [("createevenmorerecipes:brine", 500)], ["3x salt", "25% halite_crystal"], {"time": 160, "heat": "heated"}),
                 ("nether_brine", [("createevenmorerecipes:nether_brine", 500)], ["2x salt", "rose_salt_crystal"], {"time": 200, "heat": "heated"}),
                 ("deep_brine", [("createevenmorerecipes:deep_brine", 1000)], ["2x epsom_salt", "25% halite_crystal"], {"time": 200, "heat": "heated"})],
     "info": "Boils salty water down to salt and grows crystals for decoration. Needs a burner underneath.",
     "advancement": ("fluid5/salt_crystallizer", "createevenmorerecipes:fluid5/membrane_press", "Grain of Salt", "Grow salt in a Salt Crystallizer")},
    {"id": "flocculator", "type": ("flocculating", "Flocculating"), "layout": "items(1, 4).withInputTank(4000).withSecondTank(2000).withOutputTanks(1, 4000)",
     "stress": 8, "look": ("tank", (150, 140, 90)), "metal": "steel", "mechanism": "chemical_mechanism", "craft": ("create:mechanical_mixer", "create:fluid_pipe"),
     "recipes": [("silt_water", [("createevenmorerecipes:silt_water", 1000), ("createevenmorerecipes:flocculant", 50)], [("minecraft:water", 950), "river_silt", "30% river_silt"], {"time": 100}),
                 ("greywater", [("createevenmorerecipes:greywater", 1000), ("createevenmorerecipes:flocculant", 100)], [("createevenmorerecipes:soft_water", 750), "20% minecraft:clay_ball"], {"time": 160}),
                 ("sewage", [("createevenmorerecipes:sewage", 1000), ("createevenmorerecipes:flocculant", 250)], [("createevenmorerecipes:greywater", 700), "50% minecraft:bone_meal"], {"time": 200}),
                 ("brackish_water", [("createevenmorerecipes:brackish_water", 1000), ("createevenmorerecipes:flocculant", 100)], [("createevenmorerecipes:hard_water", 850), "20% salt"], {"time": 160})],
     "info": "Flocculant clumps the dirt in water together so it settles out, much faster and cleaner than a Settling Tank.",
     "advancement": ("fluid5/flocculator", "createevenmorerecipes:fluid5/membrane_press", "Clumping Together", "Clear water in a Flocculator")},
]
