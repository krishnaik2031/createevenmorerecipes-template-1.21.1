package com.more_recipes.even_more_recipes.culinary2;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.culinary2.farm.FarmBushes;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmCrops;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmDecor;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmFoods;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmSpices;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;

/**
 * Hub of the Culinary II update ("Farm, orchard, kitchen and feast"; guide {@code guide/systems/culinary-2.md}), a bolt-on to the
 * Culinary update. Called from {@code Culinary}'s four hook methods. One sub-package per theme: chat 1 is the farm
 * ({@code farm/}: ten crops, three berry bushes, four herbs, four spices, the Large Spice Rack, the staples and the farm decor).
 * The table is {@code tools/culinary2/culinary2_table.py}; {@code tools/check_food2.py} compares it with the Java rows.
 */
public final class Culinary2 {

    private Culinary2() {}

    public static void init() {
        FarmCrops.init();
        FarmBushes.init();
        FarmSpices.init();
        FarmFoods.init();
        FarmDecor.init();
    }

    /** In {@code commonSetup}'s {@code enqueueWork} (nothing yet: chat 1 has no machines). */
    public static void commonSetup() {}

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        FarmSpices.registerCapabilities(event);
    }

    /** Creative-tab items; the new crops are already in {@code CulinaryCrops.tabItems()} (they join its list). */
    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>(FarmBushes.tabItems());
        items.addAll(FarmSpices.tabItems());
        items.addAll(FarmFoods.tabItems());
        items.addAll(FarmDecor.tabItems());
        return items;
    }
}
