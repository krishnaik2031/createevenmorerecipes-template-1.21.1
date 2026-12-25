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
]
