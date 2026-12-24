package com.more_recipes.even_more_recipes.workshop.client;

import com.more_recipes.even_more_recipes.util.BottomShaftRenderer;
import com.more_recipes.even_more_recipes.workshop.machine.kit.MachineKit;

import dev.engine_room.flywheel.lib.visualization.SimpleBlockEntityVisualizer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Client only: the spinning bottom half-shaft of every {@link MachineKit} machine. */
public final class MachineKitClient {

    private MachineKitClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(MachineKitClient::registerRenderers);
        modEventBus.addListener(MachineKitClient::clientSetup);
    }

    private static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        for (MachineKit.Tiers tiers : MachineKit.all())
            for (var machine : tiers.machines())
                event.registerBlockEntityRenderer(machine.type().get(), BottomShaftRenderer::new);
    }

    private static void clientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            for (MachineKit.Tiers tiers : MachineKit.all())
                for (var machine : tiers.machines())
                    SimpleBlockEntityVisualizer.builder(machine.type().get())
                        .factory(BottomShaftRenderer.visual())
                        .skipVanillaRender(be -> true)
                        .apply();
        });
    }
}
