package com.more_recipes.even_more_recipes.booster;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.industry.distillation.PlayerTrigger;

import net.minecraft.advancements.CriterionTrigger;
import net.minecraft.core.registries.Registries;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The Booster Fluids update's code-awarded advancement triggers (tree {@code advancement/booster/}). */
public final class BoosterAdvancements {

    private BoosterAdvancements() {}

    public static final DeferredRegister<CriterionTrigger<?>> TRIGGERS =
        DeferredRegister.create(Registries.TRIGGER_TYPE, CreateEvenMoreRecipes.MODID);

    /** {@code booster/hyper}: a Booster Injector near the player gave a machine a Hyper grade (ceiling past x6). */
    public static final DeferredHolder<CriterionTrigger<?>, PlayerTrigger> HYPER =
        TRIGGERS.register("booster_hyper", PlayerTrigger::new);

    static void register(IEventBus modEventBus) {
        TRIGGERS.register(modEventBus);
    }
}
