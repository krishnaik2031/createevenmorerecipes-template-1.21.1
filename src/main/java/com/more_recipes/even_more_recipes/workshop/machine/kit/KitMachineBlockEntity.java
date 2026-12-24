package com.more_recipes.even_more_recipes.workshop.machine.kit;

import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.simibubi.create.foundation.recipe.IRecipeTypeInfo;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import com.more_recipes.even_more_recipes.industry.exchanger.HeatDemander;
import com.more_recipes.even_more_recipes.ore_processing.autoclave.AutoclaveHeat;
import com.simibubi.create.content.processing.recipe.HeatCondition;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

/** The block entity of every {@link MachineKit} machine. A heated one works only while the burner below is hot enough for its recipe. */
public final class KitMachineBlockEntity extends WorkshopMachineBlockEntity<KitRecipe> implements HeatDemander {

    private AutoclaveHeat heat = AutoclaveHeat.NONE;
    private boolean heatScanRequested = true;

    KitMachineBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, boolean compressed, MachineLayout layout) {
        super(type, pos, state, compressed, layout);
    }

    /** Read from the block, because the base constructor may ask before our own fields are set. */
    @Override
    protected IRecipeTypeInfo recipeTypeInfo() {
        return ((KitMachineBlock) getBlockState().getBlock()).recipes();
    }

    /** The block below changed: look at it again on the next tick. */
    void requestHeatScan() {
        heatScanRequested = true;
    }

    @Override
    public void lazyTick() {
        super.lazyTick();
        heatScanRequested = true;
    }

    private void scanHeat() {
        AutoclaveHeat found = holdHeat(AutoclaveHeat.of(level.getBlockState(worldPosition.below())));
        if (found.equals(heat))
            return;
        heat = found;
        markDirty();
    }

    /** True if there is no recipe yet, or the heat under the machine is enough for it. */
    private boolean heatOk() {
        return currentRecipe == null || heat.satisfies(currentRecipe.getRequiredHeat());
    }

    /** What a Heat Exchanger should send here: the current recipe's heat while the machine turns. */
    @Override
    public HeatCondition heatDemand() {
        if (currentRecipe == null || stalled || workingSpeed() < layout.minRpm())
            return HeatCondition.NONE;
        return currentRecipe.getRequiredHeat();
    }

    @Override
    public void tick() {
        if (layout.heated() && level != null && !level.isClientSide) {
            if (heatScanRequested) {
                heatScanRequested = false;
                scanHeat();
            }
            // A finished cycle that was waiting for room must not complete while the heat is missing.
            if (!heatOk())
                progress = Math.min(progress, processingTime(currentRecipe) - 1);
        }
        super.tick();
    }

    @Override
    protected float speedMultiplier() {
        return heatOk() ? super.speedMultiplier() : 0;
    }

    @Override
    public State state() {
        State state = super.state();
        if (state == State.RUNNING && level != null && !level.isClientSide && !heatOk())
            return State.NEEDS_HEAT;
        return state;
    }

    @Override
    protected MutableComponent needsHeatText() {
        return Component.translatable("createevenmorerecipes.gemworks.needs_heat");
    }
}
