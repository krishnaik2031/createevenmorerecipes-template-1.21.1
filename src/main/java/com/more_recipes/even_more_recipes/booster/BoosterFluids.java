package com.more_recipes.even_more_recipes.booster;

import java.util.List;

import com.more_recipes.even_more_recipes.ore_processing.OreProcessing;

/**
 * The Booster Fluids update's own fluids: bucketless, blockless slurries tinted by {@code BoosterClient}. Lang
 * {@code fluid_type.createevenmorerecipes.<id>}.
 */
public final class BoosterFluids {

    /** Superfluid Coolant: the top Hyper grade (x1.5 speed, ceiling +2). Liquid Neon + Supercooled Frost Quartz at Absolute cold. */
    public static final OreProcessing.Slurry SUPERFLUID_COOLANT = OreProcessing.slurry("superfluid_coolant", 0xFFC8F4FF, false);

    private BoosterFluids() {}

    public static List<OreProcessing.Slurry> all() {
        return List.of(SUPERFLUID_COOLANT);
    }

    static void init() {}
}
