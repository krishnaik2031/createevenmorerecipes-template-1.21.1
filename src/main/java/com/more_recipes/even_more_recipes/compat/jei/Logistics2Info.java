package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.logistics2.Logistics2;
import com.more_recipes.even_more_recipes.logistics_node.LogisticsNodes;

import mezz.jei.api.constants.VanillaTypes;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;

/** JEI info pages for Logistics II chat 1. */
public final class Logistics2Info {

    private Logistics2Info() {}

    public static void register(IRecipeRegistration reg) {
        addInfo(reg, Logistics2.PRIORITY_LINK_ITEM.get(), "createevenmorerecipes.info.logistics2.priority_link");
        addInfo(reg, Logistics2.RESERVE_LINK_ITEM.get(), "createevenmorerecipes.info.logistics2.reserve_link");
        addInfo(reg, Logistics2.STOCK_SENSOR_ITEM.get(), "createevenmorerecipes.info.logistics2.stock_sensor");
        addInfo(reg, Logistics2.SORTING_MANIFOLD_ITEM.get(), "createevenmorerecipes.info.logistics2.sorting_manifold");
        addInfo(reg, LogisticsNodes.SWITCH_ITEM.get(), "createevenmorerecipes.info.logistics2.switch_node");
        addInfo(reg, LogisticsNodes.BALANCER_ITEM.get(), "createevenmorerecipes.info.logistics2.balancer_node");
    }

    private static void addInfo(IRecipeRegistration reg, ItemLike item, String key) {
        reg.addIngredientInfo(new ItemStack(item), VanillaTypes.ITEM_STACK, Component.translatable(key));
    }
}
