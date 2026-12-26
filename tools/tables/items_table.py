"""Plain items and parts (no behaviour of their own), one line each; run tools/tables/gen_items.py after editing.

A line is (id, art, recipes[, options]):
  art      (shape, base[, accent]) with RGB colours; shapes: plate sheet rod tube ring gear coil bolt ingot brick board chip lump
           powder pellets bottle can drum roll fibre crystal pistol nozzle handle bomb mask vest boots
           or "minecraft:item/x@#rrggbb" / "create:item/x@#rrggbb": a recoloured copy of a vanilla or Create texture
  recipes  one or a list of: (kind, inputs, count[, extra])   kind: a processing type of ours ("turning") or Create's ("create:pressing")
                             ("shapeless", inputs, count)
                             ("shaped", ["AB", "BA"], {"A": "x", "B": "#c:y"}, count)
                             ("stonecutting", input, count)
           extra: {"time": ticks, "heat": "heated", "also": ["25% slag"]} (more results). Input specs: tables_common.py
           [] when the item comes from somewhere else (a drop, another table's recipe)
  options  {"name": "Shown Name", "tip": "Tooltip summary.", "when": [("When held", "Does this.")], "tags": ["c:rods/zinc"],
            "stack": 16, "fireproof": True, "fuel": burn ticks, "advancement": (path, parent, title, description[, frame])}

Example:
  ("shot_media", ("pellets", (120, 126, 134)), ("create:mixing", ["2x #c:nuggets/iron", ("minecraft:water", 100)], 4),
   {"tip": "Steel shot. Feeds the Shot Blaster."}),
"""

