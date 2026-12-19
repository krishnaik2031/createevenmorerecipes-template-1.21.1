package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.industry4.Industry4;
import com.more_recipes.even_more_recipes.industry4.Industry4Kind;
import com.more_recipes.even_more_recipes.utility_alloys.materials.UtilityMetal;
import com.more_recipes.even_more_recipes.utility_alloys.materials.UtilityMetals;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/**
 * JEI of Industry IV: a page per machine ({@link Industry4Category}) and an info page per machine plus one on the Carbon
 * Steel chain. Numbers in the lang text ({@code createevenmorerecipes.info.industry4.*}) are copied from the code and the
 * recipes ({@code tools/industry4/gen_industry4.py} writes both).
 */
final class Industry4JEI {

    private static final String KEY = "createevenmorerecipes.info.industry4.";

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        for (Industry4Kind kind : Industry4Kind.values())
            categories.add(Industry4Category.create(kind));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        for (Industry4Kind kind : Industry4Kind.values())
            registration.addItemStackInfo(List.of(Industry4.machine(kind).stack(), Industry4.compressedMachine(kind).stack()),
                Component.translatable(KEY + kind.id));
        registration.addItemStackInfo(List.of(Industry4.DEGASSED_STEEL_BILLET.toStack(), Industry4.BLISTER_STEEL_BAR.toStack()),
            Component.translatable(KEY + "carbon_steel_chain"));
        registration.addItemStackInfo(List.of(UtilityMetals.get(UtilityMetal.CARBON_STEEL).sheetBlockItem().toStack()),
            Component.translatable(KEY + "carbon_steel_chain"));
        registration.addItemStackInfo(Industry4.parts().stream().map(part -> part.toStack()).toList(),
            Component.translatable(KEY + "carbon_steel_parts"));
        registration.addItemStackInfo(Industry4.castIronParts().stream().map(part -> part.toStack()).toList(),
            Component.translatable(KEY + "cast_iron_parts"));
        registration.addItemStackInfo(Industry4.steelLineParts().stream().map(part -> part.toStack()).toList(),
            Component.translatable(KEY + "steel_line_parts"));
        registration.addItemStackInfo(Industry4.heavyParts().stream().map(part -> part.toStack()).toList(),
            Component.translatable(KEY + "heavy_parts"));
        registration.addItemStackInfo(Industry4.forgeParts().stream().map(part -> part.toStack()).toList(),
            Component.translatable(KEY + "forge_parts"));
    }

    private Industry4JEI() {}
}
