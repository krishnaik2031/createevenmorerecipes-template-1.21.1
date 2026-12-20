package com.more_recipes.even_more_recipes.logext.vault;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.mixin.ItemVaultBlockEntityAccessor;
import com.simibubi.create.content.logistics.vault.ItemVaultBlockEntity;
import com.simibubi.create.foundation.blockEntity.behaviour.inventory.VersionedInventoryWrapper;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandler;

/**
 * The Logistics Extensions on one vault multiblock, kept on its controller block entity ({@link VaultExtHolder}).
 * Extensions register themselves when they attach ({@link VaultExtBlockEntity}); {@link LogExtVaultInv} asks this state on
 * every insert and extract, so there is nothing to invalidate when an extension comes or goes (only the version of the
 * inventory, so a Packager that waits for a change looks again).
 */
public final class VaultExt {

    private final ItemVaultBlockEntity controller;
    private final List<VaultExtBlockEntity> extensions = new ArrayList<>(2);

    public VaultExt(ItemVaultBlockEntity controller) {
        this.controller = controller;
    }

    /** The state of a vault multiblock; {@code controller} must be its controller block entity. */
    public static VaultExt of(ItemVaultBlockEntity controller) {
        return ((VaultExtHolder) controller).logext$vaultExt();
    }

    public boolean isEmpty() {
        return extensions.isEmpty();
    }

    public List<VaultExtBlockEntity> extensions() {
        return extensions;
    }

    public void add(VaultExtBlockEntity extension) {
        if (!extensions.contains(extension))
            extensions.add(extension);
        changed();
    }

    public void remove(VaultExtBlockEntity extension) {
        extensions.remove(extension);
        changed();
    }

    /** Best offer wins: the largest stack multiplier of the attached Vault Stacks (1 without one). */
    public int stackMultiplier() {
        int best = 1;
        for (VaultExtBlockEntity extension : extensions)
            if (!extension.isRemoved())
                best = Math.max(best, extension.stackMultiplier());
        return best;
    }

    /** Filters accept as a union; no filter at all (or an empty one) accepts everything. */
    public boolean accepts(ItemStack stack) {
        boolean filtered = false;
        for (VaultExtBlockEntity extension : extensions) {
            if (extension.isRemoved() || !extension.isFilter())
                continue;
            filtered = true;
            if (extension.filterAccepts(stack))
                return true;
        }
        return !filtered;
    }

    /** Whether a powered Vault Lock keeps items from coming out. */
    public boolean locked() {
        for (VaultExtBlockEntity extension : extensions)
            if (!extension.isRemoved() && extension.locks())
                return true;
        return false;
    }

    /** Largest stack of {@code stack} the vault takes in one slot, including the Vault Stack boost. */
    public int slotLimitFor(ItemStack stack) {
        int max = stack.getMaxStackSize();
        return max <= 1 ? max : max * stackMultiplier();
    }

    /** The extension changed what the vault does: let inventory watchers (Packagers) look again. */
    public void changed() {
        IItemHandler handler = ((ItemVaultBlockEntityAccessor) controller).createevenmorerecipes$itemCapability() == null
            ? null : ((ItemVaultBlockEntityAccessor) controller).createevenmorerecipes$itemCapability().getCapability();
        if (handler instanceof VersionedInventoryWrapper versioned)
            versioned.incrementVersion();
    }
}
