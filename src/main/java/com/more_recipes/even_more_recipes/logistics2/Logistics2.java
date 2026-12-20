package com.more_recipes.even_more_recipes.logistics2;

import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCKS;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.ITEMS;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.advanced_logistics.TooltipBlockItem;
import com.more_recipes.even_more_recipes.logistics2.link.RankedLinkBlock;
import com.more_recipes.even_more_recipes.logistics2.manifold.SortingManifoldBlock;
import com.more_recipes.even_more_recipes.logistics2.manifold.SortingManifoldBlockEntity;
import com.more_recipes.even_more_recipes.logistics2.sensor.StockSensorBlock;
import com.more_recipes.even_more_recipes.logistics2.sensor.StockSensorBlockEntity;
import com.more_recipes.even_more_recipes.logistics2.sensor.StockSensorDisplaySource;
import com.simibubi.create.api.registry.CreateRegistries;
import com.simibubi.create.content.logistics.packagerLink.LogisticallyLinkedBlockItem;
import com.simibubi.create.content.logistics.packagerLink.PackagerLinkBlockEntity;
import com.simibubi.create.api.behaviour.display.DisplaySource;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;

/**
 * Logistics II, chat 1: Priority Link and Reserve Link (Stock Links that are asked first / last), Stock Sensor (network
 * stock to redstone), Sorting Manifold (a one-block multi-filter splitter). The Switch Node and Balancer Node are
 * Logistics Nodes and live in {@code logistics_node/} ({@code LogisticsNodes.SWITCH_ITEM}, {@code BALANCER_ITEM}).
 * Notes: {@code guide/systems/logistics2.md}.
 */
public final class Logistics2 {

    // Priority Link: asked before every other link (see link/LinkRanking).
    public static final DeferredBlock<RankedLinkBlock> PRIORITY_LINK = BLOCKS.registerBlock(
        "priority_link",
        props -> new RankedLinkBlock(props, -1, () -> Logistics2.PRIORITY_LINK_BE.get()),
        BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).mapColor(MapColor.GOLD).sound(SoundType.NETHERITE_BLOCK));

    public static final DeferredItem<LogisticallyLinkedBlockItem> PRIORITY_LINK_ITEM = ITEMS.registerItem(
        "priority_link", props -> new LogisticallyLinkedBlockItem(PRIORITY_LINK.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<PackagerLinkBlockEntity>> PRIORITY_LINK_BE =
        BLOCK_ENTITY_TYPES.register("priority_link",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new PackagerLinkBlockEntity(Logistics2.PRIORITY_LINK_BE.get(), pos, state),
                PRIORITY_LINK.get()).build(null));

    // Reserve Link: asked after every other link.
    public static final DeferredBlock<RankedLinkBlock> RESERVE_LINK = BLOCKS.registerBlock(
        "reserve_link",
        props -> new RankedLinkBlock(props, 1, () -> Logistics2.RESERVE_LINK_BE.get()),
        BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).mapColor(MapColor.COLOR_GRAY).sound(SoundType.NETHERITE_BLOCK));

    public static final DeferredItem<LogisticallyLinkedBlockItem> RESERVE_LINK_ITEM = ITEMS.registerItem(
        "reserve_link", props -> new LogisticallyLinkedBlockItem(RESERVE_LINK.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<PackagerLinkBlockEntity>> RESERVE_LINK_BE =
        BLOCK_ENTITY_TYPES.register("reserve_link",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new PackagerLinkBlockEntity(Logistics2.RESERVE_LINK_BE.get(), pos, state),
                RESERVE_LINK.get()).build(null));

    // Stock Sensor: tuned to a network like a Factory Gauge; gives redstone for the stock of one item.
    public static final DeferredBlock<StockSensorBlock> STOCK_SENSOR = BLOCKS.registerBlock(
        "stock_sensor",
        StockSensorBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.ANDESITE).noOcclusion().mapColor(MapColor.TERRACOTTA_BLUE)
            .sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> state.getValue(StockSensorBlock.POWERED) ? 5 : 0));

    public static final DeferredItem<LogisticallyLinkedBlockItem> STOCK_SENSOR_ITEM = ITEMS.registerItem(
        "stock_sensor", props -> new LogisticallyLinkedBlockItem(STOCK_SENSOR.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<StockSensorBlockEntity>> STOCK_SENSOR_BE =
        BLOCK_ENTITY_TYPES.register("stock_sensor",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new StockSensorBlockEntity(Logistics2.STOCK_SENSOR_BE.get(), pos, state),
                STOCK_SENSOR.get()).build(null));

    public static final DeferredRegister<DisplaySource> DISPLAY_SOURCES =
        DeferredRegister.create(CreateRegistries.DISPLAY_SOURCE, CreateEvenMoreRecipes.MODID);

    public static final DeferredHolder<DisplaySource, StockSensorDisplaySource> STOCK_SENSOR_SOURCE =
        DISPLAY_SOURCES.register("stock_sensor", StockSensorDisplaySource::new);

    // Sorting Manifold: a one-block splitter with a filter on every face.
    public static final DeferredBlock<SortingManifoldBlock> SORTING_MANIFOLD = BLOCKS.registerBlock(
        "sorting_manifold",
        SortingManifoldBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).mapColor(MapColor.TERRACOTTA_YELLOW).sound(SoundType.NETHERITE_BLOCK));

    public static final DeferredItem<TooltipBlockItem> SORTING_MANIFOLD_ITEM = ITEMS.registerItem(
        "sorting_manifold", props -> new TooltipBlockItem(SORTING_MANIFOLD.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SortingManifoldBlockEntity>> SORTING_MANIFOLD_BE =
        BLOCK_ENTITY_TYPES.register("sorting_manifold",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SortingManifoldBlockEntity(Logistics2.SORTING_MANIFOLD_BE.get(), pos, state),
                SORTING_MANIFOLD.get()).build(null));

    private Logistics2() {}

    /** Whether the item places a Priority Link or Reserve Link. */
    public static boolean isRankedLinkItem(ItemStack stack) {
        return stack.is(PRIORITY_LINK_ITEM.get()) || stack.is(RESERVE_LINK_ITEM.get());
    }

    /** Called from the mod constructor; loading this class adds the entries above to the shared registers in time. */
    public static void register(IEventBus modEventBus) {
        DISPLAY_SOURCES.register(modEventBus);
    }

    /** Called inside commonSetup's enqueueWork. */
    public static void commonSetup() {
        DisplaySource.BY_BLOCK.add(STOCK_SENSOR.get(), STOCK_SENSOR_SOURCE.get());
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        SortingManifoldBlockEntity.registerCapabilities(event, SORTING_MANIFOLD_BE.get());
    }

    public static List<DeferredItem<? extends Item>> tabItems() {
        return List.of(PRIORITY_LINK_ITEM, RESERVE_LINK_ITEM, STOCK_SENSOR_ITEM, SORTING_MANIFOLD_ITEM,
            com.more_recipes.even_more_recipes.logistics_node.LogisticsNodes.SWITCH_ITEM,
            com.more_recipes.even_more_recipes.logistics_node.LogisticsNodes.BALANCER_ITEM);
    }
}
