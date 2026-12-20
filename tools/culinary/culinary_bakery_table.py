"""Bakery & Cakes table (Bakery chat 1, Cakes; standard library only): the single source of `culinary/bakery/BakeryFluids.java`
(generated), the bakery foods / ingredients in `culinary_table.ALL_*` and the generator `gen_culinary_bakery.py`.
The Java mirrors are `culinary/bakery/BakeryFoods.java` (slices, batters, sponges, toppings), `BakeryCakes.java` (cake blocks) and the
last row of `culinary/kitchen/Station.java`; `tools/check_food.py` compares them. Later Bakery chats append their own tables here.
"""

# ---- Frosting fluids (made in a Create Mixer, used by the Decorating Station) ----------------------------------------
# id, title, tint RRGGBB, kind (WATERY | OILY), flags (V = viscous), made by, used by
FROSTINGS = [
    ("buttercream", "Buttercream", "F6E8B0", "OILY", "V2", "Mixer (Butter, 2 Sugar and Cream)", "Decorating Station (Vanilla Cake)"),
    ("chocolate_ganache", "Chocolate Ganache", "4A2A18", "OILY", "V2", "Heated Mixer (2 Chocolate Bars and Cream)",
     "Decorating Station (Chocolate Cake)"),
    ("cream_cheese_frosting", "Cream Cheese Frosting", "F8F0E0", "OILY", "V2", "Mixer (Cheese, Sugar and Cream)",
     "Decorating Station (Carrot Cake, Red Velvet Cake, Cheesecake)"),
    ("whipped_cream", "Whipped Cream", "FFFFF4", "OILY", "V1", "Mixer (Cream and Sugar)",
     "Decorating Station (Strawberry Cake, Black Forest Cake)"),
    ("fondant", "Fondant", "F8F4F0", "OILY", "V3", "Mixer (3 Sugar and Water)", "Decorating Station (Fondant Flower)"),
    ("sugar_glaze", "Sugar Glaze", "F4F0E8", "WATERY", "V1", "Mixer (2 Sugar and Water)", "Decorating Station (Honey Cake)"),
    ("caramel_sauce", "Caramel Sauce", "C07A28", "OILY", "V2", "Heated Mixer (2 Caramel and Cream)",
     "Decorating Station (Honeycomb Crunch)"),
]

# Rows in the shape tools/fluids/gen_fluid_textures.py wants: (id, kind, tint, flags, temp, light, title, made, used)
FLUIDS = [(f[0], f[3], f[2], f[4], 0, -1, f[1], f[5], f[6]) for f in FROSTINGS]

# ---- Ingredients (not edible): id, shape, (base, accent), tooltip ---------------------------------------------------
# Batters (Create Mixer), sponge layers (Brick Oven), toppings (Confectionery Kettle, Mechanical Saw, Decorating Station).
BAKERY_INGREDIENTS = [
    ("vanilla_batter", "batter", ((248, 232, 178), (226, 200, 130)), "Mix _Flour, Sugar, an Egg, Butter and Vanilla Extract_ in a Mixer."),
    ("chocolate_batter", "batter", ((112, 68, 44), (76, 44, 28)), "Mix _Flour, Sugar, an Egg, Butter and a Chocolate Bar_ in a Mixer."),
    ("carrot_batter", "batter", ((232, 168, 84), (200, 120, 48)), "Mix _Flour, Sugar, an Egg, Butter and 2 Carrots_ in a Mixer."),
    ("red_velvet_batter", "batter", ((176, 44, 52), (126, 28, 36)), "Mix _Flour, Sugar, an Egg, Butter, a Beetroot and Cocoa Beans_ in a Mixer."),
    ("honey_batter", "batter", ((236, 190, 80), (204, 148, 40)), "Mix _Flour, Sugar, an Egg, Butter and Honey_ in a Mixer."),
    ("vanilla_sponge", "sponge", ((244, 214, 140), (222, 184, 104)), "Bake _Vanilla Batter_ in a Brick Oven: 2 layers."),
    ("chocolate_sponge", "sponge", ((100, 60, 38), (70, 40, 24)), "Bake _Chocolate Batter_ in a Brick Oven: 2 layers."),
    ("carrot_sponge", "sponge", ((222, 150, 70), (188, 108, 40)), "Bake _Carrot Batter_ in a Brick Oven: 2 layers."),
    ("red_velvet_sponge", "sponge", ((168, 40, 48), (122, 26, 34)), "Bake _Red Velvet Batter_ in a Brick Oven: 2 layers."),
    ("honey_sponge", "sponge", ((232, 178, 66), (198, 136, 34)), "Bake _Honey Batter_ in a Brick Oven: 2 layers."),
    ("sprinkles", "sprinkles", ((250, 120, 170), (120, 190, 250)), "Cook _Sugar and a Pink Dye_ in a Confectionery Kettle."),
    ("candied_berry", "berry", ((206, 40, 56), (250, 130, 140)), "Cook _Sweet Berries and Sugar_ in a Confectionery Kettle."),
    ("fondant_flower", "flower", ((250, 238, 244), (244, 150, 180)), "Shape _a Poppy and Sugar_ with Fondant in a Decorating Station."),
    ("chocolate_shavings", "shavings", ((110, 66, 40), (160, 106, 70)), "Cut a _Chocolate Bar_ with a Mechanical Saw."),
    ("cinnamon_sugar", "sugar", ((222, 176, 120), (170, 106, 54)), "Cook _a Cinnamon Stick and Sugar_ in a Confectionery Kettle."),
    ("honeycomb_crunch", "crunch", ((232, 166, 42), (178, 108, 24)), "Coat _Honeycomb and Sugar_ with Caramel Sauce in a Decorating Station."),
]

