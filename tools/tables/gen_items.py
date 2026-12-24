#!/usr/bin/env python3
"""Plain items and parts from one line each. Add a line to ITEMS in items_table.py (format there), run, done.

    python3 tools/tables/gen_items.py              (needs Pillow)
    python3 tools/tables/gen_items.py --art OUT    (a picture of every shape, nothing else)

Writes per item: texture, model, recipes (recipe/<kind>/parts/), tags, lang, advancement and the registration in
parts/GeneratedItems.java (creative tab included). A deleted line removes what it wrote (items_manifest.json).
"""

import sys

from PIL import Image, ImageDraw

from tables_common import HERE, Owned, g, inputs, one, results, shade, title, write_text
from items_table import ITEMS

MANIFEST = HERE / "items_manifest.json"
JAVA = g.JAVA / "parts/GeneratedItems.java"

# Drawn in order: (primitive, coordinates, colour). b = base, a = accent, d = dark accent, 0 = cut a hole.
SHAPES = {
    "plate": [("poly", (1, 8, 9, 3, 14, 7, 6, 12), "b")],
    "sheet": [("poly", (2, 3, 13, 3, 13, 12, 2, 12), "b"), ("line", (4, 6, 11, 6), "a"), ("line", (4, 9, 11, 9), "a")],
    "rod": [("poly", (2, 12, 11, 3, 13, 5, 4, 14), "b")],
    "tube": [("poly", (1, 11, 9, 3, 13, 7, 5, 15), "b"), ("oval", (8, 2, 14, 8), "a"), ("oval", (10, 4, 12, 6), "0")],
    "ring": [("oval", (2, 2, 13, 13), "b"), ("oval", (5, 5, 10, 10), "0")],
    "gear": [("rect", (6, 1, 9, 14), "b"), ("rect", (1, 6, 14, 9), "b"), ("poly", (3, 4, 4, 3, 12, 11, 11, 12), "b"),
             ("poly", (11, 3, 12, 4, 4, 12, 3, 11), "b"), ("oval", (3, 3, 12, 12), "b"), ("oval", (5, 5, 10, 10), "a"),
             ("rect", (7, 7, 8, 8), "0")],
    "coil": [("rect", (3, 2, 12, 3), "d"), ("rect", (3, 12, 12, 13), "d"), ("rect", (4, 4, 11, 11), "b"),
             ("line", (4, 5, 11, 5), "a"), ("line", (4, 8, 11, 8), "a"), ("line", (4, 11, 11, 11), "a")],
    "bolt": [("rect", (4, 2, 11, 5), "b"), ("rect", (6, 6, 9, 14), "b"), ("line", (6, 8, 9, 8), "a"),
             ("line", (6, 10, 9, 10), "a"), ("line", (6, 12, 9, 12), "a")],
    "ingot": [("poly", (1, 9, 4, 5, 13, 4, 14, 8, 11, 12, 2, 13), "b"), ("poly", (4, 6, 12, 5, 11, 8, 3, 9), "a")],
    "brick": [("rect", (1, 5, 14, 11), "b"), ("line", (3, 7, 12, 7), "a")],
    "board": [("poly", (1, 9, 10, 4, 14, 7, 14, 9, 5, 14, 1, 11), "b"), ("line", (5, 13, 14, 8), "a")],
    "chip": [("rect", (3, 3, 12, 12), "b"), ("rect", (6, 6, 9, 9), "a")]
            + [("rect", box, "d") for n in (4, 7, 10) for box in ((1, n, 2, n), (13, n, 14, n), (n, 1, n, 2), (n, 13, n, 14))],
    "lump": [("poly", (3, 7, 6, 3, 11, 3, 14, 8, 12, 13, 5, 13, 2, 11), "b"), ("rect", (6, 6, 8, 7), "a"), ("rect", (9, 10, 10, 10), "a")],
    "powder": [("poly", (1, 13, 4, 9, 7, 6, 9, 6, 12, 9, 14, 13), "b"), ("rect", (7, 9, 7, 9), "a"), ("rect", (5, 11, 5, 11), "a"),
               ("rect", (10, 11, 10, 11), "a")],
    "pellets": [("oval", (x, y, x + 4, y + 4), c) for x, y, c in ((2, 3, "b"), (8, 2, "a"), (5, 7, "b"), (10, 8, "b"), (1, 10, "a"), (7, 11, "b"))],
    "bottle": [("rect", (6, 1, 9, 2), "a"), ("rect", (6, 3, 9, 5), "b"), ("rect", (4, 6, 11, 14), "b"), ("rect", (4, 9, 11, 11), "a")],
    "can": [("rect", (4, 2, 11, 14), "b"), ("rect", (4, 5, 11, 11), "a")],
    "drum": [("rect", (3, 1, 12, 14), "b"), ("line", (3, 5, 12, 5), "d"), ("line", (3, 10, 12, 10), "d"), ("rect", (5, 7, 10, 8), "a")],
    "roll": [("rect", (2, 5, 12, 11), "b"), ("oval", (9, 5, 14, 11), "a"), ("rect", (11, 8, 12, 8), "0")],
    "fibre": [("line", (x, 2, x + d, 13), c) for x, d, c in ((3, 2, "b"), (5, -1, "a"), (7, 1, "b"), (9, -1, "b"), (11, 1, "a"), (12, -2, "b"))]
             + [("rect", (3, 7, 12, 8), "d")],
    "crystal": [("poly", (7, 1, 10, 5, 9, 14, 5, 14, 4, 5), "b"), ("poly", (11, 6, 14, 9, 12, 14, 9, 14), "a"), ("line", (6, 5, 6, 12), "a")],
}


