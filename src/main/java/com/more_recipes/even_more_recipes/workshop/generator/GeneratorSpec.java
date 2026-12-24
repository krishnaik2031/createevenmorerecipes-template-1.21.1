package com.more_recipes.even_more_recipes.workshop.generator;

import com.more_recipes.even_more_recipes.pyro.PyroFuels;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.fluids.FluidStack;

/**
 * What a table generator burns and gives ({@code tools/tables/generators_table.py}). It runs on items, a fluid, or the heat of the
 * block below; a redstone signal stops it.
 */
public record GeneratorSpec(int rpm, double capacity, List<ItemFuel> items, int anyFuelDivisor, List<FluidFuel> fluids, int tank,
                            boolean heat) {

    /** The Compressed generator: this many times the stress capacity, fuel use and tank. */
    public static final int COMPRESSED_FACTOR = 4;
    /** A superheated heat engine turns this much faster. */
    public static final int SUPERHEATED_FACTOR = 2;

    /** {@code match}: an item id or a {@code #tag}; {@code ticks} one item lasts. */
    public record ItemFuel(String match, int ticks) {}

    /** {@code match}: a fluid id or a {@code #tag}; {@code mbPerSecond} it burns. */
    public record FluidFuel(String match, int mbPerSecond) {}

    public static GeneratorSpec of(int rpm, double capacity) {
        return new GeneratorSpec(rpm, capacity, List.of(), 0, List.of(), 0, false);
    }

    public GeneratorSpec burnsItem(String match, int ticks) {
        return new GeneratorSpec(rpm, capacity, add(items, new ItemFuel(match, ticks)), anyFuelDivisor, fluids, tank, heat);
    }

    /** Every furnace fuel, for its burn time divided by {@code divisor}. */
    public GeneratorSpec burnsAnyFuel(int divisor) {
        return new GeneratorSpec(rpm, capacity, items, divisor, fluids, tank, heat);
    }

    public GeneratorSpec burnsFluid(String match, int mbPerSecond) {
        return new GeneratorSpec(rpm, capacity, items, anyFuelDivisor, add(fluids, new FluidFuel(match, mbPerSecond)), Math.max(tank, 4000), heat);
    }

    public GeneratorSpec withTank(int mb) {
        return new GeneratorSpec(rpm, capacity, items, anyFuelDivisor, fluids, mb, heat);
    }

    /** Runs while the block below is heated, twice as fast when superheated. */
    public GeneratorSpec runsOnHeat() {
        return new GeneratorSpec(rpm, capacity, items, anyFuelDivisor, fluids, tank, true);
    }

    public boolean takesItems() {
        return !items.isEmpty() || anyFuelDivisor > 0;
    }

    /** Ticks one item of the stack lasts, 0 when it is no fuel. */
    public int itemTicks(ItemStack stack) {
        if (stack.isEmpty() || stack.hasCraftingRemainingItem())
            return 0;
        for (ItemFuel fuel : items)
            if (fuel.match.startsWith("#") ? stack.is(TagKey.create(Registries.ITEM, ResourceLocation.parse(fuel.match.substring(1))))
                : BuiltInRegistries.ITEM.getKey(stack.getItem()).equals(ResourceLocation.parse(fuel.match)))
                return fuel.ticks;
        return anyFuelDivisor > 0 ? PyroFuels.burnTime(stack) / anyFuelDivisor : 0;
    }

    /** mB per second of this fluid, 0 when it is no fuel. */
    public int fluidUse(FluidStack stack) {
        if (stack.isEmpty())
            return 0;
        for (FluidFuel fuel : fluids)
            if (fuel.match.startsWith("#") ? stack.is(TagKey.create(Registries.FLUID, ResourceLocation.parse(fuel.match.substring(1))))
                : BuiltInRegistries.FLUID.getKey(stack.getFluid()).equals(ResourceLocation.parse(fuel.match)))
                return fuel.mbPerSecond;
        return 0;
    }

    private static <T> List<T> add(List<T> list, T value) {
        List<T> out = new ArrayList<>(list);
        out.add(value);
        return List.copyOf(out);
    }
}