# ---- Cakes ---------------------------------------------------------------------------------------------------------
# id, title, slice item id, (sponge, frosting, topping) colours of the art, topping kind, nutrition and saturation of one slice
# (the same food when you eat a bite of the placed cake), slice_new (False: the slice item already exists)
CAKES = [
    ("vanilla_cake", "Vanilla Cake", "vanilla_cake_slice", ((244, 214, 140), (250, 236, 184), (250, 120, 170)), "sprinkles", 4, 0.4, True),
    ("chocolate_cake", "Chocolate Cake", "chocolate_cake_slice", ((100, 60, 38), (78, 44, 28), (150, 100, 66)), "shavings", 4, 0.4, True),
    ("carrot_cake", "Carrot Cake", "carrot_cake_slice", ((222, 150, 70), (248, 240, 224), (214, 140, 56)), "stripes", 7, 0.6, False),
    ("red_velvet_cake", "Red Velvet Cake", "red_velvet_cake_slice", ((168, 40, 48), (248, 240, 224), (244, 150, 180)), "flower", 4, 0.4, True),
    ("honey_cake", "Honey Cake", "honey_cake_slice", ((232, 178, 66), (244, 236, 214), (232, 166, 42)), "crunch", 4, 0.4, True),
    ("cheesecake", "Cheesecake", "cheesecake_slice", ((226, 192, 128), (252, 246, 230), (206, 40, 56)), "berry", 4, 0.4, True),
    ("strawberry_cake", "Strawberry Cake", "strawberry_cake_slice", ((244, 214, 140), (252, 250, 240), (206, 40, 56)), "berry", 4, 0.4, True),
    ("black_forest_cake", "Black Forest Cake", "black_forest_cake_slice", ((100, 60, 38), (252, 250, 240), (206, 40, 56)), "berry_shavings",
     5, 0.5, True),
]

# New slice foods in the shape of `culinary_table.DISHES`: id, nutrition, saturation, shape, colours, group
BAKERY_DISHES = [(c[2], c[5], c[6], "slice", c[3], "slice") for c in CAKES if c[7]]

# The Cake Knife and the cake blocks have no table rows of their own: the knife is `cake_knife`, the blocks are the CAKES ids.
CAKE_KNIFE = "cake_knife"

# ---- Decorating Station --------------------------------------------------------------------------------------------
# id, name, heated, stress per RPM, input slots, output slots, input tank (mB), map colour (mirrors the last row of Station.java)
BAKERY_STATIONS = [
    ("decorating_station", "Decorating Station", False, 2, 4, 1, 2000, "pink"),
]
BAKERY_STATION_RECIPE_TYPES = {"decorating_station": "cake_decorating"}

# Rank in the recipe graph checked by `check_food.py` (food-loop): nothing may turn a higher rank into a lower one. A Chocolate Bar
# is a rank-3 food, so batters and toppings made from it sit at 4, sponge layers at 5, cakes at 6, slices at 7 (the Brick Oven's
# carrot_cake_slice too, because the Carrot Cake is cut into it).
BAKERY_RANKS = {"carrot_cake_slice": 7}
for _i in BAKERY_INGREDIENTS:
    BAKERY_RANKS[_i[0]] = 5 if _i[1] == "sponge" else 4
for _c in CAKES:
    BAKERY_RANKS[_c[0]] = 6
    BAKERY_RANKS[_c[2]] = 7
