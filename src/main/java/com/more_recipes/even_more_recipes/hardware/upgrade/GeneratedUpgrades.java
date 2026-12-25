package com.more_recipes.even_more_recipes.hardware.upgrade;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import net.neoforged.neoforge.registries.DeferredItem;

/** Table lines written by tools/tables/gen_upgrades.py: never edit them by hand, add an entry to tools/tables/upgrades_table.py instead. */
public final class GeneratedUpgrades {

    /** Every table upgrade, for the creative tab. */
    public static final List<DeferredItem<MachineUpgradeItem>> ITEMS = new ArrayList<>();

    private GeneratedUpgrades() {}

    /** Registers everything; called once by the mod constructor. */
    public static void init() {
        // <table>
        upgrade("vibration_motor", MachineUpgradeItem.Kind.MOTOR, 1.5f, 1.5f, 0, false, 1f, 0f, 1f, "kinetic_sifter", "deck_sifter", "rotary_screen", "shaker_table");
        // </table>
    }

    private static void upgrade(String id, MachineUpgradeItem.Kind kind, float speed, float stress, int push, boolean pulls, float minRpm, float cap,
                                float yield, String... machines) {
        ITEMS.add(CreateEvenMoreRecipes.ITEMS.registerItem(id,
            props -> new MachineUpgradeItem(props.stacksTo(16), kind, speed, stress, push, pulls, minRpm, cap).yields(yield).only(machines)));
    }
}
