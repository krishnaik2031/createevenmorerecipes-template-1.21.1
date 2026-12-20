package com.more_recipes.even_more_recipes.bitsbobs;

import java.util.List;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

/** A small part (washer, screw, staple, ...): a plain item whose tooltip names the machine that makes it. */
public class BitsPartItem extends Item {

    private final String machineId;

    public BitsPartItem(Properties properties, String machineId) {
        super(properties);
        this.machineId = machineId;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("createevenmorerecipes.bitsbobs.made_in",
            Component.translatable("block.createevenmorerecipes." + machineId)).withStyle(ChatFormatting.GRAY));
    }
}
