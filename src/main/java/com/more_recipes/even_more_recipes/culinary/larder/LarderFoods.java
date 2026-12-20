package com.more_recipes.even_more_recipes.culinary.larder;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and ingredients of Culinary chat 3 (sweets, ice creams, aged cheeses and cured meats, pickles, cans and jams). The table is
 * mirrored by {@code tools/culinary/culinary_table.py} ({@code LARDER_DISHES}, {@code LARDER_INGREDIENTS}), which writes the textures,
 * models, lang and the tags {@code culinary_foods} / {@code culinary_ingredients}; {@code tools/check_food.py} compares both. Same rules
 * as {@code Dishes}: plain foods (the variety bonus of chat 1 does the rest), plain ingredients, nothing turns food back into an ingredient.
 */
public final class LarderFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    // Confectionery Kettle
    public static final DeferredItem<Item> CHOCOLATE_BAR = dish("chocolate_bar", 4, 0.4f);
    public static final DeferredItem<Item> WHITE_CHOCOLATE_BAR = dish("white_chocolate_bar", 4, 0.4f);
    public static final DeferredItem<Item> HARD_CANDY = dish("hard_candy", 2, 0.2f);
    public static final DeferredItem<Item> LOLLIPOP = dish("lollipop", 3, 0.2f);
    public static final DeferredItem<Item> TOFFEE = dish("toffee", 4, 0.3f);
    public static final DeferredItem<Item> CARAMEL_APPLE = dish("caramel_apple", 6, 0.5f);
    public static final DeferredItem<Item> FUDGE = dish("fudge", 5, 0.4f);
    public static final DeferredItem<Item> CHOCOLATE_TRUFFLE = dish("chocolate_truffle", 4, 0.5f);
    public static final DeferredItem<Item> MARSHMALLOW = dish("marshmallow", 3, 0.2f);
    public static final DeferredItem<Item> GUMMY_BEARS = dish("gummy_bears", 4, 0.3f);

    // Ice Cream Churn
    public static final DeferredItem<Item> VANILLA_ICE_CREAM = dish("vanilla_ice_cream", 5, 0.5f);
    public static final DeferredItem<Item> CHOCOLATE_ICE_CREAM = dish("chocolate_ice_cream", 6, 0.5f);
    public static final DeferredItem<Item> BERRY_ICE_CREAM = dish("berry_ice_cream", 5, 0.5f);
    public static final DeferredItem<Item> CARAMEL_ICE_CREAM = dish("caramel_ice_cream", 6, 0.5f);
    public static final DeferredItem<Item> HONEY_ICE_CREAM = dish("honey_ice_cream", 6, 0.5f);
    public static final DeferredItem<Item> POPSICLE = dish("popsicle", 3, 0.3f);
    public static final DeferredItem<Item> SORBET = dish("sorbet", 4, 0.4f);

    // Cheese Cave
    public static final DeferredItem<Item> AGED_CHEDDAR = dish("aged_cheddar", 5, 0.6f);
    public static final DeferredItem<Item> GOUDA = dish("gouda", 5, 0.6f);
    public static final DeferredItem<Item> BLUE_CHEESE = dish("blue_cheese", 5, 0.5f);
    public static final DeferredItem<Item> GARLIC_HERB_CHEESE = dish("garlic_herb_cheese", 5, 0.6f);
    public static final DeferredItem<Item> PEPPER_JACK = dish("pepper_jack", 5, 0.6f);
    public static final DeferredItem<Item> SALAMI = dish("salami", 7, 0.8f);
    public static final DeferredItem<Item> CURED_HAM = dish("cured_ham", 7, 0.8f);

    // Pickling Crock
    public static final DeferredItem<Item> PICKLES = dish("pickles", 3, 0.3f);
    public static final DeferredItem<Item> KIMCHI = dish("kimchi", 4, 0.4f);
    public static final DeferredItem<Item> SAUERKRAUT = dish("sauerkraut", 3, 0.3f);
    public static final DeferredItem<Item> PICKLED_ONIONS = dish("pickled_onions", 3, 0.3f);
    public static final DeferredItem<Item> PICKLED_PEPPERS = dish("pickled_peppers", 3, 0.3f);
    public static final DeferredItem<Item> PICKLED_CARROTS = dish("pickled_carrots", 3, 0.3f);
    public static final DeferredItem<Item> PICKLED_HERRING = dish("pickled_herring", 6, 0.7f);

    // Canning Line
    public static final DeferredItem<Item> CANNED_TOMATOES = dish("canned_tomatoes", 4, 0.5f);
    public static final DeferredItem<Item> CANNED_CORN = dish("canned_corn", 4, 0.5f);
    public static final DeferredItem<Item> CANNED_FISH = dish("canned_fish", 6, 0.7f);
    public static final DeferredItem<Item> CANNED_TOMATO_SOUP = dish("canned_tomato_soup", 6, 0.6f);
    public static final DeferredItem<Item> CANNED_CHILI = dish("canned_chili", 8, 0.7f);
    public static final DeferredItem<Item> CANNED_FRUIT = dish("canned_fruit", 5, 0.5f);

    // ingredients
    public static final DeferredItem<Item> CARAMEL = ingredient("caramel");
    public static final DeferredItem<Item> BERRY_JAM = ingredient("berry_jam");
    public static final DeferredItem<Item> GRAPE_JELLY = ingredient("grape_jelly");
    public static final DeferredItem<Item> APPLE_JAM = ingredient("apple_jam");
    public static final DeferredItem<Item> EMPTY_CAN = ingredient("empty_can");

    private LarderFoods() {}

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
