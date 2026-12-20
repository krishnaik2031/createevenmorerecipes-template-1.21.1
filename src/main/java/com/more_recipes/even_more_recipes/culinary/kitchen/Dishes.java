package com.more_recipes.even_more_recipes.culinary.kitchen;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and kitchen ingredients of Culinary chat 2 (bakery, fryer, noodles, plated meals). The table is mirrored by
 * {@code tools/culinary/culinary_table.py} ({@code DISHES}, {@code INGREDIENTS}), which writes the textures, models,
 * lang and the tags {@code culinary_foods} / {@code culinary_ingredients}; {@code tools/check_food.py} compares both.
 * Dishes are plain foods (nutrition, saturation modifier): the variety bonus of chat 1 does the rest. Ingredients are
 * plain items that only machines and recipes use; nothing turns a dish or an ingredient back into a crop or a seed.
 */
public final class Dishes {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    // Brick Oven
    public static final DeferredItem<Item> BAGUETTE = dish("baguette", 5, 0.6f);
    public static final DeferredItem<Item> CROISSANT = dish("croissant", 4, 0.5f);
    public static final DeferredItem<Item> GARLIC_BREAD = dish("garlic_bread", 6, 0.7f);
    public static final DeferredItem<Item> CINNAMON_ROLL = dish("cinnamon_roll", 6, 0.6f);
    public static final DeferredItem<Item> BERRY_MUFFIN = dish("berry_muffin", 5, 0.4f);
    public static final DeferredItem<Item> CHOCOLATE_MUFFIN = dish("chocolate_muffin", 6, 0.5f);
    public static final DeferredItem<Item> VANILLA_CUPCAKE = dish("vanilla_cupcake", 5, 0.5f);
    public static final DeferredItem<Item> CARROT_CAKE_SLICE = dish("carrot_cake_slice", 7, 0.6f);
    public static final DeferredItem<Item> FLATBREAD = dish("flatbread", 4, 0.5f);
    public static final DeferredItem<Item> PRETZEL = dish("pretzel", 3, 0.4f);
    public static final DeferredItem<Item> CORNBREAD = dish("cornbread", 6, 0.6f);
    public static final DeferredItem<Item> PIZZA_MARGHERITA = dish("pizza_margherita", 10, 0.8f);
    public static final DeferredItem<Item> MEAT_PIZZA = dish("meat_pizza", 12, 0.8f);
    public static final DeferredItem<Item> VEGGIE_PIZZA = dish("veggie_pizza", 10, 0.8f);
    public static final DeferredItem<Item> APPLE_PIE = dish("apple_pie", 8, 0.7f);
    public static final DeferredItem<Item> BERRY_PIE = dish("berry_pie", 8, 0.7f);
    public static final DeferredItem<Item> CHICKEN_POT_PIE = dish("chicken_pot_pie", 10, 0.8f);
    // Deep Fryer
    public static final DeferredItem<Item> FRENCH_FRIES = dish("french_fries", 5, 0.4f);
    public static final DeferredItem<Item> ONION_RINGS = dish("onion_rings", 4, 0.4f);
    public static final DeferredItem<Item> FRIED_CHICKEN = dish("fried_chicken", 8, 0.8f);
    public static final DeferredItem<Item> SPICY_FRIED_CHICKEN = dish("spicy_fried_chicken", 9, 0.8f);
    public static final DeferredItem<Item> FRIED_FISH = dish("fried_fish", 7, 0.7f);
    public static final DeferredItem<Item> TEMPURA_VEGETABLES = dish("tempura_vegetables", 5, 0.5f);
    public static final DeferredItem<Item> DOUGHNUT = dish("doughnut", 5, 0.5f);
    public static final DeferredItem<Item> CHURRO = dish("churro", 5, 0.5f);
    public static final DeferredItem<Item> CORN_FRITTER = dish("corn_fritter", 4, 0.4f);
    public static final DeferredItem<Item> SPRING_ROLL = dish("spring_roll", 6, 0.5f);
    public static final DeferredItem<Item> GYOZA = dish("gyoza", 7, 0.6f);
    // Pressure Cooker
    public static final DeferredItem<Item> PASTA = dish("pasta", 4, 0.5f);
    public static final DeferredItem<Item> RAMEN_NOODLES = dish("ramen_noodles", 5, 0.5f);
    public static final DeferredItem<Item> RICE_NOODLES = dish("rice_noodles", 4, 0.5f);
    public static final DeferredItem<Item> COOKED_RICE = dish("cooked_rice", 4, 0.5f);
    public static final DeferredItem<Item> STEAMED_DUMPLING = dish("steamed_dumpling", 6, 0.6f);
    // Plating Station
    public static final DeferredItem<Item> SPAGHETTI_BOLOGNESE = dish("spaghetti_bolognese", 14, 0.8f);
    public static final DeferredItem<Item> RAMEN_BOWL = dish("ramen_bowl", 14, 0.8f);
    public static final DeferredItem<Item> FISH_AND_CHIPS = dish("fish_and_chips", 14, 0.8f);
    public static final DeferredItem<Item> BURGER = dish("burger", 14, 0.8f);
    public static final DeferredItem<Item> FRIED_RICE = dish("fried_rice", 12, 0.8f);
    public static final DeferredItem<Item> SUSHI_PLATTER = dish("sushi_platter", 12, 0.8f);
    public static final DeferredItem<Item> CHICKEN_SALAD = dish("chicken_salad", 11, 0.7f);
    public static final DeferredItem<Item> GARDEN_SALAD = dish("garden_salad", 10, 0.7f);
    public static final DeferredItem<Item> CHICKEN_CURRY = dish("chicken_curry", 15, 0.9f);
    public static final DeferredItem<Item> ROAST_DINNER = dish("roast_dinner", 16, 0.9f);
    public static final DeferredItem<Item> FULL_BREAKFAST = dish("full_breakfast", 14, 0.8f);
    public static final DeferredItem<Item> DUMPLING_PLATTER = dish("dumpling_platter", 12, 0.7f);

    // Ingredients
    public static final DeferredItem<Item> RISEN_DOUGH = ingredient("risen_dough");
    public static final DeferredItem<Item> SWEET_DOUGH = ingredient("sweet_dough");
    public static final DeferredItem<Item> RICH_DOUGH = ingredient("rich_dough");
    public static final DeferredItem<Item> CINNAMON_DOUGH = ingredient("cinnamon_dough");
    public static final DeferredItem<Item> PIZZA_BASE = ingredient("pizza_base");
    public static final DeferredItem<Item> PIE_CRUST = ingredient("pie_crust");
    public static final DeferredItem<Item> RAW_PASTA = ingredient("raw_pasta");
    public static final DeferredItem<Item> RAW_RAMEN = ingredient("raw_ramen");
    public static final DeferredItem<Item> RAW_RICE_NOODLES = ingredient("raw_rice_noodles");
    public static final DeferredItem<Item> DUMPLING_WRAPPER = ingredient("dumpling_wrapper");
    public static final DeferredItem<Item> TOMATO_SAUCE = ingredient("tomato_sauce");
    public static final DeferredItem<Item> DINNER_PLATE = ingredient("dinner_plate");

    private Dishes() {}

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
