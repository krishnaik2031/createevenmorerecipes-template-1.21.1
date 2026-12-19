"""Ponder structures of Industry IV (read by tools/gen_ponder_structures.py).

Scenes: industry4/ponder/scenes/Industry4Scenes. Structure names carry the `industry4/` folder, so the files are
`ponder/industry4/<name>.nbt`.

chain: the Carbon Steel chain in a row along x. The Vacuum Arc Remelter (1,2,2) is turned from below and has a Vacuum
Pump (0,2,2, also turned from below) on its west side; the Cementation Furnace (4,2,2) stands on a Superheated Blaze
Burner and the Quench & Temper Line (7,2,2) on a Heated one, both turned by a shaft and motor on top.
mills: Rail Mill (1,2,2), Rebar Mill (3,2,2) and Spring Coiler (5,2,2), each over a shaft and a motor.
fluid_machines: Gun Barrel Drill (1,2,2) with a tank south of it (1,2,4) piped in at (1,2,3), Edge Grinder (3,2,2) and
Wire Rope Walk (5,2,2) over shafts, and the Case-Hardening Bath (7,2,2) on a Heated Blaze Burner, turned from the top.
"""

from gen_ponder_structures import Structure, motor, ours, pipe, tank


def _from_below(s, x, z, block):
    motor(s, x, 0, z, "up")
    s.put(x, 1, z, "create:shaft", axis="y")
    s.put(x, 2, z, block)


def _on_burner(s, x, z, block, blaze):
    s.put(x, 1, z, "create:blaze_burner", facing="south", blaze=blaze)
    s.put(x, 2, z, block)
    s.put(x, 3, z, "create:shaft", axis="y")
    motor(s, x, 4, z, "down")


def chain():
    s = Structure("industry4/chain", 9, 5, 5)
    _from_below(s, 0, 2, ours("vacuum_pump"))
    _from_below(s, 1, 2, ours("vacuum_arc_remelter"))
    _on_burner(s, 4, 2, ours("cementation_furnace"), "seething")
    _on_burner(s, 7, 2, ours("quench_temper_line"), "kindled")
    return s


def mills():
    s = Structure("industry4/mills", 7, 3, 5)
    for x, machine in ((1, "rail_mill"), (3, "rebar_mill"), (5, "spring_coiler")):
        _from_below(s, x, 2, ours(machine))
    return s


def fluid_machines():
    s = Structure("industry4/fluid_machines", 9, 5, 5)
    _from_below(s, 1, 2, ours("gun_barrel_drill"))
    s.put(1, 1, 4, "create:andesite_casing")
    tank(s, 1, 2, 4)
    pipe(s, 1, 2, 3, "north", "south")
    _from_below(s, 3, 2, ours("edge_grinder"))
    _from_below(s, 5, 2, ours("wire_rope_walk"))
    _on_burner(s, 7, 2, ours("case_hardening_bath"), "kindled")
    return s


STRUCTURES = [chain, mills, fluid_machines]
