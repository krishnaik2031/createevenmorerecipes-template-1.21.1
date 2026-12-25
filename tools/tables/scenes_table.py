"""
Ponder scenes of anything, step by step, one entry each; run tools/tables/gen_machine_ponder.py after editing. A single-block Workshop
machine has a ready scene in ponder_table.py; machines, engines, sensors, towers, trolley parts, plates, networks, instruments, farm
machines and drives from the tables have theirs without an entry ("ponder": False on the table line turns it off).

An entry is a dict:
  id        name of the scene, not used by another
  title     "Filling a tank with a hose"
  for       [ids] of the blocks and items that show it (ours)
  build     {(x, y, z): "block id"} or {(x, y, z): ("block id", {"facing": "north"})}; a pair of corners ((x, y, z), (x, y, z)) as
            the key fills that box; the checkered plate is y = 0, 5 by 5 from (0, 0, 0)
  steps     a list, in order:
    ("show", where[, "up"])              appears, moving down (or up north east south west). `where`: (x, y, z), or two corners ((..), (..))
    ("hide", where[, "up"])              goes away
    ("layers", ((..), (..))[, ticks])    a box appears layer by layer from the bottom (8 ticks apart)
    ("highlight", where[, "green"[, "Words."]])   outlines it, with a text if given
    ("text", (x, y, z), "Words."[, "red" | "green" | "blue" | "fast" | "input" | "output"])     points at the block and waits until it is read
    ("wait", ticks)
    ("spin", where, rpm)                 turns kinetic blocks; 0 stops them
    ("click", (x, y, z), "item id"[, "left"])     a click with an item
    ("set", (x, y, z), {"lit": True})    properties, named as in its blockstate file
    ("swap", (x, y, z), "block id"[, {...}])
    ("tank", (x, y, z), ("water id", 4000))       fills a Create Fluid Tank
    ("drop", (x, y, z), "item id")       an item falls onto the block
    ("signal", where)                    turns redstone on or off (levers, dust, lamps)
Optional:
  size      5 (default): the plate's width; up to 15 (above 9 the camera zooms out)

Example:
  {"id": "relic_case_showing", "title": "Showing finds in the Relic Case", "for": ["relic_case"], "build": {(2, 1, 2): ("relic_case", {"facing": "north"})},
   "steps": [("show", (2, 1, 2)), ("text", (2, 1, 2), "The Relic Case shows four finds."), ("click", (2, 1, 2), "minecraft:emerald")]},

By hand: moving contraptions, trains, camera moves, items on belts.
"""

SCENES = [
    # Dessert Expansion chat 9: the blocks worked by hand
    {"id": "sundae_counter_building", "title": "Building a sundae", "for": ["sundae_counter", "sundae_glass"],
     "build": {(2, 1, 2): "sundae_counter"},
     "steps": [("show", (2, 1, 2)), ("text", (2, 1, 2), "Right click with a Sundae Glass, or a Banana for a split."),
               ("click", (2, 1, 2), "createevenmorerecipes:sundae_glass"), ("text", (2, 1, 2), "Then add up to three scoops and three toppings."),
               ("click", (2, 1, 2), "createevenmorerecipes:vanilla_ice_cream"), ("click", (2, 1, 2), "createevenmorerecipes:sprinkles"),
               ("text", (2, 1, 2), "An empty hand serves it.", "green")]},
    {"id": "milk_tea_bar_building", "title": "Making a milk tea", "for": ["milk_tea_bar", "tea_cup"],
     "build": {(2, 1, 2): "milk_tea_bar"},
     "steps": [("show", (2, 1, 2)), ("text", (2, 1, 2), "Right click with a Tea Cup first."), ("click", (2, 1, 2), "createevenmorerecipes:tea_cup"),
               ("text", (2, 1, 2), "Then a mug of tea, a Milk Bucket, pearls and a sweetener."),
               ("click", (2, 1, 2), "createevenmorerecipes:mug_of_matcha"), ("click", (2, 1, 2), "minecraft:milk_bucket"),
               ("click", (2, 1, 2), "createevenmorerecipes:tapioca_pearls"), ("click", (2, 1, 2), "minecraft:sugar"),
               ("text", (2, 1, 2), "An empty hand serves it, and gives the mug and bucket back.", "green")]},
    {"id": "cup_sealer_sealing", "title": "Sealing milk teas", "for": ["cup_sealer", "cup_lid"],
     "build": {(2, 1, 2): ("cup_sealer", {"facing": "north"})},
     "steps": [("show", (2, 1, 2)), ("spin", (2, 1, 2), 32), ("text", (2, 1, 2), "The Cup Sealer is turned by a shaft on its front or back."),
               ("click", (2, 1, 2), "createevenmorerecipes:cup_lid"), ("click", (2, 1, 2), "createevenmorerecipes:milk_tea"),
               ("text", (2, 1, 2), "It puts a lid on each cup. Sealed teas stack and drink faster.", "green")]},
    {"id": "dessert_vending_machine_selling", "title": "Selling desserts", "for": ["dessert_vending_machine"],
     "build": {(2, 1, 2): ("dessert_vending_machine", {"facing": "north"})},
     "steps": [("show", (2, 1, 2)), ("text", (2, 1, 2), "Its owner stocks each of four selections by clicking with food."),
               ("click", (2, 1, 2), "createevenmorerecipes:mochi"),
               ("text", (2, 1, 2), "Sneak and click with the price to set it, such as emeralds."),
               ("text", (2, 1, 2), "Others pay by clicking with the price. An empty hand collects the earnings.", "green")]},
    {"id": "chocolate_fondue_pot_dipping", "title": "Dipping at the Fondue Pot", "for": ["chocolate_fondue_pot"],
     "build": {(2, 1, 2): "chocolate_fondue_pot"},
     "steps": [("show", (2, 1, 2)), ("text", (2, 1, 2), "Fill it with a bucket of tempered chocolate for eight dips."),
               ("text", (2, 1, 2), "Click with a treat to dip it in the chocolate.", "green")]},
]
