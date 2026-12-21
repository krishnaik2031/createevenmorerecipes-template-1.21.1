#!/usr/bin/env python3
"""Gemworks advancement tree `gemworks/`, its lang keys and the item tag `gemworks_items` (root trigger).
Never hand-edit what it writes. Usage (repo root): python3 tools/gemworks/gen_gemworks_advancements.py
Later chats append rows to TREE and ROOT_ITEMS.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "src/main/resources/data/createevenmorerecipes"
MOD = "createevenmorerecipes"

# key, icon item, parent, title, description, frame
TREE = [
    ("graphite", "graphite", "root", "Pencil Lead", "Press Graphite from Coke, Petroleum Coke, Carbon Black or methane", "task"),
    ("hpht_press", "hpht_press", "graphite", "Under Pressure", "Build an HPHT Press", "task"),
    ("industrial_grit", "industrial_diamond_grit", "hpht_press", "Grit Your Teeth", "Press Industrial Diamond Grit", "task"),
    ("diamond_sandpaper", "diamond_sandpaper", "industrial_grit", "Sharper Paper", "Craft a Diamond Sandpaper", "task"),
    ("cvd_reactor", "cvd_reactor", "industrial_grit", "Vapour Trail", "Build a CVD Reactor", "task"),
    ("lab_diamond", "lab_rough_diamond", "cvd_reactor", "Made, Not Mined", "Grow a Lab Rough Diamond", "goal"),
    ("flawless_lab_diamond", "flawless_lab_rough_diamond", "lab_diamond", "Without a Flaw",
     "Grow a Flawless Lab Rough Diamond", "challenge"),
]

ROOT_ITEMS = ["graphite", "graphite_block", "industrial_diamond_grit", "diamond_seed_plate", "lab_rough_diamond",
              "flawless_lab_rough_diamond", "diamond_sandpaper", "hpht_press", "cvd_reactor"]


def wj(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def adv(icon, key, parent, frame, items, background=None, announce=True):
    display = {"icon": {"id": f"{MOD}:{icon}"},
               "title": {"translate": f"advancements.{MOD}.gemworks.{key}.title"},
               "description": {"translate": f"advancements.{MOD}.gemworks.{key}.description"},
               "frame": frame, "show_toast": True, "announce_to_chat": announce, "hidden": False}
    if background:
        display["background"] = background
    data = {"display": display}
    if parent:
        data["parent"] = f"{MOD}:gemworks/{parent}"
    cond = items if isinstance(items, str) else [f"{MOD}:{i}" for i in items]
    data["criteria"] = {"done": {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": cond}]}}}
    data["requirements"] = [["done"]]
    return data


def main():
    lang = {}
    A = D / "advancement/gemworks"
    wj(A / "root.json", adv("lab_rough_diamond", "root", None, "task", "#createevenmorerecipes:gemworks_items",
                            "minecraft:textures/block/diamond_block.png", announce=False))
    lang[f"advancements.{MOD}.gemworks.root.title"] = "Gemworks"
    lang[f"advancements.{MOD}.gemworks.root.description"] = "Get your hands on anything from the lab-grown gem line"
    for key, icon, parent, title, desc, frame in TREE:
        wj(A / f"{key}.json", adv(icon, key, parent, frame, [icon]))
        lang[f"advancements.{MOD}.gemworks.{key}.title"] = title
        lang[f"advancements.{MOD}.gemworks.{key}.description"] = desc
    wj(D / "tags/item/gemworks_items.json", {"values": [f"{MOD}:{i}" for i in ROOT_ITEMS]})
    subprocess.run([sys.executable, str(ROOT / "tools/lang_add.py"), "-f", "-"], input=json.dumps(lang).encode(),
                   cwd=ROOT, check=True)
    print(f"gemworks advancements: {len(TREE) + 1}")


if __name__ == "__main__":
    main()
