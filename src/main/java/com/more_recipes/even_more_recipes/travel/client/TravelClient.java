package com.more_recipes.even_more_recipes.travel.client;

import com.more_recipes.even_more_recipes.travel.Travel;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client side of the fast travel blocks. */
public final class TravelClient {

    private TravelClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) ->
            event.registerEntityRenderer(Travel.SEAT_ENTITY.get(), RiderSeatRenderer::new));
    }
}
