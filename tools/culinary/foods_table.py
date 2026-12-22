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
]

FOOD_DISHES = [(line[0], *line[1]) for line in FOODS if line[1]]
FOOD_INGREDIENTS = [(line[0],) for line in FOODS if not line[1]]
