package com.more_recipes.even_more_recipes.multiblocks;

import org.jetbrains.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/**
 * Shared hatch/port block for all 18 Grand Multiblocks. Has a {@link HatchTier} property so players
 * can upgrade hatches in place with a {@link HatchUpgradeItem} without rebuilding the structure.
 * Passive: NO ticker — capabilities delegate straight to the linked controller.
 */
public class MultiblockHatchBlock extends Block implements EntityBlock {

    public static final EnumProperty<HatchTier> TIER = EnumProperty.create("tier", HatchTier.class);

    public final HatchRole role;

    public MultiblockHatchBlock(Properties properties, HatchRole role) {
        super(properties);
        this.role = role;
        registerDefaultState(stateDefinition.any().setValue(TIER, HatchTier.CAST_IRON));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(TIER);
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new MultiblockHatchBlockEntity(GrandMultiblocks.HATCH_BE.get(role).get(), pos, state, role);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        if (!state.is(newState.getBlock())) {
            BlockEntity be = level.getBlockEntity(pos);
            if (be instanceof MultiblockHatchBlockEntity hatch)
                hatch.notifyControllerDirty();
        }
        super.onRemove(state, level, pos, newState, movedByPiston);
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block neighborBlock, BlockPos neighborPos,
            boolean movedByPiston) {
        super.neighborChanged(state, level, pos, neighborBlock, neighborPos, movedByPiston);
        if (role.redstone && !level.isClientSide) {
            BlockEntity be = level.getBlockEntity(pos);
            if (be instanceof MultiblockHatchBlockEntity hatch)
                hatch.updateRedstoneSignal(level.getBestNeighborSignal(pos));
        }
    }

    @Override
    protected boolean hasAnalogOutputSignal(BlockState state) {
        return role.redstone;
    }

    @Override
    protected int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos) {
        if (!role.redstone)
            return 0;
        BlockEntity be = level.getBlockEntity(pos);
        if (be instanceof MultiblockHatchBlockEntity hatch) {
            MultiblockControllerBlockEntity controller = hatch.controller();
            if (controller != null)
                return controller.comparatorOutput();
        }
        return 0;
    }
}
