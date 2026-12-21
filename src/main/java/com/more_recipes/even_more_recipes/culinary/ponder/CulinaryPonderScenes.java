package com.more_recipes.even_more_recipes.culinary.ponder;

import static com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder.id;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.culinary.ponder.scenes.CulinaryBakeryScenes;
import com.more_recipes.even_more_recipes.culinary.ponder.scenes.CulinaryBarScenes;
import com.more_recipes.even_more_recipes.culinary.ponder.scenes.CulinaryScenes;

import net.createmod.ponder.api.registration.PonderSceneRegistrationHelper;
import net.minecraft.resources.ResourceLocation;

/**
 * Registers the Culinary scenes on the registry ids of the items they explain. Called from
 * {@code KineticPonderScenes.register} (checklist in that class's javadoc): structures are written by
 * {@code tools/ponder/culinary.py} (files {@code ponder/culinary/<name>.nbt}), text is read by
 * {@code tools/gen_ponder_lang.py} from {@code culinary/ponder}. Scene ids are prefixed {@code culinary/}.
 */
public final class CulinaryPonderScenes {

    private CulinaryPonderScenes() {}

    /** The Compressed and Supercompressed twin ids of these plain machines (see {@code CulinaryTwins.STATIONS}). */
    private static List<ResourceLocation> withTwins(String... machines) {
        List<ResourceLocation> ids = new ArrayList<>();
        for (String machine : machines) {
            ids.add(id(machine));
            ids.add(id("compressed_" + machine));
            ids.add(id("supercompressed_" + machine));
        }
        return ids;
    }

    /** Only the twins (the Twins and Pantry scene explains them; the plain machines have their own scene). */
    private static List<ResourceLocation> twinsOnly(String... machines) {
        List<ResourceLocation> ids = new ArrayList<>();
        for (String machine : machines) {
            ids.add(id("compressed_" + machine));
            ids.add(id("supercompressed_" + machine));
        }
        return ids;
    }

    private static List<ResourceLocation> plain(String... ids) {
        List<ResourceLocation> list = new ArrayList<>();
        for (String name : ids)
            list.add(id(name));
        return list;
    }

    public static void register(PonderSceneRegistrationHelper<ResourceLocation> helper) {
        ResourceLocation tag = CulinaryPonderTags.CULINARY;
        helper.forComponents(plain("tomato_seeds", "rice", "corn_kernels", "onion", "chili_seeds", "lettuce_seeds", "garlic",
                "cucumber_seeds", "vanilla_cuttings", "peppercorns", "tea_cuttings", "grape_cuttings", "spice_rack"))
            .addStoryBoard("culinary/crops", CulinaryScenes::crops, tag);

        List<ResourceLocation> bakery = withTwins("brick_oven", "noodle_press");
        bakery.add(id("proofing_cabinet"));
        helper.forComponents(bakery)
            .addStoryBoard("culinary/bakery", CulinaryScenes::bakery, tag);

        List<ResourceLocation> fryer = withTwins("deep_fryer");
        fryer.add(id("plating_station"));
        fryer.add(id("dinner_plate"));
        helper.forComponents(fryer)
            .addStoryBoard("culinary/fryer_plating", CulinaryScenes::fryerPlating, tag);

        List<ResourceLocation> sweets = withTwins("confectionery_kettle", "ice_cream_churn");
        sweets.add(id("cheese_cave"));
        helper.forComponents(sweets)
            .addStoryBoard("culinary/sweets_dairy", CulinaryScenes::sweetsDairy, tag);

        helper.forComponents(plain("pickling_crock", "canning_line", "empty_can"))
            .addStoryBoard("culinary/preserves", CulinaryScenes::preserves, tag);

        List<ResourceLocation> tea = withTwins("tea_press", "coffee_roaster");
        tea.add(id("withering_rack"));
        tea.add(id("espresso_machine"));
        helper.forComponents(tea)
            .addStoryBoard("culinary/tea_coffee", CulinaryBarScenes::teaCoffee, tag);

        helper.forComponents(plain("cocktail_shaker", "soda_fountain"))
            .addStoryBoard("culinary/bar", CulinaryBarScenes::bar, tag);

        helper.forComponents(plain("food_factory_controller", "food_factory_casing"))
            .addStoryBoard("culinary/food_factory", CulinaryBarScenes::foodFactory, tag);

        List<ResourceLocation> twins = twinsOnly("brick_oven", "deep_fryer", "noodle_press", "confectionery_kettle",
            "ice_cream_churn", "tea_press", "coffee_roaster");
        twins.addAll(plain("pantry_cabinet", "food_display_case", "dining_table", "dining_chair", "bar_stool", "bistro_table",
            "plate_setting", "bakery_counter", "market_stall", "striped_awning"));
        helper.forComponents(twins)
            .addStoryBoard("culinary/twins_pantry", CulinaryBarScenes::twinsPantry, tag);

        helper.forComponents(withTwins("decorating_station"))
            .addStoryBoard("culinary/decorating", CulinaryBakeryScenes::decorating, tag);

        helper.forComponents(withTwins("pastry_sheeter", "glazing_rack"))
            .addStoryBoard("culinary/pastry", CulinaryBakeryScenes::pastry, tag);

        helper.forComponents(withTwins("sourdough_crock"))
            .addStoryBoard("culinary/sourdough", CulinaryBakeryScenes::sourdough, tag);

        helper.forComponents(withTwins("cooling_rack", "chocolate_fountain"))
            .addStoryBoard("culinary/chocolatier", CulinaryBakeryScenes::chocolatier, tag);

        helper.forComponents(plain("vanilla_cake", "chocolate_cake", "carrot_cake", "red_velvet_cake", "honey_cake", "cheesecake",
                "strawberry_cake", "black_forest_cake", "wedding_cake", "cake_knife", "cake_stand", "cake_dome"))
            .addStoryBoard("culinary/cakes", CulinaryBakeryScenes::cakes, tag);

        List<ResourceLocation> showpieces = plain("birthday_cake", "cupcake_tower", "gingerbread_house", "pinata");
        for (int digit = 0; digit <= 9; digit++)
            showpieces.add(id("number_candle_" + digit));
        helper.forComponents(showpieces)
            .addStoryBoard("culinary/showpieces", CulinaryBakeryScenes::showpieces, tag);
    }
}
