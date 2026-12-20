package com.more_recipes.even_more_recipes.trolley.ponder;

import com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder;

import net.createmod.ponder.api.registration.PonderTagRegistrationHelper;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;

/**
 * The "Overhead Trolleys" Ponder tag (title and description are read by {@code tools/gen_ponder_lang.py}, so keep them as
 * plain string literals). Called from {@code KineticPonderTags.register}: the mod has one Ponder plugin.
 */
public final class TrolleyPonderTags {

    public static final ResourceLocation TROLLEYS = KineticPonder.id("trolleys");

    private TrolleyPonderTags() {}

    /** Every item with a trolley scene: add new ones here as well as in the scene class. */
    public static final String[] ITEMS = {
        "overhead_rail", "bronze_overhead_rail", "steel_overhead_rail", "titanium_overhead_rail", "blazesteel_overhead_rail", "cryosteel_overhead_rail",
        "trolley", "express_trolley", "cargo_crate_trolley", "compressed_trolley", "trolley_depot", "drive_wheel",
        "loading_station", "addressed_station", "package_stop", "trolley_buffer",
        "rail_switch", "signal_block", "rail_booster", "rail_brake", "trolley_detector", "sorting_yard",
    };

    public static void register(PonderTagRegistrationHelper<ResourceLocation> helper) {
        helper.registerTag(TROLLEYS)
            .addToIndex()
            .item(BuiltInRegistries.ITEM.get(KineticPonder.id("trolley")), true, false)
            .title("Overhead Trolleys")
            .description("Ceiling rails, trolleys, stations, switches and signals for moving items and packages")
            .register();

        var tag = helper.addToTag(TROLLEYS);
        for (String item : ITEMS)
            tag.add(KineticPonder.id(item));
    }
}
