package com.more_recipes.even_more_recipes.postal.client;

import com.more_recipes.even_more_recipes.postal.PostalPackets;
import com.more_recipes.even_more_recipes.postal.stamp.AddressBookItem;

import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;

/** Client side of the Postal update: sneak + scroll cycles the Address Book in the main hand. */
public final class PostalClient {

    private PostalClient() {}

    public static void init(IEventBus modEventBus) {
        NeoForge.EVENT_BUS.addListener(PostalClient::onScroll);
    }

    private static void onScroll(InputEvent.MouseScrollingEvent event) {
        Minecraft mc = Minecraft.getInstance();
        Player player = mc.player;
        if (player == null || mc.screen != null || !player.isShiftKeyDown() || !(player.getMainHandItem().getItem() instanceof AddressBookItem))
            return;
        double dy = event.getScrollDeltaY();
        if (dy == 0)
            return;
        event.setCanceled(true);
        PacketDistributor.sendToServer(new PostalPackets.CycleBook(dy > 0 ? -1 : 1));
    }
}
