#!/usr/bin/env python3
"""Small Items (components), chat 1: icons, item models and the machine assets (Pillow + stdlib).

Run from the repo root:  python3 tools/components/gen_components_assets.py   (a rerun changes nothing)
Writes (all generated, never hand-edit):
  textures/item/<part>.png + models/item/<part>.json                       one icon per part (`comp_table.PARTS`), drawn by hand-made pixel code
  models/block/components/<machine>/{block,rotor,item}.json, models/item/<machine>.json, blockstates/<machine>.json,
  loot_table/blocks/<machine>.json                                         the Bits & Bobs machine shape (a Workshop machine), no new block PNGs
Icons are never checked by eye in a run: keep the drawings simple and the palette in `RAMPS`.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "smallparts"))
import comp_table as T  # noqa: E402
import gen_smallparts_assets as A  # noqa: E402
import gen_smallparts_extras as X  # noqa: E402

ROOT = HERE.parent.parent
ASSETS = ROOT / "src/main/resources/assets/createevenmorerecipes"
DATA = ROOT / "src/main/resources/data/createevenmorerecipes"
MOD = T.MOD
OUT = X.OUTLINE

# five-step ramps, dark -> light
STEEL = [(0x34, 0x34, 0x3A), (0x6C, 0x6C, 0x74), (0xA6, 0xA6, 0xAE), (0xD3, 0xD3, 0xD9), (0xF2, 0xF2, 0xF5)]
COPPER = [(0x4A, 0x20, 0x10), (0x8A, 0x46, 0x22), (0xC2, 0x6E, 0x3A), (0xE2, 0x94, 0x58), (0xF6, 0xB8, 0x84)]
GOLD = [(0x5A, 0x3E, 0x10), (0x99, 0x72, 0x20), (0xD2, 0xA8, 0x3A), (0xEE, 0xCC, 0x5C), (0xFF, 0xE9, 0x93)]
TAN = [(0x6A, 0x50, 0x30), (0xA6, 0x82, 0x52), (0xD2, 0xB0, 0x78), (0xE6, 0xCC, 0x98), (0xF6, 0xE6, 0xBC)]
BLUE = [(0x0E, 0x20, 0x4A), (0x1C, 0x3E, 0x8A), (0x2E, 0x62, 0xC8), (0x5A, 0x8E, 0xE6), (0x96, 0xB8, 0xF4)]
RED = [(0x4A, 0x08, 0x0C), (0x8A, 0x14, 0x1C), (0xCC, 0x24, 0x2C), (0xF0, 0x58, 0x58), (0xFF, 0x9C, 0x9C)]
GREEN = [(0x0A, 0x30, 0x1A), (0x14, 0x5A, 0x2C), (0x20, 0x8A, 0x42), (0x3A, 0xB0, 0x5C), (0x7A, 0xD8, 0x8C)]
BLACK = [(0x0C, 0x0C, 0x10), (0x1C, 0x1C, 0x24), (0x30, 0x30, 0x3A), (0x4C, 0x4C, 0x58), (0x72, 0x72, 0x80)]
GLASS = [(0x4A, 0x78, 0x88), (0x86, 0xB8, 0xC8), (0xB4, 0xDC, 0xE8), (0xDC, 0xF2, 0xF8), (0xFF, 0xFF, 0xFF)]
WHITE = [(0x90, 0x8C, 0x84), (0xC4, 0xC0, 0xB8), (0xE8, 0xE4, 0xDC), (0xF6, 0xF2, 0xEA), (0xFF, 0xFF, 0xFF)]


def rect(im, x1, y1, x2, y2, rgb):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            X.put(im, x, y, rgb)


def box(im, x1, y1, x2, y2, ramp, shade=True):
    """An outlined, shaded rectangle: light on top and left, dark on the bottom."""
    rect(im, x1, y1, x2, y2, OUT)
    for y in range(y1 + 1, y2):
        for x in range(x1 + 1, x2):
            X.put(im, x, y, ramp[3] if (y == y1 + 1 and shade) else ramp[1] if (y == y2 - 1 and shade) else ramp[2])


def disc(im, cx, cy, r_out, r_in, ramp):
    """A (hollow when r_in > 0) outlined disc; light from the upper left."""
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if r_in < d <= r_out:
                edge = d > r_out - 1.0 or d <= r_in + 0.9
                lit = (x - cx) + (y - cy) < -1.5
                X.put(im, x, y, OUT if edge else ramp[3] if lit else ramp[1] if (x - cx) + (y - cy) > 2.5 else ramp[2])


def leads(im, pts):
    for x1, y1, x2, y2 in pts:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                X.put(im, x, y, STEEL[3])


# ---------------------------------------------------------------- icons
def resistor():
    im = X.new()
    leads(im, [(0, 8, 15, 8)])
    X.put(im, 0, 8, STEEL[2])
    X.put(im, 15, 8, STEEL[2])
    box(im, 3, 5, 12, 11, TAN)
    for x, c in ((5, RED[2]), (7, BLACK[2]), (9, GOLD[3])):          # the colour code
        rect(im, x, 6, x, 10, c)
    rect(im, 11, 6, 11, 10, GOLD[3])
    return im


def capacitor():
    im = X.new()
    leads(im, [(5, 12, 5, 15), (10, 12, 10, 15)])
    box(im, 3, 2, 12, 11, BLUE)
    rect(im, 4, 3, 11, 3, BLUE[4])                                    # the lit top rim
    rect(im, 10, 4, 11, 10, STEEL[3])                                 # the polarity stripe
    for y in (5, 7, 9):
        X.put(im, 10, y, BLACK[1])
        X.put(im, 11, y, BLACK[1])
    rect(im, 4, 6, 7, 7, BLUE[3])
    return im


def inductor_coil():
    im = X.new()
    cx = cy = 7.5
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if 2.6 < d <= 6.9:
                edge = d > 5.9 or d <= 3.6
                turn = int(((math.atan2(y - cy, x - cx) + math.pi) / (2 * math.pi)) * 14) % 2   # alternating winding turns
                if edge and (d > 6.2 or d <= 3.2):
                    X.put(im, x, y, OUT)
                else:
                    X.put(im, x, y, COPPER[3] if turn else COPPER[1] if (x + y) > 15 else COPPER[2])
    leads(im, [(0, 13, 3, 13), (12, 13, 15, 13)])
    return im


def ferrite_magnet():
    im = X.new()
    mask = {(x, y) for x in range(2, 14) for y in range(2, 14) if not (5 <= x <= 10 and y <= 9)}   # a horseshoe
    for x, y in mask:
        edge = any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        X.put(im, x, y, OUT if edge else BLACK[3] if (x < 8 and y < 11) else BLACK[2] if y < 12 else BLACK[1])
    for y in (3, 4, 5):                                               # the two coloured pole tips
        rect(im, 3, y, 4, y, RED[2] if y > 3 else RED[3])
        rect(im, 11, y, 12, y, STEEL[3] if y > 3 else STEEL[4])
    return im


def fuse():
    im = X.new()
    leads(im, [(0, 8, 2, 8), (13, 8, 15, 8)])
    box(im, 3, 5, 12, 11, GLASS, shade=True)
    rect(im, 5, 8, 10, 8, COPPER[3])                                  # the fuse wire
    X.put(im, 7, 7, COPPER[2])
    X.put(im, 8, 9, COPPER[2])
    for x1, x2 in ((3, 5), (10, 12)):                                 # the metal end caps
        rect(im, x1, 5, x2, 11, OUT)
        rect(im, x1 + (1 if x1 == 3 else 0), 6, x2 - (0 if x1 == 3 else 1), 10, GOLD[2])
        rect(im, x1 + (1 if x1 == 3 else 0), 6, x2 - (0 if x1 == 3 else 1), 6, GOLD[4])
    return im


def bare_pcb():
    im = X.new()
    box(im, 1, 2, 14, 13, GREEN, shade=False)
    for x, y in ((3, 4), (12, 4), (3, 11), (12, 11)):                 # mounting holes
        X.put(im, x, y, OUT)
    for y in (6, 9):                                                  # copper tracks
        rect(im, 4, y, 11, y, COPPER[3])
    rect(im, 7, 4, 7, 11, COPPER[3])
    rect(im, 4, 6, 4, 9, COPPER[3])
    rect(im, 11, 6, 11, 9, COPPER[3])
    for x, y in ((4, 6), (11, 6), (4, 9), (11, 9), (7, 4), (7, 11)):  # gold pads
        X.put(im, x, y, GOLD[3])
    return im


def diode():
    im = X.new()
    leads(im, [(0, 8, 3, 8), (12, 8, 15, 8)])
    box(im, 4, 6, 11, 10, BLACK)
    rect(im, 9, 7, 10, 9, STEEL[3])                                   # the cathode band
    rect(im, 5, 7, 7, 7, BLACK[4])
    return im


def transistor():
    im = X.new()
    leads(im, [(5, 9, 5, 15), (8, 9, 8, 15), (11, 9, 11, 15)])
    for y in range(2, 9):                                             # the black TO-92 dome, flat at the bottom
        half = int(round(5.5 * math.sqrt(max(0.0, 1 - ((8 - y) / 6.4) ** 2)))) if y < 8 else 5
        for x in range(8 - half - 1, 8 + half + 1):
            X.put(im, x, y, OUT if (x in (8 - half - 1, 8 + half) or y == 2 or y == 8) else BLACK[2] if x < 8 else BLACK[1])
    rect(im, 6, 4, 7, 4, BLACK[4])
    rect(im, 5, 6, 10, 6, BLACK[3])
    return im


def led():
    im = X.new()
    leads(im, [(6, 11, 6, 15), (10, 11, 10, 14)])
    for y in range(1, 10):                                            # the red dome
        half = int(round(4.5 * math.sqrt(max(0.0, 1 - ((9 - y) / 8.5) ** 2))))
        for x in range(8 - half - 1, 8 + half + 1):
            X.put(im, x, y, OUT if (x in (8 - half - 1, 8 + half) or y == 1) else RED[3] if (x < 8 and y < 6) else RED[2])
    rect(im, 5, 10, 11, 10, OUT)                                      # the flange
    rect(im, 5, 9, 11, 9, RED[1])
    X.put(im, 6, 3, RED[4])
    X.put(im, 6, 4, RED[4])
    return im


def piezo_element():
    im = X.new()
    disc(im, 7.5, 7.5, 7.0, 0, GOLD)
    disc(im, 7.5, 7.5, 3.8, 0, WHITE)
    leads(im, [(14, 14, 15, 14), (14, 13, 14, 13)])
    X.put(im, 14, 14, COPPER[3])
    X.put(im, 15, 14, COPPER[3])
    return im


def relay():
    im = X.new()
    leads(im, [(4, 13, 4, 15), (7, 13, 7, 15), (10, 13, 10, 15), (13, 13, 13, 15)])
    box(im, 2, 3, 14, 12, BLUE)
    rect(im, 4, 5, 8, 10, BLACK[1])                                   # the coil window
    for y in (6, 8):
        rect(im, 5, y, 7, y, COPPER[3])
    rect(im, 10, 5, 12, 7, WHITE[3])                                  # the label
    rect(im, 10, 9, 12, 9, STEEL[2])
    return im


def circuit_board():
    im = X.new()
    box(im, 0, 1, 15, 14, GREEN, shade=False)
    for y in (5, 11):                                                 # tracks
        rect(im, 2, y, 13, y, COPPER[3])
    rect(im, 8, 3, 8, 12, COPPER[2])
    rect(im, 3, 3, 6, 4, BLACK[1])                                    # a chip
    rect(im, 3, 3, 6, 3, BLACK[3])
    rect(im, 10, 2, 13, 4, BLACK[1])
    for x in (10, 12):
        X.put(im, x, 5, STEEL[3])
    rect(im, 2, 7, 5, 8, BLUE[2])                                     # a capacitor
    rect(im, 2, 7, 5, 7, BLUE[4])
    rect(im, 10, 7, 13, 8, TAN[2])                                    # a resistor
    X.put(im, 11, 7, RED[2])
    X.put(im, 12, 8, GOLD[3])
    rect(im, 3, 12, 6, 13, BLACK[1])
    for x, y in ((2, 10), (13, 10), (7, 9)):
        X.put(im, x, y, GOLD[3])
    return im


ICONS = {"resistor": resistor, "capacitor": capacitor, "inductor_coil": inductor_coil, "ferrite_magnet": ferrite_magnet,
         "fuse": fuse, "bare_pcb": bare_pcb, "diode": diode, "transistor": transistor, "led": led,
         "piezo_element": piezo_element, "relay": relay, "circuit_board": circuit_board}


# ---------------------------------------------------------------- machines
def machine_textures(machine):
    return {"casing": machine["casing"], "plate": machine["plate"], "axis": "create:block/axis",
            "axis_top": "create:block/axis_top", "particle": machine["casing"]}


def machines():
    for machine in T.MACHINES:
        mid = machine["id"]
        base = ASSETS / "models/block/components" / mid
        tex = machine_textures(machine)
        A.write_json(base / "block.json", {"parent": "minecraft:block/block", "textures": tex, "elements": A.body_elements()})
        A.write_json(base / "rotor.json", {"parent": "minecraft:block/block", "textures": tex,
                                           "elements": A.rotor_elements(machine["rotor"])})
        A.write_json(base / "item.json", {"parent": "minecraft:block/block", "textures": tex,
                                          "elements": A.body_elements() + A.rotor_elements(machine["rotor"]),
                                          "display": {"gui": {"rotation": [30, 225, 0], "scale": [0.6, 0.6, 0.6]},
                                                      "fixed": {"scale": [0.5, 0.5, 0.5]}}})
        A.write_json(ASSETS / "models/item" / (mid + ".json"), {"parent": "%s:block/components/%s/item" % (MOD, mid)})
        A.write_json(ASSETS / "blockstates" / (mid + ".json"),
                     {"variants": {"": {"model": "%s:block/components/%s/block" % (MOD, mid)}}})
        A.write_json(DATA / "loot_table/blocks" / (mid + ".json"), X.self_drop(mid))


def main():
    for part in T.PARTS:
        X.write_bytes(X.ITEM_TEX / (part["id"] + ".png"), X.png(ICONS[part["id"]]()))
        X.item_model(part["id"])
    machines()
    print("gen_components_assets: %d icons, %d machines" % (len(T.PARTS), len(T.MACHINES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
