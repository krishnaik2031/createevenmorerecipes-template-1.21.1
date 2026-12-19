package com.more_recipes.even_more_recipes.fluids3;

import com.more_recipes.even_more_recipes.compressed_kinetics.CompressedMachine;

import net.minecraft.world.level.block.state.BlockState;

/**
 * Marks the block of a Fluid Expansion III machine that has a Compressed twin (chat 4). A block entity asks its own block
 * ({@link #scale}) in a field initialiser, so one class serves both tiers: a Compressed machine has {@value #FACTOR} times the tank,
 * and does {@value #FACTOR} times the work per tick for {@value #FACTOR} times the stress, the same efficiency in an eighth of
 * the space (the Redox Charger and Discharger still give back 70%).
 */
public interface Tiered {

    /** Tank size, throughput and stress of a Compressed machine compared to the plain one ({@link CompressedMachine#STRESS_MULTIPLIER}). */
    int FACTOR = (int) CompressedMachine.STRESS_MULTIPLIER;

    boolean compressedTier();

    /** True when the block at {@code state} is the Compressed twin. */
    static boolean is(BlockState state) {
        return state.getBlock() instanceof Tiered tiered && tiered.compressedTier();
    }

    /** 1 for a plain machine, {@link #FACTOR} for a Compressed one. */
    static int scale(BlockState state) {
        return is(state) ? FACTOR : 1;
    }
}
