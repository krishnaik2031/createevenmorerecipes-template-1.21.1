package com.more_recipes.even_more_recipes.fluidindustry.ponder;

import com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder;

import net.createmod.ponder.api.registration.PonderTagRegistrationHelper;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;

/**
 * The "Fluid and Industry" Ponder tag (title and description are read by {@code tools/gen_ponder_lang.py}: keep them
 * plain literals). Called from {@code KineticPonderTags.register}.
 */
public final class FluidIndustryPonderTags {

    public static final ResourceLocation FLUID_INDUSTRY = KineticPonder.id("fluid_industry");

    private FluidIndustryPonderTags() {}

    /** Every item with a scene of this update. */
    public static final String[] ITEMS = {
        "river_intake", "compressed_river_intake", "strainer", "compressed_strainer", "flow_regulator",
        "hand_transfer_pump", "drip_feeder",
    };

    public static void register(PonderTagRegistrationHelper<ResourceLocation> helper) {
        helper.registerTag(FLUID_INDUSTRY)
            .addToIndex()
            .item(BuiltInRegistries.ITEM.get(KineticPonder.id("strainer")), true, false)
            .title("Fluid and Industry")
            .description("River intakes, strainers and fittings that meter fluid")
            .register();

        var tag = helper.addToTag(FLUID_INDUSTRY);
        for (String item : ITEMS)
            tag.add(KineticPonder.id(item));
    }
}
