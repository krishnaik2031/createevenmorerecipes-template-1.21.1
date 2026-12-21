package com.more_recipes.even_more_recipes.culinary2.world;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The foods and ingredients of Culinary II chat 4 (world cuisines): 6 ingredients (Corn Masa, the tortillas, Taco Shell, Tostada, Nori) and
 * 59 dishes from the Tortilla Press, Tandoor Oven, Sushi Counter, Sandwich Station, Steamer and the Plating Station. Mirrored by
 * {@code culinary2_table.WORLD_DISHES} / {@code WORLD_INGREDIENTS}, which write the textures, models, lang and the shared tags;
 * {@code tools/check_food.py} compares both. Plain foods and ingredients, nothing turns a food back into an ingredient.
 */
public final class WorldFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();
    private static final List<DeferredItem<Item>> INGREDIENT_ITEMS = new ArrayList<>();

    public static final DeferredItem<Item> CORN_MASA = ingredient("corn_masa");
    public static final DeferredItem<Item> FLOUR_TORTILLA = ingredient("flour_tortilla");
    public static final DeferredItem<Item> CORN_TORTILLA = ingredient("corn_tortilla");
    public static final DeferredItem<Item> TACO_SHELL = ingredient("taco_shell");
    public static final DeferredItem<Item> TOSTADA = ingredient("tostada");
    public static final DeferredItem<Item> NORI = ingredient("nori");
    public static final DeferredItem<Item> TORTILLA_CHIPS = dish("tortilla_chips", 4, 0.4f);
    public static final DeferredItem<Item> NAAN = dish("naan", 5, 0.5f);
    public static final DeferredItem<Item> GARLIC_NAAN = dish("garlic_naan", 6, 0.6f);
    public static final DeferredItem<Item> TANDOORI_CHICKEN = dish("tandoori_chicken", 9, 0.7f);
    public static final DeferredItem<Item> CHICKEN_TIKKA = dish("chicken_tikka", 8, 0.7f);
    public static final DeferredItem<Item> SEEKH_KEBAB = dish("seekh_kebab", 8, 0.7f);
    public static final DeferredItem<Item> SHISH_KEBAB = dish("shish_kebab", 9, 0.7f);
    public static final DeferredItem<Item> SAMOSA = dish("samosa", 6, 0.6f);
    public static final DeferredItem<Item> TANDOORI_FISH = dish("tandoori_fish", 8, 0.7f);
    public static final DeferredItem<Item> CUCUMBER_MAKI = dish("cucumber_maki", 5, 0.5f);
    public static final DeferredItem<Item> SALMON_MAKI = dish("salmon_maki", 6, 0.6f);
    public static final DeferredItem<Item> CALIFORNIA_ROLL = dish("california_roll", 7, 0.6f);
    public static final DeferredItem<Item> NIGIRI = dish("nigiri", 6, 0.6f);
    public static final DeferredItem<Item> TAMAGO_NIGIRI = dish("tamago_nigiri", 5, 0.5f);
    public static final DeferredItem<Item> ONIGIRI = dish("onigiri", 5, 0.5f);
    public static final DeferredItem<Item> TEMAKI = dish("temaki", 6, 0.6f);
    public static final DeferredItem<Item> INARI_SUSHI = dish("inari_sushi", 6, 0.6f);
    public static final DeferredItem<Item> CLUB_SANDWICH = dish("club_sandwich", 11, 0.8f);
    public static final DeferredItem<Item> BLT = dish("blt", 9, 0.7f);
    public static final DeferredItem<Item> HAM_SANDWICH = dish("ham_sandwich", 8, 0.7f);
    public static final DeferredItem<Item> SUB_SANDWICH = dish("sub_sandwich", 10, 0.8f);
    public static final DeferredItem<Item> CHEESEBURGER = dish("cheeseburger", 12, 0.8f);
    public static final DeferredItem<Item> BACON_BURGER = dish("bacon_burger", 13, 0.8f);
    public static final DeferredItem<Item> CHICKEN_SANDWICH = dish("chicken_sandwich", 10, 0.8f);
    public static final DeferredItem<Item> REUBEN = dish("reuben", 11, 0.8f);
    public static final DeferredItem<Item> BREAKFAST_SANDWICH = dish("breakfast_sandwich", 9, 0.7f);
    public static final DeferredItem<Item> PB_AND_J = dish("pb_and_j", 7, 0.6f);
    public static final DeferredItem<Item> PORK_BAO = dish("pork_bao", 8, 0.7f);
    public static final DeferredItem<Item> VEGGIE_BAO = dish("veggie_bao", 7, 0.6f);
    public static final DeferredItem<Item> MANTOU = dish("mantou", 5, 0.5f);
    public static final DeferredItem<Item> SIU_MAI = dish("siu_mai", 7, 0.7f);
    public static final DeferredItem<Item> RICE_ROLL = dish("rice_roll", 7, 0.6f);
    public static final DeferredItem<Item> STEAMED_FISH = dish("steamed_fish", 9, 0.7f);
    public static final DeferredItem<Item> STEAMED_EGG = dish("steamed_egg", 5, 0.5f);
    public static final DeferredItem<Item> BEEF_TACO = dish("beef_taco", 11, 0.8f);
    public static final DeferredItem<Item> FISH_TACO = dish("fish_taco", 10, 0.8f);
    public static final DeferredItem<Item> CHICKEN_BURRITO = dish("chicken_burrito", 13, 0.8f);
    public static final DeferredItem<Item> VEGGIE_BURRITO = dish("veggie_burrito", 11, 0.8f);
    public static final DeferredItem<Item> NACHOS = dish("nachos", 10, 0.8f);
    public static final DeferredItem<Item> ENCHILADAS = dish("enchiladas", 13, 0.8f);
    public static final DeferredItem<Item> CHICKEN_TOSTADA = dish("chicken_tostada", 11, 0.8f);
    public static final DeferredItem<Item> BUTTER_CHICKEN = dish("butter_chicken", 14, 0.9f);
    public static final DeferredItem<Item> KEBAB_PLATTER = dish("kebab_platter", 14, 0.9f);
    public static final DeferredItem<Item> BIRYANI = dish("biryani", 14, 0.9f);
    public static final DeferredItem<Item> TANDOORI_FEAST = dish("tandoori_feast", 16, 0.9f);
    public static final DeferredItem<Item> SUSHI_COMBO = dish("sushi_combo", 14, 0.9f);
    public static final DeferredItem<Item> CHIRASHI_BOWL = dish("chirashi_bowl", 12, 0.8f);
    public static final DeferredItem<Item> POKE_BOWL = dish("poke_bowl", 12, 0.8f);
    public static final DeferredItem<Item> BENTO_BOX = dish("bento_box", 15, 0.9f);
    public static final DeferredItem<Item> DIM_SUM_BASKET = dish("dim_sum_basket", 14, 0.9f);
    public static final DeferredItem<Item> TERIYAKI_BOWL = dish("teriyaki_bowl", 13, 0.8f);
    public static final DeferredItem<Item> MAPO_RICE = dish("mapo_rice", 12, 0.8f);
    public static final DeferredItem<Item> BBQ_PLATTER = dish("bbq_platter", 16, 0.9f);
    public static final DeferredItem<Item> BANGERS_AND_MASH = dish("bangers_and_mash", 13, 0.8f);
    public static final DeferredItem<Item> STEAK_FRITES = dish("steak_frites", 15, 0.9f);
    public static final DeferredItem<Item> BREAKFAST_PLATTER = dish("breakfast_platter", 13, 0.8f);
    public static final DeferredItem<Item> COBB_SALAD = dish("cobb_salad", 12, 0.8f);
    public static final DeferredItem<Item> CHILI_CHEESE_FRIES = dish("chili_cheese_fries", 12, 0.8f);
    public static final DeferredItem<Item> LOADED_HASH = dish("loaded_hash", 12, 0.8f);

    private WorldFoods() {}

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
