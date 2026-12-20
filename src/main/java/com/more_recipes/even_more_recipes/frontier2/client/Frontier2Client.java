package com.more_recipes.even_more_recipes.frontier2.client;

import net.neoforged.bus.api.IEventBus;

/** Client side of the Frontier + Workshop expansion: one line per chat sub-holder. */
public final class Frontier2Client {

    private Frontier2Client() {}

    /** From {@code FrontierClient.init}, during client mod construction. */
    public static void init(IEventBus modEventBus) {
        com.more_recipes.even_more_recipes.frontier2.fibre.client.FibreClient.init(modEventBus); // chat 1
    }
}
