package com.more_recipes.even_more_recipes.command;

import java.util.List;
import java.util.stream.Stream;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/** {@code /id}: id, mod and tags of the held item (main hand, else off hand). Click an entry to copy it. */
public final class IdCommand {
    public static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("id").executes(context -> run(context.getSource())));
    }

    private static int run(CommandSourceStack source) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        ItemStack stack = player.getMainHandItem().isEmpty() ? player.getOffhandItem() : player.getMainHandItem();
        if (stack.isEmpty()) {
            source.sendFailure(Component.translatable("createevenmorerecipes.command.id.empty"));
            return 0;
        }
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(stack.getItem());
        String mod = ModList.get().getModContainerById(id.getNamespace())
            .map(container -> container.getModInfo().getDisplayName()).orElse(id.getNamespace());
        line(source, Component.translatable("createevenmorerecipes.command.id.item", copyable(id.toString())));
        line(source, Component.translatable("createevenmorerecipes.command.id.mod", copyable(mod),
            copyable(id.getNamespace())));
        tags(source, "createevenmorerecipes.command.id.item_tags", stack.getTags());
        if (stack.getItem() instanceof BlockItem blockItem) {
            tags(source, "createevenmorerecipes.command.id.block_tags",
                blockItem.getBlock().builtInRegistryHolder().tags());
        }
        return 1;
    }

    private static void tags(CommandSourceStack source, String key, Stream<? extends TagKey<?>> tags) {
        List<String> names = tags.map(tag -> "#" + tag.location()).sorted().toList();
        line(source, Component.translatable(key, names.size()));
        for (String name : names) {
            line(source, Component.literal("  ").append(copyable(name)));
        }
    }

    private static Component copyable(String text) {
        return Component.literal(text).withStyle(style -> style.withColor(ChatFormatting.GREEN)
            .withClickEvent(new ClickEvent(ClickEvent.Action.COPY_TO_CLIPBOARD, text))
            .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.translatable("chat.copy.click"))));
    }

    private static void line(CommandSourceStack source, Component component) {
        source.sendSuccess(() -> component, false);
    }
}
