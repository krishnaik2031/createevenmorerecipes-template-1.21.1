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
]
