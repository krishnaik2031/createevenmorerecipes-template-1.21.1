package com.more_recipes.even_more_recipes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import com.more_recipes.even_more_recipes.network.frogport.CargoFrogportBlockEntity;
import com.more_recipes.even_more_recipes.postal.bell.DeliveryBellBlock;
import com.simibubi.create.content.logistics.box.PackageItem;
import com.simibubi.create.content.logistics.packagePort.frogport.FrogportBlockEntity;

import net.minecraft.world.item.ItemStack;

/**
 * The Cargo Frogport's throw and catch animation, which paces how often it moves a package, runs faster. Create
 * chases the animation to 1 at a fixed speed per tick on both sides.
 */
@Mixin(FrogportBlockEntity.class)
public abstract class FrogportBlockEntityMixin {

    @ModifyArg(method = "startAnimation", at = @At(value = "INVOKE",
        target = "Lnet/createmod/catnip/animation/LerpedFloat;chase(DDLnet/createmod/catnip/animation/LerpedFloat$Chaser;)Lnet/createmod/catnip/animation/LerpedFloat;"),
        index = 1, remap = false)
    private double createevenmorerecipes$cargoSpeed(double speed) {
        return (Object) this instanceof CargoFrogportBlockEntity cargo ? speed * cargo.throwSpeed() : speed;
    }

    /** A Frogport catching a package (deposit = false, server side) rings the Delivery Bells next to it. */
    @Inject(method = "startAnimation", at = @At("TAIL"), remap = false)
    private void createevenmorerecipes$bell(ItemStack box, boolean deposit, CallbackInfo ci) {
        FrogportBlockEntity self = (FrogportBlockEntity) (Object) this;
        if (!deposit && self.getLevel() != null && !self.getLevel().isClientSide() && PackageItem.isPackage(box))
            DeliveryBellBlock.ringAround(self.getLevel(), self.getBlockPos());
    }
}
