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
]

FOOD_DISHES = [(line[0], *line[1]) for line in FOODS if line[1]]
FOOD_INGREDIENTS = [(line[0],) for line in FOODS if not line[1]]
