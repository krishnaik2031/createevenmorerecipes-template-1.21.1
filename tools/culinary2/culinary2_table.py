"""Culinary II table (standard library only): the single source of the Culinary II generators (`gen_culinary2_*.py`) and of
`tools/check_food2.py`. `culinary_table.py` imports the food / ingredient / spice rows from here (one hook line) so the shared tags
(`culinary_foods`, `culinary_ingredients`, `culinary_seeds`, `culinary_spices`) stay written whole by their own generators.
The Java mirrors are `culinary2/farm/FarmCrops.java`, `FarmBushes.java`, `FarmSpices.java`, `FarmFoods.java` and the generated
`FarmPieces.java`; `check_food2.py` compares them. Later Culinary II chats append their own tables here.
Never import `culinary_table` from this file (it imports this one).
"""

# ---- Chat 1: Farm -------------------------------------------------------------------------------------------------------

# Ten crops (the same 12 fields as `culinary_table.CROPS`): id, seed id (== produce id when the produce is planted), produce id,
# nutrition (0: not edible), saturation, slowdown, ripe height (px), art kind, stem colour, leaf colours, ripe colour, unripe colour.
# Registered through `CulinaryCrops.crop(...)`, so grass seed drops, the creative tab and Create's harvesters treat them like chat 1's.
CROPS2 = [
    ("soybean", "soybeans", "soybeans", 0, 0.0, 1, 12, "vine", (84, 120, 56), [(58, 112, 48), (76, 138, 58), (104, 164, 76)],
     (196, 190, 110), (140, 168, 80)),
    ("ginger", "ginger", "ginger", 0, 0.0, 2, 12, "tall", (92, 136, 58), [(62, 118, 46), (84, 148, 60), (118, 178, 80)],
     (214, 176, 108), (170, 176, 96)),
    ("sesame", "sesame_seeds", "sesame_seeds", 0, 0.0, 1, 16, "tall", (110, 140, 62), [(76, 128, 50), (104, 156, 64), (140, 182, 86)],
     (232, 222, 186), (160, 176, 84)),
    ("bell_pepper", "bell_pepper_seeds", "bell_pepper", 2, 0.3, 1, 12, "vine", (84, 108, 50),
     [(44, 104, 40), (64, 132, 52), (90, 158, 66)], (214, 52, 40), (98, 160, 60)),
    ("eggplant", "eggplant_seeds", "eggplant", 2, 0.2, 1, 14, "vine", (84, 100, 52), [(50, 104, 48), (70, 132, 58), (96, 160, 72)],
     (92, 42, 110), (110, 150, 70)),
    ("cabbage", "cabbage_seeds", "cabbage", 2, 0.3, 1, 8, "rosette", (100, 150, 70), [(88, 150, 70), (118, 180, 86), (156, 210, 112)],
     (150, 206, 110), (112, 170, 76)),
    ("spinach", "spinach_seeds", "spinach", 2, 0.3, 1, 8, "rosette", (70, 120, 50), [(40, 100, 44), (58, 128, 54), (80, 152, 66)],
     (52, 132, 54), (92, 150, 64)),
    ("zucchini", "zucchini_seeds", "zucchini", 2, 0.3, 1, 12, "vine", (84, 110, 52), [(48, 108, 46), (68, 136, 56), (92, 160, 70)],
     (66, 128, 56), (120, 164, 76)),
    ("sweet_potato", "sweet_potato", "sweet_potato", 2, 0.3, 1, 10, "bulb", (106, 130, 58),
     [(70, 124, 52), (96, 152, 66), (132, 180, 86)], (196, 110, 70), (150, 150, 80)),
    ("peanut", "peanuts", "peanuts", 1, 0.1, 2, 8, "bulb", (88, 128, 54), [(60, 116, 48), (84, 146, 62), (118, 176, 82)],
     (214, 176, 120), (180, 170, 96)),
]

# Item art of the crop produce / seeds: produce id -> (template shape, colour override or None)
PRODUCE_ART2 = {
    "soybeans": ("pile", (196, 190, 110)), "ginger": ("bulb", (214, 176, 108)), "sesame_seeds": ("pile", (232, 222, 186)),
    "bell_pepper": ("round", None), "eggplant": ("long", None), "cabbage": ("leaf", None), "spinach": ("leaf", None),
    "zucchini": ("long", None), "sweet_potato": ("long", (200, 112, 72)), "peanuts": ("pile", (214, 176, 120)),
}

