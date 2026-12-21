package com.more_recipes.even_more_recipes.trolley.client;

import com.more_recipes.even_more_recipes.trolley.Trolleys;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.DyedItemColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;

/**
 * Client side of the trolleys: every trolley model has a paint band with tint index 0; this item colour handler tints it with
 * the trolley's {@code dyed_color} (white = the unpainted silver band). The band is drawn the same in hand, in the inventory
 * and in flight, which renders the stack through the item renderer.
 */
public final class TrolleyClient {
    private TrolleyClient() {}

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(TrolleyClient::registerItemColors);
    }

    private static void registerItemColors(RegisterColorHandlersEvent.Item event) {
        Item[] trolleys = Trolleys.trolleyItems().stream().map(h -> (Item) h.get()).toArray(Item[]::new);
        event.register((stack, tintIndex) -> tintIndex == 0 ? 0xFF000000 | DyedItemColor.getOrDefault(stack, 0xFFFFFF) : 0xFFFFFFFF,
            trolleys);
    }
}
