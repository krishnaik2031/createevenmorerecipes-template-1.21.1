#!/usr/bin/env python3
"""Industry IV generator: the Carbon Steel chain machines, their recipes, Molten Carbon Steel, advancements and lang.

Usage (repo root): python3 tools/industry4/gen_industry4.py     (needs Pillow; a rerun must leave `git status` clean)

The Carbon Steel part set itself (ingot, nugget, sheet, rod, gear, ... and their tags) comes from the alloy generators
(`UtilityMetal.CARBON_STEEL`, tools/alloys/gen_alloy_*.py); this script owns everything else of Industry IV chat 1:
  machines()     4 kinds x (base, Compressed): blockstates, block/item models, textures, loot, crafting, pickaxe tag, lang
  items()        Degassed Steel Billet and Blister Steel Bar: textures, item models, lang
  recipes()      recipe/{vacuum_arc_remelting,cementation,quench_tempering,rail_rolling}/ (the whole dirs: stale files are
                 deleted), plus recipe/mixing/industry4/ and recipe/compacting/industry4/ (Molten Carbon Steel)
  advancements() advancement/industry4/
  lang           every key above, written through tools/lang_add.py (never parses en_us.json itself)
Numbers here are quoted by the lang below and by guide/systems/industry4.md: change all three together.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "workshop"))
from workshop_common import MOD, TEXTURES, box, recolour, save_texture, write_model  # noqa: E402

RES = ROOT / "src/main/resources"
ASSETS = RES / "assets" / MOD
DATA = RES / "data" / MOD
REC = DATA / "recipe"
SIDES = ("north", "east", "south", "west")


def ramp(lo, mid, hi):
    return [(0.0, lo), (0.5, mid), (1.0, hi)]


TITANIUM = ramp((40, 44, 52), (132, 140, 152), (222, 228, 236))
CARBON = ramp((18, 22, 34), (60, 76, 108), (154, 174, 206))
DARK = ramp((10, 12, 18), (34, 40, 56), (96, 110, 138))

# id -> (name, casing ramp, accent rgb, top-centre ingredient of the base recipe, summary, condition, behaviour)
MACHINES = {
    "vacuum_arc_remelter": (
        "Vacuum Arc Remelter", TITANIUM, (120, 200, 255), {"item": f"{MOD}:graphite_electrode"},
        "Remelts _Steel Ingots_ under vacuum and argon into _Degassed Steel Billets_, the first step to Carbon Steel. Also refines Titanium Sponge.",
        "When powered from below, with a running Vacuum Pump beside it",
        "Without the _Vacuum Pump_ (32 RPM or more) nothing runs and nothing is used. Takes _Argon_ from pipes."),
    "cementation_furnace": (
        "Cementation Furnace", CARBON, (255, 130, 40), {"item": "minecraft:blast_furnace"},
        "Packs _Degassed Steel Billets_ in carbon (coke, charcoal, carbon black or petroleum coke) and bakes them into _Blister Steel Bars_.",
        "When powered from the top, with a Superheated block below",
        "Bakes up to _4 billets_ per cycle. Without heat nothing runs and nothing is used."),
    "quench_temper_line": (
        "Quench & Temper Line", CARBON, (90, 170, 230), {"item": "create:spout"},
        "Quenches _Blister Steel Bars_ in water, brine, oil or coolant and tempers them into _Carbon Steel Ingots_.",
        "When powered from the top, with a Heated block below",
        "Coolant quenches fastest, then brine, oil and water. Without heat nothing runs and nothing is used."),
    "rail_mill": (
        "Rail Mill", CARBON, (200, 200, 210), {"item": f"{MOD}:rolling_mill"},
        "Rolls _rails_, Create _train track_ and _girders_ from ingots and plate, far cheaper than the crafting table.",
        "When powered from below",
        "Set the _filter_ to pick the product when several recipes share an input."),
}
KINDS = list(MACHINES)
HEATED = ("cementation_furnace", "quench_temper_line")
TANKED = ("vacuum_arc_remelter", "quench_temper_line")  # Industry4Kind.tankMb > 0
# kind -> (recipe dir, JEI title)
RECIPE_NAMES = {"vacuum_arc_remelter": ("vacuum_arc_remelting", "Vacuum Arc Remelting"),
                "cementation_furnace": ("cementation", "Cementation"),
                "quench_temper_line": ("quench_tempering", "Quench & Tempering"),
                "rail_mill": ("rail_rolling", "Rail Rolling")}

LANG: dict[str, str] = {}


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def merge_tag(path: Path, values) -> None:
    """Union-merges values into a tag file (keeps what other generators put there), sorted: the Industry II and
    Extensions generators sort mineable/pickaxe.json too, so every one of them must leave it sorted."""
    cur = json.loads(path.read_text()) if path.exists() else {"replace": False, "values": []}
    for v in values:
        if v not in cur["values"]:
            cur["values"].append(v)
    cur["values"].sort()
    write_json(path, cur)


def m(i):
    return f"{MOD}:{i}"


def item(i, n=1):
    return [{"item": i}] * n


def tag(t, n=1):
    return [{"tag": t}] * n


def fluid(f, amount):
    return [{"type": "neoforge:single", "fluid": f, "amount": amount}]


# ---------------------------------------------------------------- machines

def machine_models(kind_id: str):
    heat = kind_id in HEATED
    for compressed in (False, True):
        name = f"compressed_{kind_id}" if compressed else kind_id
        e = [box([0, 0, 0], [16, 3, 6], "#casing", faces=("north", "east", "west", "up", "down"), name="footing_n"),
             box([0, 0, 10], [16, 3, 16], "#casing", faces=("east", "south", "west", "up", "down"), name="footing_s"),
             box([0, 0, 6], [6, 3, 10], "#casing", faces=("north", "south", "west", "up", "down"), name="footing_w"),
             box([10, 0, 6], [16, 3, 10], "#casing", faces=("north", "south", "east", "up", "down"), name="footing_e")]
        for i, (x, z) in enumerate([(0, 0), (13, 0), (0, 13), (13, 13)]):
            e.append(box([x, 3, z], [x + 3, 13, z + 3], "#casing", name=f"post{i}"))
        e += [box([3, 3, 3], [13, 5, 13], "#casing", faces=SIDES + ("up",), name="table"),
              box([3, 3, 0], [13, 13, 2], "#panel", name="back_wall"),
              box([0, 13, 0], [16, 16, 3], "#casing", name="ring_n"), box([0, 13, 13], [16, 16, 16], "#casing", name="ring_s"),
              box([0, 13, 3], [3, 16, 13], "#casing", name="ring_w"), box([13, 13, 3], [16, 16, 13], "#casing", name="ring_e")]
        e += {
            # a sealed crucible with the electrode down its middle and a vacuum port out of the east side
            "vacuum_arc_remelter": [box([5, 5, 5], [11, 11, 11], "#panel", name="crucible"),
                                    box([7, 11, 7], [9, 13, 9], "#casing", name="electrode"),
                                    box([11, 7, 7], [16, 9, 9], "#panel", name="vacuum_port")],
            # a brick-lined box with a door on the south face
            "cementation_furnace": [box([4, 5, 4], [12, 12, 12], "#panel", name="chest"),
                                    box([5, 6, 12], [11, 11, 13], "#casing", name="door")],
            # a long quench trough with a tempering hood over one end
            "quench_temper_line": [box([3, 5, 4], [13, 8, 12], "#panel", name="trough"),
                                   box([8, 8, 5], [12, 12, 11], "#panel", name="hood")],
            # two stands of rolls
            "rail_mill": [box([2, 7, 5], [14, 9, 7], "#panel", name="roll_upper"),
                          box([2, 5, 9], [14, 7, 11], "#panel", name="roll_lower"),
                          box([2, 5, 5], [4, 11, 11], "#casing", name="stand_w"),
                          box([12, 5, 5], [14, 11, 11], "#casing", name="stand_e")],
        }[kind_id]
        if compressed:
            for i, (x, z) in enumerate([(0.5, 0.5), (14.5, 0.5), (0.5, 14.5), (14.5, 14.5)]):
                e.append(box([x, 13, z], [x + 1, 16.5, z + 1], "#panel", name=f"stud{i}"))
        shaft_y = [13, 16] if heat else [0, 3]
        e.append(box([6, shaft_y[0], 6], [10, shaft_y[1], 10],
                     {f: "#axis" for f in SIDES} | {"up": "#axis_top", "down": "#axis_top"},
                     uv={s: [6, 0, 10, 16] for s in SIDES} | {"up": [6, 6, 10, 10], "down": [6, 6, 10, 10]}, name="shaft"))
        t = {"casing": f"{MOD}:block/{name}/casing", "panel": f"{MOD}:block/{name}/panel",
             "axis": "create:block/axis", "axis_top": "create:block/axis_top"}
        write_model(f"block/{name}/block", {"parent": "minecraft:block/block", "textures": t | {"particle": t["casing"]}, "elements": e})
        write_json(ASSETS / "blockstates" / f"{name}.json", {"variants": {"": {"model": f"{MOD}:block/{name}/block"}}})
        write_json(ASSETS / "models" / "item" / f"{name}.json", {"parent": f"{MOD}:block/{name}/block"})


def machine_textures(kind_id: str, casing_ramp, accent):
    from PIL import Image
    sheet = Image.open(TEXTURES / "block/steel_sheet_block.png").convert("RGBA")
    r, g, b = accent
    accent_ramp = ramp((r // 5, g // 5, b // 5), (r // 2, g // 2, b // 2), (min(255, r + 40), min(255, g + 40), min(255, b + 40)))
    for compressed in (False, True):
        name = f"compressed_{kind_id}" if compressed else kind_id
        save_texture(f"block/{name}/casing", recolour(sheet, DARK if compressed else casing_ramp))
        panel = recolour(sheet, accent_ramp)
        px = panel.load()
        for y in range(2, 6):
            for x in range(3, 13):
                px[x, y] = (8, 12, 20, 255) if (x + y) % 6 else accent + (255,)
        save_texture(f"block/{name}/panel", panel)


def machines():
    for kind_id in KINDS:
        name, casing_ramp, accent, centre, summary, cond, behaviour = MACHINES[kind_id]
        machine_textures(kind_id, casing_ramp, accent)
        machine_models(kind_id)
        titanium = kind_id == "vacuum_arc_remelter"
        metal = "titanium" if titanium else "carbon_steel"
        for compressed in (False, True):
            mid = f"compressed_{kind_id}" if compressed else kind_id
            write_json(DATA / "loot_table" / "blocks" / f"{mid}.json", {
                "type": "minecraft:block",
                "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
                           "entries": [{"type": "minecraft:item", "name": m(mid)}],
                           "conditions": [{"condition": "minecraft:survives_explosion"}]}],
                "random_sequence": f"{MOD}:blocks/{mid}"})
            if compressed:
                recipe = {"type": "minecraft:crafting_shaped", "category": "misc",
                          "pattern": ["GMG", "SXS", "BSB"],
                          "key": {"S": {"item": m(f"{metal}_sheet_block")}, "X": {"item": m(kind_id)},
                                  "M": {"item": m("thermal_mechanism")}, "G": {"tag": f"{MOD}:gated/gears/{metal}"},
                                  "B": {"tag": f"{MOD}:gated/bolts/{metal}"}},
                          "result": {"count": 1, "id": m(mid)}}
            else:
                # The Cementation Furnace and the Quench & Temper Line come before the first Carbon Steel Ingot, so they
                # are Titanium machines like the Remelter; only the Rail Mill needs Carbon Steel.
                metal_base = "carbon_steel" if kind_id == "rail_mill" else "titanium"
                recipe = {"type": "minecraft:crafting_shaped", "category": "misc",
                          "pattern": ["BRB", "GMG", "BCB"],
                          "key": {"B": {"item": m(f"{metal_base}_sheet_block")}, "R": centre,
                                  "G": {"tag": f"{MOD}:gated/gears/{metal_base}"}, "M": {"item": m("thermal_mechanism")},
                                  "C": {"item": m("titanium_casing")}},
                          "result": {"count": 1, "id": m(mid)}}
            write_json(REC / "crafting" / "industry4" / f"{mid}.json", recipe)
            LANG[f"block.{MOD}.{mid}"] = ("Compressed " if compressed else "") + name
            LANG[f"block.{MOD}.{mid}.tooltip.summary"] = (
                f"A _{name}_ that works _twice as fast_, up to _16 runs_ per cycle, with 8x the stress"
                + (" and an 8x tank." if kind_id in TANKED else ".")
                if compressed else summary)
            LANG[f"block.{MOD}.{mid}.tooltip.condition1"] = cond
            LANG[f"block.{MOD}.{mid}.tooltip.behaviour1"] = behaviour if not compressed else f"Takes _8x_ the stress of a {name}."
    merge_tag(RES / "data" / "minecraft" / "tags" / "block" / "mineable" / "pickaxe.json",
              [m(f"{p}{k}") for k in KINDS for p in ("", "compressed_")])
    LANG[f"{MOD}.industry4.needs_heat"] = "Needs %s heat below"
    LANG[f"{MOD}.industry4.needs_vacuum"] = "Needs a running Vacuum Pump beside it"
    LANG[f"{MOD}.industry4.vacuum_on"] = "Vacuum: pump running"
    LANG[f"{MOD}.industry4.heat.none"] = "no"
    LANG[f"{MOD}.industry4.heat.heated"] = "Heated"
    LANG[f"{MOD}.industry4.heat.superheated"] = "Superheated"
    LANG[f"{MOD}.jei.industry4.time"] = "%s s"
    for rn, title in RECIPE_NAMES.values():
        LANG[f"{MOD}.recipe.{rn}"] = title


# ---------------------------------------------------------------- items

def items():
    from PIL import Image
    ingot = Image.open(TEXTURES / "item/steel_ingot.png").convert("RGBA")
    save_texture("item/degassed_steel_billet", recolour(ingot, ramp((44, 48, 56), (150, 158, 170), (236, 240, 246))))
    bar = recolour(Image.open(TEXTURES / "item/carbon_steel_ingot.png").convert("RGBA"),
                   ramp((24, 20, 22), (78, 70, 74), (150, 140, 136)))
    px = bar.load()
    # the blisters: a few raised light spots on the opaque pixels
    for x, y in ((5, 7), (8, 6), (10, 9), (6, 10), (9, 11)):
        if px[x, y][3]:
            px[x, y] = (186, 176, 170, 255)
    save_texture("item/blister_steel_bar", bar)
    for i in ("degassed_steel_billet", "blister_steel_bar"):
        write_json(ASSETS / "models" / "item" / f"{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{i}"}})
    LANG[f"item.{MOD}.degassed_steel_billet"] = "Degassed Steel Billet"
    LANG[f"item.{MOD}.blister_steel_bar"] = "Blister Steel Bar"
    LANG[f"fluid_type.{MOD}.molten_carbon_steel"] = "Molten Carbon Steel"


# ---------------------------------------------------------------- recipes

def proc(rtype, ingredients, results, time=None, heat=None):
    d = {"type": rtype}
    if heat:
        d["heat_requirement"] = heat
    if time:
        d["processing_time"] = time
    d["ingredients"] = ingredients
    d["results"] = results
    return d


def out(i, n=1):
    return {"id": i} if n == 1 else {"id": i, "count": n}


#: recipe dir -> {file name: (ingredients, results, time, heat)}
def machine_recipes():
    steel, billet, bar = f"{MOD}:gated/ingots/steel", m("degassed_steel_billet"), m("blister_steel_bar")
    return {
        "vacuum_arc_remelting": {
            "degassed_steel_billet": (tag(steel) + fluid(m("argon"), 25), [out(billet)], 100, None),
            "titanium_ingot": (item(m("titanium_sponge")) + fluid(m("argon"), 100), [out(m("titanium_ingot"))], 100, None),
        },
        "cementation": {
            "blister_steel_bar_coke": (item(billet) + tag(f"{MOD}:coke"), [out(bar)], 400, "superheated"),
            "blister_steel_bar_charcoal": (item(billet) + item("minecraft:charcoal", 2), [out(bar)], 600, "superheated"),
            "blister_steel_bar_carbon_black": (item(billet) + item(m("carbon_black")), [out(bar)], 300, "superheated"),
            "blister_steel_bar_petroleum_coke": (item(billet) + item(m("petroleum_coke")), [out(bar)], 400, "superheated"),
        },
        "quench_tempering": {
            "carbon_steel_ingot_water": (item(bar) + fluid("minecraft:water", 100), [out(m("carbon_steel_ingot"))], 200, "heated"),
            "carbon_steel_ingot_brine": (item(bar) + fluid(m("brine"), 100), [out(m("carbon_steel_ingot"))], 100, "heated"),
            "carbon_steel_ingot_base_oil": (item(bar) + fluid(m("base_oil"), 50), [out(m("carbon_steel_ingot"))], 120, "heated"),
            "carbon_steel_ingot_coolant": (item(bar) + fluid(m("coolant"), 50), [out(m("carbon_steel_ingot"))], 80, "heated"),
        },
        "rail_rolling": {
            # every rail rate stays under the Salvager's return (rail 1 iron nugget, the others 4 nuggets): 9 nuggets in
            "rail": (tag("c:ingots/iron") + item("minecraft:stick"), [out("minecraft:rail", 5)], 60, None),
            "powered_rail": (tag("c:ingots/gold") + item("minecraft:redstone") + item("minecraft:stick"),
                             [out("minecraft:powered_rail", 2)], 80, None),
            "detector_rail": (tag("c:ingots/iron") + item("minecraft:redstone") + item("minecraft:stone_pressure_plate"),
                              [out("minecraft:detector_rail", 2)], 80, None),
            "activator_rail": (tag("c:ingots/iron") + item("minecraft:redstone_torch") + item("minecraft:stick"),
                               [out("minecraft:activator_rail", 2)], 80, None),
            "create_track": (tag("c:nuggets/iron") + tag("create:sleepers"), [out("create:track")], 40, None),
            "create_track_carbon_steel": (tag(f"{MOD}:gated/nuggets/carbon_steel") + tag("create:sleepers", 2),
                                          [out("create:track", 4)], 60, None),
            "metal_girder": (tag("c:plates/iron") + item("create:andesite_alloy"), [out("create:metal_girder", 4)], 60, None),
            "steel_girder": (tag(f"{MOD}:gated/plates/steel", 2) + tag(steel, 2), [out(m("steel_girder"))], 100, None),
        },
    }


def recipes():
    for rdir, entries in machine_recipes().items():
        base = REC / rdir
        kind_rtype = f"{MOD}:{rdir}"
        keep = set()
        for fname, (ings, res, time, heat) in entries.items():
            path = base / f"{fname}.json"
            keep.add(path)
            write_json(path, proc(kind_rtype, ings, res, time, heat))
        for stale in base.glob("*.json"):
            if stale not in keep:
                stale.unlink()
    # Molten Carbon Steel: remelt (superheated, like Molten Titanium) and the four Slag Mold casts.
    molten = m("molten_carbon_steel")
    write_json(REC / "mixing/industry4/carbon_steel_remelt.json",
               proc("create:mixing", tag(f"{MOD}:gated/ingots/carbon_steel"), [{"id": molten, "amount": 90}], heat="superheated"))
    for shape, mold, amt, res in (("ingot", "ingot_mold", 90, "carbon_steel_ingot"), ("nugget", "nugget_mold", 10, "carbon_steel_nugget"),
                                  ("sheet", "sheet_mold", 90, "carbon_steel_sheet"), ("block", "block_mold", 810, "carbon_steel_sheet_block")):
        write_json(REC / f"compacting/industry4/carbon_steel_cast_{shape}.json",
                   proc("create:compacting", item(m(mold)) + fluid(molten, amt), [out(m(res)), out(m(mold))]))


# ---------------------------------------------------------------- advancements

def advancements():
    def adv(name, icon, title, desc, items_, parent="root", frame="task", background=None):
        display = {"icon": {"id": m(icon)},
                   "title": {"translate": f"advancements.{MOD}.industry4.{name}.title"},
                   "description": {"translate": f"advancements.{MOD}.industry4.{name}.description"},
                   "frame": frame, "show_toast": True, "announce_to_chat": name != "root", "hidden": False}
        if background:
            display["background"] = background
        d = {"display": display,
             "criteria": {"has_item": {"trigger": "minecraft:inventory_changed",
                                       "conditions": {"items": [{"items": [m(i) for i in items_]}]}}}}
        if parent:
            d["parent"] = f"{MOD}:industry4/{parent}"
        write_json(DATA / "advancement" / "industry4" / f"{name}.json", d)
        LANG[f"advancements.{MOD}.industry4.{name}.title"] = title
        LANG[f"advancements.{MOD}.industry4.{name}.description"] = desc

    adv("root", "vacuum_arc_remelter", "Industry IV", "Build a Vacuum Arc Remelter: the Titanium gate to Carbon Steel.",
        ["vacuum_arc_remelter", "compressed_vacuum_arc_remelter"], parent=None, background="minecraft:textures/block/blue_terracotta.png")
    adv("degassed", "degassed_steel_billet", "Out Gassed", "Remelt a Steel Ingot under vacuum into a Degassed Steel Billet.",
        ["degassed_steel_billet"])
    adv("blister", "blister_steel_bar", "Blistering", "Bake a billet in carbon in the Cementation Furnace.",
        ["blister_steel_bar"], parent="degassed")
    adv("carbon_steel", "carbon_steel_ingot", "Carbon Copy", "Quench and temper a Blister Steel Bar into Carbon Steel.",
        ["carbon_steel_ingot"], parent="blister", frame="goal")
    adv("rail_mill", "rail_mill", "Rolling Stock", "Build a Rail Mill to roll rails, track and girders in bulk.",
        ["rail_mill", "compressed_rail_mill"], parent="carbon_steel")
    adv("compressed", "compressed_cementation_furnace", "Pressure Treated", "Build any Compressed Industry IV machine.",
        [f"compressed_{k}" for k in KINDS], parent="carbon_steel", frame="goal")


# ---------------------------------------------------------------- JEI info

def info():
    LANG[f"{MOD}.info.industry4.vacuum_arc_remelter"] = (
        "The Vacuum Arc Remelter remelts a Steel Ingot with 25 mB of Argon into a Degassed Steel Billet in 5 seconds at 16 RPM, "
        "and refines a Titanium Sponge with 100 mB of Argon into a Titanium Ingot. It only runs while a Vacuum Pump turning "
        "at 32 RPM or more sits right beside it; without one nothing is used.")
    LANG[f"{MOD}.info.industry4.cementation_furnace"] = (
        "The Cementation Furnace needs Superheated heat below (a Blaze Burner on Blaze Cake, or better). It bakes up to 4 "
        "Degassed Steel Billets per cycle into Blister Steel Bars, each with 1 Coke (20 s), 2 Charcoal (30 s), 1 Carbon Black "
        "(15 s) or 1 Petroleum Coke (20 s), times at 16 RPM.")
    LANG[f"{MOD}.info.industry4.quench_temper_line"] = (
        "The Quench & Temper Line needs Heated heat below. It hardens a Blister Steel Bar into a Carbon Steel Ingot with "
        "100 mB of Water (10 s), 100 mB of Brine (5 s), 50 mB of Base Oil (6 s) or 50 mB of Coolant (4 s), times at 16 RPM.")
    LANG[f"{MOD}.info.industry4.rail_mill"] = (
        "The Rail Mill rolls 1 Iron Ingot and a Stick into 5 Rails, Gold into 2 Powered Rails, Iron into 2 Detector or 2 "
        "Activator Rails, an Iron Nugget and a Sleeper into 1 Train Track, a Carbon Steel Nugget and 2 Sleepers into 4, an "
        "Iron Sheet and Andesite Alloy into 4 Metal Girders, and 2 Steel Sheets and 2 Steel Ingots into a Steel Girder. Set the "
        "filter to pick the product.")
    LANG[f"{MOD}.info.industry4.carbon_steel_chain"] = (
        "Carbon Steel sits between Titanium and Blazesteel; every Blazesteel Blend takes 4 Carbon Steel Ingots. One Steel Ingot "
        "makes one Carbon Steel Ingot: a Vacuum Arc Remelter degasses it into a billet, a Cementation Furnace carburizes the "
        "billet into a Blister Steel Bar, and a Quench & Temper Line hardens the bar into the ingot. Nothing turns it back. "
        "Carbon Steel melts (superheated) into Molten Carbon Steel and casts in the Slag Molds.")


def write_lang():
    subprocess.run([sys.executable, str(ROOT / "tools" / "lang_add.py"), "-f", "-"],
                   input=json.dumps(LANG), text=True, check=True, cwd=ROOT, stdout=subprocess.DEVNULL)


def main():
    machines()
    items()
    recipes()
    advancements()
    info()
    write_lang()
    print(f"Generated Industry IV: {len(KINDS) * 2} machines, {sum(len(v) for v in machine_recipes().values())} machine recipes, "
          f"{len(LANG)} lang keys.")


if __name__ == "__main__":
    main()
