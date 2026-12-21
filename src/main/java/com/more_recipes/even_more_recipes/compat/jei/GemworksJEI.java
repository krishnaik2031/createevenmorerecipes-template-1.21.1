package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.gemworks.GemworksCategory;
import com.more_recipes.even_more_recipes.gemworks.Gemworks;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

/**
 * JEI pages of Gemworks (lab gems). {@link CreateEvenMoreRecipesJEI} calls each method once; every chat adds ONE line per
 * method under its own comment. Title lang key {@code createevenmorerecipes.recipe.<id>}; info keys
 * {@code createevenmorerecipes.info.gemworks.*}.
 */
public final class GemworksJEI {

    private GemworksJEI() {}

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // Chat 1 Lab Diamond
        categories.add(GemworksCategory.hpht());
        categories.add(GemworksCategory.cvd());
    }

    /** Info pages and extra recipes. */
    static void registerRecipes(IRecipeRegistration registration) {
        // Chat 1 Lab Diamond
        GemworksCategory.registerInfo(registration);
        info(registration, Gemworks.GRAPHITE.toStack(), "graphite");
        info(registration, Gemworks.GRAPHITE_BLOCK_ITEM.toStack(), "graphite");
        info(registration, Gemworks.INDUSTRIAL_DIAMOND_GRIT.toStack(), "grit");
        info(registration, Gemworks.DIAMOND_SEED_PLATE.toStack(), "seed_plate");
        info(registration, Gemworks.LAB_ROUGH_DIAMOND.toStack(), "lab_rough_diamond");
        info(registration, Gemworks.FLAWLESS_LAB_ROUGH_DIAMOND.toStack(), "lab_rough_diamond");
        info(registration, Gemworks.DIAMOND_SANDPAPER.toStack(), "diamond_sandpaper");
    }

    private static void info(IRecipeRegistration registration, net.minecraft.world.item.ItemStack stack, String key) {
        registration.addItemStackInfo(stack, Component.translatable("createevenmorerecipes.info.gemworks." + key));
    }

    /** Our sandpaper on Create's sandpaper_polishing category (it is a SandPaperItem, so every recipe takes it). */
    static void registerCatalysts(IRecipeCatalystRegistration registration) {
        registration.getJeiHelpers()
            .getRecipeType(ResourceLocation.fromNamespaceAndPath("create", "sandpaper_polishing"))
            .ifPresent(type -> registration.addRecipeCatalysts(type, Gemworks.DIAMOND_SANDPAPER.get()));
    }
}
