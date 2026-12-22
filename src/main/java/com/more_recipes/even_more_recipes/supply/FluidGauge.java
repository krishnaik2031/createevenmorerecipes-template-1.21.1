package com.more_recipes.even_more_recipes.supply;

import com.more_recipes.even_more_recipes.logistics2.fluid.CanisterPackagerBlockEntity;
import com.more_recipes.even_more_recipes.logistics2.fluid.TankReadout;
import com.simibubi.create.content.logistics.BigItemStack;
import com.simibubi.create.content.logistics.factoryBoard.FactoryPanelBehaviour;
import com.simibubi.create.content.logistics.factoryBoard.FactoryPanelBlockEntity;
import com.simibubi.create.content.logistics.packager.PackagerBlockEntity;
import com.simibubi.create.content.logistics.packagerLink.LogisticallyLinkedBehaviour.RequestType;
import com.simibubi.create.content.logistics.packagerLink.LogisticsManager;
import com.simibubi.create.content.logistics.packagerLink.RequestPromise;
import com.simibubi.create.content.logistics.stockTicker.PackageOrderWithCrafts;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.fluids.FluidStack;

import java.util.List;

/**
 * Factory Gauge fluid mode: a gauge whose filter is a {@link FluidStock} stand-in (set with a Fluid Marker) counts in
 * buckets. Promises and orders are in mB, everything the gauge shows and compares is in buckets.
 * A restocker on a Fluid Packager or Tank Port fills that block's tank.
 */
public final class FluidGauge {

    public static final int BUCKET = 1000;
    /** Most one restock order asks for, in buckets. */
    public static final int RESTOCK_CAP = 16;

    private FluidGauge() {}

    public static boolean isFluid(FactoryPanelBehaviour panel) {
        return FluidStock.is(panel.getFilter());
    }

    /** Buckets of the filter fluid: in the restocked tank, or in the network's stock. */
    public static int level(FactoryPanelBehaviour panel) {
        ItemStack filter = panel.getFilter();
        FactoryPanelBlockEntity be = panel.panelBE();
        if (!be.restocker)
            return LogisticsManager.getSummaryOfNetwork(panel.network, false).getCountOf(filter) / BUCKET;
        if (!(be.getRestockedPackager() instanceof CanisterPackagerBlockEntity packager))
            return 0;
        TankReadout.Reading reading = TankReadout.read(packager.tank());
        return FluidStack.isSameFluidSameComponents(reading.fluid(), FluidStock.fluid(filter))
            ? (int) Math.min(Integer.MAX_VALUE, reading.amount() / BUCKET) : 0;
    }

    public static int buckets(int mb) {
        return (int) ((mb + (long) BUCKET - 1) / BUCKET);
    }

    public static int mb(int buckets) {
        return (int) Math.min(BigItemStack.INF, (long) buckets * BUCKET);
    }

    /** {@code BigItemStack}s of stand-ins with their counts turned from buckets into mB. */
    public static PackageOrderWithCrafts inMb(PackageOrderWithCrafts order) {
        if (order.stacks().stream().noneMatch(s -> FluidStock.is(s.stack)))
            return order;
        List<BigItemStack> stacks = order.stacks().stream()
            .map(s -> FluidStock.is(s.stack) ? new BigItemStack(s.stack, mb(s.count)) : s)
            .toList();
        return new PackageOrderWithCrafts(new com.simibubi.create.content.logistics.stockTicker.PackageOrder(stacks),
            order.orderedCrafts());
    }

    /** Create's {@code tryRestock} for a fluid filter: orders what the tank is short of. */
    public static void restock(FactoryPanelBehaviour panel) {
        FactoryPanelBlockEntity be = panel.panelBE();
        PackagerBlockEntity packager = be.getRestockedPackager();
        if (!(packager instanceof CanisterPackagerBlockEntity) || !packager.targetInventory.hasInventory())
            return;
        ItemStack filter = panel.getFilter();
        int available = LogisticsManager.getStockOf(panel.network, filter,
            packager.targetInventory.getIdentifiedInventory());
        if (available <= 0)
            return;
        int short_ = panel.getAmount() - level(panel) - panel.getPromised();
        int order = Math.min(Math.min(short_, RESTOCK_CAP) * BUCKET, available);
        if (order <= 0)
            return;
        BigItemStack ordered = new BigItemStack(filter, order);
        if (!LogisticsManager.broadcastPackageRequest(panel.network, RequestType.RESTOCK,
            PackageOrderWithCrafts.simple(List.of(ordered)), packager.targetInventory.getIdentifiedInventory(),
            panel.recipeAddress))
            return;
        panel.restockerPromises.add(new RequestPromise(ordered));
    }

    /** Fluid unpacked into a tank fulfils the promises of the restocker gauges on that block. */
    public static void arrived(CanisterPackagerBlockEntity packager, FluidStack fluid, int amount) {
        if (amount <= 0 || fluid.isEmpty())
            return;
        ItemStack standIn = FluidStock.of(fluid);
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
            if (!(packager.getLevel().getBlockEntity(packager.getBlockPos().relative(d))
                instanceof FactoryPanelBlockEntity panels) || panels.getRestockedPackager() != packager)
                continue;
            for (FactoryPanelBehaviour panel : panels.panels.values())
                if (panel.isActive())
                    panel.restockerPromises.itemEnteredSystem(standIn, amount);
        }
    }
}
