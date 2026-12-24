#!/usr/bin/env python3
"""Simple decor blocks from one line each. Add a line to BLOCKS, run, done.

    python3 tools/decor/gen_decor.py

Writes per block: blockstate, block and item models, loot table, stonecutting recipe, tags (mineable, and stairs / slabs /
walls), the lang name, a recoloured texture if asked for, and the registration in decor/GeneratedDecor.java (creative tab
included). Deleting or renaming a line removes what it wrote (tracked in tools/decor/manifest.json).

A line is (id, shape, source, texture, name[, options]):
  shape    cube | pillar | stairs | slab | wall
  source   the stonecutter input: "minecraft:andesite", "create:..." or one of our block ids
  texture  "namespace:block/x" reuses a texture; "namespace:block/x@#rrggbb" writes a recoloured copy of a vanilla or
           Create one to textures/block/decor/. A pillar takes "side|end", each written either way.
  options  {"like": "OAK_PLANKS", "tool": "axe"}: the vanilla Blocks constant whose properties are copied (default
           ANDESITE) and the mineable tag (default pickaxe)

Example:
  ("slate_column", "pillar", "minecraft:andesite",
   "minecraft:block/quartz_pillar@#6b7280|minecraft:block/quartz_pillar_top@#6b7280", "Slate Column"),
  ("slate_column_slab", "slab", "slate_column", "createevenmorerecipes:block/decor/slate_column_end", "Slate Column Slab"),
"""

import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "fluids"), str(TOOLS / "workshop")]
import lang_add  # noqa: E402
import tag_add  # noqa: E402
import workshop_common as wc  # noqa: E402
from decor_common import ASSETS, DATA, MOD, ROOT, cutting, item_model, loot, write_json  # noqa: E402

