"""Plates that attach to a host block, one entry each: run tools/tables/gen_attachments.py after editing. Code, art, recipe, loot, names,
tooltips and JEI pages are written. The plate is placed against the host, shows its fill on a comparator and in goggles, and can be read
by a Display Link; a redstone signal pauses it.

An entry is a dict:
  id      "crate_vacuum"
  host    vault      an Item Vault          link     a Stock Link            gauge    a Factory Gauge
          inventory  anything with slots    tank     anything with tanks     machine  a Workshop machine
  does    a list; the number is in brackets
            ("signal", 90)   full redstone to every other side while the host is at least 90 % full
            ("collect", 4)   dropped items within 4 blocks go into the host
            "eject"          a redstone pulse throws one stack out of the host (instead of pausing)
            ("void", 90)     destroys what is over 90 % (a stack or a bucket at a time)
            ("pull", 8)      moves items (mB for a tank) from the block behind the plate into the host, up to 8 a time (every 8 ticks)
            ("push", 8)      the other way round
  look    (metal, accent RGB); metals: cast_iron bronze steel titanium carbon_steel blazesteel cryosteel brass
  craft   (pattern, key[, count]). Keep the gates: guide/rules.md
  info    what it is for, in a sentence. What it does is added to the tooltip and JEI page
Optional:
  ponder  False: no Ponder scene (write your own in scenes_table.py); without it one is written
  name    shown name (default: the id in words)
  map     MapColor constant (default METAL)

Example:
  {"id": "vault_vacuum", "host": "vault", "does": [("collect", 4), ("signal", 90)], "look": ("steel", (90, 160, 220)),
   "craft": ([" H ", "PMP"], {"H": "minecraft:hopper", "P": "#gated/plates/steel", "M": "thermal_mechanism"}),
   "info": "Sweeps the floor into a vault."},

By hand: a plate that changes how its host works (Vault Stack, Lock, the Gauge and Link plates) needs a mixin (logext/), and a Fan
Extension style kinetic boost for a new host is extension/ (guide/systems/extensions.md).
"""

ATTACHMENTS = [
]
