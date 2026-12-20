package com.more_recipes.even_more_recipes.culinary.kitchen;

import java.util.List;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.simibubi.create.content.processing.recipe.StandardProcessingRecipe;
import com.simibubi.create.foundation.recipe.IRecipeTypeInfo;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The kitchen machines that need no heat (Proofing Cabinet, Noodle Press, Plating Station): a Workshop machine with the
 * station's layout and recipe type. The more specific recipe wins ({@link Station#mostSpecificFirst}).
 */
public class StationBlockEntity extends WorkshopMachineBlockEntity<StandardProcessingRecipe<SingleRecipeInput>> {

    private final Station station;

    public StationBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, Station station) {
        super(type, pos, state, false, station.layout);
        this.station = station;
    }

    @Override
    protected IRecipeTypeInfo recipeTypeInfo() {
        return station.recipeType();
    }

    @Override
    protected List<RecipeHolder<StandardProcessingRecipe<SingleRecipeInput>>> recipes() {
        return Station.mostSpecificFirst(super.recipes());
    }
}
