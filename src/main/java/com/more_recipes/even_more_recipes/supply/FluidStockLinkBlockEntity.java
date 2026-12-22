package com.more_recipes.even_more_recipes.supply;

import com.more_recipes.even_more_recipes.logistics2.fluid.FluidPackagerBlockEntity;
import com.simibubi.create.Create;
import com.simibubi.create.content.logistics.packager.IdentifiedInventory;
import com.simibubi.create.content.logistics.packager.InventorySummary;
import com.simibubi.create.content.logistics.packager.PackagerBlockEntity;
import com.simibubi.create.content.logistics.packager.PackagingRequest;
import com.simibubi.create.content.logistics.packagerLink.LogisticallyLinkedBehaviour;
import com.simibubi.create.content.logistics.packagerLink.PackagerLinkBlockEntity;
import com.simibubi.create.content.logistics.packagerLink.RequestPromiseQueue;
import com.simibubi.create.content.logistics.stockTicker.PackageOrderWithCrafts;
import net.createmod.catnip.data.Pair;
import net.createmod.catnip.math.BlockFace;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import org.apache.commons.lang3.mutable.MutableBoolean;

import javax.annotation.Nullable;

/**
 * The Fluid Stock Link: a Stock Link on a Fluid Packager that offers the tank behind the packager as fluid stock
 * (a {@link FluidStock} stand-in, count = mB). Orders are packed by the Fluid Packager into its empty Canisters
 * ({@link FluidPacking}). Two links of one network on the same tank count it once.
 */
public class FluidStockLinkBlockEntity extends PackagerLinkBlockEntity {

    private long lastAmount = -1;
    private FluidStack lastFluid = FluidStack.EMPTY;

    public FluidStockLinkBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    @Override
    @Nullable
    public PackagerBlockEntity getPackager() {
        PackagerBlockEntity packager = super.getPackager();
        return packager instanceof FluidPackagerBlockEntity ? packager : null;
    }

    @Nullable
    public FluidPackagerBlockEntity fluidPackager() {
        return getPackager() instanceof FluidPackagerBlockEntity packager ? packager : null;
    }

    /** The tank's position, or null without a packager. */
    @Nullable
    private BlockPos tankPos(FluidPackagerBlockEntity packager) {
        return packager.tank() == null ? null
            : packager.getBlockPos().relative(packager.getBlockState()
                .getValue(com.simibubi.create.content.logistics.packager.PackagerBlock.FACING).getOpposite());
    }

    /** The first fluid in the tank and how much of it can be drained. */
    public FluidStack available() {
        FluidPackagerBlockEntity packager = fluidPackager();
        IFluidHandler tank = packager == null ? null : packager.tank();
        return tank == null ? FluidStack.EMPTY : tank.drain(Integer.MAX_VALUE, IFluidHandler.FluidAction.SIMULATE);
    }

    private boolean ignored(FluidPackagerBlockEntity packager, @Nullable IdentifiedInventory ignoredHandler) {
        BlockPos tank = tankPos(packager);
        if (tank == null)
            return true;
        if (ignoredHandler == null || ignoredHandler.identifier() == null)
            return false;
        Direction facing = packager.getBlockState().getValue(com.simibubi.create.content.logistics.packager.PackagerBlock.FACING);
        return ignoredHandler.identifier().contains(new BlockFace(tank, facing));
    }

    /** Another Fluid Stock Link of this network with a lower id already reports the same tank. */
    private boolean shadowed(FluidPackagerBlockEntity packager) {
        BlockPos tank = tankPos(packager);
        for (LogisticallyLinkedBehaviour other : LogisticallyLinkedBehaviour.getAllPresent(behaviour.freqId, false)) {
            if (other.linkId >= behaviour.linkId || !(other.blockEntity instanceof FluidStockLinkBlockEntity link)
                || link.getLevel() != level)
                continue;
            FluidPackagerBlockEntity theirs = link.fluidPackager();
            if (theirs != null && tank != null && tank.equals(link.tankPos(theirs)))
                return true;
        }
        return false;
    }

    @Override
    public InventorySummary fetchSummaryFromPackager(@Nullable IdentifiedInventory ignoredHandler) {
        FluidPackagerBlockEntity packager = fluidPackager();
        if (packager == null || ignored(packager, ignoredHandler) || shadowed(packager))
            return InventorySummary.EMPTY;
        FluidStack fluid = available();
        if (fluid.isEmpty())
            return InventorySummary.EMPTY;
        InventorySummary summary = new InventorySummary();
        summary.add(FluidStock.of(fluid), fluid.getAmount());
        return summary;
    }

    @Override
    public Pair<PackagerBlockEntity, PackagingRequest> processRequest(net.minecraft.world.item.ItemStack stack, int amount,
        String address, int linkIndex, MutableBoolean finalLink, int orderId, @Nullable PackageOrderWithCrafts context,
        @Nullable IdentifiedInventory ignoredHandler) {
        if (!FluidStock.is(stack))
            return null;
        FluidPackagerBlockEntity packager = fluidPackager();
        if (packager == null || ignored(packager, ignoredHandler))
            return null;
        FluidStack fluid = available();
        if (fluid.isEmpty() || !FluidStack.isSameFluidSameComponents(fluid, FluidStock.fluid(stack)))
            return null;
        int planned = Math.min(amount, Math.min(fluid.getAmount(), FluidPacking.emptyCapacity(packager)));
        if (planned <= 0)
            return null;
        return Pair.of(packager,
            PackagingRequest.create(stack, planned, address, linkIndex, finalLink, 0, orderId, context));
    }

    /** Fluid that enters the tank fulfils Factory Gauge promises, as items arriving at a packager do. */
    @Override
    public void lazyTick() {
        super.lazyTick();
        if (level == null || level.isClientSide)
            return;
        FluidStack fluid = available();
        long amount = fluid.getAmount();
        boolean same = FluidStack.isSameFluidSameComponents(fluid, lastFluid);
        long arrived = lastAmount < 0 ? 0 : same ? amount - lastAmount : amount;
        lastAmount = amount;
        lastFluid = fluid.copy();
        if (arrived <= 0 || fluid.isEmpty() || !Create.LOGISTICS.hasQueuedPromises(behaviour.freqId))
            return;
        RequestPromiseQueue promises = Create.LOGISTICS.getQueuedPromises(behaviour.freqId);
        if (promises != null)
            promises.itemEnteredSystem(FluidStock.of(fluid), (int) arrived);
    }
}
