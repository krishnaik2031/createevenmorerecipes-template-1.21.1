"""
Finds: fossils, relics, coins, lost parts. One entry each: run tools/tables/gen_treasure.py after editing. An entry gives the item, where it
turns up, who trades it, art, names, tooltip and a JEI page that tells where to look.

An entry is a dict:
  id      "trilobite_fossil"
  rarity  "common" "uncommon" "rare" "epic": the colour of its name
  look    (shape, base RGB, accent RGB); shapes: fossil bone coin tablet vase, or any of items_table.py
  found   a list of  (kind, where, chance[, most at once])   chance 0.05 = 5%
          "chest"  "simple_dungeon"         any chest table of the game (chests/...): abandoned_mineshaft, village/village_mason, ...
          "dig"    "desert_pyramid"         brushing suspicious sand and gravel (archaeology/...); takes the place of what lay there
          "fish"   "treasure"               a rod's catch (gameplay/fishing/...: fish junk treasure); takes the place of the catch
          "mob"    "zombie"                 killed by a player
          "block"  "minecraft:deepslate"    breaking it. Only blocks that cannot be placed and broken again and again: stone, not gravel
          "sift"   "gravel"                 the Kinetic Sifter, with metal meshes; groups of tools/workshop/gen_sifter_recipes.py
          Our own tables: "createevenmorerecipes:name"
  info    what it is and what it is good for, in a sentence
Optional:
  trades  [("mason", 3, "buys", 1, 4)]    who, level, "buys" or "sells", how many, emeralds
  stack   16      most in one slot (default 64)
  name    shown name (default: the id in words)

Example:
  {"id": "trilobite_fossil", "rarity": "uncommon", "look": ("fossil", (150, 136, 116), (92, 78, 62)),
   "found": [("block", "minecraft:deepslate", 0.004), ("dig", "trail_ruins_rare", 0.1), ("chest", "abandoned_mineshaft", 0.15, 2)],
   "trades": [("cartographer", 2, "buys", 1, 3)], "info": "A creature of an old sea, pressed into stone."},

Never let a recipe turn a sifted or traded find into metal (guide/rules.md "No infinite metal"). Finds that open like a chest, maps, a museum:
by hand. Showing them off: storage_table.py ("show") has cases and plinths.
"""

TREASURE = [
]
