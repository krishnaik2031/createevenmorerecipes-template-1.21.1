package com.more_recipes.even_more_recipes.postal.client;

import com.more_recipes.even_more_recipes.postal.PostalMail;
import com.more_recipes.even_more_recipes.postal.PostalPackets;
import com.more_recipes.even_more_recipes.postal.stamp.AddressBookItem;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;

/** Client side of the Postal update: sneak + scroll cycles the Address Book in the main hand; cart and shelf renderers. */
public final class PostalClient {

    private PostalClient() {}

    public static void init(IEventBus modEventBus) {
        NeoForge.EVENT_BUS.addListener(PostalClient::onScroll);
        modEventBus.addListener(PostalClient::registerRenderers);
    }

    private static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(PostalMail.PARCEL_CART_ENTITY.get(), ctx -> new PostalCartRenderer(ctx, ModelLayers.MINECART));
        event.registerEntityRenderer(PostalMail.FREIGHT_CART_ENTITY.get(), ctx -> new PostalCartRenderer(ctx, ModelLayers.MINECART));
        event.registerBlockEntityRenderer(PostalMail.PACKAGE_SHELF_BE.get(), PackageShelfRenderer::new);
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
