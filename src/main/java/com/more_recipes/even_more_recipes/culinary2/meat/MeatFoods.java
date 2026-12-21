package com.more_recipes.even_more_recipes.culinary2.meat;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and ingredients of Culinary II chat 3 (meat and wok): 15 ingredients (cuts, ground meat, casing, raw sausages, three seasonings)
 * and 29 dishes from the BBQ Smoker, Wok Station, Soup Pot and Griddle. Mirrored by {@code culinary2_table.MEAT_DISHES} /
 * {@code MEAT_INGREDIENTS}, which write the textures, models, lang and the shared tags; {@code tools/check_food.py} compares both. The soups are
 * bowls ({@code soup(...)}: eating one gives the bowl back, stacks of 16). Plain foods and ingredients, nothing turns a food back into an ingredient.
 */
public final class MeatFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    public static final DeferredItem<Item> GROUND_BEEF = ingredient("ground_beef");
    public static final DeferredItem<Item> GROUND_PORK = ingredient("ground_pork");
    public static final DeferredItem<Item> GROUND_LAMB = ingredient("ground_lamb");
    public static final DeferredItem<Item> PORK_BELLY = ingredient("pork_belly");
    public static final DeferredItem<Item> BEEF_BRISKET = ingredient("beef_brisket");
    public static final DeferredItem<Item> BEEF_STRIPS = ingredient("beef_strips");
    public static final DeferredItem<Item> CHICKEN_STRIPS = ingredient("chicken_strips");
    public static final DeferredItem<Item> FISH_FILLET = ingredient("fish_fillet");
    public static final DeferredItem<Item> SAUSAGE_CASING = ingredient("sausage_casing");
    public static final DeferredItem<Item> RAW_SAUSAGE = ingredient("raw_sausage");
    public static final DeferredItem<Item> RAW_BRATWURST = ingredient("raw_bratwurst");
    public static final DeferredItem<Item> RAW_HOT_DOG = ingredient("raw_hot_dog");
    public static final DeferredItem<Item> BBQ_RUB = ingredient("bbq_rub");
    public static final DeferredItem<Item> STIR_FRY_SAUCE = ingredient("stir_fry_sauce");
    public static final DeferredItem<Item> TERIYAKI_SAUCE = ingredient("teriyaki_sauce");

    public static final DeferredItem<Item> BACON = dish("bacon", 4, 0.5f);
    public static final DeferredItem<Item> SMOKED_SAUSAGE = dish("smoked_sausage", 7, 0.7f);
    public static final DeferredItem<Item> BEEF_JERKY = dish("beef_jerky", 5, 0.5f);
    public static final DeferredItem<Item> SMOKED_FILLET = dish("smoked_fillet", 6, 0.6f);
    public static final DeferredItem<Item> SMOKED_BRISKET = dish("smoked_brisket", 11, 0.8f);
    public static final DeferredItem<Item> BEEF_STIR_FRY = dish("beef_stir_fry", 9, 0.7f);
    public static final DeferredItem<Item> CHICKEN_STIR_FRY = dish("chicken_stir_fry", 9, 0.7f);
    public static final DeferredItem<Item> VEGGIE_STIR_FRY = dish("veggie_stir_fry", 8, 0.6f);
    public static final DeferredItem<Item> TERIYAKI_CHICKEN = dish("teriyaki_chicken", 11, 0.8f);
    public static final DeferredItem<Item> KUNG_PAO_CHICKEN = dish("kung_pao_chicken", 11, 0.8f);
    public static final DeferredItem<Item> CHOW_MEIN = dish("chow_mein", 10, 0.7f);
    public static final DeferredItem<Item> MAPO_TOFU = dish("mapo_tofu", 10, 0.7f);
    public static final DeferredItem<Item> CHICKEN_NOODLE_SOUP = soup("chicken_noodle_soup", 9, 0.7f);
    public static final DeferredItem<Item> TOMATO_SOUP = soup("tomato_soup", 7, 0.6f);
    public static final DeferredItem<Item> VEGETABLE_SOUP = soup("vegetable_soup", 7, 0.6f);
    public static final DeferredItem<Item> BEEF_STEW = soup("beef_stew", 11, 0.8f);
    public static final DeferredItem<Item> ONION_SOUP = soup("onion_soup", 8, 0.7f);
    public static final DeferredItem<Item> MISO_SOUP = soup("miso_soup", 6, 0.5f);
    public static final DeferredItem<Item> FISH_CHOWDER = soup("fish_chowder", 10, 0.8f);
    public static final DeferredItem<Item> FRIED_EGGS = dish("fried_eggs", 4, 0.5f);
    public static final DeferredItem<Item> SCRAMBLED_EGGS = dish("scrambled_eggs", 5, 0.5f);
    public static final DeferredItem<Item> OMELETTE = dish("omelette", 8, 0.7f);
    public static final DeferredItem<Item> HASH_BROWNS = dish("hash_browns", 4, 0.5f);
    public static final DeferredItem<Item> GRILLED_CHEESE = dish("grilled_cheese", 8, 0.7f);
    public static final DeferredItem<Item> QUESADILLA = dish("quesadilla", 8, 0.7f);
    public static final DeferredItem<Item> BREAKFAST_SAUSAGE = dish("breakfast_sausage", 6, 0.6f);
    public static final DeferredItem<Item> GRILLED_BRATWURST = dish("grilled_bratwurst", 7, 0.7f);
    public static final DeferredItem<Item> HOT_DOG = dish("hot_dog", 6, 0.6f);
    public static final DeferredItem<Item> BEEF_PATTY = dish("beef_patty", 6, 0.6f);

    private MeatFoods() {}

    private static DeferredItem<Item> dish(String id, int nutrition, float saturation) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties()
            .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build()));
        DISH_ITEMS.add(item);
        return item;
    }

    /** A soup: a bowl food (stacks of 16) that gives the bowl back when eaten. */
    private static DeferredItem<Item> soup(String id, int nutrition, float saturation) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties().stacksTo(16)
            .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).usingConvertsTo(Items.BOWL).build()));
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
