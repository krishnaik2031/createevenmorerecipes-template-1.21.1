package com.more_recipes.even_more_recipes.culinary;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.culinary.crops.CulinaryCrops;
import com.more_recipes.even_more_recipes.culinary.crops.Perennials;
import com.more_recipes.even_more_recipes.culinary.eating.WellFed;
import com.more_recipes.even_more_recipes.culinary.spices.Spices;

import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;

/**
 * Hub of the Culinary update ("A lot more foods and drinks"; guide {@code guide/systems/culinary.md}). One hook line per method
 * in {@code CreateEvenMoreRecipes}, one sub-holder per chat: chat 1 is the crops ({@link CulinaryCrops}, {@link Perennials}),
 * the Well Fed variety bonus ({@link WellFed}) and the spices ({@link Spices}).
 */
public final class Culinary {

    private Culinary() {}

    public static void init() {
        CulinaryCrops.init();
        Perennials.init();
        Spices.init();
    }

    public static void register(IEventBus modEventBus) {
        WellFed.register(modEventBus);
        Spices.register(modEventBus);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        Spices.registerCapabilities(event);
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>(CulinaryCrops.tabItems());
        items.addAll(Perennials.tabItems());
        items.addAll(Spices.tabItems());
        return items;
    }
}
