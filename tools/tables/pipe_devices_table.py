"""
Inline pipe devices, one entry each: run tools/tables/gen_pipe_devices.py after editing. An entry gives a block that takes a fluid in at
its back, does one thing to it and gives it out at the front: code, art, recipe, loot, names, tooltip, JEI page. Every one also measures:
goggles, comparator (15 at full rate) and Display Link show its flow.

An entry is a dict:
  id        "chlorinator"
  rate      the most that goes through, mB a tick (a Mechanical Pump at 256 RPM moves 128)
  look      (metal, accent RGB); metals: cast_iron bronze steel titanium carbon_steel blazesteel cryosteel
  craft     (pattern, key) of the plain block. Keep the gates: guide/rules.md
  info      what it is for, in a sentence. What it does is added to the tooltip and JEI page
Optional:
  redstone  "stops" | "opens"     what a signal does (default: nothing)
  dial      True                  a dial for the flow, 1 mB a tick to the rate
            ("dose", 1000)        closed; each new redstone signal lets one dose through, set by a dial, 10 to 1000 mB. Not with "redstone"
  only      "minecraft:water" or "#gases"    the one fluid, or tag, that passes
  into      ("steam", 2, 1)       turns 2 mB of what passes into 1 mB of steam. Needs "only". No fluid loops: nothing may turn it back for less
  heat      True                  works only over a burner (heated or better)
  compressed  True                a Compressed version too: 4x the rate and dose
  name      shown name (default: the id in words)
  mechanism of the Compressed recipe (default "thermal_mechanism")
  map       MapColor constant (default METAL)

Example:
  {"id": "dosing_valve", "rate": 128, "dial": ("dose", 1000), "look": ("bronze", (70, 140, 190)), "compressed": True,
   "craft": (["PRP", "FMF", "PRP"], {"P": "#gated/plates/bronze", "R": "minecraft:redstone", "F": "create:fluid_pipe", "M": "thermal_mechanism"}),
   "info": "Gives a recipe exactly what it needs."},

It has a tank inside, so pressure ends at it: it pushes into a machine or tank at its front by itself, but a pipe there needs its own pump.
By hand: two fluids mixed, items added, several outlets.
"""

DEVICES = [
]
