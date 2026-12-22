package com.more_recipes.even_more_recipes.gasworks.client;

import com.more_recipes.even_more_recipes.gasworks.Gasworks;
import com.simibubi.create.content.kinetics.base.ShaftRenderer;
import com.simibubi.create.content.kinetics.base.SingleAxisRotatingVisual;

import dev.engine_room.flywheel.lib.visualization.SimpleBlockEntityVisualizer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** The boosters' spinning shaft. */
public final class GasworksClient {

    private GasworksClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(GasworksClient::registerRenderers);
        modEventBus.addListener(GasworksClient::registerVisuals);
    }

    private static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Gasworks.BOOSTER_BE.get(), ShaftRenderer::new);
    }

    private static void registerVisuals(FMLClientSetupEvent event) {
        event.enqueueWork(() -> SimpleBlockEntityVisualizer.builder(Gasworks.BOOSTER_BE.get())
            .factory(SingleAxisRotatingVisual::shaft)
            .skipVanillaRender(be -> true)
            .apply());
    }
}
