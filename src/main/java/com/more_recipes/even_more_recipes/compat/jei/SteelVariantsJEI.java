package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.frontier2.GridCategory;
import com.more_recipes.even_more_recipes.steelvariants.AnnealingRecipe;
import com.more_recipes.even_more_recipes.steelvariants.SteelVariants;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** JEI of Steel Variants: the Annealing category and the info pages of the Annealer and the casing sets. */
final class SteelVariantsJEI {

    private static final String KEY = "createevenmorerecipes.info.steel_variants.";

    private SteelVariantsJEI() {}

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        categories.add(GridCategory.create(AnnealingRecipe.class, SteelVariants.ANNEALING,
            SteelVariants.ALLOY_ANNEALER.block()::get, "annealing"));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        registration.addItemStackInfo(SteelVariants.ALLOY_ANNEALER.stack(), Component.translatable(KEY + "alloy_annealer"));
        registration.addItemStackInfo(SteelVariants.SETS.stream().map(s -> new ItemStack(s.casing.get())).toList(),
            Component.translatable(KEY + "casing"));
    }

    static void registerCatalysts(IRecipeCatalystRegistration registration) {
        // the category registers its own catalyst
    }
}
