package com.more_recipes.even_more_recipes.compat.jei.culinary;

import com.more_recipes.even_more_recipes.culinary.crops.CulinaryCrops;
import com.more_recipes.even_more_recipes.culinary.crops.Perennials;
import com.more_recipes.even_more_recipes.culinary.spices.Spices;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of the Culinary update: info pages ({@code createevenmorerecipes.info.culinary.<id>}) for the crops (one shared page for
 * every seed, one for every edible produce), the Tea Bush, the Grape Trellis, the spices and the Spice Rack. Hooked from
 * {@code FluidExpansionJEI.register}. Later chats add their machines' categories here.
 */
public final class CulinaryJEI {

    private CulinaryJEI() {}

    public static void register(IRecipeRegistration registration) {
        for (CulinaryCrops.Crop crop : CulinaryCrops.CROPS) {
            if (!crop.selfSeeded())
                info(registration, crop.seed().get().getDefaultInstance(), "seeds");
            else
                info(registration, crop.produce().toStack(), "seeds");
            if (crop.produce().get().components().has(net.minecraft.core.component.DataComponents.FOOD))
                info(registration, crop.produce().toStack(), "food");
        }
        info(registration, Perennials.TEA_CUTTINGS.toStack(), "tea_bush");
        info(registration, Perennials.GRAPE_CUTTINGS.toStack(), "grape_trellis");
        info(registration, Perennials.GRAPES.toStack(), "food");
        info(registration, Spices.SPICE_RACK_ITEM.toStack(), "spice_rack");
        for (ItemStack spice : Spices.tabItems())
            if (!spice.is(Spices.SPICE_RACK_ITEM.get()))
                info(registration, spice, "spices");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String id) {
        registration.addItemStackInfo(stack, Component.translatable("createevenmorerecipes.info.culinary." + id));
    }
}
