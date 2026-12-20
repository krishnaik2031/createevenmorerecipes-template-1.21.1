#!/usr/bin/env python3
"""Culinary update: the advancement tree `culinary/` (data/createevenmorerecipes/advancement/culinary/*.json) and its lang keys
(`advancements.createevenmorerecipes.culinary.<id>.title` / `.description`, written through culinary_common.write_lang).

Each advancement is a `place` (placed_block), an `own` (inventory_changed holding one of the items) or an `effect`
(effects_changed with Well Fed at a minimum amplifier). Ids never change, only parents. Later chats append their rows to TREE.
A run leaves git status clean.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from culinary_common import MOD, MODID_DATA, write_lang  # noqa: E402
from culinary_table import CROPS, PERENNIALS, seed_ids  # noqa: E402

OUT = MODID_DATA / "advancement/culinary"
PRODUCE = [c[2] for c in CROPS if c[3] > 0 or c[1] == c[2] and c[0] in ("rice", "onion", "garlic")]

# id, parent (or None), kind, items (str or list), frame, title, description
TREE = [
    ("root", None, "own", seed_ids(), "task", "Seeds of Flavour",
     "Find a new seed: tall grass drops them rarely and farmers sell them"),
    ("first_harvest", "root", "own", PRODUCE, "task", "Fresh Produce", "Harvest a new crop: tomatoes, corn, rice, onions and more"),
    ("tea_bush", "root", "place", "tea_bush", "task", "Tea Time", "Plant Tea Cuttings and grow a Tea Bush"),
    ("tea_leaves", "tea_bush", "own", "tea_leaves", "goal", "A Fresh Flush", "Pick Tea Leaves from a ripe Tea Bush: it bears again and again"),
    ("grape_trellis", "root", "place", "grape_trellis", "task", "Grape Expectations", "Plant Grape Cuttings and grow a Grape Trellis"),
    ("spice_rack", "first_harvest", "place", "spice_rack", "task", "Spice of Life", "Place a Spice Rack for the kitchen"),
    ("curry_powder", "spice_rack", "own", "curry_powder", "goal", "Hot Stuff",
     "Mix Chili Powder, Garlic Powder, Pepper, Cinnamon and a Dandelion into Curry Powder"),
    ("proofing_cabinet", "first_harvest", "place", "proofing_cabinet", "task", "Let It Rise",
     "Place a Proofing Cabinet and proof some Dough"),
    ("brick_oven", "proofing_cabinet", "place", "brick_oven", "task", "Hot Out of the Oven",
     "Place a Brick Oven and heat it with a Blaze Burner"),
    ("pizza_night", "brick_oven", "own", ["pizza_margherita", "meat_pizza", "veggie_pizza"], "goal", "Pizza Night",
     "Bake a pizza from a Pizza Base, cheese and toppings"),
    ("deep_fryer", "brick_oven", "place", "deep_fryer", "task", "Deep Fried", "Place a Deep Fryer and fill it with Plant Oil"),
    ("noodle_press", "proofing_cabinet", "place", "noodle_press", "task", "Noodle Around", "Place a Noodle Press"),
    ("plating_station", "noodle_press", "place", "plating_station", "task", "Fine Dining",
     "Place a Plating Station and smelt a Dinner Plate for it"),
    ("chefs_special", "plating_station", "own",
     ["spaghetti_bolognese", "ramen_bowl", "fish_and_chips", "burger", "fried_rice", "sushi_platter", "chicken_salad",
      "garden_salad", "chicken_curry", "roast_dinner", "full_breakfast", "dumpling_platter"], "goal", "Chef's Special",
     "Plate a full meal at the Plating Station"),
    ("confectionery_kettle", "brick_oven", "place", "confectionery_kettle", "task", "Sweet Tooth",
     "Place a Confectionery Kettle and heat it with a Blaze Burner"),
    ("chocolate_bar", "confectionery_kettle", "own", ["chocolate_bar", "white_chocolate_bar"], "goal", "Cocoa Cooked",
     "Cook a Chocolate Bar from cocoa beans and sugar"),
    ("ice_cream_churn", "confectionery_kettle", "place", "ice_cream_churn", "task", "Cold Comfort",
     "Place an Ice Cream Churn and put a Cold Plate beside it"),
    ("ice_cream", "ice_cream_churn", "own",
     ["vanilla_ice_cream", "chocolate_ice_cream", "berry_ice_cream", "caramel_ice_cream", "honey_ice_cream"], "goal", "Brain Freeze",
     "Churn a scoop of ice cream"),
    ("cheese_cave", "proofing_cabinet", "place", "cheese_cave", "task", "Aged to Perfection", "Place a Cheese Cave"),
    ("aged_cheese", "cheese_cave", "own", ["aged_cheddar", "gouda", "blue_cheese", "garlic_herb_cheese", "pepper_jack"], "goal",
     "Say Cheese", "Age a cheese in the Cheese Cave"),
    ("pickling_crock", "first_harvest", "place", "pickling_crock", "task", "In a Pickle", "Place a Pickling Crock and fill it with Water"),
    ("canning_line", "pickling_crock", "place", "canning_line", "task", "Tin Can Alley", "Place a Canning Line"),
    ("canned_goods", "canning_line", "own",
     ["canned_tomatoes", "canned_corn", "canned_fish", "canned_tomato_soup", "canned_chili", "canned_fruit"], "goal",
     "Pantry Stocked", "Seal food in an Empty Can"),
    ("well_fed", "first_harvest", "effect", 0, "task", "Variety Is the Spice", "Eat three different foods for the Well Fed bonus"),
    ("well_fed_max", "well_fed", "effect", 3, "challenge", "Gourmand", "Reach Well Fed IV: eat many different foods, with a Feast among them"),
]


def jid(i):
    return i if ":" in i else "%s:%s" % (MOD, i)


def criteria(kind, items):
    if kind == "effect":
        return {"well_fed": {"trigger": "minecraft:effects_changed", "conditions": {"effects": {
            jid("well_fed"): {"amplifier": {"min": items}}}}}}
    items = items if isinstance(items, list) else [items]
    out = {}
    for item in items:
        if kind == "place":
            out[item] = {"trigger": "minecraft:placed_block", "conditions": {"location": [
                {"condition": "minecraft:block_state_property", "block": jid(item)}]}}
        else:
            out[item] = {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": jid(item)}]}}
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lang = {}
    for adv_id, parent, kind, items, frame, title, desc in TREE:
        crit = criteria(kind, items)
        icon = {"effect": "tomato"}.get(kind) or (items if isinstance(items, list) else [items])[0]
        data = {
            "display": {
                "icon": {"id": jid(icon)},
                "title": {"translate": "advancements.%s.culinary.%s.title" % (MOD, adv_id)},
                "description": {"translate": "advancements.%s.culinary.%s.description" % (MOD, adv_id)},
                "frame": frame, "show_toast": True, "announce_to_chat": True, "hidden": False,
            },
            "criteria": crit,
            "requirements": [list(crit)],
        }
        if parent:
            data["parent"] = "%s:culinary/%s" % (MOD, parent)
        else:
            data["display"]["background"] = "minecraft:textures/block/hay_block_side.png"
        (OUT / ("%s.json" % adv_id)).write_text(json.dumps(data, indent=2) + "\n")
        lang["advancements.%s.culinary.%s.title" % (MOD, adv_id)] = title
        lang["advancements.%s.culinary.%s.description" % (MOD, adv_id)] = desc
    write_lang(lang)


if __name__ == "__main__":
    main()
