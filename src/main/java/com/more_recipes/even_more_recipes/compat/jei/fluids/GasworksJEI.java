package com.more_recipes.even_more_recipes.compat.jei.fluids;

import java.util.List;

import com.more_recipes.even_more_recipes.fluids.steelb.ChemRecipe;
import com.more_recipes.even_more_recipes.gasworks.Gasworks;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** JEI of the Gas Expansion: the Gas Drying page and the info pages of its blocks. */
public final class GasworksJEI {

    private static final String KEY = "createevenmorerecipes.info.gasworks.";

    private GasworksJEI() {}

    public static void addCategories(List<CreateRecipeCategory<?>> categories) {
        categories.add(ChemCategory.create(ChemRecipe.Kind.GAS_DRYING, Gasworks.DEHYDRATOR.get()));
        categories.add(ChemCategory.create(ChemRecipe.Kind.ISOMERISING, Gasworks.ISOMERISER.get()));
        categories.add(ChemCategory.create(ChemRecipe.Kind.GAS_PYROLYSIS, Gasworks.CARBON_FURNACE.get()));
    }

    public static void register(IRecipeRegistration registration) {
        info(registration, Gasworks.BRONZE_BOOSTER_ITEM.toStack(), "pressure_booster");
        info(registration, Gasworks.STEEL_BOOSTER_ITEM.toStack(), "pressure_booster");
        info(registration, Gasworks.TITANIUM_BOOSTER_ITEM.toStack(), "pressure_booster");
        info(registration, Gasworks.DEHYDRATOR_ITEM.toStack(), "gas_dehydrator");
        info(registration, Gasworks.ISOMERISER_ITEM.toStack(), "isomerisation_unit");
        info(registration, Gasworks.CARBON_FURNACE_ITEM.toStack(), "carbon_black_furnace");
        info(registration, Gasworks.STOVE_ITEM.toStack(), "camp_stove");
        info(registration, Gasworks.CANNER_ITEM.toStack(), "aerosol_canner");
        info(registration, Gasworks.SPRAY_CAN.toStack(), "spray_can");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String id) {
        registration.addItemStackInfo(stack, Component.translatable(KEY + id));
    }
}
