package com.more_recipes.even_more_recipes.compat.jei.trades;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.frontier2.GridCategory;
import com.more_recipes.even_more_recipes.trades.fibre.Fibrecraft;
import com.more_recipes.even_more_recipes.trades.leather.Leathercraft;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of the Trades update: one generic grid category per machine ({@link GridCategory}, title key
 * {@code createevenmorerecipes.recipe.<name>}) and the info pages ({@code createevenmorerecipes.info.trades.<id>}). Hooked from
 * {@code FrontierJEI}; every chat adds one block per method.
 */
public final class TradesJEI {

    private static final String KEY = "createevenmorerecipes.info.trades.";

    private TradesJEI() {}

    public static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // chat 1: fibre
        categories.add(GridCategory.create(Fibrecraft.Carding.class, Fibrecraft.CARDING, Fibrecraft.WOOL_CARDER.block()::get, "carding"));
        categories.add(GridCategory.create(Fibrecraft.Fulling.class, Fibrecraft.FULLING, Fibrecraft.FULLING_MILL.block()::get, "fulling"));
        categories.add(GridCategory.create(Fibrecraft.Knitting.class, Fibrecraft.KNITTING, Fibrecraft.KNITTING_FRAME.block()::get, "knitting"));
        categories.add(GridCategory.create(Fibrecraft.Dyeing.class, Fibrecraft.DYEING, Fibrecraft.DYE_TROUGH.block()::get, "dyeing"));
        categories.add(GridCategory.create(Fibrecraft.Sailmaking.class, Fibrecraft.SAILMAKING, Fibrecraft.SAILMAKERS_BENCH.block()::get, "sailmaking"));
        categories.add(GridCategory.create(Fibrecraft.NetMaking.class, Fibrecraft.NET_MAKING, Fibrecraft.NET_MAKER.block()::get, "net_making"));
        // chat 2: leather and woodcraft
        categories.add(GridCategory.create(Leathercraft.Saddlery.class, Leathercraft.SADDLERY, Leathercraft.SADDLERS_BENCH.block()::get, "saddlery"));
        categories.add(GridCategory.create(Leathercraft.Fleshing.class, Leathercraft.FLESHING, Leathercraft.HIDE_SCRAPER.block()::get, "fleshing"));
        categories.add(GridCategory.create(Leathercraft.BasketWeaving.class, Leathercraft.BASKET_WEAVING, Leathercraft.BASKET_WEAVERS_BENCH.block()::get, "basket_weaving"));
        categories.add(GridCategory.create(Leathercraft.BrushMaking.class, Leathercraft.BRUSH_MAKING, Leathercraft.BRUSH_MAKER.block()::get, "brush_making"));
        categories.add(GridCategory.create(Leathercraft.Wheelwrighting.class, Leathercraft.WHEELWRIGHTING, Leathercraft.WHEELWRIGHTS_BENCH.block()::get, "wheelwrighting"));
        categories.add(GridCategory.create(Leathercraft.Lampwrighting.class, Leathercraft.LAMPWRIGHTING, Leathercraft.LAMPWRIGHTS_BENCH.block()::get, "lampwrighting"));
    }

    public static void registerRecipes(IRecipeRegistration registration) {
        // chat 1: fibre
        info(registration, Fibrecraft.WOOL_CARDER.stack(), "wool_carder");
        info(registration, Fibrecraft.FULLING_MILL.stack(), "fulling_mill");
        info(registration, Fibrecraft.KNITTING_FRAME.stack(), "knitting_frame");
        info(registration, Fibrecraft.DYE_TROUGH.stack(), "dye_trough");
        info(registration, Fibrecraft.SAILMAKERS_BENCH.stack(), "sailmakers_bench");
        info(registration, Fibrecraft.NET_MAKER.stack(), "net_maker");
        info(registration, Fibrecraft.WOOL_ROVING.toStack(), "wool_roving");
        info(registration, Fibrecraft.FELT.toStack(), "felt");
        info(registration, Fibrecraft.FELT_BLOCKS.get(DyeColor.WHITE).get().asItem().getDefaultInstance(), "felt_blocks");
        for (var knit : List.of(Fibrecraft.KNIT_CAP, Fibrecraft.SCARF, Fibrecraft.KNIT_SOCKS))
            info(registration, knit.toStack(), "knitwear");
        info(registration, Fibrecraft.FISHING_NET.toStack(), "fishing_net");
        info(registration, Fibrecraft.CANVAS_TARP.get().asItem().getDefaultInstance(), "canvas_tarp");
        info(registration, Fibrecraft.CARGO_NET.get().asItem().getDefaultInstance(), "cargo_net");
        info(registration, Fibrecraft.SAFETY_NET.get().asItem().getDefaultInstance(), "safety_net");
        // chat 2: leather and woodcraft
        info(registration, Leathercraft.SADDLERS_BENCH.stack(), "saddlers_bench");
        info(registration, Leathercraft.HIDE_SCRAPER.stack(), "hide_scraper");
        info(registration, Leathercraft.BASKET_WEAVERS_BENCH.stack(), "basket_weavers_bench");
        info(registration, Leathercraft.BRUSH_MAKER.stack(), "brush_maker");
        info(registration, Leathercraft.WHEELWRIGHTS_BENCH.stack(), "wheelwrights_bench");
        info(registration, Leathercraft.LAMPWRIGHTS_BENCH.stack(), "lampwrights_bench");
        info(registration, Leathercraft.SCRAPED_HIDE.toStack(), "scraped_hide");
        info(registration, Leathercraft.FAT_SCRAP.toStack(), "fat_scrap");
        info(registration, Leathercraft.WICKER_STRIP.toStack(), "wicker_strip");
        info(registration, Leathercraft.BRISTLE_TUFT.toStack(), "bristle_tuft");
        info(registration, Leathercraft.WOODEN_WHEEL.toStack(), "wooden_wheel");
        info(registration, Leathercraft.SHOD_WHEEL.toStack(), "shod_wheel");
        info(registration, Leathercraft.PAPER_LANTERN.get().asItem().getDefaultInstance(), "paper_lanterns");
        info(registration, Leathercraft.CANDLE_LANTERN.get().asItem().getDefaultInstance(), "paper_lanterns");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String page) {
        registration.addItemStackInfo(stack, Component.translatable(KEY + page));
    }
}
