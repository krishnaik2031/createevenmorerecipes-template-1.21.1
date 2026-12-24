"""Ponder structure of the Away Factory (read by tools/gen_ponder_structures.py). Scene: logext/ponder/scenes/AwayScenes."""

from gen_ponder_structures import Structure, motor, ours


def factory():
    """A barrel, an Input Dock, a Millstone on a motor, an Output Dock and a barrel in a row (docks face their storage),
    with a Factory Ledger behind the Millstone."""
    s = Structure("away_factory/ledger", 7, 3, 5)
    s.put(1, 1, 2, "minecraft:barrel", facing="up", open=False)
    s.put(2, 1, 2, ours("factory_input_dock"), facing="west")
    motor(s, 3, 0, 2, "up")
    s.put(3, 1, 2, "create:millstone")
    s.put(4, 1, 2, ours("factory_output_dock"), facing="east")
    s.put(5, 1, 2, "minecraft:barrel", facing="up", open=False)
    s.put(3, 1, 4, ours("factory_ledger"), facing="north")
    return s


STRUCTURES = [factory]
