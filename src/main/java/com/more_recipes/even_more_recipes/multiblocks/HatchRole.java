package com.more_recipes.even_more_recipes.multiblocks;

/**
 * Roles for shared Grand Multiblock hatch/port blocks.
 */
public enum HatchRole {
    ITEM_INPUT("gm_item_input_hatch", "Item Input Hatch", false, false),
    ITEM_OUTPUT("gm_item_output_hatch", "Item Output Hatch", false, false),
    FLUID_INPUT("gm_fluid_input_hatch", "Fluid Input Hatch", true, false),
    FLUID_OUTPUT("gm_fluid_output_hatch", "Fluid Output Hatch", true, false),
    MAINTENANCE("gm_maintenance_hatch", "Maintenance Hatch", true, false),
    REDSTONE("gm_redstone_port", "Redstone Control Port", false, true);

    public final String id;
    public final String displayName;
    public final boolean fluid;
    public final boolean redstone;

    HatchRole(String id, String displayName, boolean fluid, boolean redstone) {
        this.id = id;
        this.displayName = displayName;
        this.fluid = fluid;
        this.redstone = redstone;
    }

    public boolean acceptsItems() {
        return this == ITEM_INPUT || this == ITEM_OUTPUT;
    }

    public boolean acceptsFluids() {
        return fluid;
    }
}
