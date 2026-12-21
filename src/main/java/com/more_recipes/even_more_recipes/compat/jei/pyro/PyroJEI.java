package com.more_recipes.even_more_recipes.compat.jei.pyro;

import java.util.List;

import com.more_recipes.even_more_recipes.compat.jei.frontier2.GridCategory;
import com.more_recipes.even_more_recipes.pyro.Pyro;
import com.simibubi.create.compat.jei.category.CreateRecipeCategory;

import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * JEI of Pyro: the Briquetting category (generic {@link GridCategory}) and the info pages ({@code createevenmorerecipes.info.pyro.<id>};
 * the fuel pages quote the burn time, soot and ash of {@code PyroFuels}). Hooked from {@code FrontierJEI}; every chat adds a block
 * per method.
 */
public final class PyroJEI {

    private static final String KEY = "createevenmorerecipes.info.pyro.";

    private PyroJEI() {}

    public static void addCategories(List<CreateRecipeCategory<?>> categories) {
        // chat 1: foundation
        categories.add(GridCategory.create(Pyro.Briquetting.class, Pyro.BRIQUETTING, Pyro.BRIQUETTE_PRESS.block()::get, "briquetting"));
    }

    public static void registerRecipes(IRecipeRegistration registration) {
        // chat 1: foundation
        info(registration, Pyro.BRIQUETTE_PRESS.stack(), "fuel_briquette_press");
        info(registration, Pyro.ASH_PAN_ITEM.toStack(), "ash_pan");
        info(registration, Pyro.FIRE_MECHANISM.toStack(), "fire_mechanism");
        info(registration, Pyro.COMBUSTION_MECHANISM.toStack(), "combustion_mechanism");
        info(registration, Pyro.FLINT_STRIKER.toStack(), "flint_striker");
        info(registration, Pyro.TINDERBOX.toStack(), "tinderbox");
        info(registration, Pyro.OIL_LIGHTER.toStack(), "oil_lighter");
        info(registration, Pyro.FIRELOG.toStack(), "firelog");
        info(registration, Pyro.PITCH_BRAND.toStack(), "pitch_brand");
        info(registration, Pyro.COAL_BRICK.toStack(), "coal_brick");
        info(registration, Pyro.FUEL_PELLET.toStack(), "fuel_pellet");
        info(registration, Pyro.SOOT.toStack(), "soot");
        // chat 2: open fires
        info(registration, Pyro.FIRE_PIT_ITEM.toStack(), "fire_pit");
        info(registration, Pyro.BONFIRE_ITEM.toStack(), "bonfire");
        info(registration, Pyro.FIREPLACE_ITEM.toStack(), "fireplace");
        info(registration, Pyro.MANTEL_ITEM.toStack(), "mantel");
        info(registration, Pyro.FLUE_PIPE_ITEM.toStack(), "flue_pipe");
        info(registration, Pyro.PITCH_TORCH_ITEM.toStack(), "pitch_torch");
        info(registration, Pyro.OIL_SCONCE_ITEM.toStack(), "oil_sconce");
        info(registration, Pyro.HAND_WARMER.toStack(), "hand_warmer");
    }

    private static void info(IRecipeRegistration registration, ItemStack stack, String page) {
        registration.addItemStackInfo(stack, Component.translatable(KEY + page));
    }
}
