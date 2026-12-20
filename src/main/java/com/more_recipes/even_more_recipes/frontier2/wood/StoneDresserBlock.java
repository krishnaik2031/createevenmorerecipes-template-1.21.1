package com.more_recipes.even_more_recipes.frontier2.wood;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlock;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** See {@link StoneDresserBlockEntity}. */
public class StoneDresserBlock extends WorkshopMachineBlock<StoneDresserBlockEntity> {

    public StoneDresserBlock(Properties properties) {
        super(properties, false);
    }

    @Override
    public Class<StoneDresserBlockEntity> getBlockEntityClass() {
        return StoneDresserBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends StoneDresserBlockEntity> getBlockEntityType() {
        return Woodworks.STONE_DRESSER.type().get();
    }
}
