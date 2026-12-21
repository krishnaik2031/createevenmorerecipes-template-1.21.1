package com.more_recipes.even_more_recipes.trolley;

import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.AnvilUpdateEvent;

/** The anvil recipe of the trolley upgrades: a trolley on the left, a Bearing / Rack / Lock on the right, one level and one upgrade item. */
public final class TrolleyUpgradeEvents {

    private TrolleyUpgradeEvents() {}

    public static void onAnvil(AnvilUpdateEvent event) {
        ItemStack left = event.getLeft();
        ItemStack right = event.getRight();
        if (!(left.getItem() instanceof TrolleyItem) || !(right.getItem() instanceof TrolleyUpgradeItem item))
            return;
        if (TrolleyItem.hasUpgrade(left, item.upgrade()) || right.getCount() < 1) {
            event.setCanceled(true); // each upgrade only once
            return;
        }
        ItemStack out = left.copy();
        TrolleyItem.addUpgrade(out, item.upgrade());
        String name = event.getName();
        if (name != null && !name.isBlank())
            out.set(DataComponents.CUSTOM_NAME, Component.literal(name));
        event.setOutput(out);
        event.setCost(1);
        event.setMaterialCost(1);
    }
}
