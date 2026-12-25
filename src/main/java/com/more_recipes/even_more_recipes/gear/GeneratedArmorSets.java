package com.more_recipes.even_more_recipes.gear;

/** Table lines written by tools/tables/gen_armor_sets.py: never edit them by hand, add an entry to tools/tables/armor_sets_table.py instead. */
public final class GeneratedArmorSets {

    private GeneratedArmorSets() {}

    /** Registers everything; called once by {@link ArmorSetKit#init}. */
    static void init() {
        // <table>
        ArmorSetKit.set("armour_steel", ArmorSetSpec.of(3, 8, 6, 3, 34, "#createevenmorerecipes:gated/plates/armour_steel").tough(2.5f, 0.1f)
            .resists("#minecraft:is_explosion", 0.6f)
            .resists("#minecraft:is_projectile", 0.3f));
        // </table>
    }
}
