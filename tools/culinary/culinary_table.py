"""The Culinary update's shared table (standard library only): every crop, spice and name the generators and
`tools/check_food.py` need. The Java mirrors are `culinary/crops/CulinaryCrops.java` (CROPS) and `culinary/spices/Spices.java`;
`check_food.py` compares them. Later chats append their own tables to this file (machines, drinks, ...).
"""

MOD = "createevenmorerecipes"

# id, seed id (== produce id when the produce is planted), produce id, nutrition, saturation, slowdown, ripe height (px), kind,
# stem colour, leaf colours, ripe colour, unripe colour
CROPS = [
    ("tomato", "tomato_seeds", "tomato", 2, 0.3, 1, 14, "vine", (86, 96, 46), [(44, 100, 40), (62, 130, 52), (88, 158, 66)], (214, 46, 36), (140, 168, 70)),
    ("rice", "rice", "rice", 0, 0.0, 1, 14, "grass", (120, 150, 60), [(98, 140, 56), (128, 168, 70), (160, 190, 90)], (226, 196, 96), (150, 176, 76)),
    ("corn", "corn_kernels", "corn_cob", 3, 0.4, 2, 16, "tall", (96, 138, 52), [(60, 118, 44), (84, 148, 58), (116, 176, 76)], (240, 202, 64), (160, 180, 80)),
    ("onion", "onion", "onion", 0, 0.0, 1, 10, "bulb", (70, 130, 52), [(56, 118, 44), (84, 152, 62), (118, 184, 84)], (226, 196, 150), (200, 190, 140)),
    ("chili", "chili_seeds", "chili_pepper", 1, 0.1, 1, 12, "vine", (84, 100, 44), [(40, 96, 36), (58, 126, 46), (82, 150, 60)], (200, 32, 28), (96, 160, 60)),
    ("lettuce", "lettuce_seeds", "lettuce", 2, 0.3, 1, 8, "rosette", (100, 150, 60), [(76, 150, 56), (110, 184, 76), (156, 214, 104)], (140, 206, 92), (110, 176, 70)),
    ("garlic", "garlic", "garlic", 0, 0.0, 1, 10, "bulb", (86, 130, 60), [(70, 120, 52), (98, 150, 70), (136, 180, 96)], (238, 232, 218), (210, 206, 190)),
    ("cucumber", "cucumber_seeds", "cucumber", 2, 0.3, 1, 14, "vine", (80, 110, 50), [(40, 100, 44), (60, 130, 54), (84, 156, 68)], (62, 130, 50), (130, 176, 80)),
    ("vanilla", "vanilla_cuttings", "vanilla_pod", 0, 0.0, 3, 16, "orchid", (84, 120, 56), [(48, 110, 52), (70, 140, 66), (98, 168, 84)], (70, 44, 28), (140, 156, 70)),
    ("pepper", "peppercorns", "peppercorns", 0, 0.0, 2, 14, "vine", (96, 84, 50), [(40, 96, 44), (58, 122, 54), (82, 148, 68)], (176, 40, 36), (120, 150, 64)),
]

# Names of the plant blocks and items that are not just the id title-cased.
NAMES = {
    "corn_kernels": "Corn Kernels", "corn_cob": "Corn Cob", "chili_pepper": "Chili Pepper", "vanilla_pod": "Vanilla Pod",
    "vanilla_cuttings": "Vanilla Cuttings", "peppercorns": "Peppercorns",
}

# Items that sit in `culinary_foods` (edible produce); later chats append their foods here.
PERENNIALS = [
    # id, cuttings, produce, edible
    ("tea_bush", "tea_cuttings", "tea_leaves", False),
    ("grape_trellis", "grape_cuttings", "grapes", True),
]

# id, colour of the spice, how the player gets it (lang tooltip)
SPICES = [
    ("black_pepper", (54, 50, 48), "Mill _Peppercorns_ in a Millstone."),
    ("chili_powder", (196, 54, 30), "Mill a _Chili Pepper_ in a Millstone: 2 powder each."),
    ("garlic_powder", (226, 214, 176), "Mill _Garlic_ in a Millstone: 2 powder each."),
    ("cinnamon_stick", (150, 88, 44), "Debark _Jungle Logs_ in a Debarker."),
    ("vanilla_extract", (96, 54, 26), "Mix _Vanilla Pods_ with Sugar."),
    ("curry_powder", (216, 160, 34), "Mix Chili and Garlic Powder with Pepper, Cinnamon and a Dandelion."),
]


def title(ident):
    return NAMES.get(ident, ident.replace("_", " ").title())


def seed_ids():
    return [c[1] for c in CROPS] + [p[1] for p in PERENNIALS]


def edible_ids():
    out = [c[2] for c in CROPS if c[3] > 0]
    out += [p[2] for p in PERENNIALS if p[3]]
    return out
