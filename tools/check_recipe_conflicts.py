#!/usr/bin/env python3
"""Finds recipes that fight over the same single input: one item put into one machine that has two different recipes.

Usage (repo root, standard library only):  python3 tools/check_recipe_conflicts.py [--only s] [--changed] [--no-warn]

Why: a machine (Millstone, Crushing Wheel, Fan, furnace, crafting grid, ...) takes the FIRST recipe that matches what is inside it, and
which one is first depends on the recipe id and on other mods, so the player cannot choose. Two recipes with the same type, the same
single input and different results are a bug: one of them is silently unreachable or comes out at random. (The case that started this
check: our Wood Ash recipe and Create's own `create:milling/charcoal` (Black Dye) both milled Charcoal.)

What is compared: every recipe of ours (data/createevenmorerecipes/recipe/) AND every recipe of Create (read from its jar in the Gradle
cache; Create's recipes can only be a "first" side, they are never reported against each other). A recipe counts when it has exactly one
item input (`ingredients` with one item / tag entry, or `ingredient`), no fluid input and no `neoforge:conditions`. Two recipes meet
when they have the same `type`, the same extra requirements (heat_requirement, machine, ... : every field except results, times,
experience, category, group) and an overlapping input. Tags are expanded to their items (our tags and Create's; a tag it cannot expand
only meets the same tag), so a recipe on `minecraft:charcoal` also meets one on a tag that holds Charcoal.

Types that are one-to-many on purpose (stonecutting, smithing, crafting_special_*, sequenced_assembly) and shaped crafting are skipped.
Machines with a FILTER slot (FILTER_TYPES below: Create's Saw, the Trip Hammer, Lathe, Glassworks, Extruder, Stamping Press, Hobber, Die
Caster, Sand Caster, Loom, Butcher's Block and the Bits & Bobs machines) pick the recipe by its FIRST result, so there several recipes per input are by
design; they only clash when two recipes make the same first result (the filter cannot tell them apart). A new machine with a
`FilteringBehaviour.forRecipes()` slot goes into FILTER_TYPES.

Errors:
  recipe-conflict       two recipes, same type and same single input, different results
  recipe-conflict-jar   Create's jar was not found, so only our own recipes were compared
Warnings:
  recipe-conflict-dup   two recipes, same type and input, the SAME results (one is redundant; only the time / experience differs)

A deliberate overlap goes in tools/check_allow.json under "recipe-conflict": ["<type>|<input>", ...] (globs; the key is the type, `|`, then
the item or `#tag`). Prefer moving one recipe to another machine, as Wood Ash did (Millstone -> Crushing Wheel).

Not seen: recipes with several item inputs or a fluid input (only a single plain item / tag input is compared); recipes of vanilla and of
mods other than Create (only Create's jar is read); a tag neither our files nor Create's jar define (it only meets the identical tag);
recipes with `neoforge:conditions` (skipped); a filter-slot machine missing from FILTER_TYPES (hand-maintained: it shows as a false error,
so add the type there; a stale entry is harmless); machines that choose a recipe some other way than a filter slot or the first match.
"""

import json
import sys
import zipfile
from pathlib import Path

from _check_common import DATA, cli

NAME = "check_recipe_conflicts"
PREFIXES = ("recipe-conflict",)

SKIP_TYPES = {"minecraft:stonecutting", "minecraft:smithing_transform", "minecraft:smithing_trim", "minecraft:crafting_shaped",
              "create:sequenced_assembly", "create:item_application", "create:deploying"}
SKIP_TYPE_PREFIXES = ("minecraft:crafting_special_", "minecraft:crafting_decorated_pot")
# Fields that do not say WHEN a recipe applies (what it makes and how long it takes), so they are left out of the machine key.
NOT_REQUIREMENTS = {"result", "results", "processing_time", "processingTime", "experience", "category", "group", "cookingtime",
                    "cooking_time", "show_notification", "neoforge:conditions", "ingredient", "ingredients", "key", "pattern"}
