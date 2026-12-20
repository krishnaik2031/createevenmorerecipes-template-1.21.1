package com.more_recipes.even_more_recipes.compat.jei.frontier2;

import java.util.List;

import com.more_recipes.even_more_recipes.frontier2.fibre.Fibre;
import com.more_recipes.even_more_recipes.frontier2.fibre.FibreCrops;
import com.more_recipes.even_more_recipes.frontier2.fibre.RettingRecipe;
import com.more_recipes.even_more_recipes.frontier2.fibre.SpinningRecipe;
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
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String page) {
        registration.addItemStackInfo(stack, Component.translatable(KEY + page));
    }
}
