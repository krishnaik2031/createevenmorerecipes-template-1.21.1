"""Ponder structures of the table scenes (the ponder_, machines_, generators_ and sensors_table.py of tools/tables; read by tools/gen_ponder_structures.py)."""

import sys
from pathlib import Path

from types import SimpleNamespace

from gen_ponder_structures import Structure, burner, motor, ours, pipe, tank

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "tables")]
from ponder_scenes import all_scenes  # noqa: E402
import ponder_power  # noqa: E402


def builder(scene):
    def build():
        heat = scene.get("heat")
        y = 2 if heat else 1  # a heated machine stands on its burner, with the shaft on top
        s = Structure(scene["id"], 5, 4 if heat else 3, 5)

        def supply(x, z):
            tank(s, x, y, z)
            if heat:
                s.put(x, 1, z, "create:andesite_casing")
        if heat:
            burner(s, 1, 1, 2, ultra=heat == "ultra")
            motor(s, 1, 3, 2, "down")
        else:
            motor(s, 1, 0, 2, "up")
        s.put(1, y, 2, ours(scene["id"]))
        if scene.get("cold"):
            s.put(0, y, 2, ours("cold_plate"), cold="frozen")
        if scene["fluid"]:
            pipe(s, 1, y, 3, "north", "south")
            supply(1, 4)
        if scene["second_fluid"]:
            pipe(s, 1, y, 1, "north", "south")
            supply(1, 0)
        if scene["fluid_result"]:
            pipe(s, 2, y, 2, "west", "east")
            supply(3, 2)
        return s
    return build


STRUCTURES = [builder(scene) for scene in all_scenes()] + ponder_power.structures(
    SimpleNamespace(Structure=Structure, burner=burner, motor=motor, ours=ours, pipe=pipe, tank=tank))
