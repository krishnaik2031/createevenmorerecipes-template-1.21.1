package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.supply.SupplyChain;
import mezz.jei.api.constants.VanillaTypes;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;

/** JEI info pages of the Supply Chain. Numbers copied from StockKeeperFluidMixin and FluidGauge. */
public final class SupplyInfo {

    private SupplyInfo() {}

    public static void register(IRecipeRegistration reg) {
        addInfo(reg, SupplyChain.FLUID_STOCK_LINK_ITEM.get(), "fluid_stock_link");
        addInfo(reg, SupplyChain.FLUID_MARKER.get(), "fluid_marker");
        addInfo(reg, SupplyChain.DISPENSING_TAP_ITEM.get(), "dispensing_tap");
        addInfo(reg, SupplyChain.TANK_FARM_BOARD_ITEM.get(), "tank_farm_board");
        addInfo(reg, SupplyChain.TRACKING_TABLET.get(), "tracking_tablet");
        addInfo(reg, SupplyChain.SCAN_POST_ITEM.get(), "scan_post");
        addInfo(reg, SupplyChain.LOST_OFFICE_ITEM.get(), "lost_package_office");
    }

    private static void addInfo(IRecipeRegistration reg, ItemLike item, String name) {
        reg.addIngredientInfo(new ItemStack(item), VanillaTypes.ITEM_STACK,
            Component.translatable("createevenmorerecipes.info.supply." + name));
    }
}
