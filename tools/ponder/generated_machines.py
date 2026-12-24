"""Ponder structures of the table scenes (tools/tables/ponder_table.py and machines_table.py; read by tools/gen_ponder_structures.py)."""

import sys
from pathlib import Path

from gen_ponder_structures import Structure, motor, ours, pipe, tank

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "tables")]
from ponder_scenes import all_scenes  # noqa: E402


def builder(scene):
    def build():
        s = Structure(scene["id"], 5, 3, 5)
        motor(s, 1, 0, 2, "up")
        s.put(1, 1, 2, ours(scene["id"]))
        if scene["fluid"]:
            pipe(s, 1, 1, 3, "north", "south")
            tank(s, 1, 1, 4)
        if scene["fluid_result"]:
            pipe(s, 2, 1, 2, "west", "east")
            tank(s, 3, 1, 2)
        return s
    return build


STRUCTURES = [builder(scene) for scene in all_scenes()]
