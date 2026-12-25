"""Farm and animal area machines, one entry each: run tools/tables/gen_farm.py after editing. An entry gives the machine with its
Compressed and Supercompressed versions: code, art, crafting, names and JEI page. Shaft below; reach grows with speed and goggles show
it, as on the other farm machines (guide/systems/nature.md).

An entry is a dict:
  id      "wool_comber"
  works   one of
            ("animals", ["minecraft:sheep"], ["minecraft:string"])   every adult in reach gives these, once every `every` ticks
            ("harvest", "#minecraft:crops")     blocks or a "#tag": ripe ones (highest "age") give their drops and start over
            ("stalks", "minecraft:sugar_cane")  cuts what stands on its own kind, the lowest block stays
            ("plant", "minecraft:farmland")     plants the seeds put into it on free spots above this soil
  look    (shape, accent RGB); shapes: press drum hood hopper tank tower bed
  metal   cast_iron | bronze | steel: plates, gears, sheet block, casing colour, and the Supercompressed upgrade metal
  craft   (top, centre) of the plain recipe CTC/PMP/CKC (C plate, P centre, M mechanism, K shaft), or (pattern, key)
  info    what it does, in a sentence
Optional:
  every   "animals": ticks before an animal gives again (3000)
  feed    "animals": an item used up each time ("minecraft:wheat")
  name, mechanism (default "thermal_mechanism"), map (MapColor constant, default METAL)

Example:
  {"id": "wool_comber", "works": ("animals", ["minecraft:sheep"], ["minecraft:string"]), "every": 2400, "look": ("hopper", (210, 200, 170)),
   "metal": "steel", "craft": ("minecraft:iron_bars", "create:brass_ingot"), "info": "Combs loose fibre off sheep."},
"""

FARMS = [
    {"id": "zz_comber", "works": ("animals", ["minecraft:sheep"], ["minecraft:string"]), "feed": "minecraft:wheat", "look": ("hopper", (210, 200, 170)),
     "metal": "steel", "craft": ("minecraft:iron_bars", "create:brass_ingot"), "info": "Combs sheep."},
    {"id": "zz_reaper", "works": ("harvest", "#minecraft:crops"), "look": ("press", (200, 120, 60)), "metal": "bronze",
     "craft": ("minecraft:iron_hoe", "create:mechanical_harvester"), "info": "Reaps."},
    {"id": "zz_cutter", "works": ("stalks", "minecraft:sugar_cane"), "look": ("drum", (90, 160, 90)), "metal": "cast_iron",
     "craft": ("minecraft:shears", "create:mechanical_saw"), "info": "Cuts."},
    {"id": "zz_sower", "works": ("plant", "minecraft:farmland"), "look": ("bed", (90, 120, 190)), "metal": "steel",
     "craft": ("minecraft:dispenser", "create:deployer"), "info": "Sows."},
]
