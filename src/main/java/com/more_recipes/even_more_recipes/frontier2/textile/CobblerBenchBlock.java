package com.more_recipes.even_more_recipes.frontier2.textile;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlock;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** See {@link CobblerBenchBlockEntity}. */
public class CobblerBenchBlock extends WorkshopMachineBlock<CobblerBenchBlockEntity> {

    public CobblerBenchBlock(Properties properties) {
        super(properties, false);
    }

    @Override
    public Class<CobblerBenchBlockEntity> getBlockEntityClass() {
        return CobblerBenchBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends CobblerBenchBlockEntity> getBlockEntityType() {
        return Textile.COBBLER_BENCH.type().get();
    }
}
