package com.more_recipes.even_more_recipes.workshop.screening.client;

import com.more_recipes.even_more_recipes.workshop.screening.Screening;
import com.more_recipes.even_more_recipes.workshop.sifter.client.SifterClient;
import com.more_recipes.even_more_recipes.workshop.sifter.client.SifterRenderer;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

public final class ScreeningClient {

    private ScreeningClient() {}

    public static void init() {}

    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Screening.DECK_SIFTER.type().get(),
            context -> new SifterRenderer(context, SifterClient.SIEVE));
    }

    public static void registerVisuals() {
        SifterClient.visual(Screening.DECK_SIFTER.type().get(), SifterClient.SIEVE);
    }
}
