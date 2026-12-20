package com.more_recipes.even_more_recipes.trolley;

import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCKS;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.ITEMS;

import java.util.List;

import com.more_recipes.even_more_recipes.logistics2.Logistics2;
import com.more_recipes.even_more_recipes.millworks.pneumatic.PneumaticNetwork;
import com.simibubi.create.api.behaviour.display.DisplaySource;
import com.simibubi.create.api.stress.BlockStressValues;

import net.minecraft.core.Direction;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Overhead Trolleys, chats 1 and 2: the Overhead Rail, Rail Switch, Trolley Depot, Loading Station, Drive Wheel and the
 * Trolley item (chat 1); the Addressed Station, Package Stop, Trolley Buffer, Signal Block, Rail Booster, Rail Brake and
 * Trolley Detector (chat 2). They are lane 2 of the Millworks Pneumatic Tube engine ({@code millworks/pneumatic}: network,
 * routing, flights, saving, client drawing); this package only adds the parts and their rules. Notes:
 * {@code guide/systems/trolley.md}.
 */
public final class Trolleys {

    /** Most trolleys in flight on one line (Frontier rail). */
    public static final int MAX_TROLLEYS = 8;
    /** Fastest a trolley runs on a Frontier rail, in blocks per tick (a Create chain at 256 RPM moves 0.71). */
    public static final float FRONTIER_SPEED = 1.0f;
    /** Speed of a trolley rolling downhill with no Drive Wheel running, in blocks per tick. */
    public static final float GRAVITY_SPEED = 0.3f;
    /** A gravity route must lose at least one block of height per this many parts (and never climb). */
    public static final int GRAVITY_SLOPE = 8;
    /** Stress of the Drive Wheel in SU per RPM. */
    public static final double WHEEL_STRESS = 4.0;
    /** Cargo slots of the Frontier trolley. */
    public static final int FRONTIER_SLOTS = 9;

    /** Ticks a Signal Block keeps between two trolleys. */
    public static final int HEADWAY = 20;
    /** Blocks per tick a powered Rail Booster adds to a passing trolley. */
    public static final float BOOST = 0.3f;
    /** Blocks per tick a Rail Brake slows a trolley to. */
    public static final float BRAKE_SPEED = 0.15f;
    /** Ticks a Trolley Detector's redstone pulse lasts. */
    public static final int PULSE = 8;

    private static BlockBehaviour.Properties props(MapColor colour, SoundType sound) {
        return BlockBehaviour.Properties.of().mapColor(colour).sound(sound).strength(2.0f, 6.0f).noOcclusion()
            .requiresCorrectToolForDrops();
    }

