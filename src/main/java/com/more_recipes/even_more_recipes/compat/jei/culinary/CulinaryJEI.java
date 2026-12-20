package com.more_recipes.even_more_recipes.compat.jei.culinary;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.KitchenCategory;
import com.more_recipes.even_more_recipes.culinary.crops.CulinaryCrops;
import com.more_recipes.even_more_recipes.culinary.crops.Perennials;
import com.more_recipes.even_more_recipes.culinary.kitchen.Dishes;
import com.more_recipes.even_more_recipes.culinary.kitchen.Kitchen;
import com.more_recipes.even_more_recipes.culinary.kitchen.KitchenRecipes;
import com.more_recipes.even_more_recipes.culinary.larder.Larder;
import com.more_recipes.even_more_recipes.culinary.larder.LarderFoods;
import com.more_recipes.even_more_recipes.culinary.larder.LarderRecipes;
import com.more_recipes.even_more_recipes.culinary.spices.Spices;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of the Culinary update: info pages ({@code createevenmorerecipes.info.culinary.<id>}) for the crops (one shared page for
 * every seed, one for every edible produce), the Tea Bush, the Grape Trellis, the spices and the Spice Rack. Hooked from
 * {@code FluidExpansionJEI.register}. Chat 2 adds the five kitchen categories (the Pressure Cooker's page: ingredients, an
 * arrow over the machine, results, and the heat bar for the Brick Oven and the Deep Fryer) and the info pages of the machines
 * and dishes. Chat 3 adds the five larder categories (the Ice Cream Churn's shows no bar: its page says it needs a Cold Plate) and info pages.
 * Later chats add their machines' categories here.
 */
public final class CulinaryJEI {

    private CulinaryJEI() {}

    /** The kitchen stations' categories, from {@code CreateEvenMoreRecipesJEI.registerCategories}. */
    public static void addCategories(List<CreateRecipeCategory<?>> categories) {
        categories.add(KitchenCategory.station(KitchenRecipes.Proofing.class, Kitchen.PROOFING, "proofing",
            Kitchen.PROOFING_CABINET.block(), Kitchen.PROOFING_CABINET::stack, false));
        categories.add(KitchenCategory.station(KitchenRecipes.Baking.class, Kitchen.BAKING, "baking",
            Kitchen.BRICK_OVEN.block(), Kitchen.BRICK_OVEN::stack, true));
        categories.add(KitchenCategory.station(KitchenRecipes.Frying.class, Kitchen.FRYING, "frying",
            Kitchen.DEEP_FRYER.block(), Kitchen.DEEP_FRYER::stack, true));
        categories.add(KitchenCategory.station(KitchenRecipes.NoodlePressing.class, Kitchen.NOODLE_PRESSING, "noodle_pressing",
            Kitchen.NOODLE_PRESS.block(), Kitchen.NOODLE_PRESS::stack, false));
        categories.add(KitchenCategory.station(KitchenRecipes.Plating.class, Kitchen.PLATING, "dish_plating",
            Kitchen.PLATING_STATION.block(), Kitchen.PLATING_STATION::stack, false));
        categories.add(KitchenCategory.station(LarderRecipes.Confectionery.class, Larder.CONFECTIONERY, "confectionery",
            Larder.CONFECTIONERY_KETTLE.block(), Larder.CONFECTIONERY_KETTLE::stack, true));
        categories.add(KitchenCategory.station(LarderRecipes.IceCreamChurning.class, Larder.ICE_CREAM_CHURNING, "ice_cream_churning",
            Larder.ICE_CREAM_CHURN.block(), Larder.ICE_CREAM_CHURN::stack, false));
        categories.add(KitchenCategory.station(LarderRecipes.CheeseAging.class, Larder.CHEESE_AGING, "cheese_aging",
            Larder.CHEESE_CAVE.block(), Larder.CHEESE_CAVE::stack, false));
        categories.add(KitchenCategory.station(LarderRecipes.Pickling.class, Larder.PICKLING, "pickling",
            Larder.PICKLING_CROCK.block(), Larder.PICKLING_CROCK::stack, false));
        categories.add(KitchenCategory.station(LarderRecipes.Canning.class, Larder.CANNING, "canning",
            Larder.CANNING_LINE.block(), Larder.CANNING_LINE::stack, true));
    }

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
        info(registration, Kitchen.PROOFING_CABINET.stack(), "proofing_cabinet");
        info(registration, Kitchen.BRICK_OVEN.stack(), "brick_oven");
        info(registration, Kitchen.DEEP_FRYER.stack(), "deep_fryer");
        info(registration, Kitchen.NOODLE_PRESS.stack(), "noodle_press");
        info(registration, Kitchen.PLATING_STATION.stack(), "plating_station");
        info(registration, Dishes.DINNER_PLATE.toStack(), "dinner_plate");
        for (ItemStack stack : Dishes.tabItems())
            if (!stack.is(Dishes.DINNER_PLATE.get()))
                info(registration, stack, stack.has(net.minecraft.core.component.DataComponents.FOOD) ? "dishes" : "dough");
        info(registration, Larder.CONFECTIONERY_KETTLE.stack(), "confectionery_kettle");
        info(registration, Larder.ICE_CREAM_CHURN.stack(), "ice_cream_churn");
        info(registration, Larder.CHEESE_CAVE.stack(), "cheese_cave");
        info(registration, Larder.PICKLING_CROCK.stack(), "pickling_crock");
        info(registration, Larder.CANNING_LINE.stack(), "canning_line");
        for (ItemStack stack : LarderFoods.tabItems())
            info(registration, stack, stack.has(net.minecraft.core.component.DataComponents.FOOD) ? "dishes" : "larder");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String id) {
        registration.addItemStackInfo(stack, Component.translatable("createevenmorerecipes.info.culinary." + id));
    }
}
