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
    # ---- Sifting Industry chat 8: soil ----
    {"id": "soil_grader", "type": ("soil_grading", "Soil Grading"), "layout": "items(3, 4)", "stress": 4, "look": ("hopper", (132, 96, 64)), "metal": "bronze",
     "craft": ("create:andesite_casing", "create:brass_hand"),
     "recipes": [("grade_dirt", ["4x minecraft:dirt"], ["2x graded_loam", "25% minecraft:gravel", "25% minecraft:clay_ball"]),
                 ("enrich_loam", ["graded_loam", "leaf_mould", "rich_compost"], ["black_earth"])],
     "info": "Grades dirt into Graded Loam, and works that, Leaf Mould and Rich Compost into Black Earth.",
     "ponder": {"item": "4x minecraft:dirt"},
     "advancement": ("workshop/soil_grader", "workshop/sifter", "Good Ground", "Build a Soil Grader")},
    # ---- Sifting Industry chat 7: treasure ----
    {"id": "appraisal_bench", "type": ("appraising", "Appraising"), "layout": "items(1, 4).withInputTank(4000)", "stress": 4, "look": ("bed", (150, 100, 60)), "metal": "bronze",
     "craft": ("create:goggles", "create:andesite_casing"),
     "recipes": [("clean_relic", ["crusted_relic", ("minecraft:water", 100)], ["40% old_coin", "20% clay_idol", "10% silver_coin", "20% map_corner"], {"time": 200})],
     "info": "Brushes the crust off old finds to see what they are. Needs water.",
     "ponder": {"item": "4x createevenmorerecipes:crusted_relic"},
     "advancement": ("workshop/appraisal_bench", "workshop/sifter", "Worth a Look", "Build an Appraisal Bench")},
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
    # ---- Oil Expansion chat 10: refinery scale and control ----
    {"id": "catalyst_regenerator", "type": ("catalyst_regeneration", "Catalyst Regeneration"),
     "layout": "items(4, 1).withInputTank(4000).withOutputTanks(1, 4000).withHeat()", "stress": 8, "look": ("drum", (176, 120, 60)),
     "metal": "steel", "mechanism": "chemical_mechanism", "craft": ("create:fluid_pipe", "create:blaze_burner"),
     "recipes": [("regenerate", ["4x spent_catalyst", ("oxygen", 500)], ["zeolite_catalyst", ("carbon_dioxide", 500)],
                  {"heat": "heated", "time": 200})],
     "ponder": {"item": "4x createevenmorerecipes:spent_catalyst"},
     "info": "Burns the coke off Spent Catalyst: four make one fresh Zeolite Catalyst, and the Carbon Dioxide can go down an Injection Well.",
     "advancement": ("oil_expansion/clean_burn_off", "oil_expansion/crumbs", "Back From the Coke", "Build a Catalyst Regenerator")},
    {"id": "sulfur_recovery_unit", "type": ("sulfur_recovery", "Sulfur Recovery"),
     "layout": "items(1, 1).withInputTank(4000).withSecondTank(4000).withOutputTanks(2, 4000).withHeat()", "stress": 8,
     "look": ("tower", (210, 190, 60)), "metal": "steel", "mechanism": "chemical_mechanism",
     "craft": ("create:fluid_pipe", "create:fluid_tank"),
     "recipes": [("claus", [("hydrogen_sulfide", 1000), ("oxygen", 500)], [("molten_sulfur", 500), ("minecraft:water", 250)],
                  {"heat": "heated", "time": 120})],
     "ponder": False,
     "info": "Turns Hydrogen Sulfide from the Hydrocracker, Hydrotreater and Amine Treater into Molten Sulfur.",
     "advancement": ("oil_expansion/sweet_victory", "oil_expansion/crumbs", "Sweet Victory", "Build a Sulfur Recovery Unit")},
    {"id": "crude_assay_lab", "type": ("crude_assaying", "Crude Assaying"),
     "layout": "items(1, 1).withInputTank(4000).withSecondTank(4000).withOutputTanks(1, 4000)", "stress": 8,
     "look": ("bed", (90, 140, 150)), "metal": "steel", "craft": ("create:spout", "create:brass_casing"),
     "recipes": [("light_sweet_blend", [("crude_oil", 500), ("synthetic_crude", 500)], [("blended_crude", 1000)]),
                 ("desalted_heavy_blend", [("desalted_crude", 500), ("heavy_crude", 500)], [("blended_crude", 1000)])],
     "ponder": False, "info": "Matches two unlike crudes into Blended Crude, which yields more cuts.",
     "advancement": ("oil_expansion/house_blend", "oil_expansion/crumbs", "House Blend", "Build a Crude Assay Lab")},
    # ---- Sifting Industry chat 5: screening ----
    {"id": "rotary_screen", "type": ("screening", "Screening"), "layout": "items(1, 4)", "stress": 8, "look": ("drum", (168, 122, 62)), "metal": "bronze",
     "craft": ("minecraft:iron_bars", "create:encased_fan"),
     "recipes": [("screen_spoil", ["mixed_spoil"], ["25% minecraft:gravel", "25% minecraft:sand", "25% minecraft:dirt", "25% minecraft:clay_ball"]),
                 ("screen_coarse_dirt", ["minecraft:coarse_dirt"], ["minecraft:dirt", "50% minecraft:gravel"]),
                 ("screen_silt", ["river_silt"], ["25% minecraft:clay_ball", "25% minecraft:sand"]),
                 ("screen_slag", ["slag_gravel"], ["50% minecraft:gravel", "25% minecraft:flint", "25% minecraft:sand"])],
     "info": "Tumbles Mixed Spoil and other fill back into its parts, without a mesh.",
     "advancement": ("workshop/rotary_screen", "workshop/sifter", "Round and Round", "Build a Rotary Screen")},
    {"id": "shaker_table", "type": ("table_washing", "Table Washing"), "layout": "items(1, 4).withInputTank(4000)", "stress": 8, "look": ("bed", (70, 130, 160)), "metal": "bronze",
     "craft": ("create:propeller", "create:andesite_casing"),
     "recipes": [("shake_sand", ["#minecraft:sand", ("minecraft:water", 100)], ["30% river_silt", "20% minecraft:clay_ball"]),
                 ("shake_tailings", ["2x gravel_tailings", ("minecraft:water", 100)], ["50% river_silt", "25% minecraft:sand"]),
                 ("shake_gravel", ["minecraft:gravel", ("minecraft:water", 100)], ["40% minecraft:flint", "30% minecraft:sand"])],
     "info": "Washes fine material over a shaking deck, settling out River Silt and clay. Belts feed it.",
     "ponder": {"item": "8x minecraft:sand"},
     "advancement": ("workshop/shaker_table", "workshop/sifter", "Shake It Out", "Build a Shaker Table")},
    # ---- Industry V chat 1: scrapyard and sheet shop ----
    {"id": "log_splitter", "type": ("log_splitting", "Log Splitting"), "layout": "items(1, 3)", "stress": 8, "look": ("press", (140, 96, 52)), "metal": "steel",
     "craft": ("minecraft:iron_axe", "create:mechanical_saw"),
     "recipes": [("split_logs", ["#minecraft:logs_that_burn"], ["6x firewood", "25% bark", "25% sawdust"])],
     "info": "Splits logs into Firewood, with some Bark and Sawdust.", "ponder": {"item": "8x minecraft:oak_log"},
     "advancement": ("industry5/log_splitter", "fluid_industry/root", "Split the Difference", "Build a Log Splitter")},
    {"id": "scrap_baler", "type": ("scrap_baling", "Scrap Baling"), "layout": "items(9, 1)", "stress": 8, "look": ("press", (90, 120, 80)), "metal": "steel",
     "craft": ("create:mechanical_press", "create:brass_casing"),
     "recipes": [(m + "_bale", ["9x " + m + "_offcuts"], [m + "_scrap_bale"]) for m in
                 ("iron", "copper", "gold", "brass", "cast_iron", "titanium")],
     "info": "Presses nine Offcuts of one metal into a Scrap Bale. Four bales give three ingots when heated-compacted.",
     "advancement": ("industry5/scrap_baler", "fluid_industry/root", "Nothing Wasted", "Build a Scrap Baler")},
    {"id": "alligator_shear", "type": ("shearing_stock", "Shearing"), "layout": "items(1, 1)", "stress": 8, "rows": True, "look": ("bed", (170, 70, 50)), "metal": "steel",
     "craft": ("minecraft:shears", "create:andesite_casing"),
     "recipes": [(m + "_strips", ["#gated/plates/" + p], ["2x " + m + "_strip"]) for m, p in
                 (("steel", "steel"), ("galvanized", "galvanized_iron"), ("stainless", "stainless_steel"))],
     "ponder": {"item": "2x createevenmorerecipes:steel_sheet"}, "info": "Shears a sheet metal plate into two strips.",
     "advancement": ("industry5/alligator_shear", "fluid_industry/root", "Snip Snap", "Build an Alligator Shear")},
    {"id": "plate_bending_rolls", "type": ("plate_bending", "Plate Bending"), "layout": "items(2, 1)", "stress": 8, "look": ("drum", (80, 110, 150)), "metal": "steel",
     "craft": ("create:shaft", "create:mechanical_press"),
     "recipes": [(m + "_curve", ["2x #gated/plates/" + p], [m + "_curved_plate"]) for m, p in
                 (("steel", "steel"), ("galvanized", "galvanized_iron"), ("stainless", "stainless_steel"))],
     "ponder": {"item": "2x createevenmorerecipes:steel_sheet"}, "info": "Rolls two plates into a curved plate.",
     "advancement": ("industry5/plate_bending_rolls", "fluid_industry/root", "Around the Bend", "Build Plate Bending Rolls")},
    {"id": "press_brake", "type": ("brake_forming", "Brake Forming"), "layout": "items(2, 1)", "stress": 8, "rows": True, "look": ("press", (200, 160, 60)), "metal": "steel",
     "craft": ("create:mechanical_press", "create:andesite_casing"),
     "recipes": [("steel_channel", ["2x steel_strip"], ["steel_channel"]),
                 ("galvanized_bracket", ["2x galvanized_strip"], ["galvanized_bracket"]),
                 ("stainless_trim", ["2x stainless_strip"], ["stainless_trim"])],
     "info": "Folds two strips into a channel, bracket or trim.",
     "advancement": ("industry5/press_brake", "fluid_industry/root", "Fold Here", "Build a Press Brake")},
    {"id": "phosphating_bath", "type": ("phosphating", "Phosphating"), "layout": "items(1, 1).withInputTank(2000)", "stress": 4, "mechanism": "chemical_mechanism", "look": ("tank", (70, 80, 70)), "metal": "steel",
     "craft": ("create:fluid_pipe", "create:fluid_tank"),
     "recipes": [("phosphate_plate", ["#gated/plates/steel", ("phosphoric_acid", 100)], ["phosphated_steel_plate"])],
     "ponder": {"item": "createevenmorerecipes:steel_sheet"}, "info": "Dips steel plates in Phosphoric Acid for a dark, rust-proof coat.",
     "advancement": ("industry5/phosphating_bath", "fluid_industry/root", "Dark Finish", "Build a Phosphating Bath")},
    # ---- Steel Variants chat 8: armour ----
    {"id": "drop_press", "type": ("drop_pressing", "Drop Pressing"), "layout": "items(2, 1)", "stress": 16, "look": ("press", (96, 108, 92)), "metal": "steel",
     "craft": (["ATA", "SPS", "AKA"], {"A": "#createevenmorerecipes:gated/plates/armour_steel", "T": "createevenmorerecipes:thermal_mechanism",
               "S": "create:shaft", "P": "create:mechanical_press", "K": "createevenmorerecipes:armour_steel_casing"}),
     "recipes": [("ballistic_plate", ["2x armour_plate"], ["ballistic_plate"], {"time": 200}),
                 ("blast_hinge", ["#createevenmorerecipes:gated/ingots/armour_steel", "2x armour_steel_bolts"], ["blast_hinge"])],
     "ponder": {"item": "2x createevenmorerecipes:armour_plate"}, "info": "A heavy press that stamps Ballistic Plates and Blast Hinges.",
     "advancement": ("steel_variants/drop_press", "steel_variants/root", "Stamp of Approval", "Build a Drop Press")},
    # Fluid Expansion V chat 2
    {"id": "hose_crimper", "type": ("hose_crimping", "Hose Crimping"), "layout": "items(3, 3)", "stress": 8, "look": ("press", (200, 120, 60)),
     "metal": "bronze", "craft": ("create:mechanical_press", "#createevenmorerecipes:gated/plates/bronze"),
     "recipes": [("braided_hose", ["2x hose", "2x copper_wire"], ["3x braided_hose"], {"time": 100}),
                 ("reinforced_hose", ["2x braided_hose", "2x steel_wire"], ["3x reinforced_hose"], {"time": 160}),
                 ("quick_hose", ["2x braided_hose", "rubber_gasket"], ["3x quick_hose"], {"time": 100})],
     "info": "Crimps braid onto hose, three lengths for the material the workbench turns into two.",
     "advancement": ("fluid5/hose_crimper", "createevenmorerecipes:fluid5/membrane_press", "Crimp My Style", "Crimp hoses in a Hose Crimper")},
    # Industry V chat 2: boiler shop
    {"id": "riveting_press", "type": ("press_riveting", "Press Riveting"), "layout": "items(3, 1)", "stress": 8, "look": ("press", (150, 90, 60)), "metal": "steel",
     "craft": ("minecraft:anvil", "create:mechanical_press"),
     "recipes": [("steel_rivets", ["#gated/rods/steel"], ["4x steel_rivets"]),
                 ("boiler_shell", ["2x steel_curved_plate", "4x steel_rivets"], ["boiler_shell"], {"time": 160}),
                 ("dished_end", ["2x #gated/plates/steel"], ["steel_dished_end"]),
                 ("boiler_drum", ["boiler_shell", "2x steel_dished_end", "6x steel_rivets"], ["boiler_drum"], {"time": 240})],
     "ponder": {"item": "createevenmorerecipes:steel_rod"}, "info": "Sets rivets and dishes plate: rivets, boiler shells, dished ends and whole drums.",
     "advancement": ("industry5/riveting_press", "fluid_industry/root", "Hot Rivets", "Build a Riveting Press")},
]