# Names that are not just the id title-cased.
NAMES2 = {"large_spice_rack": "Large Spice Rack", "toasted_sesame": "Toasted Sesame"}

# Bushes (the same 4 fields as `culinary_table.PERENNIALS`): block id, cuttings id, produce id, edible. A `PerennialBlock`: right click
# a ripe plant, it grows back from stage 1. Berries are foods (2 / 0.3); herbs are not (they are kept in a Spice Rack).
BERRY_FOOD2 = (2, 0.3)
PERENNIALS2 = [
    ("strawberry_bush", "strawberry_cuttings", "strawberry", True),
    ("blueberry_bush", "blueberry_cuttings", "blueberries", True),
    ("raspberry_bush", "raspberry_cuttings", "raspberries", True),
    ("basil_bush", "basil_cuttings", "basil", False),
    ("mint_bush", "mint_cuttings", "mint", False),
    ("rosemary_bush", "rosemary_cuttings", "rosemary", False),
    ("thyme_bush", "thyme_cuttings", "thyme", False),
]
# bush id -> (art kind, leaf colours, fruit or flower colour); kind "berry" bears fruit from stage 2, "herb" flowers at stage 3
BUSH_ART2 = {
    "strawberry_bush": ("berry", [(46, 112, 44), (66, 140, 56), (92, 166, 70)], (214, 36, 52)),
    "blueberry_bush": ("berry", [(40, 92, 52), (58, 116, 64), (84, 142, 82)], (60, 72, 176)),
    "raspberry_bush": ("berry", [(48, 108, 46), (70, 134, 58), (96, 160, 72)], (196, 40, 92)),
    "basil_bush": ("herb", [(44, 122, 48), (62, 148, 60), (92, 176, 78)], (240, 240, 236)),
    "mint_bush": ("herb", [(50, 140, 70), (72, 164, 88), (104, 192, 112)], (190, 150, 220)),
    "rosemary_bush": ("herb", [(60, 96, 70), (80, 120, 88), (108, 146, 112)], (130, 150, 230)),
    "thyme_bush": ("herb", [(70, 110, 56), (92, 134, 72), (122, 160, 94)], (236, 170, 206)),
}
# produce / cuttings leaf colour for the item art of a bush
BUSH_ITEM_COLOUR2 = {"strawberry": (214, 36, 52), "blueberries": (60, 72, 176), "raspberries": (196, 40, 92), "basil": (52, 140, 56),
                     "mint": (64, 172, 92), "rosemary": (84, 118, 96), "thyme": (100, 132, 70)}

# Spices (the same 3 fields as `culinary_table.SPICES`): id, colour, how the player gets it. Herbs also sit in the spice tag
# (the Spice Rack and the Pantry take them) but are bush produce, not spices.
SPICES2 = [
    ("ginger_powder", (214, 170, 96), "Mill _Ginger_ in a Millstone: 2 powder each."),
    ("paprika", (196, 64, 30), "Mill a _Bell Pepper_ in a Millstone: 2 paprika each."),
    ("turmeric_powder", (224, 160, 20), "Mix Ginger Powder, Black Pepper and a Dandelion in a Mixer."),
    ("toasted_sesame", (156, 106, 52), "Toast _Sesame Seeds_ in a Furnace, Smoker or Campfire."),
]
HERBS2 = [p[2] for p in PERENNIALS2 if not p[3]]

# Ingredients (not edible), the same 4 fields as `culinary_table.INGREDIENTS`: id, shape, (base, accent), tooltip
INGREDIENTS2 = [
    ("soy_flour", "flour", ((226, 214, 150), (190, 176, 110)), "Mill _Soybeans_ in a Millstone."),
    ("sweet_potato_flour", "flour", ((236, 170, 110), (200, 120, 70)), "Mill a _Sweet Potato_ in a Millstone."),
    ("peanut_butter", "jar", ((196, 140, 76), (150, 100, 50)), "Mix _3 Peanuts and Salt_ in a Mixer."),
    ("tahini", "jar", ((214, 184, 126), (170, 136, 84)), "Mix _3 Toasted Sesame and Water_ in a Mixer."),
]

