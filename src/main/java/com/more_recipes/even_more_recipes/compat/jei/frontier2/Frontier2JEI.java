package com.more_recipes.even_more_recipes.compat.jei.frontier2;

import java.util.List;

import com.more_recipes.even_more_recipes.frontier2.fibre.Fibre;
import com.more_recipes.even_more_recipes.frontier2.fibre.FibreCrops;
import com.more_recipes.even_more_recipes.frontier2.fibre.RettingRecipe;
import com.more_recipes.even_more_recipes.frontier2.fibre.SpinningRecipe;
import com.more_recipes.even_more_recipes.frontier2.textile.CobblingRecipe;
import com.more_recipes.even_more_recipes.frontier2.textile.RopeWalkRecipe;
import com.more_recipes.even_more_recipes.frontier2.textile.Textile;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of the Frontier + Workshop expansion: the categories of its machines and the info pages
 * ({@code createevenmorerecipes.info.frontier2.<id>}). Hooked from {@code FrontierJEI}; every chat adds one line per method.
 */
public final class Frontier2JEI {

    private static final String KEY = "createevenmorerecipes.info.frontier2.";

    private Frontier2JEI() {}

    public static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // chat 1: fibre
        categories.add(GridCategory.create(RettingRecipe.class, Fibre.RETTING, Fibre.RETTING_TANK.block()::get, "retting"));
        categories.add(GridCategory.create(SpinningRecipe.class, Fibre.SPINNING, Fibre.SPINNING_WHEEL.block()::get, "spinning"));
        // chat 2: textiles and cobbler
        categories.add(GridCategory.create(RopeWalkRecipe.class, Textile.ROPE_WALKING, Textile.ROPE_WALK.block()::get, "rope_walking"));
        categories.add(GridCategory.create(CobblingRecipe.class, Textile.COBBLING, Textile.COBBLER_BENCH.block()::get, "cobbling"));
    }

    public static void registerRecipes(IRecipeRegistration registration) {
        // chat 1: fibre
        for (FibreCrops.Crop crop : FibreCrops.CROPS) {
            info(registration, crop.seed().get().getDefaultInstance(), "fibre_seeds");
            info(registration, crop.produce().toStack(), crop.id());
        }
        info(registration, Fibre.RETTING_TANK.stack(), "retting_tank");
        info(registration, Fibre.SPINNING_WHEEL.stack(), "spinning_wheel");
        info(registration, Fibre.RETTED_FLAX.toStack(), "retted_fibre");
        info(registration, Fibre.RETTED_HEMP.toStack(), "retted_fibre");
        info(registration, Fibre.LINEN_THREAD.toStack(), "thread");
        info(registration, Fibre.HEMP_TWINE.toStack(), "thread");
        info(registration, Fibre.WOOL_YARN.toStack(), "thread");
        // chat 2: textiles and cobbler
        info(registration, Textile.ROPE_WALK.stack(), "rope_walk");
        info(registration, Textile.COBBLER_BENCH.stack(), "cobbler_bench");
        for (var cloth : List.of(Textile.LINEN_CLOTH, Textile.HEMP_CLOTH, Textile.WOOL_CLOTH))
            info(registration, cloth.toStack(), "cloth");
        info(registration, Textile.SAILCLOTH.toStack(), "sailcloth");
        info(registration, Textile.TARRED_ROPE.toStack(), "tarred_rope");
        info(registration, Textile.ROPE_COIL.asItem().getDefaultInstance(), "rope_coil");
        info(registration, Textile.ROPE_LADDER.asItem().getDefaultInstance(), "rope_ladder");
        info(registration, Textile.CURTAINS.get(net.minecraft.world.item.DyeColor.WHITE).asItem().getDefaultInstance(), "curtain");
        info(registration, Textile.RUGS.get(net.minecraft.world.item.DyeColor.WHITE).asItem().getDefaultInstance(), "rug");
        info(registration, Textile.HAMMOCK.asItem().getDefaultInstance(), "hammock");
        info(registration, Textile.BUNTING.asItem().getDefaultInstance(), "bunting");
        info(registration, Textile.LEATHER_STRAP.toStack(), "leather_strap");
        info(registration, Textile.LEATHER_BELT.toStack(), "leather_belt");
        info(registration, Textile.HARDENED_LEATHER.toStack(), "hardened_leather");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String page) {
        registration.addItemStackInfo(stack, Component.translatable(KEY + page));
    }
}
