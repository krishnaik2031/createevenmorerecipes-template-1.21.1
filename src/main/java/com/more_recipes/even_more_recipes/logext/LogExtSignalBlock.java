package com.more_recipes.even_more_recipes.logext;

import java.util.function.Supplier;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * An extension plate that gives out redstone (the Gauge Output): a weak signal on every side, read from
 * {@link LogExtBlockEntity#redstoneSignal()}. The block entity updates its neighbours when the signal changes.
 */
public class LogExtSignalBlock extends LogExtBlock {

    public LogExtSignalBlock(Properties properties, LogExtKind kind,
                             Supplier<? extends BlockEntityType<? extends LogExtBlockEntity>> type) {
        super(properties, kind, type);
    }

    @Override
    protected boolean isSignalSource(BlockState state) {
        return true;
    }

    @Override
    protected int getSignal(BlockState state, BlockGetter level, BlockPos pos, Direction direction) {
        return level.getBlockEntity(pos) instanceof LogExtBlockEntity extension ? extension.redstoneSignal() : 0;
    }
}
