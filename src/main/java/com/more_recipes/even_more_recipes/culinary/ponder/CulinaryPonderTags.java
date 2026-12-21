package com.more_recipes.even_more_recipes.culinary.ponder;

import com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder;

import net.createmod.ponder.api.registration.PonderTagRegistrationHelper;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;

/**
 * The "Culinary" Ponder tag (title and description are read by {@code tools/gen_ponder_lang.py}: plain string literals).
 * Called from {@code KineticPonderTags.register}: the mod has one Ponder plugin. The tag screen only shows items that have a
 * scene, so listing an id before its scene is written is harmless.
 */
public final class CulinaryPonderTags {

    public static final ResourceLocation CULINARY = KineticPonder.id("culinary");

    private CulinaryPonderTags() {}

    /** Every item with a Culinary scene: add new ones here as well as in {@link CulinaryPonderScenes}. */
    public static final String[] CULINARY_ITEMS = {
        // crops, tea and grapes, spices
        "tomato_seeds", "rice", "corn_kernels", "onion", "chili_seeds", "lettuce_seeds", "garlic", "cucumber_seeds",
        "vanilla_cuttings", "peppercorns", "tea_cuttings", "grape_cuttings", "spice_rack",
        // kitchen
        "proofing_cabinet", "brick_oven", "noodle_press", "deep_fryer", "plating_station", "dinner_plate",
        // larder
        "confectionery_kettle", "ice_cream_churn", "cheese_cave", "pickling_crock", "canning_line", "empty_can",
        // drinks
        "withering_rack", "tea_press", "coffee_roaster", "espresso_machine", "cocktail_shaker", "soda_fountain",
        // bakery (scenes follow in the Bakery audit chat)
        "decorating_station", "pastry_sheeter", "glazing_rack", "sourdough_crock", "cooling_rack", "chocolate_fountain",
        // Culinary II (scenes follow in its Ponder chat)
        "cold_press", "culturing_crock", "butchers_block", "sausage_stuffer", "bbq_smoker", "wok_station", "soup_pot", "griddle",
        "tortilla_press", "tandoor_oven", "sushi_counter", "sandwich_station", "steamer",
        // the factory, the twins, the pantry and the decor
        "food_factory_controller", "food_factory_casing",
        "compressed_brick_oven", "compressed_deep_fryer", "compressed_noodle_press", "compressed_confectionery_kettle",
        "compressed_ice_cream_churn", "compressed_tea_press", "compressed_coffee_roaster",
        "supercompressed_brick_oven", "supercompressed_deep_fryer", "supercompressed_noodle_press",
        "supercompressed_confectionery_kettle", "supercompressed_ice_cream_churn", "supercompressed_tea_press",
        "supercompressed_coffee_roaster",
        "pantry_cabinet", "food_display_case",
        "dining_table", "dining_chair", "bar_stool", "bistro_table", "plate_setting", "bakery_counter", "market_stall",
        "striped_awning",
    };

    public static void register(PonderTagRegistrationHelper<ResourceLocation> helper) {
        helper.registerTag(CULINARY)
            .addToIndex()
            .item(BuiltInRegistries.ITEM.get(KineticPonder.id("brick_oven")), true, false)
            .title("Culinary")
            .description("Growing crops, baking, frying, sweets, cheese, preserves, tea, coffee, cocktails and bulk cooking in the Food Factory")
            .register();

        var culinary = helper.addToTag(CULINARY);
        for (String item : CULINARY_ITEMS)
            culinary.add(KineticPonder.id(item));
    }
}
