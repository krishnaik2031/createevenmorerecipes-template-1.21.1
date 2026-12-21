package com.more_recipes.even_more_recipes.culinary2.orchard;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and ingredients of Culinary II chat 2 (orchard, pressing and culturing): 30 dishes made on the existing stations and the two
 * new ones, and 11 ingredients (tofu, tempeh, miso, soy sauce, rice vinegar, zest, jams, preserved lemon, pesto, vinaigrette). Mirrored by
 * {@code culinary2_table.ORCHARD_DISHES} / {@code ORCHARD_INGREDIENTS}, which write the textures, models, lang and the shared tags;
 * {@code tools/check_food.py} compares both. Plain foods and ingredients, nothing turns a food back into an ingredient.
 */
public final class OrchardFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    public static final DeferredItem<Item> TOFU = ingredient("tofu");
    public static final DeferredItem<Item> TEMPEH = ingredient("tempeh");
    public static final DeferredItem<Item> MISO = ingredient("miso");
    public static final DeferredItem<Item> SOY_SAUCE = ingredient("soy_sauce");
    public static final DeferredItem<Item> RICE_VINEGAR = ingredient("rice_vinegar");
    public static final DeferredItem<Item> CITRUS_ZEST = ingredient("citrus_zest");
    public static final DeferredItem<Item> ORANGE_MARMALADE = ingredient("orange_marmalade");
    public static final DeferredItem<Item> PEACH_JAM = ingredient("peach_jam");
    public static final DeferredItem<Item> PRESERVED_LEMON = ingredient("preserved_lemon");
    public static final DeferredItem<Item> PESTO = ingredient("pesto");
    public static final DeferredItem<Item> VINAIGRETTE = ingredient("vinaigrette");

    public static final DeferredItem<Item> CANDIED_CITRUS = dish("candied_citrus", 3, 0.3f);
    public static final DeferredItem<Item> LEMON_CURD = dish("lemon_curd", 4, 0.4f);
    public static final DeferredItem<Item> LEMON_SORBET = dish("lemon_sorbet", 4, 0.4f);
    public static final DeferredItem<Item> ORANGE_SORBET = dish("orange_sorbet", 4, 0.4f);
    public static final DeferredItem<Item> PEACH_ICE_CREAM = dish("peach_ice_cream", 6, 0.5f);
    public static final DeferredItem<Item> PICKLED_OLIVES = dish("pickled_olives", 3, 0.3f);
    public static final DeferredItem<Item> PICKLED_GINGER = dish("pickled_ginger", 3, 0.3f);
    public static final DeferredItem<Item> CANNED_PEACHES = dish("canned_peaches", 5, 0.5f);
    public static final DeferredItem<Item> OLIVE_PIZZA = dish("olive_pizza", 8, 0.7f);
    public static final DeferredItem<Item> NATTO = dish("natto", 4, 0.4f);
    public static final DeferredItem<Item> SWEET_POTATO_FRIES = dish("sweet_potato_fries", 5, 0.5f);
    public static final DeferredItem<Item> ZUCCHINI_FRITTERS = dish("zucchini_fritters", 5, 0.5f);
    public static final DeferredItem<Item> FRIED_TOFU = dish("fried_tofu", 5, 0.5f);
    public static final DeferredItem<Item> RAISINS = dish("raisins", 3, 0.3f);
    public static final DeferredItem<Item> DRIED_CITRUS_WHEELS = dish("dried_citrus_wheels", 3, 0.3f);
    public static final DeferredItem<Item> DRIED_PEACHES = dish("dried_peaches", 3, 0.3f);
    public static final DeferredItem<Item> FRUIT_LEATHER = dish("fruit_leather", 4, 0.4f);
    public static final DeferredItem<Item> TOFU_SCRAMBLE = dish("tofu_scramble", 10, 0.7f);
    public static final DeferredItem<Item> EGGPLANT_PARMESAN = dish("eggplant_parmesan", 12, 0.8f);
    public static final DeferredItem<Item> STUFFED_PEPPERS = dish("stuffed_peppers", 11, 0.8f);
    public static final DeferredItem<Item> GREEK_SALAD = dish("greek_salad", 10, 0.7f);
    public static final DeferredItem<Item> LEMON_HERB_CHICKEN = dish("lemon_herb_chicken", 13, 0.8f);
    public static final DeferredItem<Item> ORANGE_GLAZED_SALMON = dish("orange_glazed_salmon", 13, 0.8f);
    public static final DeferredItem<Item> CANDIED_YAMS = dish("candied_yams", 10, 0.7f);
    public static final DeferredItem<Item> CABBAGE_ROLLS = dish("cabbage_rolls", 11, 0.7f);
    public static final DeferredItem<Item> MISO_GLAZED_TOFU = dish("miso_glazed_tofu", 11, 0.7f);
    public static final DeferredItem<Item> PEANUT_NOODLES = dish("peanut_noodles", 12, 0.8f);
    public static final DeferredItem<Item> PESTO_PASTA = dish("pesto_pasta", 12, 0.8f);
    public static final DeferredItem<Item> TEMPEH_RICE_BOWL = dish("tempeh_rice_bowl", 12, 0.8f);

    private OrchardFoods() {}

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
