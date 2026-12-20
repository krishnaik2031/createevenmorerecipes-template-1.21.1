package com.more_recipes.even_more_recipes.compat.jei;

import java.util.List;

import com.more_recipes.even_more_recipes.bitsbobs.BitsBobs;
import com.more_recipes.even_more_recipes.bitsbobs.SprocketDrives;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;

/** JEI pages of the Bits & Bobs update, hooked into {@link FabricationJEI} (one line per method). */
final class BitsBobsJEI {

    static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // machine id -> its recipe type (the JEI category id): "punching", "cold_heading", "thread_rolling", "wire_forming"
        categories.add(BitsMachineCategory.create("washer_punch", "punching"));
        categories.add(BitsMachineCategory.create("cold_header", "cold_heading"));
        categories.add(BitsMachineCategory.create("thread_roller", "thread_rolling"));
        categories.add(BitsMachineCategory.create("wire_former", "wire_forming"));
        categories.add(BitsMachineCategory.create("gear_shaper", "gear_shaping"));
        categories.add(BitsMachineCategory.create("ring_roller", "ring_rolling"));
        categories.add(BitsMachineCategory.create("bearing_assembler", "bearing_assembly"));
    }

    static void registerRecipes(IRecipeRegistration registration) {
        BitsMachineCategory.registerInfo(registration);
        // the three upgrades and the Sprocket Chain Drives: one info page each (lang `info.bitsbobs.<id>`)
        BitsBobs.upgradeStacks().forEach(stack -> registration.addItemStackInfo(stack, Component.translatable(
            "createevenmorerecipes.info.bitsbobs." + BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath())));
        SprocketDrives.DRIVES.values().forEach(drive -> registration.addItemStackInfo(drive.item().toStack(),
            Component.translatable("createevenmorerecipes.info.bitsbobs.sprocket_chain_drive")));
    }

    private BitsBobsJEI() {}
}
