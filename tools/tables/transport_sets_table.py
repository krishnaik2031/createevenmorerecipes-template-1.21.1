"""Belt and logistics sets, one entry per metal: run tools/tables/gen_transport_sets.py after editing. An entry gives the Belt Connector
(faster belts), Chute, Filtered Chute, Funnel, Tunnel, Vault and Depot of a metal: code, art, models, recipes, loot, tags, names, tooltips
and JEI pages.

An entry is a dict:
  id      a metal with gated/plates/<id> (metals_table.py makes one)
  ramp    its colours, dark to light, 2 or more
  like    the existing set whose numbers it takes: bronze cast_iron steel titanium blazesteel cryosteel
Optional:
  name    shown name (default: the id in words)
  stats   numbers that differ from `like`: chuteMotion (x speed), chuteExtract (items a pull), funnelCooldown (ticks), funnelAmount
          (items), tunnelTimer (ticks), beltSpeed (x), vaultWidth, vaultLength, vaultSlots (stacks a block), depotStacks, depotSpeed (x)
  map     MapColor constant (default METAL);  hardness (default 5);  dye  belt tint, a DyeColor constant (default LIGHT_GRAY)

Example:
  {"id": "monel", "ramp": ("2E3A34", "5C7266", "A9C2B4"), "like": "titanium", "stats": {"beltSpeed": 2.25}, "dye": "GREEN"},

Add new entries at the end and never reorder them: belts in a world remember the position. By hand: Packagers, Frogports, Stock Links,
gauges and any block that works in a new way.
"""

SETS = [
]
