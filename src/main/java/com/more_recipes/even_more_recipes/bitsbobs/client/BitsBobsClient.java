package com.more_recipes.even_more_recipes.bitsbobs.client;

import java.util.LinkedHashMap;
import java.util.Map;

import com.more_recipes.even_more_recipes.bitsbobs.BitsBobs;
import com.more_recipes.even_more_recipes.bitsbobs.SprocketDrives;
import com.more_recipes.even_more_recipes.bitsbobs.storage.BitsStorage;
import com.more_recipes.even_more_recipes.workshop.client.SpinningPartRenderer;

import dev.engine_room.flywheel.lib.model.baked.PartialModel;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** The moving part of each Bits & Bobs machine: a rotor (shaft and die wheel) spinning with the shaft below. */
public final class BitsBobsClient {

    private static final Map<String, PartialModel> ROTORS = new LinkedHashMap<>();
    /** Sprocket wheels by drive id (authored along Z). */
    private static final Map<String, PartialModel> WHEELS = new LinkedHashMap<>();

    static {
        for (String id : new String[] {"washer_punch", "cold_header", "thread_roller", "wire_former", "gear_shaper", "ring_roller",
            "bearing_assembler", "micro_moulder", "kitting_bench", "plating_barrel"})
            ROTORS.put(id, SpinningPartRenderer.partial("bitsbobs/" + id + "/rotor"));
        for (SprocketDrives.Tier tier : SprocketDrives.Tier.values())
            WHEELS.put(tier.id(), SpinningPartRenderer.partial("bitsbobs/" + tier.id() + "/wheel"));
    }

    private BitsBobsClient() {}

    /** Must run during client mod construction, before models load. */
    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(BitsBobsClient::registerScreens);
    }

    private static void registerScreens(RegisterMenuScreensEvent event) {
        event.register(BitsStorage.PARTS_CABINET_MENU.get(), PartsCabinetScreen::new);
    }

    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        ROTORS.forEach((id, rotor) -> SpinningPartRenderer.register(event, BitsBobs.MACHINES.get(id).type().get(), rotor));
        WHEELS.forEach((id, wheel) -> SprocketDriveRenderer.registerWheel(event, SprocketDrives.DRIVES.get(id).type().get(), wheel));
    }

    public static void registerVisuals() {
        ROTORS.forEach((id, rotor) -> SpinningPartRenderer.visual(BitsBobs.MACHINES.get(id).type().get(), rotor));
        WHEELS.forEach((id, wheel) -> SprocketDriveRenderer.wheelVisual(SprocketDrives.DRIVES.get(id).type().get(), wheel));
    }
}
