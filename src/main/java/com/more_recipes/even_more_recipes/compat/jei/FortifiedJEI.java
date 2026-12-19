package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.utility_alloys.materials.UtilityMetal;
import com.more_recipes.even_more_recipes.utility_alloys.materials.UtilityMetals;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/** JEI info page of Fortified Steel (text from {@code tools/fortified/gen_fortified.py}, numbers copied from its recipes). */
final class FortifiedJEI {

    static void registerRecipes(IRecipeRegistration registration) {
        UtilityMetals.MetalSet set = UtilityMetals.get(UtilityMetal.FORTIFIED_STEEL);
        registration.addItemStackInfo(List.of(set.ingot().toStack(), set.sheetBlockItem().toStack()), Component.translatable("createevenmorerecipes.info.fortified.fortified_steel"));
    }

    private FortifiedJEI() {}
}
