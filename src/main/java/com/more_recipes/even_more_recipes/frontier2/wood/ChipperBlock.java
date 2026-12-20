package com.more_recipes.even_more_recipes.frontier2.wood;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlock;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** See {@link ChipperBlockEntity}. */
public class ChipperBlock extends WorkshopMachineBlock<ChipperBlockEntity> {

    public ChipperBlock(Properties properties) {
        super(properties, false);
    }

    @Override
    public Class<ChipperBlockEntity> getBlockEntityClass() {
        return ChipperBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends ChipperBlockEntity> getBlockEntityType() {
        return Woodworks.WOOD_CHIPPER.type().get();
    }
}
