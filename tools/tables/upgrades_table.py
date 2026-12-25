"""
Machine upgrades, one entry each: run tools/tables/gen_upgrades.py after editing. An upgrade is an item a player clicks onto a Workshop
machine (every machine of machines_table.py is one; hardware/upgrade). An entry gives the item: code, art, recipe, names, tooltip, JEI page.

An entry is a dict:
  id      "rotor_kit"
  slot    a machine takes one upgrade of each slot kind, one in all (two when Compressed):
          bearing gearset loader flywheel seal servo governor lens motor, or "special": a kind of its own for what fits none of these
  look    (shape, base RGB, accent RGB); shapes of items_table.py
  craft   (pattern, key[, count]). Keep the gates: guide/rules.md
  info    what it is, in a sentence. Its numbers are added to the tooltip and JEI page
Numbers, at least one (a "flywheel", which keeps it running when the power stops, and a "seal", no stress while idle, work without):
  speed   1.25   the machine works 25% faster
  stress  0.8    it needs 20% less stress
  needs   0.5    its minimum speed is halved
  cap     64     it never works faster than at 64 RPM ("governor")
  push    4      it gives 4 items every 8 ticks to the inventory it was clicked towards ("loader"); "pulls": True also fetches inputs from the opposite side
  yield   1.2    by-products are 20% likelier. Never on a recipe that gives metal, and 1.5 with everything else at most
Optional:
  only    ["kinetic_sifter"]   fits only these machines (their Compressed versions too)
  name    shown name (default: the id in words)

Example:
  {"id": "rotor_kit", "slot": "special", "speed": 1.2, "stress": 1.1, "yield": 1.1, "only": ["kinetic_sifter"],
   "look": ("gear", (140, 146, 152), (200, 160, 80)), "info": "A balanced rotor for a spinning machine.",
   "craft": ([" P ", "PMP", " P "], {"P": "#gated/plates/steel", "M": "thermal_mechanism"})},

By hand: an effect that is not one of these numbers (a Kind and its code), a shape drawn on the machine.
"""

UPGRADES = [
    {"id": "vibration_motor", "slot": "motor", "speed": 1.5, "stress": 1.5, "only": ["kinetic_sifter", "deck_sifter", "rotary_screen", "shaker_table"],
     "look": ("coil", (168, 172, 186), (200, 150, 70)), "info": "Shakes a screening machine harder.",
     "craft": ([" P ", "EME", " P "], {"P": "#gated/plates/titanium", "E": "titanium_eccentric", "M": "thermal_mechanism"})},
]
