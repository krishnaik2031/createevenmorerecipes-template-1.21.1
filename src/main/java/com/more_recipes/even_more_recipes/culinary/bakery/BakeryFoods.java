package com.more_recipes.even_more_recipes.culinary.bakery;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and ingredients of Bakery chat 1 (cake slices, batters, sponge layers and toppings). The table is mirrored by
 * {@code tools/culinary/culinary_bakery_table.py} ({@code BAKERY_DISHES}, {@code BAKERY_INGREDIENTS}), which writes the textures, models,
 * lang and the tags {@code culinary_foods} / {@code culinary_ingredients}; {@code tools/check_food.py} compares both. Same rules as
 * {@code Dishes}: plain foods (the Well Fed variety bonus does the rest), plain ingredients, nothing turns food back into an ingredient.
 * The carrot cake's slice is the Brick Oven's existing {@code carrot_cake_slice}, not a new item.
 */
public final class BakeryFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    // slices of the flavour cakes (BakeryCakes)
    public static final DeferredItem<Item> VANILLA_CAKE_SLICE = dish("vanilla_cake_slice", 4, 0.4f);
    public static final DeferredItem<Item> CHOCOLATE_CAKE_SLICE = dish("chocolate_cake_slice", 4, 0.4f);
    public static final DeferredItem<Item> RED_VELVET_CAKE_SLICE = dish("red_velvet_cake_slice", 4, 0.4f);
    public static final DeferredItem<Item> HONEY_CAKE_SLICE = dish("honey_cake_slice", 4, 0.4f);
    public static final DeferredItem<Item> CHEESECAKE_SLICE = dish("cheesecake_slice", 4, 0.4f);
    public static final DeferredItem<Item> STRAWBERRY_CAKE_SLICE = dish("strawberry_cake_slice", 4, 0.4f);
    public static final DeferredItem<Item> BLACK_FOREST_CAKE_SLICE = dish("black_forest_cake_slice", 5, 0.5f);

    // batters (Create Mixer)
    public static final DeferredItem<Item> VANILLA_BATTER = ingredient("vanilla_batter");
    public static final DeferredItem<Item> CHOCOLATE_BATTER = ingredient("chocolate_batter");
    public static final DeferredItem<Item> CARROT_BATTER = ingredient("carrot_batter");
    public static final DeferredItem<Item> RED_VELVET_BATTER = ingredient("red_velvet_batter");
    public static final DeferredItem<Item> HONEY_BATTER = ingredient("honey_batter");

    // sponge layers (Brick Oven)
    public static final DeferredItem<Item> VANILLA_SPONGE = ingredient("vanilla_sponge");
    public static final DeferredItem<Item> CHOCOLATE_SPONGE = ingredient("chocolate_sponge");
    public static final DeferredItem<Item> CARROT_SPONGE = ingredient("carrot_sponge");
    public static final DeferredItem<Item> RED_VELVET_SPONGE = ingredient("red_velvet_sponge");
    public static final DeferredItem<Item> HONEY_SPONGE = ingredient("honey_sponge");

    // toppings
    public static final DeferredItem<Item> SPRINKLES = ingredient("sprinkles");
    public static final DeferredItem<Item> CANDIED_BERRY = ingredient("candied_berry");
    public static final DeferredItem<Item> FONDANT_FLOWER = ingredient("fondant_flower");
    public static final DeferredItem<Item> CHOCOLATE_SHAVINGS = ingredient("chocolate_shavings");
    public static final DeferredItem<Item> CINNAMON_SUGAR = ingredient("cinnamon_sugar");
    public static final DeferredItem<Item> HONEYCOMB_CRUNCH = ingredient("honeycomb_crunch");

    private BakeryFoods() {}

    private static DeferredItem<Item> dish(String id, int nutrition, float saturation) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties()
            .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build()));
        DISH_ITEMS.add(item);
        return item;
    }

    private static DeferredItem<Item> ingredient(String id) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerSimpleItem(id);
        INGREDIENT_ITEMS.add(item);
        return item;
    }

    /** Loading the class registers the items. */
    public static void init() {}

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        for (DeferredItem<Item> item : INGREDIENT_ITEMS)
            items.add(item.toStack());
        for (DeferredItem<Item> item : DISH_ITEMS)
            items.add(item.toStack());
        return items;
    }
}
