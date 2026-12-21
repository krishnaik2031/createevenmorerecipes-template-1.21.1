package com.more_recipes.even_more_recipes.culinary2.dining;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The six servings of Culinary II chat 5: one dish per {@link Feasts} block. No recipe makes them: an empty-handed right click eats one
 * from the placed Feast, a Dinner Plate takes one as an item. Mirrored by {@code culinary2_table.FEAST_DISHES}; {@code tools/check_food.py}
 * compares both. Every serving is a Feast-tier food (10 hunger or more).
 */
public final class FeastFoods {

    private static final List<DeferredItem<Item>> DISH_ITEMS = new ArrayList<>();

    public static final DeferredItem<Item> SLICED_TURKEY = dish("sliced_turkey", 12, 0.8f);
    public static final DeferredItem<Item> POT_ROAST_PLATE = dish("pot_roast_plate", 13, 0.8f);
    public static final DeferredItem<Item> PAELLA_PORTION = dish("paella_portion", 12, 0.8f);
    public static final DeferredItem<Item> HOT_POT_BOWL = dish("hot_pot_bowl", 12, 0.8f);
    public static final DeferredItem<Item> FONDUE_SKEWER = dish("fondue_skewer", 10, 0.8f);
    public static final DeferredItem<Item> SUSHI_SAMPLER = dish("sushi_sampler", 12, 0.8f);

    private FeastFoods() {}

    private static DeferredItem<Item> dish(String id, int nutrition, float saturation) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties()
            .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build()));
        DISH_ITEMS.add(item);
        return item;
    }

    /** Loading the class registers the items. */
    public static void init() {}

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        for (DeferredItem<Item> item : DISH_ITEMS)
            items.add(item.toStack());
        return items;
    }
}
