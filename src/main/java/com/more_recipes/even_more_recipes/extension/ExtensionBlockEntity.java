package com.more_recipes.even_more_recipes.extension;

import java.util.List;

import org.jetbrains.annotations.Nullable;

import com.more_recipes.even_more_recipes.lubrication.Lubrications;
import com.more_recipes.even_more_recipes.maintenance.MachineBuffs;
import com.simibubi.create.content.kinetics.base.KineticBlockEntity;
import com.simibubi.create.foundation.utility.CreateLang;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The kinetic half of an {@link ExtensionBlock}. The RPM sets the stage (below 128 / 128 to 255 / 256 and up), the stage
 * sets the boost and the stress per RPM; the Thermal tier multiplies the boost by {@value #THERMAL_BOOST} and the stress by
 * {@value #THERMAL_STRESS}.
 *
 * <ul>
 * <li><b>Fan Extensions</b> (subclass {@code FanExtensionBlockEntity}): the boost is {@code FanBoost}'s processing
 * multiplier (2 / 4 / 6).</li>
 * <li><b>Every other host</b> (a heater's boost is its fuel economy instead of a speed, see {@link #effect()}): every {@value MachineBuffs#EXTENSION_REFRESH_TICKS} ticks (and on a speed change or a
 * neighbour change) the extension offers its factor (1.5 / 2 / 3) to the host's {@code BuffState}; it multiplies with the
 * Maintenance speed channels inside the host's speed cap. No per-tick scan: the host is looked up only on a refresh.</li>
 * </ul>
 */
public class ExtensionBlockEntity extends KineticBlockEntity {

    /** Boost per stage (index 1 to 3): below 128 RPM, 128 to 255 RPM, 256 RPM and up. */
    public static final float[] BOOST = {1f, 1.5f, 2f, 3f};
    /** Stress per RPM per stage (the Fan Extension's 2 / 4 / 6). */
    public static final float[] STRESS = {0f, 2f, 4f, 6f};
    public static final int MAX_STAGE = 3;
    public static final float THERMAL_BOOST = 1.5f;
    public static final float THERMAL_STRESS = 2f;

    /** The host this extension offered to at the last refresh (server), to withdraw the offer when it leaves. */
    private @Nullable BlockPos offeredTo;
    private int lastSignal;

    public ExtensionBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    /** 1 below 128 RPM, 2 from 128, 3 from 256. */
    public static int stageFor(float rpm) {
        float speed = Math.abs(rpm);
        return speed >= 256 ? 3 : speed >= 128 ? 2 : 1;
    }

    public ExtensionKind kind() {
        return getBlockState().getBlock() instanceof ExtensionBlock block ? block.kind() : ExtensionKind.FAN;
    }

    public boolean isThermal() {
        return getBlockState().getBlock() instanceof ExtensionBlock block && block.thermal();
    }

    public float boostScale() {
        return isThermal() ? THERMAL_BOOST : 1;
    }

    public float stressScale() {
        return isThermal() ? THERMAL_STRESS : 1;
    }

    public Direction facing() {
        return getBlockState().getValue(ExtensionBlock.FACING);
    }

    /** The current stage (1 when stopped or overstressed: {@link #getSpeed()} is 0 then). */
    public int stage() {
        return stageFor(getSpeed());
    }

    /** The boost on a non-fan host right now: 1 when stopped, overstressed or not attached. */
    public float boost() {
        float speed = getSpeed();
        return speed == 0 ? 1 : BOOST[stageFor(speed)] * boostScale();
    }

    /**
     * What the extension does to its host right now, as a multiplier: the speed factor for most hosts, the fuel economy of
     * a heater (Burner Bellows Extension). 1 when stopped. For goggles and the Display Source.
     */
    public float effect() {
        float boost = boost();
        return kind() == ExtensionKind.BELLOWS ? MachineBuffs.burnShare(boost) : boost;
    }

    /** The host this extension is bolted to (both sides), or null. */
    public @Nullable BlockEntity host() {
        return level == null ? null : kind().hostAt(level, worldPosition, facing());
    }

    public boolean isAttached() {
        return host() != null;
    }

    // ---- Stress ---------------------------------------------------------------------------------------------------

    /** Stress per RPM. Create multiplies this by the current RPM to get the total SU used. */
    @Override
    public float calculateStressApplied() {
        float impact = STRESS[stageFor(getTheoreticalSpeed())] * stressScale();
        this.lastStressApplied = impact;
        return impact;
    }

    /** Create reads a block's stress-per-RPM only when it joins a network: tell it whenever the stage changes. */
    @Override
    public void onSpeedChanged(float previousSpeed) {
        super.onSpeedChanged(previousSpeed);
        if (level == null || level.isClientSide)
            return;
        if (hasNetwork() && STRESS[stageFor(getTheoreticalSpeed())] * stressScale() != lastStressApplied)
            getOrCreateNetwork().updateStressFor(this, calculateStressApplied());
        refreshHost();
    }

    /** Server: tell comparators when the signal changed (a speed change, a host placed or removed). */
    private void updateSignal() {
        int signal = signal();
        if (signal != lastSignal) {
            lastSignal = signal;
            level.updateNeighbourForOutputSignal(worldPosition, getBlockState().getBlock());
        }
    }

    // ---- Offering the boost to the host ---------------------------------------------------------------------------

    @Override
    public void tick() {
        super.tick();
        if (level != null && !level.isClientSide
            && Math.floorMod(level.getGameTime() + worldPosition.hashCode(), MachineBuffs.EXTENSION_REFRESH_TICKS) == 0)
            refreshHost();
    }

    /** Server: offer the boost to the host now (or withdraw it). Fan Extensions are read by {@code FanBoost} instead. */
    public void refreshHost() {
        if (level == null || level.isClientSide)
            return;
        updateSignal();
        if (usesFanBoost())
            return;
        BlockEntity host = host();
        BlockPos hostPos = host == null ? null : host.getBlockPos();
        if (offeredTo != null && !offeredTo.equals(hostPos)) {
            MachineBuffs.releaseExtension(level.getBlockEntity(offeredTo), worldPosition);
            offeredTo = null;
        }
        if (host != null) {
            MachineBuffs.offerExtension(host, worldPosition, boost());
            offeredTo = hostPos;
        }
    }

    /** True for the Fan Extensions: their boost goes through {@code FanBoost}, not the host's speed factor. */
    protected boolean usesFanBoost() {
        return kind() == ExtensionKind.FAN;
    }

    /** Broken or picked up (not a chunk unload): withdraw the offer so the host does not keep the boost. */
    @Override
    public void remove() {
        if (level != null && !level.isClientSide && offeredTo != null)
            MachineBuffs.releaseExtension(level.getBlockEntity(offeredTo), worldPosition);
        super.remove();
    }

    /** Comparator and Display Source: 0 when stopped or unattached, else 5 / 10 / 15 by stage. */
    public int signal() {
        return getSpeed() == 0 || !isAttached() ? 0 : stage() * 5;
    }

    // ---- Goggles ----------------------------------------------------------------------------------------------------

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        boolean added = super.addToGoggleTooltip(tooltip, isPlayerSneaking);
        if (!added)
            CreateLang.translate("gui.goggles.kinetic_stats").forGoggles(tooltip);
        BlockEntity host = host();
        if (host == null) {
            CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.not_attached",
                Component.translatable("tooltip.createevenmorerecipes.extension.host." + kind().key()))
                .withStyle(ChatFormatting.GOLD)).forGoggles(tooltip);
            return true;
        }
        addAttachedTooltip(tooltip, host);
        return true;
    }

    /** The lines shown while attached. Fan Extensions override this with their fan speed-up lines. */
    protected void addAttachedTooltip(List<Component> tooltip, BlockEntity host) {
        if (kind() == ExtensionKind.BELLOWS) {
            // A heater's fuel lasts longer; its heat level is never touched, so it is not a speed.
            CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.burn",
                host.getBlockState().getBlock().getName(), Lubrications.formatFactor(effect()))
                .withStyle(ChatFormatting.GRAY)).forGoggles(tooltip);
            CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.heat")
                .withStyle(ChatFormatting.DARK_GRAY)).forGoggles(tooltip);
            return;
        }
        CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.speedup",
            host.getBlockState().getBlock().getName(), Lubrications.formatFactor(boost()))
            .withStyle(ChatFormatting.GRAY)).forGoggles(tooltip);
        if (kind() == ExtensionKind.CRUSHER)
            CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.chance",
                Lubrications.formatFactor(Math.min(MachineBuffs.CHANCE_CAP, MachineBuffs.chanceShare(boost()))))
                .withStyle(ChatFormatting.GRAY)).forGoggles(tooltip);
        CreateLang.builder().add(Component.translatable("tooltip.createevenmorerecipes.extension.cap")
            .withStyle(ChatFormatting.DARK_GRAY)).forGoggles(tooltip);
    }
}
