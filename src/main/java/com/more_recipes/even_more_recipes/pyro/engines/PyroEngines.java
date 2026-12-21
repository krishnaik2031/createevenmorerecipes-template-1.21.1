package com.more_recipes.even_more_recipes.pyro.engines;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.simibubi.create.api.boiler.BoilerHeater;
import com.simibubi.create.api.stress.BlockStressValues;
import com.simibubi.create.content.processing.burner.BlazeBurnerBlock;
import com.simibubi.create.content.processing.burner.BlazeBurnerBlock.HeatLevel;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Pyro chat 5, Engines (guide {@code guide/systems/pyro.md}): Stirling Engine, Two-Stroke Engine (Fire gated), Gas Engine, Rotary
 * Engine, Cogeneration Unit and Throttle Valve (Combustion gated). Hooked from {@code Pyro} with one line per method. Numbers live
 * in {@link EngineKind}, {@link EngineBlockEntity} and {@code tools/pyro/gen_pyro_chat5.py}: change them together.
 */
public final class PyroEngines {

    private static BlockBehaviour.Properties engine(MapColor colour) {
        return BlockBehaviour.Properties.of().mapColor(colour).strength(3.5f, 6f).sound(SoundType.METAL).requiresCorrectToolForDrops()
            .noOcclusion().lightLevel(state -> state.getValue(EngineBlock.LIT) ? 12 : 0);
    }

    public static final DeferredBlock<EngineBlock> STIRLING_ENGINE = CreateEvenMoreRecipes.BLOCKS.registerBlock("stirling_engine",
        p -> new EngineBlock(p, EngineKind.STIRLING), engine(MapColor.COLOR_ORANGE));
    public static final DeferredBlock<EngineBlock> TWO_STROKE_ENGINE = CreateEvenMoreRecipes.BLOCKS.registerBlock("two_stroke_engine",
        p -> new EngineBlock(p, EngineKind.TWO_STROKE), engine(MapColor.COLOR_GRAY));
    public static final DeferredBlock<EngineBlock> GAS_ENGINE = CreateEvenMoreRecipes.BLOCKS.registerBlock("gas_engine",
        p -> new EngineBlock(p, EngineKind.GAS), engine(MapColor.COLOR_LIGHT_BLUE));
    public static final DeferredBlock<EngineBlock> ROTARY_ENGINE = CreateEvenMoreRecipes.BLOCKS.registerBlock("rotary_engine",
        p -> new EngineBlock(p, EngineKind.ROTARY), engine(MapColor.COLOR_RED));
    public static final DeferredBlock<CogenerationBlock> COGENERATION_UNIT = CreateEvenMoreRecipes.BLOCKS.registerBlock("cogeneration_unit",
        CogenerationBlock::new, engine(MapColor.COLOR_YELLOW));

    public static final DeferredItem<BlockItem> STIRLING_ENGINE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(STIRLING_ENGINE);
    public static final DeferredItem<BlockItem> TWO_STROKE_ENGINE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(TWO_STROKE_ENGINE);
    public static final DeferredItem<BlockItem> GAS_ENGINE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(GAS_ENGINE);
    public static final DeferredItem<BlockItem> ROTARY_ENGINE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(ROTARY_ENGINE);
    public static final DeferredItem<BlockItem> COGENERATION_UNIT_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(COGENERATION_UNIT);

    /** One block entity type for all five engines (the kind comes from the block). */
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<EngineBlockEntity>> ENGINE_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("pyro_engine", () -> BlockEntityType.Builder.of(
            (pos, state) -> new EngineBlockEntity(PyroEngines.ENGINE_BE.get(), pos, state),
            STIRLING_ENGINE.get(), TWO_STROKE_ENGINE.get(), GAS_ENGINE.get(), ROTARY_ENGINE.get(), COGENERATION_UNIT.get()).build(null));

    public static final DeferredBlock<ThrottleValveBlock> THROTTLE_VALVE = CreateEvenMoreRecipes.BLOCKS.registerBlock("throttle_valve",
        ThrottleValveBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(2.5f, 5f).sound(SoundType.METAL)
            .requiresCorrectToolForDrops().noOcclusion());
    public static final DeferredItem<BlockItem> THROTTLE_VALVE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(THROTTLE_VALVE);

    private PyroEngines() {}

    /** Called from {@code Pyro.init()}: loading the class registers everything above. */
    public static void init() {}

    private static List<DeferredBlock<? extends EngineBlock>> engines() {
        return List.of(STIRLING_ENGINE, TWO_STROKE_ENGINE, GAS_ENGINE, ROTARY_ENGINE, COGENERATION_UNIT);
    }

    /** In {@code commonSetup}'s {@code enqueueWork}: stress, RPM and the Cogeneration Unit as a boiler heater. */
    public static void commonSetup() {
        for (DeferredBlock<? extends EngineBlock> block : engines()) {
            EngineKind kind = block.get().kind();
            BlockStressValues.CAPACITIES.register(block.get(), () -> kind.capacity());
            // Only the Rotary Engine has a faster fuel (blaze), and Stirling heat doubles at Seething.
            int top = kind == EngineKind.ROTARY ? kind.rpm() * EngineBlockEntity.BLAZE_FACTOR
                : kind == EngineKind.STIRLING ? kind.rpm() * EngineKind.SEETHING_FACTOR : kind.rpm();
            BlockStressValues.RPM.register(block.get(), new BlockStressValues.GeneratedRpm(top, true));
        }
        BoilerHeater.REGISTRY.register(COGENERATION_UNIT.get(),
            (level, pos, state) -> state.getValue(BlazeBurnerBlock.HEAT_LEVEL) == HeatLevel.KINDLED ? 1 : BoilerHeater.NO_HEAT);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, ENGINE_BE.get(), (be, side) -> be.itemHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, ENGINE_BE.get(), (be, side) -> be.fluidHandler());
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        for (DeferredItem<BlockItem> item : List.of(STIRLING_ENGINE_ITEM, TWO_STROKE_ENGINE_ITEM, GAS_ENGINE_ITEM, ROTARY_ENGINE_ITEM,
            COGENERATION_UNIT_ITEM, THROTTLE_VALVE_ITEM))
            items.add(item.toStack());
        return items;
    }
}
