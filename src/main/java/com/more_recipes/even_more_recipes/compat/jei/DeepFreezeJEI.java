package com.more_recipes.even_more_recipes.compat.jei;

import net.minecraft.network.chat.Component;

import com.more_recipes.even_more_recipes.deepfreeze.DeepFreeze;

import mezz.jei.api.registration.IRecipeRegistration;

/** JEI info pages of Deep Freeze (text from {@code tools/deepfreeze/gen_deepfreeze.py}, numbers copied from its recipes). */
final class DeepFreezeJEI {

    static void registerRecipes(IRecipeRegistration registration) {
        registration.addItemStackInfo(DeepFreeze.CHILLED_MECHANISM.toStack(), Component.translatable("createevenmorerecipes.info.deepfreeze.chilled_mechanism"));
        registration.addItemStackInfo(DeepFreeze.FROZEN_MECHANISM.toStack(), Component.translatable("createevenmorerecipes.info.deepfreeze.frozen_mechanism"));
        registration.addItemStackInfo(DeepFreeze.ICE_MECHANISM.toStack(), Component.translatable("createevenmorerecipes.info.deepfreeze.ice_mechanism"));
    }

    private DeepFreezeJEI() {}
}
