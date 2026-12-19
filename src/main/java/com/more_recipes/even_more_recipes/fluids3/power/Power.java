package com.more_recipes.even_more_recipes.fluids3.power;

import java.util.List;
import java.util.function.BiConsumer;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.Machine;
import com.simibubi.create.api.stress.BlockStressValues;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;

/**
 * Fluid Expansion III chat 3, Power and Thermal: three fluid-driven generators (the Hydro Turbine, the Binary-Cycle Turbine and
 * the Redox Discharger, all {@link TankGeneratorBlockEntity}), the Redox Charger (the Redox Flow Battery's other half) and the
 * Heat Pump. See {@code guide/systems/fluid-expansion-3.md}.
 */
public final class Power {

    private static BlockBehaviour.Properties props(MapColor colour) {
        return WorkshopMachines.properties(colour).strength(4.0f, 8.0f).sound(SoundType.NETHERITE_BLOCK).requiresCorrectToolForDrops();
    }

    public static final Machine<TankGeneratorBlock, HydroTurbineBlockEntity> HYDRO_TURBINE = WorkshopMachines.register("hydro_turbine",
        p -> new TankGeneratorBlock(p, ParticleTypes.FALLING_WATER, () -> Power.HYDRO_TURBINE.type().get()),
        HydroTurbineBlockEntity::new, props(MapColor.COLOR_LIGHT_BLUE));
    public static final Machine<TankGeneratorBlock, BinaryTurbineBlockEntity> BINARY_TURBINE = WorkshopMachines.register("binary_cycle_turbine",
        p -> new TankGeneratorBlock(p, ParticleTypes.CLOUD, () -> Power.BINARY_TURBINE.type().get()),
        BinaryTurbineBlockEntity::new, props(MapColor.COLOR_ORANGE));
    public static final Machine<TankGeneratorBlock, RedoxDischargerBlockEntity> REDOX_DISCHARGER = WorkshopMachines.register("redox_discharger",
        p -> new TankGeneratorBlock(p, ParticleTypes.ELECTRIC_SPARK, () -> Power.REDOX_DISCHARGER.type().get()),
        RedoxDischargerBlockEntity::new, props(MapColor.COLOR_PURPLE));
    public static final Machine<RedoxChargerBlock, RedoxChargerBlockEntity> REDOX_CHARGER = WorkshopMachines.register("redox_charger",
        RedoxChargerBlock::new, RedoxChargerBlockEntity::new, props(MapColor.COLOR_PURPLE));
    public static final Machine<HeatPumpBlock, HeatPumpBlockEntity> HEAT_PUMP = WorkshopMachines.register("heat_pump",
        HeatPumpBlock::new, HeatPumpBlockEntity::new, props(MapColor.COLOR_CYAN));

    private Power() {}

    /** Loading the class registers everything above. */
    public static void init() {}

    public static void register(IEventBus modEventBus) {}

    /** Common setup, inside {@code enqueueWork}. */
    public static void commonSetup() {
        generator(HYDRO_TURBINE, HydroTurbineBlockEntity.CAPACITY, HydroTurbineBlockEntity.RPM);
        generator(BINARY_TURBINE, BinaryTurbineBlockEntity.CAPACITY, BinaryTurbineBlockEntity.RPM);
        generator(REDOX_DISCHARGER, RedoxDischargerBlockEntity.CAPACITY, RedoxDischargerBlockEntity.RPM);
        WorkshopMachines.stress(REDOX_CHARGER.block(), RedoxChargerBlockEntity.STRESS_IMPACT, false);
        WorkshopMachines.stress(HEAT_PUMP.block(), HeatPumpBlockEntity.STRESS_IMPACT, false);
    }

    private static void generator(Machine<TankGeneratorBlock, ?> machine, double capacity, int rpm) {
        BlockStressValues.CAPACITIES.register(machine.block().get(), () -> capacity);
        BlockStressValues.RPM.register(machine.block().get(), new BlockStressValues.GeneratedRpm(rpm, true));
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, HYDRO_TURBINE.type().get(), (be, side) -> be.fluidHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, BINARY_TURBINE.type().get(), (be, side) -> be.fluidHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, REDOX_DISCHARGER.type().get(), (be, side) -> be.fluidHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, REDOX_CHARGER.type().get(), (be, side) -> be.fluidHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, HEAT_PUMP.type().get(), (be, side) -> be.fluidHandler());
    }

    public static List<ItemStack> tabItems() {
        return List.of(HYDRO_TURBINE.stack(), BINARY_TURBINE.stack(), HEAT_PUMP.stack(), REDOX_CHARGER.stack(), REDOX_DISCHARGER.stack());
    }

    /** JEI info pages: one per item, text key {@code createevenmorerecipes.info.fluids3.<id>}. */
    public static void registerInfo(BiConsumer<ItemStack, String> info) {
        info.accept(HYDRO_TURBINE.stack(), "hydro_turbine");
        info.accept(BINARY_TURBINE.stack(), "binary_cycle_turbine");
        info.accept(HEAT_PUMP.stack(), "heat_pump");
        info.accept(REDOX_CHARGER.stack(), "redox_charger");
        info.accept(REDOX_DISCHARGER.stack(), "redox_discharger");
    }
}
