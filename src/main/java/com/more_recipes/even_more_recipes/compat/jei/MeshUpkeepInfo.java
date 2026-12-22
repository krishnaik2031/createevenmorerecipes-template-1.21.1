package com.more_recipes.even_more_recipes.compat.jei;

import com.more_recipes.even_more_recipes.workshop.meshes.MeshUpkeep;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;

/** JEI "info" pages of the mesh upkeep blocks ({@code createevenmorerecipes.info.workshop.mesh_*}). */
final class MeshUpkeepInfo {

    private static final String KEY = "createevenmorerecipes.info.workshop.";

    static void register(IRecipeRegistration registration) {
        registration.addItemStackInfo(MeshUpkeep.LOOM.stack(), Component.translatable(KEY + "mesh_loom"));
        registration.addItemStackInfo(MeshUpkeep.RACK_ITEM.toStack(), Component.translatable(KEY + "mesh_rack"));
        registration.addItemStackInfo(MeshUpkeep.SIEVE_ITEM.toStack(), Component.translatable(KEY + "hand_sieve"));
    }

    private MeshUpkeepInfo() {}
}
