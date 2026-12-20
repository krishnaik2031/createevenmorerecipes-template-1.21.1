package com.more_recipes.even_more_recipes.frontier2.textile;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlock;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** See {@link RopeWalkBlockEntity}. */
public class RopeWalkBlock extends WorkshopMachineBlock<RopeWalkBlockEntity> {

    public RopeWalkBlock(Properties properties) {
        super(properties, false);
    }

    @Override
    public Class<RopeWalkBlockEntity> getBlockEntityClass() {
        return RopeWalkBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends RopeWalkBlockEntity> getBlockEntityType() {
        return Textile.ROPE_WALK.type().get();
    }
}
