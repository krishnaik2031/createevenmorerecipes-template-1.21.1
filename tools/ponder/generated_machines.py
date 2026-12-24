"""Ponder structures of the table scenes (tools/tables/ponder_table.py and machines_table.py; read by tools/gen_ponder_structures.py)."""

import sys
from pathlib import Path

from gen_ponder_structures import Structure, burner, motor, ours, pipe, tank

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "tables")]
from ponder_scenes import all_scenes  # noqa: E402


def builder(scene):
    def build():
        s = Structure(scene["id"], 5, 4 if scene.get("heat") else 3, 5)
        y = 1
        if scene.get("heat"):
            y = 2
            burner(s, 1, 1, 2)
        motor(s, 1, 3 if y == 2 else 0, 2, "down" if y == 2 else "up")
        s.put(1, y, 2, ours(scene["id"]))
        if scene["fluid"]:
            pipe(s, 1, y, 3, "north", "south")
            tank(s, 1, y, 4)
        if scene["fluid_result"]:
            pipe(s, 2, y, 2, "west", "east")
            tank(s, 3, y, 2)
        return s
    return build


STRUCTURES = [builder(scene) for scene in all_scenes()]
