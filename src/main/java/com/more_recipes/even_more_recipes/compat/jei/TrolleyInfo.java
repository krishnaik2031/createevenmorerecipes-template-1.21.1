package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.trolley.Trolleys;

import mezz.jei.api.constants.VanillaTypes;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;

/** JEI info pages for the Overhead Trolleys. Numbers copied from Trolleys (8 per line, speeds), the Depot (16) and Station. */
public final class TrolleyInfo {

    private TrolleyInfo() {}

    public static void register(IRecipeRegistration reg) {
        add(reg, Trolleys.RAIL_ITEM.get(), "overhead_rail");
        add(reg, Trolleys.SWITCH_ITEM.get(), "rail_switch");
        add(reg, Trolleys.DEPOT_ITEM.get(), "trolley_depot");
        add(reg, Trolleys.STATION_ITEM.get(), "loading_station");
        add(reg, Trolleys.WHEEL_ITEM.get(), "drive_wheel");
        add(reg, Trolleys.TROLLEY.get(), "trolley");
    }

    private static void add(IRecipeRegistration reg, ItemLike item, String id) {
        reg.addIngredientInfo(new ItemStack(item), VanillaTypes.ITEM_STACK, Component.translatable("createevenmorerecipes.info.trolley." + id));
    }
}
