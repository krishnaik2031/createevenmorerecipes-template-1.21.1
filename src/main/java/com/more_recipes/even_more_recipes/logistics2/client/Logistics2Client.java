package com.more_recipes.even_more_recipes.logistics2.client;

import com.more_recipes.even_more_recipes.logistics2.Logistics2;
import com.simibubi.create.content.redstone.displayLink.LinkBulbRenderer;
import com.simibubi.create.foundation.blockEntity.renderer.SmartBlockEntityRenderer;

import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client registration for Logistics II, called from CreateEvenMoreRecipesClient. */
public final class Logistics2Client {

    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        // The links' glowing bulb, as Create registers it for its own Stock Link.
        event.registerBlockEntityRenderer(Logistics2.PRIORITY_LINK_BE.get(), LinkBulbRenderer::new);
        event.registerBlockEntityRenderer(Logistics2.RESERVE_LINK_BE.get(), LinkBulbRenderer::new);
        // Filter items on the sensor's and manifold's value boxes.
        event.registerBlockEntityRenderer(Logistics2.STOCK_SENSOR_BE.get(), SmartBlockEntityRenderer::new);
        event.registerBlockEntityRenderer(Logistics2.SORTING_MANIFOLD_BE.get(), SmartBlockEntityRenderer::new);
    }

    private Logistics2Client() {}
}
