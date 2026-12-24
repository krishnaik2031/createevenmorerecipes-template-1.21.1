package com.more_recipes.even_more_recipes.workshop.machine.kit;

import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.simibubi.create.foundation.recipe.IRecipeTypeInfo;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/** The block entity of every {@link MachineKit} machine. */
public final class KitMachineBlockEntity extends WorkshopMachineBlockEntity<KitRecipe> {

    KitMachineBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, boolean compressed, MachineLayout layout) {
        super(type, pos, state, compressed, layout);
    }

    /** Read from the block, because the base constructor may ask before our own fields are set. */
    @Override
    protected IRecipeTypeInfo recipeTypeInfo() {
        return ((KitMachineBlock) getBlockState().getBlock()).recipes();
    }
}