BLOCKS = [
    ("tatami_mat_block", "cube", "minecraft:hay_block", "minecraft:block/hay_block_top@#b9c27a", "Tatami Mat", {"tool": "hoe", "like": "HAY_BLOCK"}),
    ("brushed_stainless_panel", "cube", "createevenmorerecipes:stainless_steel_plating", "createevenmorerecipes:block/steel_variants/brushed_stainless", "Brushed Stainless Panel"),
    ("brushed_stainless_panel_slab", "slab", "brushed_stainless_panel", "createevenmorerecipes:block/steel_variants/brushed_stainless", "Brushed Stainless Panel Slab"),
    ("brushed_stainless_panel_stairs", "stairs", "brushed_stainless_panel", "createevenmorerecipes:block/steel_variants/brushed_stainless", "Brushed Stainless Panel Stairs"),
    ("brushed_stainless_panel_wall", "wall", "brushed_stainless_panel", "createevenmorerecipes:block/steel_variants/brushed_stainless", "Brushed Stainless Panel Wall"),
    ("mirror_stainless_panel", "cube", "createevenmorerecipes:stainless_steel_plating", "createevenmorerecipes:block/steel_variants/mirror_stainless", "Mirror Stainless Panel"),
    ("mirror_stainless_panel_slab", "slab", "mirror_stainless_panel", "createevenmorerecipes:block/steel_variants/mirror_stainless", "Mirror Stainless Panel Slab"),
    ("mirror_stainless_panel_stairs", "stairs", "mirror_stainless_panel", "createevenmorerecipes:block/steel_variants/mirror_stainless", "Mirror Stainless Panel Stairs"),
    ("mirror_stainless_panel_wall", "wall", "mirror_stainless_panel", "createevenmorerecipes:block/steel_variants/mirror_stainless", "Mirror Stainless Panel Wall"),
    ("corrugated_weathering_facade", "cube", "createevenmorerecipes:weathering_steel_plating", "createevenmorerecipes:block/steel_variants/corrugated_facade", "Corrugated Weathering Facade"),
    ("corrugated_weathering_facade_slab", "slab", "corrugated_weathering_facade", "createevenmorerecipes:block/steel_variants/corrugated_facade", "Corrugated Weathering Facade Slab"),
    ("corrugated_weathering_facade_stairs", "stairs", "corrugated_weathering_facade", "createevenmorerecipes:block/steel_variants/corrugated_facade", "Corrugated Weathering Facade Stairs"),
    ("corrugated_weathering_facade_wall", "wall", "corrugated_weathering_facade", "createevenmorerecipes:block/steel_variants/corrugated_facade", "Corrugated Weathering Facade Wall"),
    ("riveted_weathering_facade", "cube", "createevenmorerecipes:weathering_steel_plating", "createevenmorerecipes:block/steel_variants/riveted_facade", "Riveted Weathering Facade"),
    ("riveted_weathering_facade_slab", "slab", "riveted_weathering_facade", "createevenmorerecipes:block/steel_variants/riveted_facade", "Riveted Weathering Facade Slab"),
    ("riveted_weathering_facade_stairs", "stairs", "riveted_weathering_facade", "createevenmorerecipes:block/steel_variants/riveted_facade", "Riveted Weathering Facade Stairs"),
    ("riveted_weathering_facade_wall", "wall", "riveted_weathering_facade", "createevenmorerecipes:block/steel_variants/riveted_facade", "Riveted Weathering Facade Wall"),
    ("cobbled_white_iron", "cube", "createevenmorerecipes:white_iron_plating", "createevenmorerecipes:block/steel_variants/cobbled_white_iron", "Cobbled White Iron"),
    ("cobbled_white_iron_slab", "slab", "cobbled_white_iron", "createevenmorerecipes:block/steel_variants/cobbled_white_iron", "Cobbled White Iron Slab"),
    ("cobbled_white_iron_stairs", "stairs", "cobbled_white_iron", "createevenmorerecipes:block/steel_variants/cobbled_white_iron", "Cobbled White Iron Stairs"),
    ("cobbled_white_iron_wall", "wall", "cobbled_white_iron", "createevenmorerecipes:block/steel_variants/cobbled_white_iron", "Cobbled White Iron Wall"),
    ("ribbed_white_iron_panel", "cube", "createevenmorerecipes:white_iron_plating", "createevenmorerecipes:block/steel_variants/ribbed_white_iron", "Ribbed White Iron Panel"),
    ("ribbed_white_iron_panel_slab", "slab", "ribbed_white_iron_panel", "createevenmorerecipes:block/steel_variants/ribbed_white_iron", "Ribbed White Iron Panel Slab"),
    ("ribbed_white_iron_panel_stairs", "stairs", "ribbed_white_iron_panel", "createevenmorerecipes:block/steel_variants/ribbed_white_iron", "Ribbed White Iron Panel Stairs"),
    ("ribbed_white_iron_panel_wall", "wall", "ribbed_white_iron_panel", "createevenmorerecipes:block/steel_variants/ribbed_white_iron", "Ribbed White Iron Panel Wall"),
    ("lagged_pipe_cladding", "pillar", "createevenmorerecipes:slag_wool", "minecraft:block/white_wool@#b6ae9c|minecraft:block/iron_block@#8d9197", "Lagged Pipe Cladding"),
    ("lagged_tank_cladding", "cube", "createevenmorerecipes:slag_wool", "minecraft:block/white_wool@#b6ae9c", "Lagged Tank Cladding"),
    ("lagged_tank_cladding_slab", "slab", "lagged_tank_cladding", "createevenmorerecipes:block/decor/lagged_tank_cladding", "Lagged Tank Cladding Slab"),
    ("lagged_tank_cladding_stairs", "stairs", "lagged_tank_cladding", "createevenmorerecipes:block/decor/lagged_tank_cladding", "Lagged Tank Cladding Stairs"),
    ("tailings_bricks", "cube", "createevenmorerecipes:gravel_tailings", "minecraft:block/stone_bricks@#857b69", "Tailings Bricks"),
    ("tailings_bricks_slab", "slab", "tailings_bricks", "createevenmorerecipes:block/decor/tailings_bricks", "Tailings Bricks Slab"),
    ("tailings_bricks_stairs", "stairs", "tailings_bricks", "createevenmorerecipes:block/decor/tailings_bricks", "Tailings Bricks Stairs"),
    ("tailings_bricks_wall", "wall", "tailings_bricks", "createevenmorerecipes:block/decor/tailings_bricks", "Tailings Bricks Wall"),
    ("tailings_concrete", "cube", "createevenmorerecipes:gravel_tailings", "minecraft:block/white_concrete_powder@#8d877b", "Tailings Concrete"),
    ("tailings_concrete_slab", "slab", "tailings_concrete", "createevenmorerecipes:block/decor/tailings_concrete", "Tailings Concrete Slab"),
    ("tailings_concrete_stairs", "stairs", "tailings_concrete", "createevenmorerecipes:block/decor/tailings_concrete", "Tailings Concrete Stairs"),
    ("silal_stovework", "cube", "createevenmorerecipes:silal_plating", "minecraft:block/polished_blackstone_bricks@#7a5c4c", "Silal Stovework"),
    ("silal_stovework_slab", "slab", "silal_stovework", "minecraft:block/polished_blackstone_bricks@#7a5c4c", "Silal Stovework Slab"),
    ("silal_stovework_stairs", "stairs", "silal_stovework", "minecraft:block/polished_blackstone_bricks@#7a5c4c", "Silal Stovework Stairs"),
    ("silal_stovework_wall", "wall", "silal_stovework", "minecraft:block/polished_blackstone_bricks@#7a5c4c", "Silal Stovework Wall"),
    ("silal_grille_panel", "cube", "createevenmorerecipes:silal_plating", "minecraft:block/chiseled_polished_blackstone@#7a5c4c", "Silal Grille Panel"),
    ("silal_grille_panel_slab", "slab", "silal_grille_panel", "minecraft:block/chiseled_polished_blackstone@#7a5c4c", "Silal Grille Panel Slab"),
    ("silal_grille_panel_stairs", "stairs", "silal_grille_panel", "minecraft:block/chiseled_polished_blackstone@#7a5c4c", "Silal Grille Panel Stairs"),
    ("silal_grille_panel_wall", "wall", "silal_grille_panel", "minecraft:block/chiseled_polished_blackstone@#7a5c4c", "Silal Grille Panel Wall"),
    ("station_tile", "cube", "minecraft:smooth_stone", "minecraft:block/smooth_stone@#aeb4b8", "Station Tile"),
    ("station_tile_slab", "slab", "station_tile", "createevenmorerecipes:block/decor/station_tile", "Station Tile Slab"),
    ("station_tile_stairs", "stairs", "station_tile", "createevenmorerecipes:block/decor/station_tile", "Station Tile Stairs"),
    ("hazard_tile", "cube", "minecraft:smooth_stone", "minecraft:block/smooth_stone@#e0b93c", "Hazard Platform Tile"),
    ("hazard_tile_slab", "slab", "hazard_tile", "createevenmorerecipes:block/decor/hazard_tile", "Hazard Platform Tile Slab"),
    ("station_brick", "cube", "minecraft:stone", "minecraft:block/stone_bricks@#8c5b43", "Station Bricks"),
    ("station_brick_slab", "slab", "station_brick", "createevenmorerecipes:block/decor/station_brick", "Station Brick Slab"),
    ("station_brick_stairs", "stairs", "station_brick", "createevenmorerecipes:block/decor/station_brick", "Station Brick Stairs"),
    ("station_brick_wall", "wall", "station_brick", "createevenmorerecipes:block/decor/station_brick", "Station Brick Wall"),
    ("platform_pillar", "pillar", "minecraft:smooth_stone", "minecraft:block/quartz_pillar@#4a6f63|minecraft:block/quartz_pillar_top@#4a6f63", "Platform Pillar"),
]

