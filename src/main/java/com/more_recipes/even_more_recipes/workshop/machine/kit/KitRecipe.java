package com.more_recipes.even_more_recipes.workshop.machine.kit;

import com.more_recipes.even_more_recipes.trades.TradeRecipe;
import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;
import com.simibubi.create.content.processing.recipe.ProcessingRecipeParams;

/**
 * A recipe of any {@link MachineKit} machine. Its limits follow from the machine's layout: up to {@value #MAX_ITEMS} item
 * entries (none without input slots), one fluid ingredient with an input tank, one fluid result per output tank, two item
 * results. {@code tools/_check_common.py} ({@code kit_machines}) computes the same numbers.
 */
public final class KitRecipe extends TradeRecipe {

    public static final int MAX_ITEMS = 9;

    private final boolean needsItems;

    public KitRecipe(WorkshopRecipeType type, ProcessingRecipeParams params, MachineLayout layout) {
        super(type, params, layout.inputSlots() > 0 ? MAX_ITEMS : 0, layout.inputTankCapacity() > 0 ? 1 : 0, layout.outputTanks());
        needsItems = layout.inputTankCapacity() == 0;
    }

    /** A machine with an input tank may run on its fluid alone. */
    @Override
    protected boolean needsItems() {
        return needsItems;
    }
}
