package com.more_recipes.even_more_recipes.workshop.machine.kit;

import java.util.function.Supplier;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlock;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;

import net.minecraft.world.level.block.entity.BlockEntityType;

/** The block of a {@link MachineKit} machine; it knows its recipe type, which the shared block entity reads. */
public final class KitMachineBlock extends WorkshopMachineBlock<KitMachineBlockEntity> {

    private final Supplier<BlockEntityType<KitMachineBlockEntity>> type;
    private final WorkshopRecipeType recipes;

    KitMachineBlock(Properties properties, boolean compressed, Supplier<BlockEntityType<KitMachineBlockEntity>> type,
                    WorkshopRecipeType recipes) {
        super(properties, compressed);
        this.type = type;
        this.recipes = recipes;
    }

    WorkshopRecipeType recipes() {
        return recipes;
    }

    @Override
    public Class<KitMachineBlockEntity> getBlockEntityClass() {
        return KitMachineBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends KitMachineBlockEntity> getBlockEntityType() {
        return WorkshopMachines.typeOf(this, type.get());
    }
}
