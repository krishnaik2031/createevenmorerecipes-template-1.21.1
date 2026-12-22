package com.more_recipes.even_more_recipes.fluidindustry.plumbing;

import java.util.List;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;

/** Goggle lines shared by the plumbing blocks. */
final class PlumbingText {

    static final String KEY = "createevenmorerecipes.plumbing.";

    private PlumbingText() {}

    static void line(List<Component> tooltip, Component text, ChatFormatting colour) {
        tooltip.add(Component.literal("    ").append(text.copy().withStyle(colour)));
    }

    static void tank(List<Component> tooltip, FluidTank tank) {
        FluidStack fluid = tank.getFluid();
        line(tooltip, fluid.isEmpty()
            ? Component.translatable(KEY + "tank_empty", tank.getCapacity())
            : Component.translatable(KEY + "tank", fluid.getHoverName(), fluid.getAmount(), tank.getCapacity()),
            ChatFormatting.AQUA);
    }
}
