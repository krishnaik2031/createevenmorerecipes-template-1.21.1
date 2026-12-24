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
 * with all tiers as catalysts, one info page for the plain and Compressed machine
 * ({@code createevenmorerecipes.info.machine.<id>}) and the Supercompressed one's own, which its generator writes.
 */
final class MachineKitJEI {

    private static final String INFO = "createevenmorerecipes.info.machine.";
    private static final String SUPER_INFO = "createevenmorerecipes.info.supercompressed.";

    private MachineKitJEI() {}

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        for (MachineKit.Tiers tiers : MachineKit.all())
            categories.add(GridCategory.create(KitRecipe.class, tiers.recipeType(), tiers.layout().heated(), tiers.plain().block(), tiers.recipeName(),
                tiers.compressed().block(), tiers.supercompressed().block()));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        for (MachineKit.Tiers tiers : MachineKit.all()) {
            registration.addItemStackInfo(tiers.plain().stack(), Component.translatable(INFO + tiers.id()));
            registration.addItemStackInfo(tiers.compressed().stack(), Component.translatable(INFO + tiers.id()));
            registration.addItemStackInfo(tiers.supercompressed().stack(),
                Component.translatable(SUPER_INFO + "supercompressed_" + tiers.id()));
        }
    }
}