# Recipe types whose machine has a filter slot that selects the recipe by its first result (so one input may have many recipes).
FILTER_TYPES = {
    "create:cutting",  # Mechanical Saw (SawBlockEntity.getRecipes: outputMatchesFilter)
    "createevenmorerecipes:hammering",  # Trip Hammer
    "createevenmorerecipes:turning",  # Lathe
    "createevenmorerecipes:glassblowing",  # Glassworks
    "createevenmorerecipes:extruding", "createevenmorerecipes:stamping", "createevenmorerecipes:hobbing",
    "createevenmorerecipes:die_casting", "createevenmorerecipes:sand_casting",  # Fabrication
    "createevenmorerecipes:weaving",  # Loom
    "createevenmorerecipes:butchering",  # Butcher's Block (StationBlockEntity filter slot on top, only this station)
    # Bits & Bobs (BitsMachineBlockEntity)
    "createevenmorerecipes:wire_forming", "createevenmorerecipes:thread_rolling", "createevenmorerecipes:ring_rolling",
    "createevenmorerecipes:punching", "createevenmorerecipes:gear_shaping", "createevenmorerecipes:cold_heading",
    "createevenmorerecipes:bearing_assembly", "createevenmorerecipes:micro_moulding",
}
GRADLE = Path.home() / ".gradle" / "caches" / "modules-2" / "files-2.1" / "com.simibubi.create"
MAX_TAG_ITEMS = 5000


def find_create_jar():
    jars = sorted((p for p in GRADLE.glob("create-1.21.1/*/*/create-1.21.1-*.jar") if "sources" not in p.name),
                  key=lambda p: p.stat().st_mtime, reverse=True)
    return jars[0] if jars else None


def load_create(jar):
    """(recipes [(label, data)], tags {tag id: json}) of Create's jar."""
    recipes, tags = [], {}
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if not name.endswith(".json"):
                continue
            if name.startswith("data/create/recipe/"):
                try:
                    recipes.append(("create:" + name[len("data/create/recipe/"):-5], json.loads(z.read(name))))
                except ValueError:
                    pass
            elif name.startswith("data/create/tags/item/"):
                try:
                    tags["create:" + name[len("data/create/tags/item/"):-5]] = json.loads(z.read(name))
                except ValueError:
                    pass
    return recipes, tags


def own_tags():
    """{tag id: json} of every item tag in our data (namespaces createevenmorerecipes, c, minecraft, create, ...)."""
    out = {}
    data_root = DATA.parent
    for ns in data_root.iterdir():
        base = ns / "tags" / "item"
        if not base.is_dir():
            continue
        for p in base.rglob("*.json"):
            try:
                out["%s:%s" % (ns.name, p.relative_to(base).with_suffix("").as_posix())] = json.loads(p.read_text())
            except ValueError:
                pass
    return out


class TagIndex:
    """Expands a tag id to the item ids it holds, merging our files with Create's (a tag can be spread over both)."""

    def __init__(self, *sources):
        self.merged = {}
        for src in sources:
            for tid, data in src.items():
                self.merged.setdefault(tid, []).extend(data.get("values", []) if isinstance(data, dict) else [])
        self.cache = {}

    def items(self, tid, seen=()):
        if tid in self.cache:
            return self.cache[tid]
        if tid not in self.merged or tid in seen:
            return None  # unknown: the caller keeps the tag itself as the input
        out = set()
        for v in self.merged[tid]:
            v = v.get("id") if isinstance(v, dict) else v
            if not isinstance(v, str):
                continue
            if v.startswith("#"):
                sub = self.items(v[1:], seen + (tid,))
                if sub is None:
                    out.add(v)  # a tag we cannot expand stays as a token
                else:
                    out |= sub
            else:
                out.add(v)
        self.cache[tid] = out
        return out


def single_input(recipe):
    """The one item input of a recipe as ('item', id) / ('tag', id), or None if it has none, several, or a fluid."""
    ing = recipe.get("ingredient")
    if ing is None:
        lst = recipe.get("ingredients")
        if not isinstance(lst, list) or len(lst) != 1:
            return None
        ing = lst[0]
    if isinstance(ing, list):
        if len(ing) != 1:
            return None
        ing = ing[0]
    if not isinstance(ing, dict) or "fluid" in ing or "fluid_tag" in ing or "type" in ing:
        return None  # fluids and custom ingredient types (neoforge:single fluid, compound, ...) are not plain items
    if isinstance(ing.get("item"), str):
        return ("item", ing["item"])
    if isinstance(ing.get("tag"), str):
        return ("tag", ing["tag"])
    return None


