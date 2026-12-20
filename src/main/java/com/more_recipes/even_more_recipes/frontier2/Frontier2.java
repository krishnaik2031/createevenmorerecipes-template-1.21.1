package com.more_recipes.even_more_recipes.frontier2;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.frontier2.fibre.Fibre;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;

/**
 * Hub of the Frontier + Workshop expansion (guide {@code guide/systems/frontier-workshop.md}, plan memory
 * {@code frontier-workshop-plan}). Hooked from {@code Frontier} with one line per method; every chat registers in its own
 * sub-holder (chat 1: {@link Fibre}, package {@code frontier2/fibre/}) and adds ONE line per method here. The fluids are
 * {@link Frontier2Fluids} (generated); their buckets reach the creative tab through {@code FluidExpansion.tabItems}.
 */
public final class Frontier2 {

    private Frontier2() {}

    public static void init() {
        Frontier2Fluids.init();
        Fibre.init(); // chat 1
        // one line per chat sub-holder: Xxx.init();
    }

    /** In {@code commonSetup}'s {@code enqueueWork}: stress values, fuels, Display Sources. */
    public static void commonSetup() {
        Fibre.commonSetup(); // chat 1
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        Fibre.registerCapabilities(event); // chat 1
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        items.addAll(Fibre.tabItems()); // chat 1
        return items;
    }
}