def draw(shape, base, accent=None):
    """The 16x16 picture: flat shapes, then a light top-left edge, a dark bottom-right edge and an outline."""
    if shape not in SHAPES:
        sys.exit("unknown art shape %r (one of %s)" % (shape, " ".join(SHAPES)))
    accent = accent or shade(base, 1.35)
    colours = {"b": base, "a": accent, "d": shade(accent, 0.55)}
    flat = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(flat)
    for kind, at, colour in SHAPES[shape]:
        fill = colours[colour] + (255,) if colour != "0" else (0, 0, 0, 0)
        if kind == "poly":
            d.polygon(at, fill=fill)
        elif kind == "rect":
            d.rectangle(at, fill=fill)
        elif kind == "oval":
            d.ellipse(at, fill=fill)
        else:
            d.line(at, fill=fill)
    out = flat.copy()

    def solid(x, y):
        return 0 <= x < 16 and 0 <= y < 16 and flat.getpixel((x, y))[3] > 0
    for y in range(16):
        for x in range(16):
            if not solid(x, y):
                continue
            c = flat.getpixel((x, y))[:3]
            if not solid(x + 1, y) or not solid(x, y + 1):
                c = shade(c, 0.5)
            elif not solid(x - 1, y) or not solid(x, y - 1):
                c = shade(c, 1.3)
            else:
                c = shade(c, 0.94 + 0.03 * ((x * 5 + y * 3) % 5))
            out.putpixel((x, y), c + (255,))
    return out


def picture(art):
    if isinstance(art, tuple):
        return draw(*art)
    source, _, colour = art.partition("@#")
    ns, path = source.split(":")
    img = {"minecraft": g.minecraft_texture, "create": g.create_texture}[ns](path)
    if not colour:
        sys.exit("%s: give a colour (\"%s@#rrggbb\")" % (art, source))
    mid = tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))
    return g.recolour(img, [(0.0, shade(mid, 0.4)), (0.5, mid), (1.0, shade(mid, 1.45))])


def recipe(name, n, line):
    """Writes one recipe of `name` and returns its file."""
    kind = line[0]
    crafting = kind in ("shapeless", "shaped")
    path = "%s/parts/%s%s" % ("crafting" if crafting else kind.split(":")[-1], name, "_%d" % n if n > 1 else "")
    if kind == "shaped":
        _, pattern, key, count = line
        g.shaped(path, pattern, {k: one(v) for k, v in key.items()}, name, count)
    elif kind == "shapeless":
        g.shapeless(path, inputs(line[1]), name, line[2])
    elif kind == "stonecutting":
        g.stonecutting(path, one(line[1]), name, line[2])
    else:
        extra = line[3] if len(line) > 3 else {}
        g.processing(kind, path, inputs(line[1]), [g.out(name, line[2])] + results(extra.get("also", ())),
                     time=extra.get("time"), heat=extra.get("heat"))
    return g.RECIPES / (path + ".json")


def java(rows):
    lines = ['        add("%s", new Item.Properties()%s);' % row for row in rows]
    return """package com.more_recipes.even_more_recipes.parts;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/** Generated by tools/tables/gen_items.py: never edit by hand, add a line to tools/tables/items_table.py instead. */
public final class GeneratedItems {

    private static final List<DeferredItem<Item>> ITEMS = new ArrayList<>();

    static {
%s
    }

    private GeneratedItems() {}

    private static void add(String id, Item.Properties properties) {
        ITEMS.add(CreateEvenMoreRecipes.ITEMS.registerSimpleItem(id, properties));
    }

    /** Loading the class registers everything above. */
    public static void init() {}

    public static List<ItemStack> tabItems() {
        return ITEMS.stream().map(DeferredItem::toStack).toList();
    }
}
""" % "\n".join(lines)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--art":
        sheet = Image.new("RGBA", (16 * len(SHAPES) + 16, 32), (139, 139, 139, 255))
        for n, shape in enumerate(SHAPES):
            img = draw(shape, (150, 158, 170), (196, 120, 60))
            sheet.paste(img, (8 + n * 16, 8), img)
        sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save(sys.argv[2])
        return
    owned, rows = Owned(MANIFEST, __file__), []
    for line in ITEMS:
        name, art, recipes, *rest = line
        opts = rest[0] if rest else {}
        key = "item.%s.%s" % (g.MOD, name)
        owned.new(name, line, key)
        g.save_texture("item/parts/" + name, picture(art))
        g.flat_item(name, "%s:item/parts/%s" % (g.MOD, name))
        owned.file(g.ASSETS / ("textures/item/parts/%s.png" % name), g.ASSETS / ("models/item/%s.json" % name))
        for n, step in enumerate([recipes] if isinstance(recipes, tuple) else recipes, 1):
            owned.file(recipe(name, n, step))
        for tag in opts.get("tags", ()):
            namespace, _, rest_of = tag.rpartition(":")
            owned.tag("%s:item/%s" % (namespace or g.MOD, rest_of), name)
        owned.lang({key: opts.get("name", title(name))})
        if "tip" in opts:
            owned.lang(g.tooltip(key, opts["tip"], *opts.get("when", ())))
        if "advancement" in opts:
            path, parent, head, text, *frame = opts["advancement"]
            owned.lang(g.advancement(path, name, parent, head, text, frame=frame[0] if frame else "task"))
            owned.file(g.DATA / ("advancement/%s.json" % path))
        rows.append((name, (".stacksTo(%d)" % opts["stack"] if "stack" in opts else "")
                     + (".fireResistant()" if opts.get("fireproof") else "")))
    write_text(JAVA, java(rows))
    gone = owned.finish()
    print("%d items, %d removed" % (len(rows), gone))


if __name__ == "__main__":
    main()
