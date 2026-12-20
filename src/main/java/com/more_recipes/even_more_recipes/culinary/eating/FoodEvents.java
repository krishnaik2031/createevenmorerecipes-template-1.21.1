package com.more_recipes.even_more_recipes.culinary.eating;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;

/** Feeds every finished meal into {@link WellFed}. The event carries a copy of the item that was eaten. */
@EventBusSubscriber(modid = CreateEvenMoreRecipes.MODID)
public final class FoodEvents {

    private FoodEvents() {}

    @SubscribeEvent
    public static void onFinished(LivingEntityUseItemEvent.Finish event) {
        if (event.getEntity() instanceof ServerPlayer player)
            WellFed.onEaten(player, event.getItem());
    }
}