def result_key(recipe):
    """Canonical (sorted) text of what a recipe makes: ids and amounts, not the chance."""
    res = recipe.get("results", recipe.get("result"))
    if res is None:
        return ""
    if not isinstance(res, list):
        res = [res]
    out = []
    for r in res:
        if isinstance(r, dict):
            out.append("%s x%s" % (r.get("id") or r.get("item") or r.get("fluid") or "?", r.get("count", r.get("amount", 1))))
        else:
            out.append(str(r))
    return " + ".join(sorted(out))


def first_result(recipe):
    res = recipe.get("results", recipe.get("result"))
    if isinstance(res, list):
        res = res[0] if res else None
    return (res.get("id") or res.get("item") or res.get("fluid")) if isinstance(res, dict) else res


def machine_key(recipe):
    """The type plus every field that limits when the recipe applies (heat, machine, ...); for a filter machine also the first result."""
    extras = {k: v for k, v in recipe.items() if k not in NOT_REQUIREMENTS}
    if recipe.get("type") in FILTER_TYPES:
        extras["_first_result"] = first_result(recipe)
    return json.dumps(extras, sort_keys=True)


def collect(recipes, tags, label_is_own):
    """[(rkey, input token, label, results, recipe)] for every recipe with a single plain item input."""
    out = []
    for label, data in recipes:
        if not isinstance(data, dict) or "neoforge:conditions" in data:
            continue
        rtype = data.get("type", "")
        if rtype in SKIP_TYPES or rtype.startswith(SKIP_TYPE_PREFIXES):
            continue
        inp = single_input(data)
        if inp is None:
            continue
        kind, ident = inp
        tokens = {ident}
        if kind == "tag":
            expanded = tags.items(ident)
            tokens = expanded if expanded else {"#" + ident}
            if len(tokens) > MAX_TAG_ITEMS:
                continue
        rkey = machine_key(data)
        for tok in tokens:
            out.append((rkey, tok, label, result_key(data), label_is_own, ident if kind == "tag" else None))
    return out


def run(ctx):
    own = [(p, d) for p, d in ctx.recipes()]
    jar = find_create_jar()
    create, create_tags = ([], {})
    if jar is not None:
        create, create_tags = load_create(jar)
    else:
        ctx.error("recipe-conflict-jar", "Create's jar not found under %s: only our own recipes were compared (run ./gradlew build once)" % GRADLE)
    tags = TagIndex(own_tags(), create_tags)

    rows = collect(own, tags, True) + collect(create, tags, False)
    groups = {}
    for rkey, tok, label, results, is_own, via in rows:
        groups.setdefault((rkey, tok), []).append((label, results, is_own, via))

    seen = set()
    for (rkey, tok), members in groups.items():
        if len(members) < 2 or not any(m[2] for m in members):
            continue  # a clash needs at least one of our recipes; Create against Create is Create's business
        by_label = {}
        for label, results, is_own, via in members:
            by_label[label] = (results, is_own, via)
        if len(by_label) < 2:
            continue
        rtype = json.loads(rkey).get("type", "?")
        key = "%s|%s" % (rtype, tok)
        names = sorted(by_label)
        sig = (key, tuple(names))
        if sig in seen:
            continue
        seen.add(sig)
        distinct = {v[0] for v in by_label.values()}
        own_file = next(l for l in names if by_label[l][1])
        extras = {k: v for k, v in json.loads(rkey).items() if k not in ("type", "_first_result")}
        what = "%s%s" % (tok, "  (%s)" % ", ".join("%s=%s" % kv for kv in extras.items()) if extras else "")
        detail = "; ".join("%s -> %s" % (n if not by_label[n][1] else n.rsplit("/recipe/", 1)[-1], by_label[n][0] or "(nothing)") for n in names)
        file = own_file if own_file.startswith("src/") else None
        if len(distinct) > 1:
            ctx.error("recipe-conflict", "%s: input %s has %d recipes with different results: %s" % (rtype, what, len(by_label), detail),
                      file=file, key=key)
        else:
            ctx.warn("recipe-conflict-dup", "%s: input %s has %d recipes with the same result (%s); one is redundant: %s" %
                     (rtype, what, len(by_label), next(iter(distinct)) or "(nothing)", ", ".join(names)), file=file, key=key)


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
