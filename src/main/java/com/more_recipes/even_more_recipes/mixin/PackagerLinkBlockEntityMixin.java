package com.more_recipes.even_more_recipes.mixin;

import org.apache.commons.lang3.mutable.MutableBoolean;
import org.jetbrains.annotations.Nullable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import com.more_recipes.even_more_recipes.logext.link.LinkExt;
import com.more_recipes.even_more_recipes.logext.link.LinkExtHolder;
import com.simibubi.create.content.logistics.packager.IdentifiedInventory;
import com.simibubi.create.content.logistics.packager.InventorySummary;
import com.simibubi.create.content.logistics.packager.PackagerBlockEntity;
import com.simibubi.create.content.logistics.packager.PackagingRequest;
import com.simibubi.create.content.logistics.packagerLink.PackagerLinkBlockEntity;
import com.simibubi.create.content.logistics.stockTicker.PackageOrderWithCrafts;

import net.createmod.catnip.data.Pair;
import net.minecraft.world.item.ItemStack;

/**
 * Hook of the Stock Link Logistics Extensions: the link keeps the extensions on it ({@link LinkExtHolder}), and while there
 * are any, what it offers (summary) and what it answers a request with go through {@link LinkExt}. Priority and Reserve Links
 * reuse this block entity type, so they are covered too.
 */
@Mixin(PackagerLinkBlockEntity.class)
public abstract class PackagerLinkBlockEntityMixin implements LinkExtHolder {

    @Unique
    private LinkExt createevenmorerecipes$ext;

    @Override
    public LinkExt logext$linkExt() {
        if (createevenmorerecipes$ext == null)
            createevenmorerecipes$ext = new LinkExt((PackagerLinkBlockEntity) (Object) this);
        return createevenmorerecipes$ext;
    }

    @Inject(method = "fetchSummaryFromPackager", at = @At("RETURN"), cancellable = true, remap = false)
    private void createevenmorerecipes$filterSummary(@Nullable IdentifiedInventory ignoredHandler,
                                                     CallbackInfoReturnable<InventorySummary> cir) {
        if (createevenmorerecipes$ext != null && !createevenmorerecipes$ext.isEmpty())
            cir.setReturnValue(createevenmorerecipes$ext.filterSummary(cir.getReturnValue()));
    }

    @Inject(method = "processRequest", at = @At("HEAD"), cancellable = true, remap = false)
    private void createevenmorerecipes$process(ItemStack stack, int amount, String address, int linkIndex,
                                               MutableBoolean finalLink, int orderId, @Nullable PackageOrderWithCrafts context,
                                               @Nullable IdentifiedInventory ignoredHandler,
                                               CallbackInfoReturnable<Pair<PackagerBlockEntity, PackagingRequest>> cir) {
        if (createevenmorerecipes$ext != null && !createevenmorerecipes$ext.isEmpty())
            cir.setReturnValue(createevenmorerecipes$ext.process(stack, amount, address, linkIndex, finalLink, orderId,
                context, ignoredHandler));
    }
}
