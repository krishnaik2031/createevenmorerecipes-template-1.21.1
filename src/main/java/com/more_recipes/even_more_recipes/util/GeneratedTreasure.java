package com.more_recipes.even_more_recipes.util;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.neoforged.neoforge.registries.DeferredItem;

/** Table lines written by tools/tables/gen_treasure.py: never edit them by hand, add an entry to tools/tables/treasure_table.py instead. */
public final class GeneratedTreasure {

    /** Every find, for the creative tab. */
    public static final List<DeferredItem<Item>> ITEMS = new ArrayList<>();

    private GeneratedTreasure() {}

    /** Registers everything; called once by the mod constructor. */
    public static void init() {
        // <table>
        // </table>
    }

    private static void find(String id, Rarity rarity, int stack) {
        ITEMS.add(CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties().rarity(rarity).stacksTo(stack)));
    }
}
