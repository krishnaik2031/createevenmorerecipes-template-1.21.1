package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.logext.LogExt;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/**
 * JEI info pages of the Logistics Extensions (guide: {@code guide/systems/logistics-extensions.md}). The numbers quoted in
 * the lang text come from {@code VaultStackBlockEntity.MULTIPLIERS} (2 / 4 / 8) and {@code VaultMagnetBlockEntity}
 * (radius 3 / 5 / 8, a scan every 10 ticks, 8 items): change them together.
 */
final class LogExtInfo {

    private static final String KEY = "createevenmorerecipes.info.logext.";

    static void register(IRecipeRegistration registration) {
        Component general1 = Component.translatable(KEY + "general1");
        Component general2 = Component.translatable(KEY + "general2");
        for (LogExt.Entry entry : LogExt.all()) {
            String family = entry.id().replaceAll("_(i|ii|iii)$", "");
            registration.addItemStackInfo(entry.item().toStack(), general1, general2, Component.translatable(KEY + family));
        }
    }

    private LogExtInfo() {}
}
