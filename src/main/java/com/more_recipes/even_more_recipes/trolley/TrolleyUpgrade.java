package com.more_recipes.even_more_recipes.trolley;

import java.util.Locale;

/**
 * An upgrade a trolley carries: a bit in the {@code trolley_upgrades} data component of its stack ({@link Trolleys#UPGRADES}),
 * added at an anvil with the matching upgrade item ({@link TrolleyUpgradeEvents}).
 */
public enum TrolleyUpgrade {
    /** Adds {@link Trolleys#BEARING_BONUS} to the trolley's speed factor. */
    BEARING,
    /** Adds {@link Trolleys#RACK_SLOTS} cargo slots. */
    RACK,
    /** The trolley is unloaded only at an Addressed Station whose address filter matches its address. */
    LOCK;

    public int bit() {
        return 1 << ordinal();
    }

    public String id() {
        return name().toLowerCase(Locale.ROOT);
    }
}
