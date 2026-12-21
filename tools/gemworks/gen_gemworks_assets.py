#!/usr/bin/env python3
"""Generates Gemworks' assets (chat 1, Lab Diamond): item and block textures, models, blockstates and loot tables.
Needs Pillow.

Usage (from the repo root): python3 tools/gemworks/gen_gemworks_assets.py

Items (textures/item/gemworks/<id>.png + models/item/<id>.json): graphite, industrial_diamond_grit, diamond_seed_plate,
lab_rough_diamond, flawless_lab_rough_diamond (recoloured from the ore line's rough diamond), diamond_sandpaper
(Create's sand paper recoloured).
Blocks: graphite_block (cube; texture, blockstate, models, loot table), hpht_press and cvd_reactor:
  models/block/<id>/block.json  the static machine, models/block/<id>/stub.json  the partial that spins with the shaft,
  models/block/<id>/item.json   both, textures/block/<id>/casing.png, models/item/<id>.json, blockstates/<id>.json,
  loot_table/blocks/<id>.json.
The CVD feed gas and the seed plate are drawn by the block entity renderer. Deterministic (no random), so a run leaves
`git status` clean.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "workshop"))
from workshop_common import (ASSETS, MOD, ROOT, TEXTURES, box, create_texture, minecraft_texture, recolour,  # noqa: E402
                             save_texture, write_model)

DATA = ROOT / "src/main/resources/data" / MOD
SIDES = ("north", "east", "south", "west")

GRAPHITE = [(0.0, (14, 14, 18)), (0.45, (52, 54, 62)), (0.8, (104, 108, 120)), (1.0, (170, 176, 188))]
GRIT = [(0.0, (60, 120, 140)), (0.5, (170, 225, 240)), (1.0, (250, 255, 255))]
LAB_ROUGH = [(0.0, (30, 100, 128)), (0.5, (110, 214, 236)), (1.0, (232, 252, 255))]
FLAWLESS = [(0.0, (60, 140, 170)), (0.5, (160, 236, 250)), (1.0, (255, 255, 255))]
SANDPAPER = [(0.0, (60, 90, 110)), (0.5, (150, 210, 228)), (1.0, (232, 250, 255))]
GUNMETAL = [(0.0, (20, 22, 28)), (0.5, (66, 72, 84)), (1.0, (128, 136, 150))]
TITANIUM = [(0.0, (34, 36, 48)), (0.5, (108, 114, 134)), (1.0, (190, 196, 218))]

MACHINES = ("hpht_press", "cvd_reactor")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def own_texture(path):
    from PIL import Image
    img = Image.open(TEXTURES / path)
    img.load()
    return img.convert("RGBA")


def hash01(x, y, salt):
    n = (x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


# ---- Item textures ----------------------------------------------------------------------------------------------------

def tex_graphite():
    return recolour(minecraft_texture("item/iron_ingot"), GRAPHITE)


def tex_grit():
    from PIL import Image
    img = recolour(minecraft_texture("item/gunpowder"), GRIT)
    px = img.load()
    for x, y in ((5, 9), (9, 7), (7, 11), (10, 10)):
        if px[x, y][3]:
            px[x, y] = (255, 255, 255, 255)
    return img


def tex_seed_plate():
    from PIL import Image
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y in range(2, 14):
        for x in range(2, 14):
            edge = x in (2, 13) or y in (2, 13)
            base = (24, 26, 34) if edge else (58, 62, 76)
            if not edge and (x + y) % 4 == 0:
                base = (74, 80, 98)
            px[x, y] = base + (255,)
    # The diamond lattice: a diagonal cross of icy specks and a bright seed in the middle.
    for i in range(4, 12):
        for (x, y) in ((i, i), (i, 15 - i)):
            if (i % 2) == 0:
                px[x, y] = (120, 214, 236, 255)
    for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)):
        px[x, y] = (236, 252, 255, 255)
    px[2, 2] = px[13, 2] = px[2, 13] = px[13, 13] = (96, 100, 116, 255)
    return img


def tex_lab_rough():
    img = recolour(own_texture("item/rough_diamond.png"), LAB_ROUGH)
    px = img.load()
    # A tiny dark seed mark on the lower facet tells it from the ore line's rough diamond.
    for y in range(img.height - 1, 0, -1):
        done = False
        for x in range(img.width):
            if px[x, y][3] and not done and x > 4:
                px[x, y] = (20, 70, 96, 255)
                done = True
        if done:
            break
    return img


def tex_flawless_lab_rough():
    img = recolour(own_texture("item/rough_diamond.png"), FLAWLESS)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][3] and hash01(x, y, 7) > 0.93:
                px[x, y] = (255, 255, 255, 255)
    return img


def tex_sandpaper():
    return recolour(create_texture("item/sand_paper"), SANDPAPER)


def tex_graphite_block():
    from PIL import Image
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    px = img.load()
    for y in range(16):
        layer = 0.5 if (y // 3) % 2 == 0 else 0.0
        for x in range(16):
            v = 0.12 + layer * 0.1 + hash01(x, y, 3) * 0.12
            if hash01(x, y, 11) > 0.92:
                v += 0.28
            c = tuple(int(a + (b - a) * min(1.0, v * 1.4)) for a, b in zip((10, 10, 14), (150, 156, 170)))
            px[x, y] = c + (255,)
    return img


ITEMS = {
    "graphite": tex_graphite,
    "industrial_diamond_grit": tex_grit,
    "diamond_seed_plate": tex_seed_plate,
    "lab_rough_diamond": tex_lab_rough,
    "flawless_lab_rough_diamond": tex_flawless_lab_rough,
    "diamond_sandpaper": tex_sandpaper,
}


# ---- Machine models -----------------------------------------------------------------------------------------------------

def textures(block_id):
    return {
        "casing": "%s:block/%s/casing" % (MOD, block_id),
        "glass": "minecraft:block/glass",
        "axis": "create:block/axis",
        "axis_top": "create:block/axis_top",
        "particle": "%s:block/%s/casing" % (MOD, block_id),
    }


def hpht_frame():
    return [
        box([0, 0, 0], [16, 3, 16], "#casing", name="footing"),
        box([1, 3, 1], [4.5, 12, 4.5], "#casing", name="post_nw"),
        box([11.5, 3, 1], [15, 12, 4.5], "#casing", name="post_ne"),
        box([1, 3, 11.5], [4.5, 12, 15], "#casing", name="post_sw"),
        box([11.5, 3, 11.5], [15, 12, 15], "#casing", name="post_se"),
        # The die: a lower anvil, the pressing chamber between the posts and the upper anvil.
        box([4.5, 3, 4.5], [11.5, 6, 11.5], "#casing", name="lower_anvil"),
        box([5.5, 6, 5.5], [10.5, 8, 10.5], "#casing", name="chamber"),
        box([4.5, 8, 4.5], [11.5, 11, 11.5], "#casing", name="upper_anvil"),
        # Feed hopper on the north face and a heat sleeve on the south face.
        box([5, 4, 0], [11, 9, 1], "#casing", name="hopper"),
        box([5, 4, 15], [11, 9, 16], "#casing", name="sleeve"),
        box([0, 12, 0], [16, 14, 16], "#casing", name="head"),
    ]


def hpht_stub():
    side = [6, 0, 10, 2]
    end = [6, 6, 10, 10]
    axis = {f: "#axis" for f in SIDES} | {"up": "#axis_top", "down": "#axis_top"}
    return [
        box([6, 14, 6], [10, 16, 10], axis, uv={"north": side, "east": side, "south": side, "west": side,
                                                  "up": end, "down": end}, name="shaft"),
        box([4, 14, 4], [12, 15, 12], "#casing", name="flange"),
    ]


def cvd_frame():
    return [
        box([0, 0, 0], [16, 3, 16], "#casing", name="footing"),
        box([2, 3, 2], [3.5, 13, 3.5], "#casing", name="post_nw"),
        box([12.5, 3, 2], [14, 13, 3.5], "#casing", name="post_ne"),
        box([2, 3, 12.5], [3.5, 13, 14], "#casing", name="post_sw"),
        box([12.5, 3, 12.5], [14, 13, 14], "#casing", name="post_se"),
        box([3.5, 3, 2.5], [12.5, 13, 3], "#glass", name="pane_n", uv=[0, 0, 16, 16]),
        box([3.5, 3, 13], [12.5, 13, 13.5], "#glass", name="pane_s", uv=[0, 0, 16, 16]),
        box([2.5, 3, 3.5], [3, 13, 12.5], "#glass", name="pane_w", uv=[0, 0, 16, 16]),
        box([13, 3, 3.5], [13.5, 13, 12.5], "#glass", name="pane_e", uv=[0, 0, 16, 16]),
        # The substrate stage the seed plate floats over, the gas inlet (west) and the exhaust stack (east).
        box([6, 3, 6], [10, 4.5, 10], "#casing", name="stage"),
        box([0, 6, 6], [2.5, 10, 10], "#casing", name="inlet"),
        box([13.5, 4, 6.5], [16, 7, 9.5], "#casing", name="exhaust"),
        # Plasma coil rings round the vessel and the lid the shaft comes out of.
        box([1.75, 8, 1.75], [14.25, 9, 2.5], "#casing", name="band_n"),
        box([1.75, 8, 13.5], [14.25, 9, 14.25], "#casing", name="band_s"),
        box([1.75, 8, 2.5], [2.5, 9, 13.5], "#casing", name="band_w"),
        box([13.5, 8, 2.5], [14.25, 9, 13.5], "#casing", name="band_e"),
        box([2, 13, 2], [14, 14, 14], "#casing", name="lid"),
    ]


def cvd_stub():
    side = [6, 0, 10, 2]
    end = [6, 6, 10, 10]
    axis = {f: "#axis" for f in SIDES} | {"up": "#axis_top", "down": "#axis_top"}
    return [
        box([6, 14, 6], [10, 16, 10], axis, uv={"north": side, "east": side, "south": side, "west": side,
                                                  "up": end, "down": end}, name="shaft"),
        box([4.5, 14, 4.5], [11.5, 15, 11.5], "#casing", name="flange"),
    ]


FRAMES = {"hpht_press": (hpht_frame, hpht_stub, GUNMETAL), "cvd_reactor": (cvd_frame, cvd_stub, TITANIUM)}


def model(block_id, elements):
    return {"parent": "minecraft:block/block", "render_type": "minecraft:cutout", "textures": textures(block_id),
            "elements": elements}


def loot(block_id):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:item", "name": "%s:%s" % (MOD, block_id)}],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
        "random_sequence": "%s:blocks/%s" % (MOD, block_id),
    }


def main():
    for item_id, fn in ITEMS.items():
        save_texture("item/gemworks/" + item_id, fn())
        write_json(ASSETS / "models/item" / (item_id + ".json"),
                   {"parent": "minecraft:item/generated", "textures": {"layer0": "%s:item/gemworks/%s" % (MOD, item_id)}})

    # Graphite block: a plain cube.
    save_texture("block/gemworks/graphite_block", tex_graphite_block())
    write_json(ASSETS / "models/block/gemworks/graphite_block.json",
               {"parent": "minecraft:block/cube_all", "textures": {"all": MOD + ":block/gemworks/graphite_block"}})
    write_json(ASSETS / "blockstates/graphite_block.json",
               {"variants": {"": {"model": MOD + ":block/gemworks/graphite_block"}}})
    write_json(ASSETS / "models/item/graphite_block.json", {"parent": MOD + ":block/gemworks/graphite_block"})
    write_json(DATA / "loot_table/blocks/graphite_block.json", loot("graphite_block"))

    for block_id in MACHINES:
        frame, stub, ramp = FRAMES[block_id]
        write_model("block/%s/block" % block_id, model(block_id, frame()))
        write_model("block/%s/stub" % block_id, model(block_id, stub()))
        write_model("block/%s/item" % block_id, model(block_id, frame() + stub()))
        write_json(ASSETS / "models/item" / (block_id + ".json"), {"parent": "%s:block/%s/item" % (MOD, block_id)})
        save_texture("block/%s/casing" % block_id, recolour(create_texture("block/brass_casing"), ramp))
        write_json(DATA / "loot_table/blocks" / (block_id + ".json"), loot(block_id))
        write_json(ASSETS / "blockstates" / (block_id + ".json"),
                   {"variants": {"": {"model": "%s:block/%s/block" % (MOD, block_id)}}})
    print("Wrote the Gemworks textures, models, blockstates and loot tables.")


if __name__ == "__main__":
    main()
