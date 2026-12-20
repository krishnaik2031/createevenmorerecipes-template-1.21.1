package com.more_recipes.even_more_recipes.multiblocks;

import java.util.List;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;

/**
 * Link Tool: right-click a Link Bus, then a second Link Bus (of another structure, within range) to make the first
 * structure feed its outputs into the second one's inputs. Sneak and right-click a Link Bus to cut its link.
 */
public class LinkToolItem extends Item {

    private static final String SRC = "Src";
    private static final String DIM = "Dim";

    public LinkToolItem(Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("createevenmorerecipes.item.gm_link_tool.tooltip").withStyle(ChatFormatting.GRAY));
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        BlockEntity be = level.getBlockEntity(pos);
        if (!(be instanceof MultiblockHatchBlockEntity bus) || bus.role != HatchRole.LINK_BUS)
            return InteractionResult.PASS;
        if (level.isClientSide)
            return InteractionResult.SUCCESS;
        Player player = context.getPlayer();
        ItemStack stack = context.getItemInHand();

        if (player != null && player.isShiftKeyDown()) {
            bus.setLinkTarget(null);
            clear(stack);
            message(player, Component.translatable("createevenmorerecipes.gm.link.cut").withStyle(ChatFormatting.YELLOW));
            return InteractionResult.CONSUME;
        }

        CompoundTag data = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        String dim = level.dimension().location().toString();
        if (!data.contains(SRC) || !dim.equals(data.getString(DIM))) {
            CompoundTag tag = new CompoundTag();
            tag.putLong(SRC, pos.asLong());
            tag.putString(DIM, dim);
            stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
            message(player, Component.translatable("createevenmorerecipes.gm.link.first").withStyle(ChatFormatting.AQUA));
            return InteractionResult.CONSUME;
        }

        BlockPos srcPos = BlockPos.of(data.getLong(SRC));
        clear(stack);
        if (srcPos.equals(pos)) {
            message(player, Component.translatable("createevenmorerecipes.gm.link.same").withStyle(ChatFormatting.RED));
            return InteractionResult.CONSUME;
        }
        if (!(level.getBlockEntity(srcPos) instanceof MultiblockHatchBlockEntity src) || src.role != HatchRole.LINK_BUS) {
            message(player, Component.translatable("createevenmorerecipes.gm.link.lost").withStyle(ChatFormatting.RED));
            return InteractionResult.CONSUME;
        }
        MultiblockControllerBlockEntity a = src.controller();
        MultiblockControllerBlockEntity b = bus.controller();
        if (a != null && a == b) {
            message(player, Component.translatable("createevenmorerecipes.gm.link.same_structure")
                .withStyle(ChatFormatting.RED));
            return InteractionResult.CONSUME;
        }
        if (com.more_recipes.even_more_recipes.compat.sable.SableCompat.distanceSqr(level, srcPos, pos)
                > (double) MultiblockControllerBlockEntity.LINK_RANGE * MultiblockControllerBlockEntity.LINK_RANGE) {
            message(player, Component.translatable("createevenmorerecipes.gm.link.far",
                MultiblockControllerBlockEntity.LINK_RANGE).withStyle(ChatFormatting.RED));
            return InteractionResult.CONSUME;
        }
        src.setLinkTarget(pos);
        message(player, Component.translatable("createevenmorerecipes.gm.link.done").withStyle(ChatFormatting.GREEN));
        return InteractionResult.CONSUME;
    }

    private static void clear(ItemStack stack) {
        stack.remove(DataComponents.CUSTOM_DATA);
    }

    private static void message(Player player, Component text) {
        if (player != null)
            player.displayClientMessage(text, true);
    }
}
