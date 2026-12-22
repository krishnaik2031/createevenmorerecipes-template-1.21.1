package com.more_recipes.even_more_recipes.steelvariants.client;

import com.more_recipes.even_more_recipes.steelvariants.SteelVariants;
import com.more_recipes.even_more_recipes.util.EncasedCasingClient;
import com.more_recipes.even_more_recipes.workshop.client.SpinningPartRenderer;

import dev.engine_room.flywheel.lib.model.baked.PartialModel;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client side of Steel Variants: casing connectivity of the six sets and the Alloy Annealer's spinning drum. */
public final class SteelVariantsClient {

    public static final PartialModel DRUM = SpinningPartRenderer.partial("alloy_annealer/drum");

    /** Ids of {@code SteelVariants.SETS}, in order (also the texture prefixes). */
    private static final String[] IDS = {"stainless_steel", "electrical_steel", "weathering_steel", "armour_steel", "white_iron", "silal"};

    private SteelVariantsClient() {}

    /** From the client mod constructor. */
    public static void init(IEventBus modEventBus) {
        for (int i = 0; i < IDS.length; i++) {
            var set = SteelVariants.SETS.get(i);
            EncasedCasingClient.init(modEventBus, IDS[i], set.casing, set.shaft, set.cogwheel, set.largeCogwheel,
                set.shaftBe, set.cogwheelBe, set.largeCogwheelBe);
        }
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) ->
            SpinningPartRenderer.register(event, SteelVariants.ALLOY_ANNEALER.type().get(), DRUM));
        modEventBus.addListener((FMLClientSetupEvent event) ->
            SpinningPartRenderer.visual(SteelVariants.ALLOY_ANNEALER.type().get(), DRUM));
    }
}
