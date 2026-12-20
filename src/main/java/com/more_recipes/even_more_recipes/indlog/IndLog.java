package com.more_recipes.even_more_recipes.indlog;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.advanced_logistics.TooltipBlockItem;
import com.more_recipes.even_more_recipes.indlog.andon.AndonLight;
import com.more_recipes.even_more_recipes.indlog.andon.AndonTowerBlock;
import com.more_recipes.even_more_recipes.indlog.andon.AndonTowerBlockEntity;
import com.more_recipes.even_more_recipes.indlog.feeder.FluidProductionPortBlock;
import com.more_recipes.even_more_recipes.indlog.feeder.FluidProductionPortBlockEntity;
import com.more_recipes.even_more_recipes.indlog.feeder.LineFeederBlock;
import com.more_recipes.even_more_recipes.indlog.feeder.LineFeederBlockEntity;
import com.more_recipes.even_more_recipes.indlog.meter.LineEfficiencyMeterBlock;
import com.more_recipes.even_more_recipes.indlog.meter.LineEfficiencyMeterBlockEntity;
import com.more_recipes.even_more_recipes.indlog.meter.LineMeterDisplaySource;
import com.more_recipes.even_more_recipes.indlog.planner.ProductionPlannerBlock;
import com.more_recipes.even_more_recipes.indlog.planner.ProductionPlannerBlockEntity;
import com.more_recipes.even_more_recipes.indlog.shift.ShiftTimerBlock;
import com.more_recipes.even_more_recipes.indlog.shift.ShiftTimerBlockEntity;
import com.more_recipes.even_more_recipes.indlog.shift.ShiftTimerDisplaySource;
import com.more_recipes.even_more_recipes.network.port.ProductionPortBlockEntity;
import com.simibubi.create.api.behaviour.display.DisplaySource;
import com.simibubi.create.api.registry.CreateRegistries;
import com.simibubi.create.content.logistics.packagerLink.LogisticallyLinkedBlockItem;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Industrial Logistics (see {@code guide/systems/industrial-logistics.md}): demand-driven industry on top of the
 * Network tier. Chat 1: Line Feeder, Fluid Production Port, Production Planner, Line Efficiency Meter, Andon Tower,
 * Shift Timer. Its own holder so the shared files only carry one-line hooks ({@link #register}, {@link #commonSetup},
 * {@link #registerCapabilities}, {@link #tabItems}).
 */
public final class IndLog {

    private static BlockBehaviour.Properties packager(MapColor colour) {
        return BlockBehaviour.Properties.ofFullCopy(Blocks.GOLD_BLOCK).noOcclusion()
            .isRedstoneConductor((state, level, pos) -> false).mapColor(colour).sound(SoundType.NETHERITE_BLOCK);
    }

    // Line Feeder: a Production Port that also feeds Frame controllers and Grand Multiblock hatches.
    public static final DeferredBlock<LineFeederBlock> LINE_FEEDER = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "line_feeder", LineFeederBlock::new, packager(MapColor.COLOR_PURPLE));

    public static final DeferredItem<LogisticallyLinkedBlockItem> LINE_FEEDER_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "line_feeder", props -> new LogisticallyLinkedBlockItem(LINE_FEEDER.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<LineFeederBlockEntity>> LINE_FEEDER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("line_feeder",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new LineFeederBlockEntity(IndLog.LINE_FEEDER_BE.get(), pos, state),
                LINE_FEEDER.get()).build(null));

    // Fluid Production Port: a Production Port that also orders the recipe's fluids as canisters.
    public static final DeferredBlock<FluidProductionPortBlock> FLUID_PRODUCTION_PORT = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "fluid_production_port", FluidProductionPortBlock::new, packager(MapColor.COLOR_LIGHT_BLUE));

    public static final DeferredItem<LogisticallyLinkedBlockItem> FLUID_PRODUCTION_PORT_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "fluid_production_port", props -> new LogisticallyLinkedBlockItem(FLUID_PRODUCTION_PORT.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<FluidProductionPortBlockEntity>> FLUID_PRODUCTION_PORT_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("fluid_production_port",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new FluidProductionPortBlockEntity(IndLog.FLUID_PRODUCTION_PORT_BE.get(), pos, state),
                FLUID_PRODUCTION_PORT.get()).build(null));

    // Production Planner: a Dispatch Core that plans one level deeper, more often.
    public static final DeferredBlock<ProductionPlannerBlock> PRODUCTION_PLANNER = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "production_planner", ProductionPlannerBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.ANDESITE).noOcclusion().mapColor(MapColor.COLOR_MAGENTA).sound(SoundType.WOOD));

    public static final DeferredItem<LogisticallyLinkedBlockItem> PRODUCTION_PLANNER_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "production_planner", props -> new LogisticallyLinkedBlockItem(PRODUCTION_PLANNER.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ProductionPlannerBlockEntity>> PRODUCTION_PLANNER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("production_planner",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new ProductionPlannerBlockEntity(IndLog.PRODUCTION_PLANNER_BE.get(), pos, state),
                PRODUCTION_PLANNER.get()).build(null));

    // Line Efficiency Meter: supplied / starved / idle shares of the ports it touches, comparator and Display Source.
    public static final DeferredBlock<LineEfficiencyMeterBlock> LINE_METER = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "line_efficiency_meter", LineEfficiencyMeterBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.COPPER_BLOCK).noOcclusion().mapColor(MapColor.COLOR_CYAN).sound(SoundType.COPPER));

    public static final DeferredItem<TooltipBlockItem> LINE_METER_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "line_efficiency_meter", props -> new TooltipBlockItem(LINE_METER.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<LineEfficiencyMeterBlockEntity>> LINE_METER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("line_efficiency_meter",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new LineEfficiencyMeterBlockEntity(IndLog.LINE_METER_BE.get(), pos, state),
                LINE_METER.get()).build(null));

    // Andon Tower: green / amber / red lamp for the ports next to it.
    public static final DeferredBlock<AndonTowerBlock> ANDON_TOWER = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "andon_tower", AndonTowerBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).noOcclusion().mapColor(MapColor.METAL).sound(SoundType.METAL)
            .lightLevel(state -> state.getValue(AndonTowerBlock.LIGHT) == AndonLight.OFF ? 0 : 10));

    public static final DeferredItem<TooltipBlockItem> ANDON_TOWER_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "andon_tower", props -> new TooltipBlockItem(ANDON_TOWER.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<AndonTowerBlockEntity>> ANDON_TOWER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("andon_tower",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new AndonTowerBlockEntity(IndLog.ANDON_TOWER_BE.get(), pos, state),
                ANDON_TOWER.get()).build(null));

    // Shift Timer: redstone by time of day.
    public static final DeferredBlock<ShiftTimerBlock> SHIFT_TIMER = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "shift_timer", ShiftTimerBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.COPPER_BLOCK).noOcclusion().mapColor(MapColor.COLOR_ORANGE).sound(SoundType.COPPER));

    public static final DeferredItem<TooltipBlockItem> SHIFT_TIMER_ITEM = CreateEvenMoreRecipes.ITEMS.registerItem(
        "shift_timer", props -> new TooltipBlockItem(SHIFT_TIMER.get(), props));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ShiftTimerBlockEntity>> SHIFT_TIMER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("shift_timer",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new ShiftTimerBlockEntity(IndLog.SHIFT_TIMER_BE.get(), pos, state),
                SHIFT_TIMER.get()).build(null));

    public static final DeferredRegister<DisplaySource> DISPLAY_SOURCES =
        DeferredRegister.create(CreateRegistries.DISPLAY_SOURCE, CreateEvenMoreRecipes.MODID);

    public static final DeferredHolder<DisplaySource, LineMeterDisplaySource> LINE_METER_SOURCE =
        DISPLAY_SOURCES.register("line_efficiency_meter", LineMeterDisplaySource::new);

    public static final DeferredHolder<DisplaySource, ShiftTimerDisplaySource> SHIFT_TIMER_SOURCE =
        DISPLAY_SOURCES.register("shift_timer", ShiftTimerDisplaySource::new);

    private IndLog() {}

    /** Called from the mod constructor: loading the class registers the blocks, items and block entities. */
    public static void register(IEventBus modEventBus) {
        DISPLAY_SOURCES.register(modEventBus);
    }

    /** Called inside commonSetup's enqueueWork. */
    public static void commonSetup() {
        // The Planner shows its goals through the Dispatch Core's Display Source.
        DisplaySource.BY_BLOCK.add(PRODUCTION_PLANNER.get(), com.more_recipes.even_more_recipes.network.dispatch.Dispatch.DISPLAY_SOURCE.get());
        DisplaySource.BY_BLOCK.add(LINE_METER.get(), LINE_METER_SOURCE.get());
        DisplaySource.BY_BLOCK.add(SHIFT_TIMER.get(), SHIFT_TIMER_SOURCE.get());
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        ProductionPortBlockEntity.registerPortCapabilities(event, LINE_FEEDER_BE.get());
        ProductionPortBlockEntity.registerPortCapabilities(event, FLUID_PRODUCTION_PORT_BE.get());
    }

    public static List<DeferredItem<? extends Item>> tabItems() {
        return List.of(LINE_FEEDER_ITEM, FLUID_PRODUCTION_PORT_ITEM, PRODUCTION_PLANNER_ITEM, LINE_METER_ITEM,
            ANDON_TOWER_ITEM, SHIFT_TIMER_ITEM);
    }
}
