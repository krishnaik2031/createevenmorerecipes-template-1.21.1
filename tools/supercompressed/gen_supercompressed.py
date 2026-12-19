#!/usr/bin/env python3
"""Generates the Supercompressed tier's data and assets (guide/systems/compressed.md, "Supercompressed tier").

Usage (repo root, needs Pillow):

    python3 tools/supercompressed/gen_supercompressed.py

A Supercompressed machine is the upgrade of a Compressed one (Java: `supercompressed/`). For every entry of MACHINES this
derives everything from the Compressed machine's hand-written files, so the two never drift:
  * blockstate, block and item models: copies of the Compressed ones with every `createevenmorerecipes:block/compressed_*`
    model reference renamed and every texture swapped for a recoloured copy;
  * textures/block/supercompressed/<line>/*.png: the Compressed textures with their copper-red metal pixels recoloured to
    the line's metal (Titanium for the Bronze-graded machines, Blazesteel for the Steel-graded ones); greys, glass and
    other colours stay;
  * loot table (drops itself), the crafting recipe (the Compressed machine in the centre, four sheet blocks of the line's
    metal, and the mechanism of the Compressed machine's own recipe, so the Thermal gate is kept), the mineable/pickaxe
    entries, the `kinetic/supercompressed_machines` advancement, and the lang block (names, tooltips, tier lines).
Everything is deterministic: a rerun leaves `git status` clean. The numbers in the tooltips are copied from the Java
(CompressionTier.SUPER_*, SupercompressedSpoutBlockEntity / ItemDrain capacities, the millstone and crusher speeds):
change them together.
"""

import colorsys
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "src/main/resources/assets/createevenmorerecipes"
DATA = ROOT / "src/main/resources/data"
MOD = "createevenmorerecipes"

# ---------------------------------------------------------------------------------------------------------------------
# The machines. `src` is the Compressed machine's id (its files are the template), `id` the new one.
#   dirs   model directories under models/block/ that are renamed as a whole (compressed_x/ -> supercompressed_x/)
#   files  single model files under models/block/ (compressed_x.json -> supercompressed_x.json)
#   loot   False for the invisible controller; item False for blocks without an item
# ---------------------------------------------------------------------------------------------------------------------

LINES = {
    # Titanium: the sheet block's own ramp (dark, mid, light) widened with in-between steps
    "titanium": {
        "sheet": MOD + ":titanium_sheet_block",
        "ramp": [(0.00, "#262935"), (0.20, "#3a3d4d"), (0.45, "#5b6076"), (0.70, "#727992"), (0.88, "#a9b0cc"),
                 (1.00, "#dfe4f6")],
    },
    # Blazesteel: dark maroon body with orange glints (the sheet block's ramp)
    "blazesteel": {
        "sheet": MOD + ":blazesteel_sheet_block",
        "ramp": [(0.00, "#1a0f12"), (0.20, "#24161a"), (0.40, "#492722"), (0.60, "#6b3224"), (0.80, "#b8581f"),
                 (0.92, "#f48f32"), (1.00, "#ffd070")],
    },
}

MACHINES = [
    {"src": "compressed_millstone", "line": "titanium", "name": "Supercompressed Millstone",
     "dirs": ["compressed_millstone"], "files": [],
     "summary": "A _Compressed Millstone_ upgraded with Titanium: grinds _1.5x faster_ again (_6x_ Create's) and costs "
                "_4x_ the stress. Still grinds up to a stack per cycle."},
    {"src": "compressed_spout", "line": "titanium", "name": "Supercompressed Spout",
     "dirs": ["compressed_spout"], "files": [],
     "summary": "A _Compressed Spout_ upgraded with Titanium: a _40,000 mB_ tank and fills _1.5x faster_ again."},
    {"src": "compressed_item_drain", "line": "titanium", "name": "Supercompressed Item Drain",
     "dirs": [], "files": ["compressed_item_drain"],
     "summary": "A _Compressed Item Drain_ upgraded with Titanium: a _64,000 mB_ tank and empties _1.5x faster_ again."},
    {"src": "compressed_crushing_wheel", "line": "blazesteel", "name": "Supercompressed Crushing Wheel",
     "dirs": ["compressed_crushing_wheel"], "files": [],
     "summary": "A pair of _Compressed Crushing Wheels_ upgraded with Blazesteel: crushes _1.5x faster_ again (_3x_ "
                "Create's), costs _4x_ the stress, and bonus outputs miss only a _quarter_ as often (75%% becomes "
                "93.75%%). Pairs only with other Supercompressed wheels."},
]

