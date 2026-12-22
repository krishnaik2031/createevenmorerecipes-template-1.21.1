"""Bean to bar (culinary/chocolate, Dessert Expansion chat 1): the Cocoa Conche, Tempering Table and Chocolate Moulder, their
foods and the tempered chocolate fluids. Mirrors Chocolate.java, ChocolateFoods.java and the three rows of kitchen/Station.java."""

# id, nutrition, saturation, shape of the texture, colours (same columns as culinary_table.DISHES)
CHOCOLATE_DISHES = [
    ("dark_chocolate_bar", 4, 0.6, "bar", ((66, 36, 24), (40, 20, 14))),
    ("ruby_chocolate_bar", 5, 0.4, "bar", ((206, 104, 128), (156, 66, 92))),
]

# id, texture shape, (base, accent), tooltip
CHOCOLATE_INGREDIENTS = [
    ("cocoa_mass", "mass", ((86, 48, 28), (58, 30, 16)), "Grind _Cocoa Beans_ or _Cocoa Nibs_ in a Cocoa Conche."),
    ("cocoa_butter", "butter", ((244, 220, 140), (210, 180, 96)), "Press _Cocoa Mass_ in a Basin."),
    ("cocoa_powder", "powder", ((136, 78, 46), (104, 56, 32)), "Press _Cocoa Mass_ in a Basin."),
]

CHOCOLATE_STATIONS = [("cocoa_conche", "Cocoa Conche", False, 3, 2, 3, 0, "brown"),
                      ("tempering_table", "Tempering Table", True, 2, 3, 0, 2000, "quartz"),
                      ("chocolate_moulder", "Chocolate Moulder", False, 2, 2, 3, 2000, "brown")]

CHOCOLATE_RECIPE_TYPES = {"cocoa_conche": "conching", "tempering_table": "chocolate_tempering", "chocolate_moulder": "chocolate_moulding"}

# same columns as culinary_bakery_table.FLUIDS; the last entry is the bar each one sets into
CHOCOLATE_FLUIDS = [
    ("tempered_%s_chocolate" % kind, "OILY", colour, "V3", 0, -1, "Tempered %s Chocolate" % kind.title(), "Tempering Table",
     "Chocolate Moulder", bar)
    for kind, colour, bar in (("dark", "3D2012", "dark_chocolate_bar"), ("milk", "7A4A2A", "chocolate_bar"),
                              ("white", "F0E2BC", "white_chocolate_bar"), ("ruby", "C8617A", "ruby_chocolate_bar"))]

# giant bar id -> (the fluid it is moulded from, the square it breaks into, base colour)
GIANT_BARS = {
    "giant_%s_chocolate_bar" % kind: ("tempered_%s_chocolate" % kind, square, colour)
    for kind, square, colour in (("dark", "dark_chocolate_bar", (70, 38, 24)), ("milk", "chocolate_bar", (116, 70, 42)),
                                 ("white", "white_chocolate_bar", (240, 226, 188)), ("ruby", "ruby_chocolate_bar", (204, 100, 126)))}

MOULDS = ["chocolate_bar_mould", "giant_bar_mould"]
