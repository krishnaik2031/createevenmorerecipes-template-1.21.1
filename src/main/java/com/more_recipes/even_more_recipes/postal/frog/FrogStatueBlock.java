package com.more_recipes.even_more_recipes.postal.frog;

import java.util.Map;

import com.more_recipes.even_more_recipes.indlog.floor.FloorShapes;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Decor: a sitting frog (Frog Statues) or a lily-pad post (Frog Perches). Facing only; nothing ticks. */
public class FrogStatueBlock extends Block {

    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    /** The statue, drawn facing north: body, head and the two eyes. */
    public static final VoxelShape STATUE = Shapes.or(Block.box(3, 0, 3, 13, 6, 14), Block.box(4, 6, 2, 12, 9, 10));
    /** The perch: a post and a lily pad on top. */
    public static final VoxelShape PERCH = Shapes.or(Block.box(6, 0, 6, 10, 13, 10), Block.box(2, 13, 2, 14, 14, 14));

    private final Map<Direction, VoxelShape> shapes;

    public FrogStatueBlock(Properties properties, VoxelShape northShape) {
        super(properties);
        this.shapes = FloorShapes.horizontal(northShape);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state.getValue(FACING));
    }
}
