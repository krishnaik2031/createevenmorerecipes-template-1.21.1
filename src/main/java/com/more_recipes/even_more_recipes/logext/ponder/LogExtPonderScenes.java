package com.more_recipes.even_more_recipes.logext.ponder;

import static com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder.id;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.logext.ponder.scenes.LogExtScenes;

import net.createmod.ponder.api.registration.PonderSceneRegistrationHelper;
import net.minecraft.resources.ResourceLocation;

/**
 * Registers the Logistics Extensions scenes (called from {@code KineticPonderScenes.register}). Structures are written by
 * {@code tools/ponder/logext.py} ({@code ponder/logext/<name>.nbt}), text is read by {@code tools/gen_ponder_lang.py}.
 */
public final class LogExtPonderScenes {

    private LogExtPonderScenes() {}

    private static List<ResourceLocation> plain(String... names) {
        List<ResourceLocation> list = new ArrayList<>();
        for (String name : names)
            list.add(id(name));
        return list;
    }

    public static void register(PonderSceneRegistrationHelper<ResourceLocation> helper) {
        ResourceLocation tag = LogExtPonderTags.LOGEXT;
        helper.forComponents(plain("vault_stack_i", "vault_stack_ii", "vault_stack_iii", "vault_filter", "vault_lock",
                "vault_magnet_i", "vault_magnet_ii", "vault_magnet_iii", "vault_ledger", "vault_label", "vault_void", "vault_tidy",
                "vault_ejector", "vault_overflow"))
            .addStoryBoard("logext/vault", LogExtScenes::vault, tag);
        helper.forComponents(plain("link_filter", "link_reserve", "link_gate", "link_quota", "link_ledger", "link_address",
                "link_alarm"))
            .addStoryBoard("logext/link", LogExtScenes::link, tag);
        helper.forComponents(plain("gauge_gate", "gauge_eco", "gauge_dial", "gauge_output", "gauge_ledger", "gauge_priority",
                "gauge_guard"))
            .addStoryBoard("logext/gauge", LogExtScenes::gauge, tag);
        helper.forComponents(plain("compressed_hub", "readout_gauge"))
            .addStoryBoard("logext/hub", LogExtScenes::hub, tag);
        List<ResourceLocation> copier = plain("extension_copier");
        for (String rack : new String[] {"casing", "plating", "panel", "grate", "vent", "lamp", "pillar", "cabinet"})
            copier.add(id("extension_rack_" + rack));
        helper.forComponents(copier)
            .addStoryBoard("logext/copier", LogExtScenes::copier, tag);
    }
}
