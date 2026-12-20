package com.more_recipes.even_more_recipes.multiblocks;

import org.jetbrains.annotations.Nullable;

import com.more_recipes.even_more_recipes.fluids.cold.ColdDemander;
import com.more_recipes.even_more_recipes.fluids.cold.ColdLevel;
import com.more_recipes.even_more_recipes.industry.exchanger.HeatDemander;
import com.simibubi.create.content.processing.recipe.HeatCondition;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.items.IItemHandler;

/**
 * Passive hatch block entity (zero ticker!). Simply remembers its linked controller position and
 * forwards item/fluid capabilities and redstone signals directly to the controller.
 */
public class MultiblockHatchBlockEntity extends BlockEntity implements HeatDemander, ColdDemander {

    public final HatchRole role;
    private @Nullable BlockPos controllerPos;
    private int redstoneSignal;
    private @Nullable BlockPos linkTarget;

    public MultiblockHatchBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, HatchRole role) {
        super(type, pos, state);
        this.role = role;
    }

    public void setController(@Nullable BlockPos pos) {
        this.controllerPos = pos;
        setChanged();
    }

    public @Nullable BlockPos controllerPos() {
        return controllerPos;
    }

    public HatchTier tier() {
        if (getBlockState().hasProperty(MultiblockHatchBlock.TIER))
            return getBlockState().getValue(MultiblockHatchBlock.TIER);
        return HatchTier.CAST_IRON;
    }

    public @Nullable MultiblockControllerBlockEntity controller() {
        if (level == null || controllerPos == null || !level.isLoaded(controllerPos))
            return null;
        if (level.getBlockEntity(controllerPos) instanceof MultiblockControllerBlockEntity c)
            return c;
        return null;
    }

    public void notifyControllerDirty() {
        MultiblockControllerBlockEntity c = controller();
        if (c != null)
            c.requestScan();
    }

    public void updateRedstoneSignal(int signal) {
        if (this.redstoneSignal == signal)
            return;
        this.redstoneSignal = signal;
        setChanged();
        MultiblockControllerBlockEntity c = controller();
        if (c != null)
            c.onRedstoneChanged(signal);
    }

    public int redstoneSignal() {
        return redstoneSignal;
    }

    /**
     * Heat Input Hatch only: tells a Heat Exchanger whose Heat Pipe chain ends under this hatch what the structure needs,
     * the same way a heated machine does (the exchanger only serves a {@link HeatDemander} above the chain).
     */
    @Override
    public HeatCondition heatDemand() {
        if (role != HatchRole.HEAT_INPUT)
            return HeatCondition.NONE;
        MultiblockControllerBlockEntity c = controller();
        return c == null ? HeatCondition.NONE : c.heatDemand();
    }

    /** Heat Input Hatch only: a Cold Plate beside it serves the structure's cold (the Cryo Forge), so the plate drains only while it works. */
    @Override
    public ColdLevel coldDemand() {
        if (role != HatchRole.HEAT_INPUT)
            return ColdLevel.NONE;
        MultiblockControllerBlockEntity c = controller();
        return c == null ? ColdLevel.NONE : c.coldDemand();
    }

    /** Link Bus only: the Link Bus whose structure receives this structure's outputs. */
    public @Nullable BlockPos linkTarget() {
        return linkTarget;
    }

    public void setLinkTarget(@Nullable BlockPos target) {
        this.linkTarget = target;
        setChanged();
    }

    public @Nullable IItemHandler itemCapability() {
        if (!role.acceptsItems())
            return null;
        MultiblockControllerBlockEntity c = controller();
        if (c == null || !c.isFormed())
            return null;
        return switch (role) {
            case ITEM_INPUT -> c.itemInputHandler();
            case CATALYST -> c.catalystHandler();
            case ASH_TRAP -> c.ashHandler();
            default -> c.itemOutputHandler();
        };
    }

    public @Nullable IFluidHandler fluidCapability() {
        if (!role.acceptsFluids())
            return null;
        MultiblockControllerBlockEntity c = controller();
        if (c == null || !c.isFormed())
            return null;
        return switch (role) {
            case FLUID_INPUT -> c.fluidInputHandler();
            case FLUID_OUTPUT -> c.fluidOutputHandler();
            case MAINTENANCE -> c.maintenanceFluidHandler();
            case ECONOMIZER -> c.wasteHandler();
            default -> null;
        };
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        if (controllerPos != null)
            tag.put("Controller", NbtUtils.writeBlockPos(controllerPos));
        tag.putInt("Redstone", redstoneSignal);
        if (linkTarget != null)
            tag.put("LinkTarget", NbtUtils.writeBlockPos(linkTarget));
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        controllerPos = NbtUtils.readBlockPos(tag, "Controller").orElse(null);
        redstoneSignal = tag.getInt("Redstone");
        linkTarget = NbtUtils.readBlockPos(tag, "LinkTarget").orElse(null);
    }
}
