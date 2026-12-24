"""Shared helpers for NEW generators. This docstring is the manual: import from here instead of copying an older script.

    import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import genlib as g

Names: a bare id is ours ("flour"), "ns:id" is kept ("minecraft:sugar"), "#ns:tag" is an item tag.

Paths    g.ROOT, g.ASSETS, g.DATA (our data), g.RES_DATA (all namespaces), g.RECIPES, g.JAVA (our source package), g.MOD
JSON     g.write_json(path, obj)
Recipes  g.ref(id), g.ing(spec), g.out(id, count=1, chance=None), g.fluid(id_or_#tag, mb), g.fluid_out(id, mb)
         g.processing(kind, path, ingredients, results, time=None, heat=None) -> recipe/<path>.json. kind: ours ("baking") or
           "create:mixing". ingredients/results: specs, or dicts from fluid()/out(); a result may be (id, count).
         g.shaped(path, pattern, key, result, count=1, category="misc"), g.shapeless(path, ingredients, result, count=1)
         g.stonecutting(path, source, result, count=1)
Blocks   g.loot(block, kind="self"|"slab"), g.cube_blockstate(block), g.facing_blockstate(block) (model
           block/<id>/block, turned by horizontal `facing`), g.block_item(block, model=None), g.flat_item(id, texture=None)
Tags     g.tag(path, ids) appends to tags, path like "minecraft:block/mineable/pickaxe" or "item/foods" (ours);
         g.own_tag(path, ids) replaces a tag file this generator owns
Lang     g.lang({key: text}) once per run, g.tooltip(key, summary, (condition, behaviour), ...) -> dict for it
Advance  g.advancement("oil_expansion/tyred_out", icon, parent, title, description, items=None, every=False, frame="task")
           -> dict for g.lang(). Done on holding any of `items` (every=True: all of them; default: the icon)
Art      g.box, g.write_model, g.child_model, g.create_texture, g.minecraft_texture, g.recolour, g.save_texture, g.save_png
           (all from tools/workshop/workshop_common.py)
"""

import contextlib
import io
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "workshop")]
import lang_add  # noqa: E402
import tag_add  # noqa: E402
from workshop_common import (ASSETS, MOD, ROOT, box, child_model, create_texture, minecraft_texture, recolour,  # noqa: E402,F401
                             save_png, save_texture, write_model)

RES_DATA = ROOT / "src/main/resources/data"
DATA = RES_DATA / MOD
RECIPES = DATA / "recipe"
JAVA = ROOT / "src/main/java/com/more_recipes/even_more_recipes"


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


# ---- Recipes --------------------------------------------------------------------------------------------------------

def ref(name):
    return name if ":" in name else "%s:%s" % (MOD, name)


def ing(spec):
    if isinstance(spec, dict):
        return spec
    return {"tag": spec[1:]} if spec.startswith("#") else {"item": ref(spec)}


def out(name, count=1, chance=None):
    result = {"id": ref(name)}
    if count != 1:
        result["count"] = count
    if chance is not None:
        result["chance"] = chance
    return result


def fluid(name, mb):
    if name.startswith("#"):
        return {"type": "neoforge:tag", "tag": name[1:], "amount": mb}
    return {"type": "neoforge:single", "fluid": ref(name), "amount": mb}


def fluid_out(name, mb):
    return {"id": ref(name), "amount": mb}


def processing(kind, path, ingredients, results, time=None, heat=None):
    recipe = {"type": ref(kind)}
    if heat:
        recipe["heat_requirement"] = heat
    if time:
        recipe["processing_time"] = time
    recipe["ingredients"] = [ing(i) for i in ingredients]
    recipe["results"] = [r if isinstance(r, dict) else out(*r) if isinstance(r, tuple) else out(r) for r in results]
    write_json(RECIPES / (path + ".json"), recipe)


def shaped(path, pattern, key, result, count=1, category="misc"):
    write_json(RECIPES / (path + ".json"), {
        "type": "minecraft:crafting_shaped", "category": category, "pattern": pattern,
        "key": {k: ing(v) for k, v in key.items()}, "result": {"count": count, "id": ref(result)}})


def shapeless(path, ingredients, result, count=1, category="misc"):
    write_json(RECIPES / (path + ".json"), {
        "type": "minecraft:crafting_shapeless", "category": category,
        "ingredients": [ing(i) for i in ingredients], "result": {"count": count, "id": ref(result)}})


