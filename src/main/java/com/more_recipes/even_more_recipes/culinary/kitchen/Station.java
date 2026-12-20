package com.more_recipes.even_more_recipes.culinary.kitchen;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.function.Supplier;

import com.more_recipes.even_more_recipes.workshop.machine.MachineLayout;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;
import com.simibubi.create.content.processing.recipe.ProcessingRecipe;

import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.material.MapColor;

/**
 * The five kitchen machines of Culinary chat 2: id, stress per RPM, layout, recipe type, map colour and whether the
 * recipes need heat (read from the block at the back or above, as the Pressure Cooker does). Mirrored by
 * {@code STATIONS} in {@code tools/culinary/culinary_table.py}; {@code check_food.py} compares the ids and layouts.
 */
public enum Station {
    PROOFING_CABINET("proofing_cabinet", false, 2, MachineLayout.items(2, 4), () -> Kitchen.PROOFING, MapColor.WOOD),
    BRICK_OVEN("brick_oven", true, 4, MachineLayout.items(3, 4), () -> Kitchen.BAKING, MapColor.TERRACOTTA_RED),
    DEEP_FRYER("deep_fryer", true, 4, MachineLayout.items(3, 4).withInputTank(2000), () -> Kitchen.FRYING, MapColor.COLOR_GRAY),
    NOODLE_PRESS("noodle_press", false, 4, MachineLayout.items(2, 4), () -> Kitchen.NOODLE_PRESSING, MapColor.STONE),
    PLATING_STATION("plating_station", false, 2, MachineLayout.items(5, 2), () -> Kitchen.PLATING, MapColor.GOLD);

    public final String id;
    public final boolean heated;
    /** Stress impact per RPM. */
    public final double stress;
    public final MachineLayout layout;
    public final MapColor colour;
    private final Supplier<WorkshopRecipeType> recipeType;

    Station(String id, boolean heated, double stress, MachineLayout layout, Supplier<WorkshopRecipeType> recipeType, MapColor colour) {
        this.id = id;
        this.heated = heated;
        this.stress = stress;
        this.layout = layout;
        this.recipeType = recipeType;
        this.colour = colour;
    }

    public WorkshopRecipeType recipeType() {
        return recipeType.get();
    }

    /**
     * The recipes with more ingredients first (then by id): the machine takes the first recipe that matches, so a recipe
     * that needs {@code dough + sugar} is tried before one that only needs {@code dough}, whatever the load order.
     */
    public static <R extends ProcessingRecipe<?, ?>> List<RecipeHolder<R>> mostSpecificFirst(List<RecipeHolder<R>> recipes) {
        List<RecipeHolder<R>> sorted = new ArrayList<>(recipes);
        sorted.sort(Comparator
            .comparingInt((RecipeHolder<R> holder) -> -(holder.value().getIngredients().size() + holder.value().getFluidIngredients().size()))
            .thenComparing(holder -> holder.id().toString()));
        return sorted;
    }
}
