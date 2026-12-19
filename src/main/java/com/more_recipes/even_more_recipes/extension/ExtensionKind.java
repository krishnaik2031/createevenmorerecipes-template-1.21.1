package com.more_recipes.even_more_recipes.extension;

import java.util.Locale;

import org.jetbrains.annotations.Nullable;

import com.more_recipes.even_more_recipes.parallel.routing.RoutedMachine;
import com.simibubi.create.content.kinetics.base.BlockBreakingKineticBlockEntity;
import com.simibubi.create.content.kinetics.base.IRotate;
import com.simibubi.create.content.kinetics.deployer.DeployerBlockEntity;
import com.simibubi.create.content.kinetics.fan.EncasedFanBlock;
import com.simibubi.create.content.kinetics.fan.EncasedFanBlockEntity;
import com.simibubi.create.content.kinetics.millstone.MillstoneBlockEntity;
import com.simibubi.create.content.kinetics.mixer.MechanicalMixerBlockEntity;
import com.simibubi.create.content.kinetics.press.MechanicalPressBlockEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

/**
 * What an Extension block bolts onto: the host machine type and which of its faces take an extension. An extension's
 * FACING points at its host, the shaft input is on the back. A host face is refused when it carries a shaft (rotation
 * goes there), is the machine's working face (the Press's and Mixer's underside, a Millstone's top and bottom, the
 * pole of a Deployer, the working end of a Saw or Drill) or the machine is a Parallel row member (its row parts
 * occupy the sides). Guide: {@code guide/systems/extensions.md}.
 */
public enum ExtensionKind {
    /** Encased Fan: its air current is boosted through {@code FanBoost}, not the Maintenance speed factor. */
    FAN,
    PRESS,
    MIXER,
    MILLSTONE,
    DEPLOYER,
    /** Saws and Drills (everything on {@code BlockBreakingKineticBlockEntity}). */
    CUTTER;

    /** Lang segment: {@code press}, {@code cutter}... */
    public String key() {
        return name().toLowerCase(Locale.ROOT);
    }

    public boolean isHost(@Nullable BlockEntity be) {
        if (be == null || be instanceof RoutedMachine)
            return false;
        return switch (this) {
            case FAN -> be instanceof EncasedFanBlockEntity;
            case PRESS -> be instanceof MechanicalPressBlockEntity;
            case MIXER -> be instanceof MechanicalMixerBlockEntity;
            case MILLSTONE -> be instanceof MillstoneBlockEntity;
            case DEPLOYER -> be instanceof DeployerBlockEntity;
            case CUTTER -> be instanceof BlockBreakingKineticBlockEntity;
        };
    }

    /**
     * Whether an extension may touch {@code hostState}'s {@code face} (the host's side facing the extension).
     * Block-state only, so placement and the block entity ask the same question.
     */
    public boolean acceptsFace(LevelReader level, BlockPos hostPos, BlockState hostState, Direction face) {
        if (this == FAN)
            return hostState.getBlock() instanceof EncasedFanBlock
                && hostState.getValue(EncasedFanBlock.FACING).getAxis() != face.getAxis();
        if (hostState.getBlock() instanceof IRotate rotate && rotate.hasShaftTowards(level, hostPos, hostState, face))
            return false;
        return switch (this) {
            case PRESS, MIXER -> face != Direction.DOWN;
            case MILLSTONE -> face.getAxis() != Direction.Axis.Y;
            case DEPLOYER, CUTTER -> !hostState.hasProperty(BlockStateProperties.FACING)
                || hostState.getValue(BlockStateProperties.FACING) != face;
            default -> true;
        };
    }

    /**
     * The host block entity an extension at {@code extensionPos} facing {@code facing} is attached to, or null. The
     * block entity must be the exact host type, its state must accept the face, and the chunk must be loaded.
     */
    public @Nullable BlockEntity hostAt(LevelReader level, BlockPos extensionPos, Direction facing) {
        BlockPos hostPos = extensionPos.relative(facing);
        if (!level.hasChunkAt(hostPos))
            return null;
        BlockEntity be = level.getBlockEntity(hostPos);
        if (!isHost(be) || !acceptsFace(level, hostPos, level.getBlockState(hostPos), facing.getOpposite()))
            return null;
        return be;
    }

    /** Placement helper: is there a host on the {@code towards} side of {@code pos}? */
    public boolean hasHost(LevelReader level, BlockPos pos, Direction towards) {
        return hostAt(level, pos, towards) != null;
    }
}
