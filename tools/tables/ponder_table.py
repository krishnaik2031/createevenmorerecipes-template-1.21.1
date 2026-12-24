"""Standard Ponder scenes of single-block machines powered by a shaft from below, one entry each; run tools/tables/gen_machine_ponder.py
after editing. Works for any machine on WorkshopMachineBlockEntity. Machines of machines_table.py get theirs without an entry here.

The scene: the machine appears and turns, takes items (and a fluid), gives the result (and a fluid), notes on speed and stress, your
extra lines, then the Compressed machine swaps in. Special behaviour, several blocks or belts: write the scene by hand
(guide/systems of a sibling, `*SceneKit`).

An entry is a dict:
  id, title   the machine's block id; the scene title ("Washing parts with the Parts Washer")
  intro       the first text: what it does
  stress      SU per RPM
  item        what goes in, "8x minecraft:sand" (no tags), or None
  result      what comes out, "slag", or None
Optional:
  heat          True (or "ultra"): the machine stands on a burner, its shaft is on top
  cold          True: a Cold Plate beside it
  second_fluid  a second fluid that goes in, ("minecraft:lava", 100)
  fluid       ("minecraft:water", 4000): piped in from a tank
  fluid_result  piped out into a tank
  extra       ["More text.", ...]
  compressed  the last text, when the default (twice as fast, bigger batches, 8x the stress) is wrong; False when there is no such block
"""

SCENES = [
]