# Dishes (foods) of Culinary II: the same shape as `culinary_table.DISHES` (id, nutrition, saturation, shape, colours, group).
# Chat 1 has none of its own (berries and the new produce are foods through the crop tables above).
DISHES2 = []

# Rank in the recipe graph checked by `check_food.py` (food-loop): nothing may turn a higher rank into a lower one.
# 0 seed / cutting, 1 produce, 2 spice / staple, 3 prepared food.
RANKS2 = {}
for _c in CROPS2:
    RANKS2[_c[1]] = 0
    RANKS2[_c[2]] = 1
for _p in PERENNIALS2:
    RANKS2[_p[1]] = 0
    RANKS2[_p[2]] = 1
for _s in SPICES2:
    RANKS2[_s[0]] = 2
for _i in INGREDIENTS2:
    RANKS2[_i[0]] = 2

# ---- Farm decor and the Large Spice Rack --------------------------------------------------------------------------------
# id, name, boxes (x0, y0, z0, x1, y1, z1, texture key), blurb. The boxes are both model and collision shape (generated `FarmPieces.java`).
DECOR2 = {
    "compost_bin": ("Compost Bin", [
        (1, 0, 1, 15, 1, 15, "dark"), (1, 1, 1, 15, 12, 2, "wood"), (1, 1, 14, 15, 12, 15, "wood"),
        (1, 1, 2, 2, 12, 14, "wood"), (14, 1, 2, 15, 12, 14, "wood"), (2, 1, 2, 14, 9, 14, "soil"), (3, 9, 3, 13, 10.5, 13, "leaf")],
     "A slatted wooden bin of rich compost and green scraps."),
    "produce_crate": ("Produce Crate", [
        (1, 0, 1, 15, 1, 15, "wood"), (1, 1, 1, 15, 7, 2, "wood"), (1, 1, 14, 15, 7, 15, "wood"),
        (1, 1, 2, 2, 7, 14, "wood"), (14, 1, 2, 15, 7, 14, "wood"), (2, 1, 2, 14, 6, 14, "produce")],
     "A wooden crate heaped with fresh vegetables."),
    "garden_trough": ("Garden Trough", [
        (0, 0, 3, 16, 6, 4, "wood"), (0, 0, 12, 16, 6, 13, "wood"), (0, 0, 4, 1, 6, 12, "wood"), (15, 0, 4, 16, 6, 12, "wood"),
        (1, 0, 4, 15, 1, 12, "dark"), (1, 1, 4, 15, 5, 12, "soil"), (2, 5, 5, 6, 8, 11, "leaf"), (9, 5, 5, 14, 7, 11, "leaf")],
     "A long wooden trough of soil and greens."),
    "herb_planter": ("Herb Planter", [
        (3, 0, 3, 13, 6, 13, "wood"), (4, 5, 4, 12, 6.5, 12, "soil"), (4.5, 6.5, 4.5, 11.5, 10, 11.5, "leaf"),
        (6, 10, 6, 10, 12, 10, "leaf")],
     "A small wooden planter bristling with herbs."),
}
DECOR_RECIPES2 = {
    "compost_bin": (2, ["PPP", "PCP", "PPP"], {"P": {"tag": "minecraft:planks"}, "C": {"item": "minecraft:composter"}}),
    "produce_crate": (2, ["PSP", "S S", "PSP"], {"P": {"tag": "minecraft:planks"}, "S": {"item": "minecraft:stick"}}),
    "garden_trough": (2, ["P P", "PDP", "PPP"], {"P": {"tag": "minecraft:planks"}, "D": {"item": "minecraft:dirt"}}),
    "herb_planter": (1, ["PFP", "PPP"], {"P": {"tag": "minecraft:planks"}, "F": {"item": "minecraft:flower_pot"}}),
}

SPICE_RACK_SLOTS = 9
LARGE_RACK_SLOTS = 18


def seed_ids2():
    return [c[1] for c in CROPS2] + [p[1] for p in PERENNIALS2]


def edible_ids2():
    out = [c[2] for c in CROPS2 if c[3] > 0]
    out += [p[2] for p in PERENNIALS2 if p[3]]
    return out


def spice_tag_ids2():
    """Ids of the item tag `culinary_spices` that Culinary II adds: its spices and its herbs."""
    return [s[0] for s in SPICES2] + HERBS2
