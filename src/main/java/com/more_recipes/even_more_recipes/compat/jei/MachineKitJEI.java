package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.frontier2.GridCategory;
import com.more_recipes.even_more_recipes.workshop.machine.kit.KitRecipe;
import com.more_recipes.even_more_recipes.workshop.machine.kit.MachineKit;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/**
 * JEI of every {@link MachineKit} machine: a {@link GridCategory} (title {@code createevenmorerecipes.recipe.<recipe type>})
 * with both tiers as catalysts, and one info page for both ({@code createevenmorerecipes.info.machine.<id>}).
 */
final class MachineKitJEI {

    private static final String INFO = "createevenmorerecipes.info.machine.";

    private MachineKitJEI() {}

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        for (MachineKit.Tiers tiers : MachineKit.all())
            categories.add(GridCategory.create(KitRecipe.class, tiers.recipeType(), tiers.plain().block(), tiers.recipeName(),
                tiers.compressed().block()));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        for (MachineKit.Tiers tiers : MachineKit.all())
            for (var machine : tiers.machines())
                registration.addItemStackInfo(machine.stack(), Component.translatable(INFO + tiers.id()));
    }
}
