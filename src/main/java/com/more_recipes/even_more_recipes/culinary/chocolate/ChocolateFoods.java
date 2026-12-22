package com.more_recipes.even_more_recipes.culinary.chocolate;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The bars and cocoa ingredients of bean to bar. Milk and White Chocolate are the existing {@code chocolate_bar} and
 * {@code white_chocolate_bar}. Mirrored by {@code tools/culinary/culinary_chocolate_table.py} ({@code check_food.py}).
 */
public final class ChocolateFoods {

    private static final List<DeferredItem<Item>> ALL = new ArrayList<>();

    public static final DeferredItem<Item> DARK_CHOCOLATE_BAR = dish("dark_chocolate_bar", 4, 0.6f);
    public static final DeferredItem<Item> RUBY_CHOCOLATE_BAR = dish("ruby_chocolate_bar", 5, 0.4f);

    public static final DeferredItem<Item> COCOA_MASS = ingredient("cocoa_mass");
    public static final DeferredItem<Item> COCOA_BUTTER = ingredient("cocoa_butter");
    public static final DeferredItem<Item> COCOA_POWDER = ingredient("cocoa_powder");

    private ChocolateFoods() {}

    private static DeferredItem<Item> dish(String id, int nutrition, float saturation) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties()
            .food(new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build()));
        ALL.add(item);
        return item;
    }

    private static DeferredItem<Item> ingredient(String id) {
        DeferredItem<Item> item = CreateEvenMoreRecipes.ITEMS.registerSimpleItem(id);
        ALL.add(item);
        return item;
    }

    /** Loading the class registers the items. */
    public static void init() {}

    public static List<ItemStack> tabItems() {
        return ALL.stream().map(DeferredItem::toStack).toList();
    }
}
