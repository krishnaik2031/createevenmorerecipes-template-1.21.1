package com.more_recipes.even_more_recipes.steelvariants.client;

import com.more_recipes.even_more_recipes.steelvariants.SteelVariants;
import com.more_recipes.even_more_recipes.util.EncasedCasingClient;
import com.more_recipes.even_more_recipes.workshop.client.SpinningPartRenderer;

import dev.engine_room.flywheel.lib.model.baked.PartialModel;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client side of Steel Variants: casing connectivity of the six sets and the machines' spinning parts. */
public final class SteelVariantsClient {

    /** The Workshop-base machines and the spinning part of each, in {@code SteelVariants.machines()} order. */
    private static final PartialModel[] SPINNING = {
        SpinningPartRenderer.partial("alloy_annealer/drum"), SpinningPartRenderer.partial("pasteuriser/drum"),
        SpinningPartRenderer.partial("hygienic_mixer/paddle"), SpinningPartRenderer.partial("cip_washer/rotor"),
        SpinningPartRenderer.partial("pickling_bath/rack")};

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
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers event) -> {
            var machines = SteelVariants.machines();
            for (int i = 0; i < SPINNING.length; i++)
                SpinningPartRenderer.register(event, machines.get(i).type().get(), SPINNING[i]);
        });
        modEventBus.addListener((FMLClientSetupEvent event) -> {
            var machines = SteelVariants.machines();
            for (int i = 0; i < SPINNING.length; i++)
                SpinningPartRenderer.visual(machines.get(i).type().get(), SPINNING[i]);
        });
    }
}
