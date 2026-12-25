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
           Placeable food: {"servings": "cake" | "bar" | "feast", "block": "berry_pie", "block_name": "Berry Pie"}. The line is then
           one serving (a slice, a square, a bowl) and the recipe makes the whole block: a cake or bar gives 7 servings (by hand,
           or with a Cake Knife), a feast 6 (by hand, or onto a Dinner Plate). The block is drawn from the line's colours.

Example:
  ("waffle", (6, 0.6), ("square", (214, 160, 82), (240, 204, 128), (150, 98, 40)),
   ("baking", ["batter"], 2, {"time": 160, "heat": "heated"})),
  ("sprinkles", None, ("lump", (240, 120, 160), (120, 200, 240)),
   ("create:milling", ["minecraft:sugar"], 4), {"tip": "A kitchen ingredient. Milled from sugar."}),
"""

FOODS = [
    ("zz_pie_slice", (4, 0.4), ("slice", (222, 170, 90), (180, 40, 60), (250, 236, 200)),
     ("shapeless", ["minecraft:sweet_berries", "minecraft:wheat", "minecraft:sugar"], 1), {"servings": "cake", "block": "zz_pie"}),
    ("zz_nougat_square", (3, 0.3), ("square", (222, 190, 140), (120, 80, 50), (250, 240, 220)),
     ("shapeless", ["minecraft:honeycomb", "minecraft:sugar"], 1), {"servings": "bar", "block": "zz_nougat"}),
    ("zz_stew_bowl", (7, 0.6), ("square", (170, 90, 50), (90, 140, 60), (200, 130, 70)),
     ("shapeless", ["minecraft:beef", "minecraft:carrot", "minecraft:potato"], 1), {"servings": "feast", "block": "zz_stew"}),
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
    # Dessert Expansion chat 7: world desserts (Waffle Iron, Crepe Griddle, Mochi Mortar, Deep Fryer, Plating Station)
    ('waffle', (5, 0.5), ('square', (224, 170, 80), (150, 100, 44), (246, 206, 120)),
     ('waffle_ironing', ['create:wheat_flour', '#c:eggs', 'minecraft:sugar'], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_waffle', (6, 0.5), ('square', (112, 70, 46), (70, 42, 28), (150, 100, 66)),
     ('waffle_ironing', ['create:wheat_flour', '#c:eggs', 'cocoa_powder'], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('cinnamon_waffle', (6, 0.5), ('square', (204, 140, 66), (150, 100, 44), (240, 200, 140)),
     ('waffle_ironing', ['create:wheat_flour', '#c:eggs', 'cinnamon_sugar'], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('berry_waffle', (8, 0.6), ('square', (224, 170, 80), (200, 40, 70), (250, 240, 220)),
     ('plating', ['waffle', 'minecraft:sweet_berries', 'cream_dollop'], 1), {}),
    ('crepe', (4, 0.4), ('flat', (238, 204, 132), (214, 160, 82), (250, 226, 160)),
     ('crepe_griddling', ['create:wheat_flour', '#c:eggs', ('minecraft:milk', 250)], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_crepe', (7, 0.6), ('flat', (238, 204, 132), (112, 70, 46), (150, 100, 66)),
     ('crepe_griddling', ['crepe', 'cocoa_powder', 'minecraft:sugar'], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('berry_crepe', (7, 0.6), ('flat', (238, 204, 132), (190, 36, 70), (250, 240, 220)),
     ('plating', ['crepe', 'berry_jam', 'cream_dollop'], 1), {}),
    ('banana_crepe', (7, 0.6), ('flat', (238, 204, 132), (246, 214, 70), (250, 240, 220)),
     ('plating', ['crepe', '#createevenmorerecipes:bananas', 'caramel'], 1), {}),
    ('dorayaki', (6, 0.6), ('blob', (184, 116, 52), (100, 50, 40), (220, 160, 90)),
     ('crepe_griddling', ['create:wheat_flour', '#c:eggs', 'sweet_bean_paste', ('minecraft:milk', 250)], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('sweet_bean_paste', None, ('dish', (124, 48, 48), (170, 86, 76)),
     ('mochi_pounding', ['soybeans', 'soybeans', 'minecraft:sugar', ('minecraft:water', 250)], 2), {'tip': 'A sweet filling. Pounded from Soybeans and Sugar with Water in a Mochi Mortar.'}),
    ('mochi', (4, 0.5), ('blob', (248, 244, 236), (224, 216, 204), (255, 255, 255)),
     ('mochi_pounding', ['cooked_rice', 'cooked_rice', 'minecraft:sugar', ('minecraft:water', 250)], 3), {}),
    ('dango', (4, 0.5), ('stick', (246, 240, 226), (176, 128, 76), (255, 255, 255)),
     ('mochi_pounding', ['cooked_rice', 'rice', 'minecraft:sugar', ('minecraft:water', 250)], 3), {}),
    ('mitarashi_dango', (6, 0.6), ('stick', (214, 140, 50), (176, 128, 76), (244, 190, 90)),
     ('plating', ['dango', 'caramel'], 1), {}),
    ('hanami_dango', (6, 0.6), ('stick', (240, 150, 180), (150, 190, 96), (250, 244, 232)),
     ('plating', ['dango', 'matcha_powder', 'minecraft:sweet_berries'], 1), {}),
    ('matcha_mochi', (6, 0.6), ('blob', (140, 180, 90), (110, 150, 70), (190, 214, 140)),
     ('plating', ['mochi', 'matcha_powder'], 1), {}),
    ('daifuku', (6, 0.6), ('blob', (246, 240, 232), (124, 48, 48), (255, 255, 255)),
     ('plating', ['mochi', 'sweet_bean_paste'], 1), {}),
    ('berry_daifuku', (7, 0.6), ('blob', (246, 200, 212), (190, 36, 70), (255, 232, 238)),
     ('plating', ['mochi', 'sweet_bean_paste', 'minecraft:sweet_berries'], 1), {}),
    ('ice_cream_mochi', (7, 0.6), ('blob', (250, 232, 200), (232, 236, 240), (255, 255, 255)),
     ('plating', ['mochi', 'vanilla_ice_cream'], 1), {}),
    ('banana_fritter', (6, 0.5), ('blob', (214, 150, 60), (150, 100, 44), (246, 214, 70)),
     ('frying', ['#createevenmorerecipes:bananas', 'create:wheat_flour', ('createevenmorerecipes:plant_oil', 50)], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('funnel_cake', (6, 0.5), ('pretzel', (226, 164, 72), (150, 100, 44), (250, 240, 220)),
     ('frying', ['create:wheat_flour', '#c:eggs', 'minecraft:sugar', ('createevenmorerecipes:plant_oil', 50)], 2, {'time': 160, 'heat': 'heated'}), {}),
    ('fried_ice_cream', (8, 0.6), ('blob', (210, 146, 58), (250, 244, 232), (244, 190, 90)),
     ('frying', ['vanilla_ice_cream', 'create:wheat_flour', '#c:eggs', ('createevenmorerecipes:plant_oil', 50)], 1, {'time': 160, 'heat': 'heated'}), {}),
    ('chocolate_churro', (7, 0.6), ('stick', (112, 70, 46), (70, 42, 28), (220, 156, 76)),
     ('plating', ['churro', 'dark_chocolate_bar'], 1), {}),
    ('caramel_churro', (7, 0.6), ('stick', (214, 140, 50), (150, 90, 30), (250, 240, 220)),
     ('plating', ['churro', 'caramel'], 1), {}),
]

FOOD_DISHES = [(line[0], *line[1]) for line in FOODS if line[1]]
FOOD_INGREDIENTS = [(line[0],) for line in FOODS if not line[1]]
# Lines whose recipe makes a placed block: the block gives them, no recipe does (check_food.py)
FOOD_SERVINGS = [line[0] for line in FOODS if len(line) > 4 and "servings" in line[4]]
