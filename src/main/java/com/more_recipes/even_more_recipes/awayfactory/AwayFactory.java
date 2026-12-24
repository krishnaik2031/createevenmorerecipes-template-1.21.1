package com.more_recipes.even_more_recipes.awayfactory;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.util.BlockKit;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The Away Factory update: a Factory Ledger measures a factory while it is loaded and pays its production out of the real docked
 * inputs after its chunks were away. Notes and the anti-cheat rules: {@code guide/systems/away-factory.md}.
 */
public final class AwayFactory {

    public static final BlockKit<FactoryLedgerBlock, FactoryLedgerBlockEntity> LEDGER =
        BlockKit.block(LedgerTier.BRASS.id(), p -> new FactoryLedgerBlock(p, LedgerTier.BRASS), WorkshopMachines.properties(MapColor.GOLD))
            .entity(FactoryLedgerBlockEntity::new).tab();
    public static final BlockKit<FactoryDockBlock, FactoryDockBlockEntity> INPUT_DOCK = dock("factory_input_dock", true);
    public static final BlockKit<FactoryDockBlock, FactoryDockBlockEntity> OUTPUT_DOCK = dock("factory_output_dock", false);

    public static final DeferredItem<SurveyToolItem> SURVEY_TOOL = CreateEvenMoreRecipes.ITEMS.registerItem(
        "factory_survey_tool", SurveyToolItem::new, new Item.Properties().stacksTo(1));

    private static BlockKit<FactoryDockBlock, FactoryDockBlockEntity> dock(String id, boolean input) {
        return BlockKit.block(id, p -> new FactoryDockBlock(p, input), WorkshopMachines.properties(MapColor.GOLD).noOcclusion())
            .entity(FactoryDockBlockEntity::new).tab();
    }

    public static MutableComponent text(String key, Object... args) {
        return Component.translatable("createevenmorerecipes.away." + key, args);
    }

    public static void init() {
        NeoForge.EVENT_BUS.addListener(AwayClock::onServerTick);
        NeoForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> RecipeSolver.clear());
    }

    public static List<ItemStack> tabItems() {
        return List.of(SURVEY_TOOL.toStack());
    }

    private AwayFactory() {}
}
