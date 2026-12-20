package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;

/** JEI pages of the Bits & Bobs update, hooked into {@link FabricationJEI} (one line per method). */
final class BitsBobsJEI {

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // machine id -> its recipe type (the JEI category id): "punching", "cold_heading", "thread_rolling", "wire_forming"
        categories.add(BitsMachineCategory.create("washer_punch", "punching"));
        categories.add(BitsMachineCategory.create("cold_header", "cold_heading"));
        categories.add(BitsMachineCategory.create("thread_roller", "thread_rolling"));
        categories.add(BitsMachineCategory.create("wire_former", "wire_forming"));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        BitsMachineCategory.registerInfo(registration);
    }

    private BitsBobsJEI() {}
}
