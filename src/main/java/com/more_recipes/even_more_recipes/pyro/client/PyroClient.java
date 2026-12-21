package com.more_recipes.even_more_recipes.pyro.client;

import com.more_recipes.even_more_recipes.pyro.Pyro;
import com.more_recipes.even_more_recipes.workshop.client.SpinningPartRenderer;

import dev.engine_room.flywheel.lib.model.baked.PartialModel;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client side of Pyro: the spinning flywheel of the Fuel Briquette Press. */
public final class PyroClient {

    public static final PartialModel FLYWHEEL = SpinningPartRenderer.partial("fuel_briquette_press/flywheel");

    private PyroClient() {}

    /** From {@code FrontierClient.init}, during client mod construction (partials must exist before models load). */
    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(PyroClient::registerRenderers);
        modEventBus.addListener(PyroClient::registerVisuals);
    }

    private static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        SpinningPartRenderer.register(event, Pyro.BRIQUETTE_PRESS.type().get(), FLYWHEEL);
    }

    private static void registerVisuals(FMLClientSetupEvent event) {
        SpinningPartRenderer.visual(Pyro.BRIQUETTE_PRESS.type().get(), FLYWHEEL);
    }
}