SHAPES = {"cube": "Block::new", "pillar": "RotatedPillarBlock::new", "stairs": None, "slab": "SlabBlock::new",
          "wall": "WallBlock::new"}
PLURAL = {"stairs": "stairs", "slab": "slabs", "wall": "walls"}
MANIFEST = Path(__file__).resolve().parent / "manifest.json"
JAVA = ROOT / "src/main/java/com/more_recipes/even_more_recipes/decor/GeneratedDecor.java"


def tags(shape, tool):
    out = [("block", "minecraft", "mineable/" + tool)]
    if shape in PLURAL:
        out += [(kind, "minecraft", PLURAL[shape]) for kind in ("block", "item")]
    return out


def tag_file(kind, ns, name):
    return str(ROOT / "src/main/resources/data" / ns / "tags" / kind / (name + ".json"))


def texture(spec, bid, suffix, files):
    """The model's texture id for `spec`, writing the recoloured PNG if it asks for one."""
    if "@" not in spec:
        return spec
    source, colour = spec.split("@")
    ns, path = source.split(":")
    load = {"minecraft": wc.minecraft_texture, "create": wc.create_texture}[ns]
    mid = tuple(int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    ramp = [(0.0, tuple(c * 45 // 100 for c in mid)), (0.5, mid), (1.0, tuple(c + (255 - c) * 40 // 100 for c in mid))]
    name = "block/decor/" + bid + suffix
    wc.save_texture(name, wc.recolour(load(path), ramp))
    files.append(ASSETS / "textures" / (name + ".png"))
    return "%s:%s" % (MOD, name)


def vanilla_state(shape, replacements):
    """A vanilla stone brick blockstate with its model ids swapped for ours."""
    text = wc.open_zip(wc.CLIENT_JAR).read("assets/minecraft/blockstates/stone_brick_%s.json" % shape).decode()
    for old, new in replacements:
        text = text.replace('"minecraft:block/%s' % old, '"' + new)
    return json.loads(text)


def block(bid, shape, source, tex, files):
    """Writes one block's asset and data files, appending each path to `files`."""
    ref = "%s:block/%s" % (MOD, bid)

    def put(path, obj):
        write_json(path, obj)
        files.append(path)

    def model(suffix, parent, textures):
        put(ASSETS / ("models/block/%s%s.json" % (bid, suffix)), {"parent": "minecraft:block/" + parent, "textures": textures})

    state = None
    item = ref
    if shape == "pillar":
        side, end = (texture(t, bid, s, files) for t, s in zip(tex.split("|"), ("_side", "_end")))
        model("", "cube_column", {"end": end, "side": side})
        model("_horizontal", "cube_column_horizontal", {"end": end, "side": side})
        flat = ref + "_horizontal"
        state = {"variants": {"axis=x": {"model": flat, "x": 90, "y": 90}, "axis=y": {"model": ref},
                              "axis=z": {"model": flat, "x": 90}}}
    else:
        tex = texture(tex, bid, "", files)
        sides = {"bottom": tex, "side": tex, "top": tex}
        if shape == "cube":
            model("", "cube_all", {"all": tex})
            state = {"variants": {"": {"model": ref}}}
        elif shape == "stairs":
            for suffix, parent in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
                model(suffix, parent, sides)
            state = vanilla_state("stairs", [("stone_brick_stairs", ref)])
        elif shape == "slab":
            model("", "slab", sides)
            model("_top", "slab_top", sides)
            model("_double", "cube_all", {"all": tex})
            state = vanilla_state("slab", [("stone_brick_slab", ref), ("stone_bricks", ref + "_double")])
        elif shape == "wall":
            for suffix, parent in (("_post", "template_wall_post"), ("_side", "template_wall_side"),
                                   ("_side_tall", "template_wall_side_tall"), ("_inventory", "wall_inventory")):
                model(suffix, parent, {"wall": tex})
            state = vanilla_state("wall", [("stone_brick_wall", ref)])
            item = ref + "_inventory"
    put(ASSETS / ("blockstates/%s.json" % bid), state)

    item_model(bid, item)
    loot(bid, "slab" if shape == "slab" else "self")
    recipe = DATA / ("recipe/stonecutting/decor/%s.json" % bid)
    cutting(recipe, source, bid, 2 if shape == "slab" else 1)
    files += [ASSETS / ("models/item/%s.json" % bid), DATA / ("loot_table/blocks/%s.json" % bid), recipe]


def java(specs):
    lines = []
    for bid, shape, like in specs:
        factory = SHAPES[shape] or "p -> new StairBlock(Blocks.%s.defaultBlockState(), p)" % like
        lines.append('        add("%s", %s, Blocks.%s);' % (bid, factory, like))
    return """package com.more_recipes.even_more_recipes.decor;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredItem;

/** Generated by tools/decor/gen_decor.py: never edit by hand, add a line to its BLOCKS list instead. */
public final class GeneratedDecor {

    private static final List<DeferredItem<BlockItem>> ITEMS = new ArrayList<>();

    static {
%s
    }

    private GeneratedDecor() {}

    private static void add(String id, Function<BlockBehaviour.Properties, Block> factory, Block like) {
        ITEMS.add(CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(
            CreateEvenMoreRecipes.BLOCKS.registerBlock(id, factory, BlockBehaviour.Properties.ofFullCopy(like))));
    }

    /** Loading the class registers everything above. */
    public static void init() {}

    public static List<ItemStack> tabItems() {
        return ITEMS.stream().map(DeferredItem::toStack).toList();
    }
}
""" % "\n".join(lines)


def main():
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    new, names, specs = {}, {}, []
    for bid, shape, source, tex, name, *rest in BLOCKS:
        opts = rest[0] if rest else {}
        like, tool = opts.get("like", "ANDESITE"), opts.get("tool", "pickaxe")
        if shape not in SHAPES:
            sys.exit("%s: unknown shape %r" % (bid, shape))
        if bid in new:
            sys.exit("%s is listed twice" % bid)
        if bid not in old and (ASSETS / ("blockstates/%s.json" % bid)).exists():
            sys.exit("%s is already a block of the mod; pick another id" % bid)
        files = []
        block(bid, shape, source, tex, files)
        new[bid] = {"shape": shape, "tool": tool, "files": [str(f.relative_to(ROOT)) for f in files]}
        names["block.%s.%s" % (MOD, bid)] = name
        specs.append((bid, shape, like))

    # Whatever an earlier run wrote and this one did not
    kept = {f for entry in new.values() for f in entry["files"]}
    for bid, entry in old.items():
        for f in set(entry["files"]) - kept:
            (ROOT / f).unlink(missing_ok=True)
        wanted = tags(new[bid]["shape"], new[bid]["tool"]) if bid in new else []
        for tag in tags(entry["shape"], entry["tool"]):
            if tag not in wanted:
                tag_add.main(["--rm", tag_file(*tag), "%s:%s" % (MOD, bid)])

    added = {}
    for bid, entry in new.items():
        for tag in tags(entry["shape"], entry["tool"]):
            added.setdefault(tag, []).append("%s:%s" % (MOD, bid))
    for tag, ids in added.items():
        tag_add.main([tag_file(*tag), *ids])

    gone = ["block.%s.%s" % (MOD, b) for b in old if b not in new]
    pairs = ["%s=%s" % p for p in names.items()]
    if gone or pairs:
        lang_add.main(pairs + (["--rm", *gone] if gone else []))

    JAVA.parent.mkdir(parents=True, exist_ok=True)
    JAVA.write_text(java(specs))
    if new:
        MANIFEST.write_text(json.dumps(new, indent=2) + "\n")
    else:
        MANIFEST.unlink(missing_ok=True)
    print("%d decor blocks, %d removed" % (len(new), len(gone)))


if __name__ == "__main__":
    main()
