package com.more_recipes.even_more_recipes.compat.jei.culinary;

import com.more_recipes.even_more_recipes.culinary2.farm.FarmBushes;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmDecor;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmFoods;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmSpices;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of the Culinary II update: info pages ({@code createevenmorerecipes.info.culinary2.<id>}). The crops are covered by
 * {@link CulinaryJEI}'s loop over {@code CulinaryCrops.CROPS} (the Culinary II crops join that list). Called from {@code CulinaryJEI.register}.
 */
public final class Culinary2JEI {

    private Culinary2JEI() {}

    public static void register(IRecipeRegistration registration) {
        for (FarmBushes.Bush bush : FarmBushes.BUSHES) {
            boolean berry = bush.produce().get().components().has(net.minecraft.core.component.DataComponents.FOOD);
            info(registration, bush.cuttings().toStack(), berry ? "berry_bush" : "herb_bush");
            if (berry)
                registration.addItemStackInfo(bush.produce().toStack(), Component.translatable("createevenmorerecipes.info.culinary.food"));
        }
        info(registration, FarmSpices.LARGE_SPICE_RACK_ITEM.toStack(), "large_spice_rack");
        for (ItemStack stack : FarmSpices.tabItems())
            if (!stack.is(FarmSpices.LARGE_SPICE_RACK_ITEM.get()))
                info(registration, stack, "spices");
        for (ItemStack stack : FarmFoods.tabItems())
            info(registration, stack, "staples");
        for (ItemStack stack : FarmDecor.tabItems())
            info(registration, stack, "farm_decor");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String id) {
        registration.addItemStackInfo(stack, Component.translatable("createevenmorerecipes.info.culinary2." + id));
    }
}
