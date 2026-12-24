package com.more_recipes.even_more_recipes.workshop.machine.kit;

import java.util.List;

import com.more_recipes.even_more_recipes.industry.exchanger.HeatDemander;
import com.more_recipes.even_more_recipes.ore_processing.autoclave.AutoclaveHeat;
import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.simibubi.create.content.processing.burner.BlazeBurnerBlock.HeatLevel;
import com.simibubi.create.content.processing.recipe.HeatCondition;
import com.simibubi.create.foundation.recipe.IRecipeTypeInfo;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/** The block entity of every {@link MachineKit} machine. */
public final class KitMachineBlockEntity extends WorkshopMachineBlockEntity<KitRecipe> implements HeatDemander {

    /** The heat below, for machines with {@link MachineLayout#withHeat}; always NONE for the others. */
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

    void requestHeatScan() {
        heatScanRequested = true;
    }

    @Override
    public void lazyTick() {
        super.lazyTick();
        heatScanRequested = true;
    }

    private boolean heatOk() {
        return !layout.heated() || currentRecipe == null || heat.satisfies(currentRecipe.getRequiredHeat());
    }

    @Override
    public void tick() {
        if (layout.heated() && level != null && !level.isClientSide) {
            if (heatScanRequested) {
                heatScanRequested = false;
                AutoclaveHeat found = holdHeat(AutoclaveHeat.of(level.getBlockState(worldPosition.below())));
                if (!found.equals(heat)) {
                    heat = found;
                    markDirty();
                }
            }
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
        return state == State.RUNNING && level != null && !level.isClientSide && !heatOk() ? State.NEEDS_HEAT : state;
    }

    @Override
    protected MutableComponent needsHeatText() {
        return Component.translatable("createevenmorerecipes.gemworks.needs_heat");
    }

    @Override
    public HeatCondition heatDemand() {
        return !layout.heated() || currentRecipe == null || stalled || workingSpeed() < layout.minRpm() ? HeatCondition.NONE
            : currentRecipe.getRequiredHeat();
    }

    @Override
    public void write(CompoundTag compound, HolderLookup.Provider registries, boolean clientPacket) {
        if (layout.heated()) {
            compound.putInt("HeatLevel", heat.level().ordinal());
            compound.putBoolean("HeatUltra", heat.ultra());
        }
        super.write(compound, registries, clientPacket);
    }

    @Override
    protected void read(CompoundTag compound, HolderLookup.Provider registries, boolean clientPacket) {
        if (layout.heated()) {
            HeatLevel[] levels = HeatLevel.values();
            heat = new AutoclaveHeat(levels[Math.clamp(compound.getInt("HeatLevel"), 0, levels.length - 1)], compound.getBoolean("HeatUltra"));
            heatScanRequested = true;
        }
        super.read(compound, registries, clientPacket);
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        super.addToGoggleTooltip(tooltip, isPlayerSneaking);
        if (layout.heated())
            tooltip.add(Component.literal("    ").append(Component.translatable("createevenmorerecipes.crucible.heat",
                Component.translatable("createevenmorerecipes.crucible.heat." + heat.key()))).withStyle(ChatFormatting.GRAY));
        return true;
    }
}
