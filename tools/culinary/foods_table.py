"""Plain foods and food ingredients, one line each; run tools/culinary/gen_foods.py after editing. Standard library only.

A line is (id, food, art, recipe[, options]):
  food     (nutrition, saturation), or None for an ingredient (not edible)
  art      RGB colours after a shape name. Food: (shape, base, accent, topping), shapes of culinary_art.draw_dish:
           loaf crescent swirl muffin slice flat pretzel square pizza pie fries ring drumstick fillet stick blob noodles rice bowl
           Ingredient: (shape, base, accent), shapes of culinary_art.draw_ingredient:
           lump flat dish noodles jar plate
  recipe   (kind, inputs, count[, extra]) or a list of them. kind: a processing type of ours ("baking") or of Create
           ("create:mixing"), or "shapeless". inputs: genlib specs ("flour" is ours, "minecraft:sugar", "#c:eggs") and
           ("fluid id or #tag", mb). extra: {"time": ticks, "heat": "heated"}
  options  {"name": "Shown Name", "tip": "Tooltip summary."}  (an ingredient should have a tip saying how it is made)

Example:
  ("waffle", (6, 0.6), ("square", (214, 160, 82), (240, 204, 128), (150, 98, 40)),
   ("baking", ["batter"], 2, {"time": 160, "heat": "heated"})),
  ("sprinkles", None, ("lump", (240, 120, 160), (120, 200, 240)),
   ("create:milling", ["minecraft:sugar"], 4), {"tip": "A kitchen ingredient. Milled from sugar."}),
"""

FOODS = [
    # Dessert Expansion chat 4: the parlour. Bananas only drop from jungle leaves (gen_culinary_parlour.py).
    ("banana", (4, 0.4), ("crescent", (246, 214, 70), (214, 170, 40), (120, 86, 30)), []),
    ("cream_dollop", None, ("dish", (250, 248, 240), (210, 222, 232)),
     ("create:compacting", [("createevenmorerecipes:whipped_cream", 250)], 2),
     {"tip": "A sundae topping. Compacted from Whipped Cream."}),
    ("candied_cherry", None, ("lump", (200, 24, 52), (250, 120, 140)),
     ("shapeless", ["minecraft:sweet_berries", "minecraft:sweet_berries", "minecraft:sugar"], 2),
     {"tip": "A sundae topping. Crafted from Sweet Berries and Sugar."}),
    # Dessert Expansion chat 6: custards and meringue (the Custard Pot, the Brick Oven, the Plating Station)
    ('custard', (4, 0.4), ('bowl', (226, 226, 232), (244, 208, 92), (255, 232, 140)),
     ('custard_cooking', ['#c:eggs', 'minecraft:sugar', ('minecraft:milk', 250)], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('untorched_creme_brulee', (3, 0.3), ('bowl', (226, 226, 232), (248, 226, 150), (255, 240, 190)),
     ('custard_cooking', ['#c:eggs', 'vanilla_extract', 'cream_dollop', ('minecraft:milk', 250)], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_mousse', (6, 0.5), ('bowl', (226, 226, 232), (120, 76, 52), (250, 244, 232)),
     ('custard_cooking', ['cocoa_powder', '#c:eggs', 'cream_dollop', ('minecraft:milk', 250)], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('ladyfinger', (3, 0.3), ('stick', (236, 196, 112), (250, 226, 160), (250, 248, 240)),
     ('baking', ['create:wheat_flour', '#c:eggs', 'minecraft:sugar'], 3, {'time': 160, 'heat': 'heated'}), {}),
    ('meringue_mix', None, ('dish', (252, 250, 244), (224, 228, 236)),
     ('create:mixing', ['#c:eggs', '#c:eggs', 'minecraft:sugar'], 2),
     {'tip': 'Whisked eggs and sugar. Mixed, then baked into meringues, macarons and souffles.'}),
    ('meringue', (3, 0.3), ('swirl', (250, 246, 236), (232, 218, 190), (255, 255, 255)),
     ('baking', ['meringue_mix'], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('vanilla_macaron', (4, 0.4), ('ring', (240, 218, 158), (250, 240, 220), (240, 218, 158)),
     ('baking', ['meringue_mix', 'vanilla_extract'], 3, {'time': 160, 'heat': 'heated'}), {}),
    ('berry_macaron', (4, 0.4), ('ring', (232, 112, 156), (250, 240, 220), (232, 112, 156)),
     ('baking', ['meringue_mix', 'minecraft:sweet_berries'], 3, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_macaron', (4, 0.4), ('ring', (128, 82, 56), (250, 240, 220), (128, 82, 56)),
     ('baking', ['meringue_mix', 'cocoa_powder'], 3, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_souffle', (7, 0.6), ('muffin', (110, 68, 44), (146, 96, 62), (250, 250, 250)),
     ('baking', ['meringue_mix', 'cocoa_powder', 'cream_dollop'], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('tiramisu', (8, 0.7), ('square', (222, 188, 130), (250, 240, 214), (110, 68, 40)),
     ('plating', ['ladyfinger', 'ladyfinger', 'cream_dollop', 'coffee_beans', 'cocoa_powder'], 1), {}),
    ('trifle', (8, 0.6), ('bowl', (210, 228, 240), (244, 208, 92), (200, 40, 70)),
     ('plating', ['custard', 'ladyfinger', 'minecraft:sweet_berries', 'cream_dollop'], 1), {}),
]

FOOD_DISHES = [(line[0], *line[1]) for line in FOODS if line[1]]
FOOD_INGREDIENTS = [(line[0],) for line in FOODS if not line[1]]
