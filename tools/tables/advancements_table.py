"""
Advancements, one line each: run tools/tables/gen_advancements.py after editing.

A line is (id, icon, parent, title, description[, options]):
  id       "sifting/first_relic": the update's folder and a name. "sifting/root" with parent None starts a tab of its own
  icon     item or block id (a bare one is ours)
  parent   id of the advancement before it
  options  {"get": [items or "#tags"]}    to own one of them (default: the icon)
           {"get": [...], "every": True}  to own all of them
           {"place": "block id"}          to place it
           {"effect": "minecraft:..."}    to have the effect
           {"frame": "goal" | "challenge"}, {"xp": 100} experience, {"hidden": True}
           {"background": "minecraft:textures/block/stone.png"}   needed for a root

Example:
  ("sifting/root", "wood_sieve", None, "Sifting", "Shake things loose", {"background": "minecraft:textures/block/gravel.png"}),
  ("sifting/deck", "deck_sifter", "sifting/root", "Three Decks", "Place a Deck Sifter", {"place": "deck_sifter", "frame": "goal"}),

By hand: triggers of our own (guide/adding_blocks.md).
"""

ADVANCEMENTS = [
  # Fluid Expansion V chat 2
  ("fluid5/braided_coupling", "braided_coupling", "fluid5/hose_crimper", "Long Reach", "Place a Braided Coupling", {"place": "braided_coupling"}),
  ("fluid5/reinforced_coupling", "reinforced_coupling", "fluid5/braided_coupling", "Under Pressure", "Place a Reinforced Coupling",
   {"place": "reinforced_coupling"}),
  ("fluid5/water_main", "water_main", "fluid5/membrane_press", "Mains Supply", "Lay a Water Main", {"place": "water_main"}),
  ("fluid5/dosing_valve", "dosing_valve", "fluid5/membrane_press", "By the Spoonful", "Place a Dosing Valve", {"place": "dosing_valve"}),
  ("fluid5/gas_holder", "gas_holder", "fluid5/membrane_press", "Hold Your Breath", "Place a Gas Holder", {"place": "gas_holder"}),
    # Culinary III chat 1
    ("culinary3/spit_and_skewer", "rotisserie_chicken", "culinary/root", "Over the Coals", "Own a Rotisserie Chicken and a Souvlaki",
     {"get": ["rotisserie_chicken", "souvlaki"], "every": True}),
    ("culinary3/world_tour", "lamb_tagine", "culinary3/spit_and_skewer", "Around the World in Eight Pots",
     "Own a dish from every hands-on station: ceviche, doner, satay, hummus, schnitzel, pierogi, risotto and tagine",
     {"get": ["ceviche", "doner_kebab", "satay", "hummus", "schnitzel", "pierogi", "risotto", "lamb_tagine"], "every": True, "frame": "challenge", "xp": 100}),
]
