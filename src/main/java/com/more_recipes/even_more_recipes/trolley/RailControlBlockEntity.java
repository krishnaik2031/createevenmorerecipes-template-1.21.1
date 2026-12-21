package com.more_recipes.even_more_recipes.trolley;

import java.util.List;

import com.more_recipes.even_more_recipes.millworks.pneumatic.TubeItem;
import com.simibubi.create.api.equipment.goggles.IHaveGoggleInformation;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The block entity of the Signal Block, Rail Booster, Rail Brake and Trolley Detector (the kind comes from the block).
 * It acts when a trolley is handed into it ({@link #onEnter}): changes its speed, holds it, or counts it.
 */
public class RailControlBlockEntity extends RailPartBlockEntity implements IHaveGoggleInformation {

    private long passed;
    private String lastAddress = "";
    private int lastItems;
    /** Game time of the last trolley a signal let through (transient). */
    private long lastPass = -1_000_000L;
    /** Game time the detector's pulse ends (transient). */
    private long pulseUntil;
    /** Fill Detector: the comparator strength of the trolley that just passed (transient) and the percent it showed (saved, for goggles and Display Links). */
    private int fillSignal;
    private int lastFill;

    public RailControlBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    public ControlKind kind() {
        return ((RailControlBlock) getBlockState().getBlock()).kind();
    }

    private boolean powered() {
        return getBlockState().getValue(RailPartBlock.POWERED);
    }

    public long passed() {
        return passed;
    }

    public String lastAddress() {
        return lastAddress;
    }

    public int lastItems() {
        return lastItems;
    }

    /** Fill Detector: the comparator output (0 once {@value Trolleys#FILL_HOLD} ticks have passed). */
    public int fillSignal() {
        return fillSignal;
    }

    /** Fill Detector: how full the last trolley was, in percent. */
    public int lastFill() {
        return lastFill;
    }

    /** Trolleys a signal holds right now. */
    public int holding() {
        int held = 0;
        for (TubeItem item : items)
            if (item.speed <= 0)
                held++;
        return held;
    }

    private void light(boolean lit) {
        BlockState state = getBlockState();
        if (state.getValue(RailControlBlock.LIT) != lit) {
            level.setBlock(worldPosition, state.setValue(RailControlBlock.LIT, lit), 3);
            level.updateNeighbourForOutputSignal(worldPosition, state.getBlock());
        }
    }

    @Override
    protected void onEnter(TubeItem item) {
        long now = level.getGameTime();
        switch (kind()) {
            case SIGNAL -> {
                if (powered() || now - lastPass < Trolleys.HEADWAY || holding() > 0) {
                    hold(item);
                    light(true);
                } else {
                    lastPass = now;
                }
            }
            case BOOSTER -> {
                float cap = Trolleys.effectiveCap(localCap(), item.stack);
                if (powered() && item.speed < cap) {
                    item.speed = Math.min(cap, item.speed + Trolleys.BOOST);
                    resend(item);
                    light(true);
                    pulseUntil = now + 10;
                }
            }
            case BRAKE -> {
                if (!powered() && item.speed > Trolleys.BRAKE_SPEED) {
                    item.speed = Trolleys.BRAKE_SPEED;
                    resend(item);
                    light(true);
                    pulseUntil = now + 10;
                }
            }
            case FILL -> {
                passed++;
                lastFill = Math.round(TrolleyItem.fill(item.stack) * 100);
                fillSignal = TrolleyItem.fillSignal(item.stack);
                light(true);
                level.updateNeighbourForOutputSignal(worldPosition, getBlockState().getBlock());
                pulseUntil = now + Trolleys.FILL_HOLD;
                setChanged();
                sendData();
            }
            case DETECTOR -> {
                passed++;
                lastAddress = TrolleyItem.address(item.stack);
                lastItems = TrolleyItem.count(item.stack);
                light(true);
                pulseUntil = now + Trolleys.PULSE;
                setChanged();
                sendData();
            }
        }
    }

    @Override
    protected boolean canRelease(TubeItem item) {
        long now = level.getGameTime();
        if (powered() || now - lastPass < Trolleys.HEADWAY)
            return false;
        lastPass = now;
        return true;
    }

    @Override
    protected void serverTick() {
        super.serverTick();
        if (kind() == ControlKind.SIGNAL) {
            boolean red = powered() || holding() > 0;
            if (red != getBlockState().getValue(RailControlBlock.LIT))
                light(red);
        } else if (pulseUntil != 0 && level.getGameTime() >= pulseUntil) {
            pulseUntil = 0;
            light(false);
            if (fillSignal != 0) {
                fillSignal = 0;
                level.updateNeighbourForOutputSignal(worldPosition, getBlockState().getBlock());
            }
        }
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        tag.putLong("Passed", passed);
        tag.putString("LastAddress", lastAddress);
        tag.putInt("LastItems", lastItems);
        tag.putInt("LastFill", lastFill);
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        passed = tag.getLong("Passed");
        lastAddress = tag.getString("LastAddress");
        lastItems = tag.getInt("LastItems");
        lastFill = tag.getInt("LastFill");
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        tooltip.add(Component.literal("    ").append(getBlockState().getBlock().getName()));
        String key = "createevenmorerecipes.trolley.control." + kind().name().toLowerCase() + (powered() ? ".powered" : ".idle");
        tooltip.add(Component.literal("    ").append(Component.translatable(key)).withStyle(ChatFormatting.AQUA));
        if (kind() == ControlKind.FILL) {
            tooltip.add(Component.literal("    ").append(Component.translatable("createevenmorerecipes.trolley.control.fill_last",
                lastFill)).withStyle(ChatFormatting.GRAY));
            tooltip.add(Component.literal("    ").append(Component.translatable("createevenmorerecipes.trolley.control.passed",
                passed)).withStyle(ChatFormatting.GRAY));
        }
        if (kind() == ControlKind.DETECTOR) {
            tooltip.add(Component.literal("    ").append(Component.translatable("createevenmorerecipes.trolley.control.passed",
                passed)).withStyle(ChatFormatting.GRAY));
            tooltip.add(Component.literal("    ").append(Component.translatable("createevenmorerecipes.logistics2.tube.last",
                lastAddress.isEmpty() ? Component.translatable("createevenmorerecipes.logistics2.tube.no_address") : lastAddress))
                .withStyle(ChatFormatting.DARK_GRAY));
        }
        return true;
    }
}
