package com.more_recipes.even_more_recipes.mixin;

import java.util.List;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.more_recipes.even_more_recipes.logistics2.link.LinkRanking;
import com.simibubi.create.content.logistics.packagerLink.LogisticsManager;

/**
 * Priority Link and Reserve Link: where several links look at one inventory, Create picks one at random; the pick now
 * stays among the best-ranked ones (see LinkRanking).
 */
@Mixin(LogisticsManager.class)
public abstract class LogisticsManagerMixin {

    // Ordinal 0 is the pick from a group of links on one inventory (the later List.get calls read the order's stacks).
    @WrapOperation(method = "findPackagersForRequest", at = @At(value = "INVOKE",
        target = "Ljava/util/List;get(I)Ljava/lang/Object;", ordinal = 0), remap = false)
    private static Object createevenmorerecipes$pickBestRanked(List<?> group, int index, Operation<Object> original) {
        return LinkRanking.pick(group, index);
    }
}
