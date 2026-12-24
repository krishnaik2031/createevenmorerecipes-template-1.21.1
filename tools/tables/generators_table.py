"""Power sources, one entry each: run tools/tables/gen_generators.py after editing. An entry gives a block that burns items or a fluid,
or runs on heat, and turns a shaft at its back, plus its Compressed version (4x the stress capacity, fuel use and tank): code, art,
recipes, loot, names, JEI page. A redstone signal stops it, a comparator reads its fuel, goggles show it.

An entry is a dict:
  id, rpm, su   "peat_engine", 32, 64    speed, and stress capacity in SU per RPM (compare the Stirling Engine: 16, 48; the
                Gas Engine: 32, 96)
  fuel          one or a list of: ("#minecraft:coals", 400)      item or tag, ticks one lasts
                                  ("any", 4)                     every furnace fuel, its burn time divided by 4
                                  ("fluid", "diesel", 20)        fluid or tag, mB a second
                                  "heat"                         the block below: heated 1x speed, superheated 2x
  look          (metal, accent RGB); metals: cast_iron bronze steel
  craft         (pattern, key) of the plain block. Keep the gates: guide/rules.md
  info          what it is, in a sentence. Numbers and fuels are added to the JEI text by the generator
Optional:
  name          shown name (default: the id in words)
  tank          mB (default 4000 with a fluid)
  mechanism     of the Compressed recipe (default "thermal_mechanism")
  map           MapColor constant (default METAL)

Example:
  {"id": "peat_engine", "rpm": 32, "su": 32, "fuel": ("any", 4), "look": ("cast_iron", (150, 90, 50)),
   "craft": (["PPP", "PMS", "PPP"], {"P": "#gated/plates/cast_iron", "M": "thermal_mechanism", "S": "create:shaft"}),
   "info": "A small engine for any furnace fuel."},

By hand: wind and water power, exhaust or by-products, engines of several blocks.

Every entry gets a Ponder scene (ponder_power.py: fuel, turning shaft, redstone, the Compressed swap). "ponder": {"title": "...",
"extra": ["More text."]} adds to it, "ponder": False leaves it out.
"""

GENERATORS = [
]