ITEMS = [
    # Fluid Expansion V: clean water
    ("ion_exchange_resin", ("pellets", (214, 168, 66)), ("create:mixing", ["2x pvc_resin", "sulfur", ("minecraft:water", 250)], 4, {"heat": "heated"}),
     {"tip": "Beads for the _Ion Exchange Column_. Come out spent; salt water regenerates them."}),
    ("spent_resin", ("pellets", (128, 112, 90)), [], {"name": "Spent Resin", "tip": "Full of hardness. An _Ion Exchange Column_ regenerates it with salt."}),
    ("alum", ("crystal", (226, 232, 240)), ("create:mixing", ["minecraft:clay_ball", "sulfur", ("minecraft:water", 250)], 2, {"heat": "heated"}),
     {"tip": "Mix it into water to make _Flocculant_."}),
    ("halite_crystal", ("crystal", (222, 228, 236)), [], {"name": "Halite Crystal", "tip": "Grown in a _Salt Crystallizer_. For decoration."}),
    ("rose_salt_crystal", ("crystal", (232, 146, 138)), [], {"name": "Rose Salt Crystal", "tip": "Grown from Nether Brine in a _Salt Crystallizer_."}),
    ("epsom_salt", ("powder", (236, 236, 230)), [], {"name": "Epsom Salt", "tip": "Crystallized from Deep Brine. For decoration."}),
    # ---- Sifting Industry chat 9: the sea ----
    ("scallop_shell", ("plate", (232, 190, 160)), [], {"tip": "Sifted from _Ocean Sand_. Makes _Shell Bricks_."}),
    ("conch_shell", ("coil", (236, 214, 190)), [], {"tip": "Sifted from _Ocean Sand_. Makes _Mother of Pearl_."}),
    ("pearl", ("pellets", (236, 232, 240)), [], {"tip": "A lucky find in _Ocean Sand_.",
     "advancement": ("workshop/pearl", "workshop/sifter", "Pearl of Great Price", "Sift out a Pearl", "goal")}),
    ("black_pearl", ("pellets", (60, 58, 76)), [], {"tip": "Very rare. Collectors pay well for it."}),
    # ---- Sifting Industry chat 8: soil and life ----
    ("earthworm", ("tube", (188, 116, 112)), [], {"tip": "Sifted from dirt, mud and podzol. Lives in a _Worm Bin_ and makes good bait.",
     "tags": ["createevenmorerecipes:worms", "createevenmorerecipes:fishing_bait/worms"]}),
    ("grub", ("lump", (224, 208, 160)), [], {"tip": "Sifted from podzol and mycelium. Lives in a _Worm Bin_ and makes good bait.",
     "tags": ["createevenmorerecipes:worms", "createevenmorerecipes:fishing_bait/worms"]}),
    ("leaf_mould", ("powder", (112, 84, 52)), ("create:compacting", ["9x #minecraft:leaves"], 2),
     {"tip": "Rotted leaves. Goes into _graded soils_."}),
    # ---- Oil Expansion chat 10 ----
    ("spent_catalyst", ("powder", (74, 70, 66)), [],
     {"tip": "Coked catalyst fines out of the Catalytic Cracker. Burn them clean in a Catalyst Regenerator."}),
    # ---- Sifting Industry chat 6: big screening ----
    ("titanium_screen_panel", ("plate", (188, 190, 200)),
     ("shaped", ["RWR", "WWW", "RWR"], {"R": "#createevenmorerecipes:gated/rods/titanium", "W": "steel_wire"}, 2),
     {"name": "Titanium Screen Panel", "tip": "A woven deck for the _Grand Screening Plant_."}),
    ("titanium_eccentric", ("gear", (178, 180, 192), (110, 116, 130)),
     ("shaped", [" P ", "PSP", " T "], {"P": "#createevenmorerecipes:gated/plates/titanium", "S": "create:shaft", "T": "thermal_mechanism"}, 1),
     {"name": "Titanium Eccentric", "tip": "An off-centre weight that shakes. Goes into the _Grand Screening Plant_ and the _Vibration Motor_."}),
    ("factory_time_upgrade", ("board", (176, 141, 66), (90, 170, 220)),
     ("shaped", [" P ", "BCB", " P "], {"P": "create:precision_mechanism", "B": "#c:plates/brass", "C": "minecraft:clock"}, 1),
     {"name": "Factory Time Upgrade", "tip": "Right-click a Factory Ledger: trips may last _1 hour_ longer. Two at most, never over 8 hours.", "stack": 16,
      "tags": ["createevenmorerecipes:away_time_upgrades"]}),
    ("factory_efficiency_upgrade", ("board", (176, 141, 66), (230, 180, 70)),
     ("shaped", [" P ", "BCB", " P "], {"P": "create:precision_mechanism", "B": "#c:plates/brass", "C": "create:electron_tube"}, 1),
     {"name": "Factory Efficiency Upgrade", "tip": "Right-click a Factory Ledger: _5%%_ more of the measured speed. Two at most, never over 75%%.", "stack": 16,
      "tags": ["createevenmorerecipes:away_efficiency_upgrades"]}),
    # ---- Industry V chat 1: scrapyard and sheet shop ----
    ("firewood", ("rod", (146, 101, 58), (196, 150, 96)), [],
     {"tip": "Split logs from the _Log Splitter_. Burns for _250 ticks_, six to a log.", "fuel": 250, "tags": ["createevenmorerecipes:industry5_items"]}),
    ("steel_strip", ("rod", (128, 134, 143)), [],
     {"tip": "Sheared from a _Steel Plate_ by the _Alligator Shear_. Feeds the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("steel_curved_plate", ("tube", (128, 134, 143)), [],
     {"tip": "Rolled by the _Plate Bending Rolls_ for ducting and boiler shells.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("galvanized_strip", ("rod", (176, 184, 190)), [],
     {"tip": "Sheared from a _Galvanized Plate_ by the _Alligator Shear_. Feeds the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("galvanized_curved_plate", ("tube", (176, 184, 190)), [],
     {"tip": "Rolled by the _Plate Bending Rolls_ for ducting and boiler shells.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("stainless_strip", ("rod", (205, 210, 216)), [],
     {"tip": "Sheared from a _Stainless Plate_ by the _Alligator Shear_. Feeds the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("stainless_curved_plate", ("tube", (205, 210, 216)), [],
     {"tip": "Rolled by the _Plate Bending Rolls_ for ducting and boiler shells.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("steel_channel", ("brick", (128, 134, 143)), [],
     {"tip": "A folded section from the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("galvanized_bracket", ("coil", (176, 184, 190)), [],
     {"tip": "A folded angle from the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("stainless_trim", ("rod", (205, 210, 216), (120, 140, 170)), [],
     {"tip": "A folded edging from the _Press Brake_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("phosphated_steel_plate", ("plate", (58, 62, 70)), [],
     {"tip": "A steel plate with a dark _phosphate_ coat, for dark steel finishes.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("iron_scrap_bale", ("brick", (190, 190, 195)), [],
     {"tip": "Nine _Iron Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    ("copper_scrap_bale", ("brick", (201, 112, 78)), [],
     {"tip": "Nine _Copper Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    ("gold_scrap_bale", ("brick", (236, 196, 72)), [],
     {"tip": "Nine _Gold Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    ("brass_scrap_bale", ("brick", (214, 171, 88)), [],
     {"tip": "Nine _Brass Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    ("cast_iron_scrap_bale", ("brick", (86, 88, 94)), [],
     {"tip": "Nine _Cast Iron Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    ("titanium_scrap_bale", ("brick", (196, 188, 176)), [],
     {"tip": "Nine _Titanium Offcuts_ pressed tight. _4_ bales heated-compact into _3_ ingots.", "tags": ["createevenmorerecipes:industry5_items", "createevenmorerecipes:scrap"]}),
    # ---- Steel Variants chat 8: armour ----
    ("ballistic_plate", ("plate", (86, 96, 82), (150, 160, 140)), [],
     {"tip": "Stamped from two _Armour Plates_ by the _Drop Press_. Goes into _Armour Steel_ armour."}),
    ("blast_hinge", ("gear", (96, 108, 92)), [],
     {"tip": "Stamped by the _Drop Press_. Hangs a _Bulkhead Door_."}),
    # ---- Industry V chat 2: boiler shop and steelwork ----
    ("steel_rivets", ("bolt", (150, 154, 162)), [],
     {"tip": "Set by the _Riveting Press_. Hold boiler shells and drums together.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("boiler_shell", ("drum", (108, 114, 124)), [],
     {"tip": "A riveted barrel of two curved plates, from the _Riveting Press_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("steel_dished_end", ("ring", (132, 138, 148)), [],
     {"tip": "The domed cap of a boiler drum, pressed by the _Riveting Press_.", "tags": ["createevenmorerecipes:industry5_items"]}),
    ("boiler_drum", ("drum", (80, 86, 98), (190, 150, 90)), [],
     {"tip": "A shell with both ends riveted on. The _Boiler Shop_ builds Steel Fluid Tanks around it.", "tags": ["createevenmorerecipes:industry5_items"]}),
    # Fluid Expansion V chat 5: fish farming
    ("fish_feed", ("pellets", (150, 115, 70)), ("create:mixing", ["minecraft:wheat", "minecraft:bone_meal"], 4),
     {"tip": "Feeds the fish in a Fish Hatchery and a Raceway."}),
    ("cod_fry", ("lump", (170, 150, 110)), [], {"tip": "Young cod. Grow them in a Raceway."}),
    ("salmon_fry", ("lump", (200, 110, 90)), [], {"tip": "Young salmon. Grow them in a Raceway."}),
]
