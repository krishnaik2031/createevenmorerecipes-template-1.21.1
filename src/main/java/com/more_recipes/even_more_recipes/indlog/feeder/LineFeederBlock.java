package com.more_recipes.even_more_recipes.indlog.feeder;

import com.more_recipes.even_more_recipes.indlog.IndLog;
import com.more_recipes.even_more_recipes.network.port.ProductionPortBlock;
import com.simibubi.create.content.logistics.packager.PackagerBlockEntity;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** The Line Feeder (see {@link LineFeederBlockEntity}): a Production Port that also reads framework machines. */
public class LineFeederBlock extends ProductionPortBlock {

    public LineFeederBlock(Properties properties) {
        super(properties);
    }

    @Override
    public BlockEntityType<? extends PackagerBlockEntity> getBlockEntityType() {
        return IndLog.LINE_FEEDER_BE.get();
    }
}
