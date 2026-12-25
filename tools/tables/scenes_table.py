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
    {"id": "making_drinking_water", "title": "Making water safe to drink", "for": ["chlorinator", "uv_steriliser"],
     "build": {(1, 1, 2): ("chlorinator", {"facing": "east"}), (3, 1, 2): ("uv_steriliser", {"facing": "east"})},
     "steps": [("show", (1, 1, 2)), ("text", (1, 1, 2), "The Chlorinator turns Soft Water into Potable Water. A redstone signal stops it.", "input"),
               ("show", (3, 1, 2)), ("text", (3, 1, 2), "The UV Steriliser turns 2 mB of Rain Water into 1 mB of Potable Water, only while it has a signal.", "green")]},
    {"id": "drinking_water", "title": "Drinking from a Fountain", "for": ["drinking_fountain", "water_cooler"],
     "build": {(1, 1, 2): ("drinking_fountain", {}), (3, 1, 2): ("water_cooler", {})},
     "steps": [("show", (1, 1, 2)), ("text", (1, 1, 2), "Pipe water into a Drinking Fountain, then drink with an empty hand. A sip takes 250 mB.", "input"),
               ("text", (1, 1, 2), "Potable, Mineral, Soft and Chilled Water each give their own effect."),
               ("show", (3, 1, 2)), ("text", (3, 1, 2), "A Water Cooler beside a Cold Plate, at Chilled or colder, makes effects last twice as long.", "blue")]},
]
