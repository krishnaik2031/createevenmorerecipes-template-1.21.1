package com.more_recipes.even_more_recipes.fortified;

import com.more_recipes.even_more_recipes.ore_processing.OreProcessing;

/**
 * Fortified Steel: the main-line metal between Steel and Titanium. Its part set is {@code UtilityMetal.FORTIFIED_STEEL};
 * this holder only registers its molten fluid (90 mB = 1 ingot, remelts superheated, casts in the Slag Molds).
 * Recipes, advancements and lang come from {@code tools/fortified/gen_fortified.py}; see {@code guide/systems/fortified.md}.
 */
public final class Fortified {

    /** Molten Fortified Steel (90 mB = 1 ingot): remelts from ingots, casts in the Slag Molds. */
    public static final OreProcessing.Slurry MOLTEN_FORTIFIED_STEEL = OreProcessing.molten("molten_fortified_steel", 0xFF5E9C98);

    private Fortified() {}

    /** Called from {@code CreateEvenMoreRecipes}: loading the class registers the fluid. */
    public static void init() {}
}