def stonecutting(path, source, result, count=1):
    write_json(RECIPES / (path + ".json"), {
        "type": "minecraft:stonecutting", "ingredient": ing(source), "result": {"count": count, "id": ref(result)}})


# ---- Blocks and items -----------------------------------------------------------------------------------------------

def loot(block, kind="self"):
    entry = {"type": "minecraft:item", "name": ref(block)}
    if kind == "slab":
        entry["functions"] = [
            {"function": "minecraft:set_count", "count": 2.0, "add": False, "conditions": [{
                "condition": "minecraft:block_state_property", "block": ref(block), "properties": {"type": "double"}}]},
            {"function": "minecraft:explosion_decay"}]
    write_json(DATA / ("loot_table/blocks/%s.json" % block), {
        "type": "minecraft:block",
        "pools": [{"rolls": 1.0, "bonus_rolls": 0.0, "entries": [entry],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": "%s:blocks/%s" % (MOD, block)})


def cube_blockstate(block):
    write_json(ASSETS / ("blockstates/%s.json" % block), {"variants": {"": {"model": "%s:block/%s/block" % (MOD, block)}}})


def facing_blockstate(block):
    model = "%s:block/%s/block" % (MOD, block)
    write_json(ASSETS / ("blockstates/%s.json" % block), {"variants": {
        "facing=%s" % side: {"model": model, "y": y} if y else {"model": model}
        for side, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})


def block_item(block, model=None):
    write_json(ASSETS / ("models/item/%s.json" % block), {"parent": model or "%s:block/%s/block" % (MOD, block)})


def flat_item(name, texture=None):
    write_json(ASSETS / ("models/item/%s.json" % name), {
        "parent": "minecraft:item/generated", "textures": {"layer0": texture or "%s:item/%s" % (MOD, name)}})


# ---- Tags and lang --------------------------------------------------------------------------------------------------

def _tag_path(path):
    namespace, _, rest = path.rpartition(":")
    return RES_DATA / (namespace or MOD) / "tags" / (rest + ".json")


def tag(path, ids):
    target = _tag_path(path)
    if not target.exists():
        write_json(target, {"values": []})
    with contextlib.redirect_stdout(io.StringIO()):
        tag_add.main([str(target), *map(ref, ids)])


def own_tag(path, ids):
    write_json(_tag_path(path), {"values": [ref(i) for i in ids]})


def tooltip(key, summary, *pairs):
    """tooltip("block.createevenmorerecipes.x", "What it is.", ("When powered", "Does this."))"""
    entries = {key + ".tooltip.summary": summary}
    for n, (condition, behaviour) in enumerate(pairs, 1):
        entries["%s.tooltip.condition%d" % (key, n)] = condition
        entries["%s.tooltip.behaviour%d" % (key, n)] = behaviour
    return entries


def advancement(path, icon, parent, title, description, items=None, every=False, frame="task"):
    """Writes advancement/<path>.json (own the item(s): any of them, or all with every=True) and returns its two lang entries.
    items: item ids or "#tags", default the icon. Custom triggers, placed blocks and item components: write the JSON yourself."""
    key = "advancements.%s.%s." % (MOD, path.replace("/", "."))
    names = [ref(i) for i in ([icon] if items is None else items)]
    if not names:
        raise ValueError("%s: an advancement needs at least one item" % path)
    if frame not in ("task", "goal", "challenge"):
        raise ValueError("%s: unknown frame %r" % (path, frame))
    criteria = ["done"] if len(names) == 1 else [n.lstrip("#").split(":")[-1].replace("/", "_") for n in names]
    if len(set(criteria)) != len(criteria):
        raise ValueError("%s: two items share a criterion name" % path)
    write_json(DATA / ("advancement/%s.json" % path), {
        "display": {"icon": {"id": ref(icon)}, "title": {"translate": key + "title"},
                    "description": {"translate": key + "description"}, "frame": frame, "show_toast": True,
                    "announce_to_chat": True, "hidden": False},
        "parent": ref(parent),
        "criteria": {c: {"trigger": "minecraft:inventory_changed",
                         "conditions": {"items": [{"items": n if n.startswith("#") else [n]}]}}
                     for c, n in zip(criteria, names)},
        "requirements": [[c] for c in criteria] if every else [criteria]})
    return {key + "title": title, key + "description": description}


def lang(entries, remove=()):
    args = ["%s=%s" % pair for pair in entries.items()]
    if remove:
        args += ["--rm", *remove]
    if args:
        lang_add.main(args)
