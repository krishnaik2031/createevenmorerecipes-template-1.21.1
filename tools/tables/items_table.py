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
            "stack": 16, "fireproof": True, "advancement": (path, parent, title, description[, frame])}

Example:
  ("shot_media", ("pellets", (120, 126, 134)), ("create:mixing", ["2x #c:nuggets/iron", ("minecraft:water", 100)], 4),
   {"tip": "Steel shot. Feeds the Shot Blaster."}),
"""

ITEMS = [
    ("factory_time_upgrade", ("board", (176, 141, 66), (90, 170, 220)),
     ("shaped", [" P ", "BCB", " P "], {"P": "create:precision_mechanism", "B": "#c:plates/brass", "C": "minecraft:clock"}, 1),
     {"name": "Factory Time Upgrade", "tip": "Right-click a Factory Ledger: trips may last _1 hour_ longer. Two at most, never over 8 hours.", "stack": 16,
      "tags": ["createevenmorerecipes:away_time_upgrades"]}),
    ("factory_efficiency_upgrade", ("board", (176, 141, 66), (230, 180, 70)),
     ("shaped", [" P ", "BCB", " P "], {"P": "create:precision_mechanism", "B": "#c:plates/brass", "C": "create:electron_tube"}, 1),
     {"name": "Factory Efficiency Upgrade", "tip": "Right-click a Factory Ledger: _5%%_ more of the measured speed. Two at most, never over 75%%.", "stack": 16,
      "tags": ["createevenmorerecipes:away_efficiency_upgrades"]}),
]
