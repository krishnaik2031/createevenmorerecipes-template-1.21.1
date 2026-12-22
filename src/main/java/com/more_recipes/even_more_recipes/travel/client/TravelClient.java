package com.more_recipes.even_more_recipes.travel.client;

import com.more_recipes.even_more_recipes.travel.Travel;

import com.simibubi.create.content.kinetics.base.ShaftRenderer;
import com.simibubi.create.content.kinetics.base.SingleAxisRotatingVisual;
import dev.engine_room.flywheel.lib.visualization.SimpleBlockEntityVisualizer;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import com.more_recipes.even_more_recipes.travel.zip.Ziplines;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client side of the fast travel blocks. */
public final class TravelClient {

    private TravelClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) ->
            event.registerEntityRenderer(Travel.SEAT_ENTITY.get(), RiderSeatRenderer::new));
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) -> {
            event.registerEntityRenderer(Ziplines.RIDE.get(), ZiplineRideRenderer::new);
            event.registerBlockEntityRenderer(Ziplines.ANCHOR_BE.get(), CableAnchorRenderer::new);
            event.registerBlockEntityRenderer(Ziplines.WINCH_BE.get(), ShaftRenderer::new);
        });
        modEventBus.addListener((FMLClientSetupEvent event) -> event.enqueueWork(() ->
            SimpleBlockEntityVisualizer.builder(Ziplines.WINCH_BE.get())
                .factory(SingleAxisRotatingVisual::shaft)
                .skipVanillaRender(be -> true)
                .apply()));
    }
}