# Invisible block (no item, no loot, no model) that belongs to a machine.
CONTROLLERS = [
    {"src": "compressed_crushing_wheel_controller", "name": "Supercompressed Crushing Wheel Controller"},
]


def sid(src):
    return src.replace("compressed_", "supercompressed_", 1)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------------
# Textures
# ---------------------------------------------------------------------------------------------------------------------

def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ramp_colour(ramp, t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(ramp, ramp[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            a, b = hexrgb(c0), hexrgb(c1)
            return tuple(round(a[i] + (b[i] - a[i]) * f) for i in range(3))
    return hexrgb(ramp[-1][1])


def is_metal(r, g, b):
    """The Compressed textures' copper-red metal: warm hue (red to orange) with some saturation."""
    h, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return s >= 0.2 and (h <= 0.12 or h >= 0.92)


def recolour(img, ramp):
    img = img.convert("RGBA")
    out = img.copy()
    src, dst = img.load(), out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = src[x, y]
            if a == 0 or not is_metal(r, g, b):
                continue
            lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
            dst[x, y] = ramp_colour(ramp, (lum - 0.05) / 0.70) + (a,)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Models, blockstates, items
# ---------------------------------------------------------------------------------------------------------------------

TEX_PREFIX = MOD + ":block/"
written_textures = {}


def texture_for(rest, line):
    """The recoloured copy's reference for the texture `block/<rest>` (the original when nothing would change)."""
    src = ASSETS / "textures/block" / (rest + ".png")
    if not src.exists():
        return None
    out_rel = "supercompressed/%s/%s" % (line, rest.replace("/", "_"))
    key = (rest, line)
    if key not in written_textures:
        original = Image.open(src).convert("RGBA")
        changed = recolour(original, LINES[line]["ramp"])
        if list(changed.getdata()) == list(original.getdata()):
            written_textures[key] = None
        else:
            out = ASSETS / "textures/block" / (out_rel + ".png")
            out.parent.mkdir(parents=True, exist_ok=True)
            changed.save(out, optimize=True)
            mcmeta = Path(str(src) + ".mcmeta")
            if mcmeta.exists():
                (ASSETS / "textures/block" / (out_rel + ".png.mcmeta")).write_text(mcmeta.read_text())
            written_textures[key] = out_rel
    return written_textures[key]


def convert(node, line):
    """Rewrites a model/blockstate JSON value: renamed models, recoloured textures."""
    if isinstance(node, dict):
        return {k: convert(v, line) for k, v in node.items()}
    if isinstance(node, list):
        return [convert(v, line) for v in node]
    if isinstance(node, str) and node.startswith(TEX_PREFIX):
        rest = node[len(TEX_PREFIX):]
        if rest.startswith("compressed_"):
            tex = texture_for(rest, line)
            # a model reference (compressed_x, compressed_x/part) has no png of that name; a texture inside a
            # compressed_* folder (compressed_spout/spout, compressed_fluid_pipe/pump) does
            if tex is None and not (ASSETS / "textures/block" / (rest + ".png")).exists():
                return TEX_PREFIX + sid(rest)
            return TEX_PREFIX + (tex or rest)
        tex = texture_for(rest, line)
        return TEX_PREFIX + (tex or rest)
    return node


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_assets(machine):
    src, new, line = machine["src"], sid(machine["src"]), machine["line"]
    write_json(ASSETS / "blockstates" / (new + ".json"), convert(load(ASSETS / "blockstates" / (src + ".json")), line))
    write_json(ASSETS / "models/item" / (new + ".json"), convert(load(ASSETS / "models/item" / (src + ".json")), line))
    for d in machine["dirs"]:
        for f in sorted((ASSETS / "models/block" / d).glob("*.json")):
            write_json(ASSETS / "models/block" / sid(d) / f.name, convert(load(f), line))
    for f in machine["files"]:
        write_json(ASSETS / "models/block" / (sid(f) + ".json"),
                   convert(load(ASSETS / "models/block" / (f + ".json")), line))


def write_controller(c):
    write_json(ASSETS / "blockstates" / (sid(c["src"]) + ".json"),
               convert(load(ASSETS / "blockstates" / (c["src"] + ".json")), "titanium"))


def write_loot(machine):
    new = sid(machine["src"])
    write_json(DATA / MOD / "loot_table/blocks" / (new + ".json"), {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:item", "name": "%s:%s" % (MOD, new)}],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
        "random_sequence": "%s:blocks/%s" % (MOD, new),
    })


def write_recipe(machine):
    """The Compressed machine's recipe shape: its mechanism, four sheet blocks of the line's metal, and the Compressed
    machine itself where it had the base machine."""
    src = machine["src"]
    old = load(DATA / MOD / "recipe/crafting" / (src + ".json"))
    key = dict(old["key"])
    # old: S = the Compressed line's sheet block, X = the base machine, M (and anything else) = the mechanism
    key["S"] = {"item": LINES[machine["line"]]["sheet"]}
    key["X"] = {"item": "%s:%s" % (MOD, src)}
    write_json(DATA / MOD / "recipe/crafting" / (sid(src) + ".json"), {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": old["pattern"],
        "key": key,
        "result": {"count": 1, "id": "%s:%s" % (MOD, sid(src))},
    })


def write_tags():
    path = DATA / "minecraft/tags/block/mineable/pickaxe.json"
    data = load(path)
    for m in MACHINES:
        entry = "%s:%s" % (MOD, sid(m["src"]))
        if entry not in data["values"]:
            data["values"].append(entry)
    data["values"].sort()
    write_json(path, data)


def write_advancement():
    names = [sid(m["src"]) for m in MACHINES]
    write_json(DATA / MOD / "advancement/kinetic/supercompressed_machines.json", {
        "display": {
            "icon": {"id": "%s:%s" % (MOD, names[0])},
            "title": {"translate": "advancements.createevenmorerecipes.kinetic.supercompressed_machines.title"},
            "description": {"translate": "advancements.createevenmorerecipes.kinetic.supercompressed_machines.description"},
            "frame": "goal",
            "show_toast": True,
            "announce_to_chat": True,
            "hidden": False,
        },
        "parent": "%s:kinetic/compressed_machines" % MOD,
        "criteria": {n: {"trigger": "minecraft:inventory_changed",
                         "conditions": {"items": [{"items": "%s:%s" % (MOD, n)}]}} for n in sorted(names)},
        "requirements": [sorted(names)],
    })


def write_lang():
    lang = {
        "createevenmorerecipes.compression_tier.none": "Standard",
        "createevenmorerecipes.compression_tier.compressed": "Compressed",
        "createevenmorerecipes.compression_tier.supercompressed": "Supercompressed",
        "createevenmorerecipes.goggles.compression_tier": "Tier: %s",
        "advancements.createevenmorerecipes.kinetic.supercompressed_machines.title": "Supercompressed Processing",
        "advancements.createevenmorerecipes.kinetic.supercompressed_machines.description":
            "Craft any Supercompressed processing machine.",
    }
    for m in MACHINES:
        key = "block.%s.%s" % (MOD, sid(m["src"]))
        lang[key] = m["name"]
        lang[key + ".tooltip.summary"] = m["summary"]
    for c in CONTROLLERS:
        lang["block.%s.%s" % (MOD, sid(c["src"]))] = c["name"]
    subprocess.run([sys.executable, str(ROOT / "tools/lang_add.py"), "--after",
                    "block.createevenmorerecipes.compressed_crushing_wheel_controller", "-f", "-"],
                   input=json.dumps(lang), text=True, check=True, stdout=subprocess.DEVNULL)


def main():
    for m in MACHINES:
        write_assets(m)
        write_loot(m)
        write_recipe(m)
    for c in CONTROLLERS:
        write_controller(c)
    write_tags()
    write_advancement()
    write_lang()
    print("Supercompressed: %d machines, %d textures" % (len(MACHINES), sum(1 for v in written_textures.values() if v)))


if __name__ == "__main__":
    main()
