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
        find("ammonite_fossil", Rarity.UNCOMMON, 64);
        find("trilobite_fossil", Rarity.UNCOMMON, 64);
        find("fern_fossil", Rarity.COMMON, 64);
        find("raptor_bone", Rarity.RARE, 64);
        find("clay_idol", Rarity.UNCOMMON, 64);
        find("old_coin", Rarity.COMMON, 64);
        find("silver_coin", Rarity.UNCOMMON, 64);
        find("crown_coin", Rarity.RARE, 64);
        find("rune_tablet", Rarity.EPIC, 64);
        find("crusted_relic", Rarity.COMMON, 64);
        find("map_corner", Rarity.UNCOMMON, 64);
        // </table>
    }

    private static void find(String id, Rarity rarity, int stack) {
        ITEMS.add(CreateEvenMoreRecipes.ITEMS.registerItem(id, Item::new, new Item.Properties().rarity(rarity).stacksTo(stack)));
    }
}