    public static final DeferredBlock<OverheadRailBlock> RAIL =
        BLOCKS.registerBlock("overhead_rail", OverheadRailBlock::new, props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<RailSwitchBlock> SWITCH =
        BLOCKS.registerBlock("rail_switch", RailSwitchBlock::new, props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<TrolleyDepotBlock> DEPOT =
        BLOCKS.registerBlock("trolley_depot", TrolleyDepotBlock::new, props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<LoadingStationBlock> STATION =
        BLOCKS.registerBlock("loading_station", LoadingStationBlock::new, props(MapColor.COLOR_YELLOW, SoundType.COPPER));
    public static final DeferredBlock<DriveWheelBlock> WHEEL = BLOCKS.registerBlock("drive_wheel", DriveWheelBlock::new,
        props(MapColor.COLOR_GRAY, SoundType.NETHERITE_BLOCK).strength(3.5f, 6.0f));

    public static final DeferredBlock<AddressedStationBlock> ADDRESSED = BLOCKS.registerBlock("addressed_station",
        props -> new AddressedStationBlock(props, false), props(MapColor.COLOR_YELLOW, SoundType.COPPER));
    public static final DeferredBlock<AddressedStationBlock> PACKAGE_STOP = BLOCKS.registerBlock("package_stop",
        props -> new AddressedStationBlock(props, true), props(MapColor.COLOR_YELLOW, SoundType.COPPER));
    public static final DeferredBlock<TrolleyBufferBlock> BUFFER =
        BLOCKS.registerBlock("trolley_buffer", TrolleyBufferBlock::new, props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<RailControlBlock> SIGNAL = BLOCKS.registerBlock("signal_block",
        props -> new RailControlBlock(props, ControlKind.SIGNAL), props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<RailControlBlock> BOOSTER = BLOCKS.registerBlock("rail_booster",
        props -> new RailControlBlock(props, ControlKind.BOOSTER), props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<RailControlBlock> BRAKE = BLOCKS.registerBlock("rail_brake",
        props -> new RailControlBlock(props, ControlKind.BRAKE), props(MapColor.COLOR_GRAY, SoundType.COPPER));
    public static final DeferredBlock<RailControlBlock> DETECTOR = BLOCKS.registerBlock("trolley_detector",
        props -> new RailControlBlock(props, ControlKind.DETECTOR), props(MapColor.COLOR_GRAY, SoundType.COPPER));

    public static final DeferredItem<BlockItem> RAIL_ITEM = ITEMS.registerSimpleBlockItem(RAIL);
    public static final DeferredItem<BlockItem> SWITCH_ITEM = ITEMS.registerSimpleBlockItem(SWITCH);
    public static final DeferredItem<BlockItem> DEPOT_ITEM = ITEMS.registerSimpleBlockItem(DEPOT);
    public static final DeferredItem<BlockItem> STATION_ITEM = ITEMS.registerSimpleBlockItem(STATION);
    public static final DeferredItem<BlockItem> WHEEL_ITEM = ITEMS.registerSimpleBlockItem(WHEEL);
    public static final DeferredItem<BlockItem> ADDRESSED_ITEM = ITEMS.registerSimpleBlockItem(ADDRESSED);
    public static final DeferredItem<BlockItem> PACKAGE_STOP_ITEM = ITEMS.registerSimpleBlockItem(PACKAGE_STOP);
    public static final DeferredItem<BlockItem> BUFFER_ITEM = ITEMS.registerSimpleBlockItem(BUFFER);
    public static final DeferredItem<BlockItem> SIGNAL_ITEM = ITEMS.registerSimpleBlockItem(SIGNAL);
    public static final DeferredItem<BlockItem> BOOSTER_ITEM = ITEMS.registerSimpleBlockItem(BOOSTER);
    public static final DeferredItem<BlockItem> BRAKE_ITEM = ITEMS.registerSimpleBlockItem(BRAKE);
    public static final DeferredItem<BlockItem> DETECTOR_ITEM = ITEMS.registerSimpleBlockItem(DETECTOR);
    public static final DeferredItem<TrolleyItem> TROLLEY =
        ITEMS.registerItem("trolley", props -> new TrolleyItem(props, FRONTIER_SLOTS));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RailPartBlockEntity>> RAIL_BE =
        BLOCK_ENTITY_TYPES.register("overhead_rail", () -> BlockEntityType.Builder.of(
            (pos, state) -> new RailPartBlockEntity(Trolleys.RAIL_BE.get(), pos, state), RAIL.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RailSwitchBlockEntity>> SWITCH_BE =
        BLOCK_ENTITY_TYPES.register("rail_switch", () -> BlockEntityType.Builder.of(
            (pos, state) -> new RailSwitchBlockEntity(Trolleys.SWITCH_BE.get(), pos, state), SWITCH.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<TrolleyDepotBlockEntity>> DEPOT_BE =
        BLOCK_ENTITY_TYPES.register("trolley_depot", () -> BlockEntityType.Builder.of(
            (pos, state) -> new TrolleyDepotBlockEntity(Trolleys.DEPOT_BE.get(), pos, state), DEPOT.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<LoadingStationBlockEntity>> STATION_BE =
        BLOCK_ENTITY_TYPES.register("loading_station", () -> BlockEntityType.Builder.of(
            (pos, state) -> new LoadingStationBlockEntity(Trolleys.STATION_BE.get(), pos, state), STATION.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<DriveWheelBlockEntity>> WHEEL_BE =
        BLOCK_ENTITY_TYPES.register("drive_wheel", () -> BlockEntityType.Builder.of(
            (pos, state) -> new DriveWheelBlockEntity(Trolleys.WHEEL_BE.get(), pos, state), WHEEL.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<AddressedStationBlockEntity>> ADDRESSED_BE =
        BLOCK_ENTITY_TYPES.register("addressed_station", () -> BlockEntityType.Builder.of(
            (pos, state) -> new AddressedStationBlockEntity(Trolleys.ADDRESSED_BE.get(), pos, state), ADDRESSED.get(),
            PACKAGE_STOP.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<TrolleyBufferBlockEntity>> BUFFER_BE =
        BLOCK_ENTITY_TYPES.register("trolley_buffer", () -> BlockEntityType.Builder.of(
            (pos, state) -> new TrolleyBufferBlockEntity(Trolleys.BUFFER_BE.get(), pos, state), BUFFER.get()).build(null));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RailControlBlockEntity>> CONTROL_BE =
        BLOCK_ENTITY_TYPES.register("rail_control", () -> BlockEntityType.Builder.of(
            (pos, state) -> new RailControlBlockEntity(Trolleys.CONTROL_BE.get(), pos, state), SIGNAL.get(), BOOSTER.get(),
            BRAKE.get(), DETECTOR.get()).build(null));

    public static final DeferredHolder<DisplaySource, TrolleyDisplaySource> DISPLAY_SOURCE =
        Logistics2.DISPLAY_SOURCES.register("trolley", TrolleyDisplaySource::new);

    private Trolleys() {}

    /** Loading the class adds the blocks, items and block entity types to our registers. */
    public static void init() {}

    /** Called inside commonSetup's enqueueWork. */
    public static void commonSetup() {
        BlockStressValues.IMPACTS.register(WHEEL.get(), () -> WHEEL_STRESS);
        DisplaySource.BY_BLOCK.add(DETECTOR.get(), DISPLAY_SOURCE.get());
        DisplaySource.BY_BLOCK.add(STATION.get(), DISPLAY_SOURCE.get());
        DisplaySource.BY_BLOCK.add(ADDRESSED.get(), DISPLAY_SOURCE.get());
        DisplaySource.BY_BLOCK.add(PACKAGE_STOP.get(), DISPLAY_SOURCE.get());
    }

    public static List<DeferredItem<? extends Item>> tabItems() {
        return List.of(RAIL_ITEM, SWITCH_ITEM, DEPOT_ITEM, STATION_ITEM, WHEEL_ITEM, TROLLEY, ADDRESSED_ITEM, PACKAGE_STOP_ITEM,
            BUFFER_ITEM, SIGNAL_ITEM, BOOSTER_ITEM, BRAKE_ITEM, DETECTOR_ITEM);
    }

    /**
     * Blocks per tick a trolley launches at: the line's Drive Wheel (|RPM| / 64, cap 4) or, with none running, gravity
     * ({@link #GRAVITY_SPEED}) on a route that never climbs and drops at least one block per {@link #GRAVITY_SLOPE}
     * parts; never above the lowest rail cap on the route. 0 = it cannot move.
     */
    static float launchSpeed(Level level, PneumaticNetwork network, PneumaticNetwork.Plan plan) {
        float drive = network.speed(level);
        if (drive > 0)
            return Math.min(drive, plan.cap());
        int ups = 0;
        int downs = 0;
        for (byte step : plan.route()) {
            Direction dir = Direction.from3DDataValue(step);
            if (dir == Direction.UP)
                ups++;
            else if (dir == Direction.DOWN)
                downs++;
        }
        if (ups == 0 && downs > 0 && downs * GRAVITY_SLOPE >= plan.route().length)
            return Math.min(GRAVITY_SPEED, plan.cap());
        return 0;
    }
}
