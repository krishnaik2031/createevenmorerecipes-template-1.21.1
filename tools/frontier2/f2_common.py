"""Helpers shared by the Frontier + Workshop expansion generators (`tools/frontier2/gen_f2_*.py`): the Culinary helpers (JSON writing,
tag appending, the lang block) plus recipe and advancement builders."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "culinary"))
from culinary_common import ASSETS, DATA, LANG, MOD, MODID_DATA, append_tag, asset, item_tag, mod, write_json, write_lang  # noqa: E402,F401

RECIPES = MODID_DATA / "recipe"


def item(i):
    """Ingredient JSON for an item id ('x:y'), a tag ('#x:y') or a bare mod id."""
    if i.startswith("#"):
        return {"tag": i[1:]}
    return {"item": i if ":" in i else mod(i)}


def fluid(i, amount):
    return {"type": "neoforge:single", "fluid": i if ":" in i else mod(i), "amount": amount}


def result(i, count=1):
    r = {"id": i if ":" in i else mod(i)}
    if count != 1:
        r["count"] = count
    return r


def fresult(i, amount):
    return {"id": i if ":" in i else mod(i), "amount": amount}


def recipe(path, data):
    write_json(RECIPES / (path + ".json"), data)


def processing(rtype, path, ingredients, results, time=None, heat=None):
    """A Create-style processing recipe; `ingredients` already in JSON form (a count is a repeated entry)."""
    data = {"type": rtype, "ingredients": ingredients, "results": results}
    if heat:
        data["heat_requirement"] = heat
    if time:
        data["processing_time"] = time
    recipe(path, data)
