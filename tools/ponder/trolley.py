"""Ponder structures of the Overhead Trolley update (read by tools/gen_ponder_structures.py).

Scenes: trolley/ponder/scenes/TrolleyScenes. Structure files are `ponder/trolley/<name>.nbt`. Every scene shows its
structure piece by piece, so a structure holds the finished build. Connection flags are set by hand (Ponder runs no
placement logic).

overhead_line (9x5x6): Trolley Depot (0,3,2); rails along x at y = 3 up to (4,3,2), which turns down into (4,2,2); rails
  (5..6,2,2); an Unload Loading Station (7,2,2) facing east into a chest (8,2,2). A Drive Wheel (3,3,3) faces north
  against the rail (3,3,2), with a Creative Motor (3,3,4) behind it.
stations (10x3x5): chest (0,1,2), a Load station (1,1,2) facing west, rails, an Addressed Station (4,1,2) facing north into
  a chest (4,1,1), a rail, a Package Stop (6,1,2) facing north into a chest (6,1,1), a rail, a Trolley Buffer (8,1,2).
signals (11x4x5): Trolley Depot (0,1,2), rail, a Rail Switch (2,1,2) with output north, a branch rail + Buffer north, then
  east: rail, Signal Block (4), Rail Booster (5), Rail Brake (6), Trolley Detector (7), rail (8), Buffer (9).
sorting_yard (7x3x5): a Sorting Yard (3,1,2) with sorted east, north and west, a rail and a Trolley Depot on all four sides.
"""

from gen_ponder_structures import Structure, motor, ours

SIDES = ("up", "down", "north", "south", "east", "west")


def conn(*sides):
    return {d: (d in sides) for d in SIDES}


def put(s, x, y, z, name, *sides, **props):
    s.put(x, y, z, ours(name), **conn(*sides), **props)


def chest(s, x, y, z, facing):
    s.put(x, y, z, "minecraft:chest", facing=facing, type="single", waterlogged=False)


def overhead_line():
    s = Structure("trolley/overhead_line", 9, 5, 6)
    put(s, 0, 3, 2, "trolley_depot", "east", auto=False)
    put(s, 1, 3, 2, "overhead_rail", "west", "east")
    put(s, 2, 3, 2, "overhead_rail", "west", "east")
    put(s, 3, 3, 2, "overhead_rail", "west", "east", "south")
    put(s, 4, 3, 2, "overhead_rail", "west", "down")
    put(s, 4, 2, 2, "overhead_rail", "up", "east")
    put(s, 5, 2, 2, "overhead_rail", "west", "east")
    put(s, 6, 2, 2, "overhead_rail", "west", "east")
    put(s, 7, 2, 2, "loading_station", "west", facing="east", mode="unload")
    chest(s, 8, 2, 2, "west")
    s.put(3, 3, 3, ours("drive_wheel"), facing="north")
    motor(s, 3, 3, 4, "north")
    return s


def stations():
    s = Structure("trolley/stations", 10, 3, 5)
    chest(s, 0, 1, 2, "east")
    put(s, 1, 1, 2, "loading_station", "east", facing="west", mode="load")
    put(s, 2, 1, 2, "overhead_rail", "west", "east")
    put(s, 3, 1, 2, "overhead_rail", "west", "east")
    put(s, 4, 1, 2, "addressed_station", "west", "east", facing="north", mode="unload")
    chest(s, 4, 1, 1, "south")
    put(s, 5, 1, 2, "overhead_rail", "west", "east")
    put(s, 6, 1, 2, "package_stop", "west", "east", facing="north", mode="unload")
    chest(s, 6, 1, 1, "south")
    put(s, 7, 1, 2, "overhead_rail", "west", "east")
    put(s, 8, 1, 2, "trolley_buffer", "west", auto=False)
    return s


def signals():
    s = Structure("trolley/signals", 11, 4, 5)
    put(s, 0, 1, 2, "trolley_depot", "east", auto=False)
    put(s, 1, 1, 2, "overhead_rail", "west", "east")
    put(s, 2, 1, 2, "rail_switch", "west", "east", "north", output="north", powered=False)
    put(s, 2, 1, 1, "overhead_rail", "south", "north")
    put(s, 2, 1, 0, "trolley_buffer", "south", auto=False)
    put(s, 3, 1, 2, "overhead_rail", "west", "east")
    put(s, 4, 1, 2, "signal_block", "west", "east", powered=False, lit=False)
    put(s, 5, 1, 2, "rail_booster", "west", "east", powered=False, lit=False)
    put(s, 6, 1, 2, "rail_brake", "west", "east", powered=False, lit=False)
    put(s, 7, 1, 2, "trolley_detector", "west", "east", powered=False, lit=False)
    put(s, 8, 1, 2, "overhead_rail", "west", "east")
    put(s, 9, 1, 2, "trolley_buffer", "west", auto=False)
    return s


def sorting_yard():
    s = Structure("trolley/sorting_yard", 7, 3, 5)
    s.put(3, 1, 2, ours("sorting_yard"), **conn("west", "east", "north", "south"),
          sorted_north=True, sorted_east=True, sorted_west=True, sorted_south=False, sorted_up=False, sorted_down=False)
    put(s, 2, 1, 2, "overhead_rail", "west", "east")
    put(s, 1, 1, 2, "trolley_depot", "east", auto=False)
    put(s, 4, 1, 2, "overhead_rail", "west", "east")
    put(s, 5, 1, 2, "trolley_depot", "west", auto=False)
    put(s, 3, 1, 1, "overhead_rail", "south", "north")
    put(s, 3, 1, 0, "trolley_depot", "south", auto=False)
    put(s, 3, 1, 3, "overhead_rail", "south", "north")
    put(s, 3, 1, 4, "trolley_depot", "north", auto=False)
    return s


STRUCTURES = [overhead_line, stations, signals, sorting_yard]
