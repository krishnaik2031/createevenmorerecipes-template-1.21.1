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
    # the Bronze foundry of Fluid and Industry chat 2, added with Industry V
    {"id": "lost_wax_bench", "title": "Casting with the Lost-Wax Bench", "intro": "The Lost-Wax Bench presses wax moulds, then pours bronze into them.",
     "stress": 6, "item": "createevenmorerecipes:wax_mould", "result": "createevenmorerecipes:cast_bronze_fitting",
     "fluid": ("createevenmorerecipes:molten_bronze", 2000), "extra": ["A filter on its side picks what it makes."]},
    {"id": "bell_casting_pit", "title": "Casting bells in the Bell Casting Pit", "intro": "The Bell Casting Pit casts Tuned Alarm Bells.",
     "stress": 8, "item": "createevenmorerecipes:wax_mould", "result": "createevenmorerecipes:tuned_alarm_bell",
     "fluid": ("createevenmorerecipes:molten_bronze", 2000), "extra": ["A bell also needs clay and a Cast Bronze Fitting."]},
    {"id": "centrifugal_caster", "title": "Spinning rings in the Centrifugal Caster", "intro": "The Centrifugal Caster spins molten bronze into rings and sleeves.",
     "stress": 10, "item": "minecraft:sand", "result": "createevenmorerecipes:bronze_ring",
     "fluid": ("createevenmorerecipes:molten_bronze", 2000), "extra": ["A filter on its side picks what it makes."]},
]
