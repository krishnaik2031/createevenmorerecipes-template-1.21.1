package com.more_recipes.even_more_recipes.booster.client;

import com.more_recipes.even_more_recipes.booster.BoosterFluids;
import com.more_recipes.even_more_recipes.ore_processing.OreProcessing;
import com.more_recipes.even_more_recipes.ore_processing.client.OreProcessingClient;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

/** Client side of the Booster Fluids update: fluid tints (called from {@code MaintenanceClient}). */
public final class BoosterClient {

    private BoosterClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(BoosterClient::registerFluids);
    }

    private static void registerFluids(RegisterClientExtensionsEvent event) {
        for (OreProcessing.Slurry fluid : BoosterFluids.all())
            OreProcessingClient.registerTinted(event, fluid);
    }
}
