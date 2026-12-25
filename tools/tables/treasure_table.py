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
    # ---- Sifting Industry chat 7 ----
    {"id": "ammonite_fossil", "rarity": "uncommon", "look": ("fossil", (150, 136, 116), (92, 78, 62)),
     "found": [("block", "minecraft:stone", 0.001), ("dig", "trail_ruins_common", 0.08)], "info": "A coiled shell pressed into stone."},
    {"id": "trilobite_fossil", "rarity": "uncommon", "look": ("fossil", (120, 112, 108), (70, 62, 58)),
     "found": [("block", "minecraft:deepslate", 0.002), ("sift", "deepslate_gravel", 0.003)], "info": "A creature of an old sea."},
    {"id": "fern_fossil", "rarity": "common", "look": ("tablet", (96, 96, 90), (130, 140, 100)),
     "found": [("sift", "tuff_gravel", 0.004), ("sift", "mud", 0.004)], "info": "A leaf print in slate."},
    {"id": "raptor_bone", "rarity": "rare", "look": ("bone", (214, 204, 176), (150, 136, 110)),
     "found": [("dig", "desert_pyramid", 0.1), ("sift", "sand", 0.001), ("sift", "soul_soil", 0.002)], "info": "The bone of some quick hunter."},
    {"id": "clay_idol", "rarity": "uncommon", "look": ("vase", (176, 106, 72), (230, 190, 120)),
     "found": [("sift", "clay", 0.002), ("chest", "abandoned_mineshaft", 0.12)], "info": "A little figure somebody prayed to."},
    {"id": "old_coin", "rarity": "common", "look": ("coin", (120, 128, 104), (84, 90, 70)),
     "found": [("sift", "sand", 0.003), ("chest", "simple_dungeon", 0.2, 3)], "info": "Money of a lost town, too corroded to spend or smelt."},
    {"id": "silver_coin", "rarity": "uncommon", "look": ("coin", (190, 196, 204), (130, 136, 150)),
     "found": [("sift", "calcite_gravel", 0.002), ("chest", "shipwreck_treasure", 0.25, 2)], "info": "A bright coin with a worn face. It cannot be smelted."},
    {"id": "crown_coin", "rarity": "rare", "look": ("coin", (224, 184, 70), (150, 110, 40)),
     "found": [("chest", "buried_treasure", 0.3)], "info": "A king's coin, worth more whole than melted."},
    {"id": "rune_tablet", "rarity": "epic", "look": ("tablet", (130, 124, 140), (120, 220, 210)),
     "found": [("chest", "stronghold_library", 0.25), ("sift", "deepslate_gravel", 0.0004)], "info": "Carved with letters nobody reads."},
    {"id": "crusted_relic", "rarity": "common", "look": ("vase", (150, 128, 100), (104, 90, 72)),
     "found": [("sift", "gravel", 0.008), ("sift", "sand", 0.008), ("sift", "dirt", 0.006)], "info": "Something old under a crust. An Appraisal Bench cleans it."},
    {"id": "map_corner", "rarity": "uncommon", "look": ("tablet", (212, 188, 140), (150, 110, 70)),
     "found": [("sift", "sand", 0.002), ("sift", "red_sand", 0.002), ("chest", "shipwreck_map", 0.4, 2)], "info": "A torn corner of a map. Four make a Treasure Map."},
]
