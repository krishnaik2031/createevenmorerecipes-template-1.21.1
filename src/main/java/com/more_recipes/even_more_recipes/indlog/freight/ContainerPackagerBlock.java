package com.more_recipes.even_more_recipes.indlog.freight;

import com.more_recipes.even_more_recipes.indlog.IndLog;
import com.more_recipes.even_more_recipes.network.crate.CargoPackagerBlock;
import com.simibubi.create.content.logistics.packager.PackagerBlockEntity;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** A Cargo Packager that packs Freight Containers (81 stacks). */
public class ContainerPackagerBlock extends CargoPackagerBlock {

    public ContainerPackagerBlock(Properties properties) {
        super(properties);
    }

    @Override
    public BlockEntityType<? extends PackagerBlockEntity> getBlockEntityType() {
        return IndLog.CONTAINER_PACKAGER_BE.get();
    }
}
