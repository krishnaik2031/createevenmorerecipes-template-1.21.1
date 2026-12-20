package com.more_recipes.even_more_recipes.indlog.client;

import com.more_recipes.even_more_recipes.indlog.IndLog;
import com.simibubi.create.content.logistics.packager.PackagerRenderer;
import com.simibubi.create.content.logistics.packager.PackagerVisual;
import com.simibubi.create.foundation.blockEntity.renderer.SmartBlockEntityRenderer;

import dev.engine_room.flywheel.lib.visualization.SimpleBlockEntityVisualizer;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client registration for Industrial Logistics, called from CreateEvenMoreRecipesClient. */
public final class IndLogClient {

    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        // Also draw the product filter and value boxes (a SmartBlockEntityRenderer).
        event.registerBlockEntityRenderer(IndLog.LINE_FEEDER_BE.get(), PackagerRenderer::new);
        event.registerBlockEntityRenderer(IndLog.FLUID_PRODUCTION_PORT_BE.get(), PackagerRenderer::new);
        // The Shift Timer's value boxes.
        event.registerBlockEntityRenderer(IndLog.SHIFT_TIMER_BE.get(), SmartBlockEntityRenderer::new);
    }

    public static void registerVisuals() {
        SimpleBlockEntityVisualizer.builder(IndLog.LINE_FEEDER_BE.get())
            .factory(PackagerVisual::new)
            .skipVanillaRender(be -> false)
            .apply();
        SimpleBlockEntityVisualizer.builder(IndLog.FLUID_PRODUCTION_PORT_BE.get())
            .factory(PackagerVisual::new)
            .skipVanillaRender(be -> false)
            .apply();
    }

    private IndLogClient() {}
}
