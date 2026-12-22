#!/usr/bin/env python3
"""Generates the kinetic instruments (Measuring Blocks, chat 1): textures, models, blockstates, item models, loot,
recipes, advancements, the mineable tag and lang. Never hand-edit the output; rerun this (from the repo root, needs
Pillow and Create's jar in the Gradle cache).

    python3 tools/measuring/gen_measuring.py

Faces: the two on the shaft axis are a casing with a shaft hole, the other four a dial or a digit window. Needles and
digits are drawn by InstrumentRenderer (the dial pivot is 9 px up the face, so row 7 of the texture).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import genlib as g  # noqa: E402
from PIL import Image  # noqa: E402

T = g.MOD + ":block/measuring/"
CREAM = (0xE6, 0xDC, 0xBC, 255)
RIM = (0x4A, 0x46, 0x40, 255)
INK = (0x2A, 0x24, 0x1E, 255)
WINDOW = (0x1C, 0x22, 0x20, 255)
RED = (0xB4, 0x2A, 0x20, 255)

# id -> (face kind, has lamp, accent colour of the frame corners)
INSTRUMENTS = {
    "tachometer": ("dial", False, (0x2F, 0x7A, 0xC8, 255)),
    "speed_switch": ("dial", True, (0x3A, 0x9A, 0x4A, 255)),
    "stress_switch": ("dial", True, (0xD6, 0x8A, 0x20, 255)),
    "load_meter": ("window", False, (0x8A, 0x4A, 0xB0, 255)),
    "power_meter": ("counter", False, (0xC8, 0xA8, 0x30, 255)),
    "overstress_alarm": ("window", True, (0xB4, 0x2A, 0x20, 255)),
}


def casing():
    return g.create_texture("block/andesite_casing").convert("RGBA").crop((0, 0, 16, 16))


def disc(img, cx, cy, radius, colour):
    for y in range(16):
        for x in range(16):
            if math.hypot(x + .5 - cx, y + .5 - cy) <= radius:
                img.putpixel((x, y), colour)


def rect(img, x1, y1, x2, y2, colour):
    for y in range(y1, y2):
        for x in range(x1, x2):
            img.putpixel((x, y), colour)


def face(kind, accent, lamp=None):
    img = casing()
    if kind == "dial":
        disc(img, 8, 7, 6.8, RIM)
        disc(img, 8, 7, 6.1, CREAM)
        for i in range(11):
            a = math.radians(-135 + i * 27)
            for r in (5.2,) if i % 5 else (4.3, 5.2):
                img.putpixel((int(8 + math.sin(a) * r), int(7 - math.cos(a) * r)), INK)
    else:
        top, bottom = (3, 13) if kind == "counter" else (4, 12)
        rect(img, 1, top, 15, bottom, RIM)
        rect(img, 2, top + 1, 14, bottom - 1, WINDOW)
    for x, y in ((0, 0), (15, 0), (0, 15), (15, 15), (1, 0), (0, 1)):
        img.putpixel((x, y), accent)
    if lamp is not None:
        rect(img, 12, 0, 16, 4, RIM)
        rect(img, 13, 1, 15, 3, (0xFF, 0x4A, 0x30, 255) if lamp else (0x50, 0x18, 0x14, 255))
    return img


def shaft_end():
    img = casing()
    disc(img, 8, 8, 3.4, RIM)
    disc(img, 8, 8, 2.6, (0x14, 0x12, 0x10, 255))
    return img


def solid(colour):
    return Image.new("RGBA", (16, 16), colour)


def cube_model(axis, face_tex, end_tex):
    ends = {"x": ("east", "west"), "y": ("up", "down"), "z": ("north", "south")}[axis]
    faces = {}
    for side in ("north", "south", "east", "west", "up", "down"):
        entry = {"uv": [0, 0, 16, 16], "texture": "#end" if side in ends else "#face", "cullface": side}
        if side not in ends and side in ("up", "down"):
            entry["rotation"] = 180  # the renderer's "up" on these faces
        faces[side] = entry
    return {"parent": "minecraft:block/block", "textures": {"particle": end_tex, "face": face_tex, "end": end_tex},
            "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": faces}]}


def part(frm, to, tex):
    return g.box(frm, to, "#" + tex, uv=[0, 0, 4, 4])


def make_art():
    g.save_texture("block/measuring/end", shaft_end())
    g.save_texture("block/measuring/needle", solid(RED))
    g.save_texture("block/measuring/hub", solid(RIM))
    g.save_texture("block/measuring/marker", solid((0x2A, 0x9A, 0x40, 255)))
    g.write_model("block/measuring/needle", {
        "textures": {"particle": T + "needle", "needle": T + "needle", "hub": T + "hub"},
        "elements": [part((7.6, 9, -0.3), (8.4, 13.8, -0.05), "needle"), part((7.1, 8.1, -0.4), (8.9, 9.9, -0.05), "hub")]})
    g.write_model("block/measuring/marker", {
        "textures": {"particle": T + "marker", "marker": T + "marker"},
        "elements": [part((7.6, 13.4, -0.2), (8.4, 15.2, -0.02), "marker")]})
    for name, (kind, has_lamp, accent) in INSTRUMENTS.items():
        variants = {}
        for lit in (False, True):
            tex = name + ("_lit" if lit and has_lamp else "")
            g.save_texture("block/measuring/" + tex, face(kind, accent, lit if has_lamp else None))
            for axis in "xyz":
                model = name + "_" + axis + ("_lit" if lit and has_lamp else "")
                g.write_model("block/measuring/" + model, cube_model(axis, T + tex, T + "end"))
                variants["axis=%s,lit=%s" % (axis, str(lit).lower())] = {"model": T + model}
        g.write_json(g.ASSETS / ("blockstates/%s.json" % name), {"variants": variants})
        g.block_item(name, T + name + "_y")


AM = "andesite_mechanism"
PM = "create:precision_mechanism"
# Basic meters use an Andesite Mechanism, the finer ones a Precision Mechanism. No metal gate: pre-Bronze.
RECIPES = {
    "tachometer": ["create:speedometer", "create:andesite_casing", AM, "minecraft:glass_pane"],
    "speed_switch": ["create:speedometer", "create:andesite_casing", AM, "minecraft:redstone"],
    "stress_switch": ["create:stressometer", "create:andesite_casing", PM, "minecraft:redstone"],
    "load_meter": ["create:stressometer", "create:andesite_casing", AM, "minecraft:glass_pane"],
    "power_meter": ["create:stressometer", "create:andesite_casing", PM, "minecraft:clock"],
    "overstress_alarm": ["create:stressometer", "create:andesite_casing", AM, "minecraft:note_block",
                         "minecraft:redstone_lamp"],
}


def make_data():
    for name in INSTRUMENTS:
        g.loot(name)
        g.shapeless("crafting/measuring/" + name, RECIPES[name], name)
        g.write_json(g.DATA / ("advancement/kinetic/%s.json" % name), {
            "display": {
                "icon": {"id": g.ref(name)},
                "title": {"translate": "advancements.createevenmorerecipes.kinetic.%s.title" % name},
                "description": {"translate": "advancements.createevenmorerecipes.kinetic.%s.description" % name},
                "frame": "task", "show_toast": True, "announce_to_chat": True, "hidden": False},
            "parent": g.MOD + ":kinetic/root",
            "criteria": {"got_it": {"trigger": "minecraft:placed_block", "conditions": {"location": [{
                "condition": "minecraft:any_of",
                "terms": [{"condition": "minecraft:block_state_property", "block": g.ref(name)}]}]}}},
            "requirements": [["got_it"]]})
    g.tag("minecraft:block/mineable/pickaxe", list(INSTRUMENTS))


NAMES = {
    "tachometer": ("Tachometer", "A large _RPM_ dial on a shaft.", "Clicking the face",
                   "Sets the _full scale_, 16 to 256 RPM. A comparator reads the needle."),
    "speed_switch": ("Speed Switch", "A redstone switch on the _speed_ of a shaft.", "Inside the RPM band",
                     "Gives a full _redstone signal_. Click a face to set the two ends of the band."),
    "stress_switch": ("Stress Switch", "A redstone switch on the _stress usage_ of a network.", "Above the on mark",
                      "Gives a _redstone signal_ until usage drops to the off mark, so it never flickers."),
    "load_meter": ("Load Meter", "Shows the _spare stress capacity_ of a network.", "On a shaft",
                   "Displays spare _SU_ in big digits. A comparator reads the spare share."),
    "power_meter": ("Power Meter", "Counts stress _used and offered_ over time.", "Sneak-clicking it",
                    "Resets the counters. Top row is used, bottom row is offered, in SU-minutes."),
    "overstress_alarm": ("Overstress Alarm", "Lights, rings and signals when the network is _overstressed_.",
                         "Empty-hand clicking it", "Clears the trip count and the time of the last trip."),
}

ADVANCEMENTS = {
    "tachometer": ("Round and Round", "Place a Tachometer"),
    "speed_switch": ("Sweet Spot", "Place a Speed Switch"),
    "stress_switch": ("Easy Does It", "Place a Stress Switch so your factory sheds load by itself"),
    "load_meter": ("Room to Spare", "Place a Load Meter"),
    "power_meter": ("Reading the Meter", "Place a Power Meter"),
    "overstress_alarm": ("Red Alert", "Place an Overstress Alarm and hope it stays quiet"),
}

JEI = {
    "tachometer": "A needle shows the shaft's RPM against a full scale you set on its face: 16, 32, 64, 128 or 256 RPM. "
                  "A comparator reads it as 0 to 15, and a Display Link shows speed and scale.",
    "speed_switch": "Gives a full redstone signal while the speed is inside a band of RPM (both ends included). Click a "
                    "face to set the two ends; the marks on the dial show them. A stopped shaft never counts.",
    "stress_switch": "Turns on when the network's stress usage reaches the on percentage and off again only when it "
                     "falls to the off percentage (90%% and 70%% to begin with). Overstress reads as 100%%. Wire it to a "
                     "clutch or a gearshift to shed load.",
    "load_meter": "Shows the network's spare stress capacity (capacity minus stress) in big digits, 0 while "
                  "overstressed. A comparator reads the spare share of the capacity.",
    "power_meter": "Adds up the network's stress over time in SU-minutes: the top row is what the machines used, the "
                   "bottom row what the sources offered. It counts once a second while loaded. Sneak-click it with an "
                   "empty hand to reset. A comparator reads the current usage.",
    "overstress_alarm": "While its network is overstressed its lamp is lit, it gives a redstone signal and rings every "
                        "3 seconds. It counts the trips and keeps the time of the last one. Click it with an empty hand "
                        "to clear them. A comparator reads the trip count, up to 15.",
}

TEXT = {
    "full_scale": "Full scale", "band": "Speed band", "from": "From", "to": "To", "thresholds": "Switching points",
    "on_at": "On at", "off_at": "Off at", "rpm": "Speed: %1$s RPM", "scale": "Full scale: %1$s RPM",
    "band_range": "Band: %1$s to %2$s RPM", "output_on": "Signal: on", "output_off": "Signal: off",
    "usage": "Usage: %1$s", "threshold_range": "On at %1$s, off at %2$s", "spare": "Spare: %1$s su",
    "load": "Load: %1$s of %2$s su", "used": "Used: %1$s SU-min", "offered": "Offered: %1$s SU-min",
    "average": "Average usage: %1$s", "since": "Counting for %1$s", "overstressed": "OVERSTRESSED",
    "normal": "Network is fine", "trips": "Trips: %1$s", "last_trip": "Last trip: day %1$s at %2$s",
    "never": "No trip recorded",
}


def make_lang():
    entries = {"createevenmorerecipes.display_source.instrument": "Kinetic Instrument"}
    for name, (title, summary, condition, behaviour) in NAMES.items():
        key = "block.createevenmorerecipes." + name
        entries[key] = title
        entries.update(g.tooltip(key, summary, (condition, behaviour)))
        entries["advancements.createevenmorerecipes.kinetic.%s.title" % name] = ADVANCEMENTS[name][0]
        entries["advancements.createevenmorerecipes.kinetic.%s.description" % name] = ADVANCEMENTS[name][1]
        entries["createevenmorerecipes.jei.info.measuring." + name] = JEI[name]
    for key, text in TEXT.items():
        entries["createevenmorerecipes.instrument." + key] = text
    g.lang(entries)


if __name__ == "__main__":
    make_art()
    make_data()
    make_lang()
