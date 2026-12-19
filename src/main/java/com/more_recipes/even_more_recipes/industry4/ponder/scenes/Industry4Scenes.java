package com.more_recipes.even_more_recipes.industry4.ponder.scenes;

import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.fluid;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.input;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.machineState;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.ours;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.output;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.setInputFluid;
import static com.more_recipes.even_more_recipes.industry4.ponder.scenes.Industry4SceneKit.tank;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.industry.ponder.IndustryPonderTags;
import com.more_recipes.even_more_recipes.industry4.Industry4;
import com.more_recipes.even_more_recipes.industry4.Industry4Kind;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity.State;
import com.simibubi.create.foundation.ponder.CreateSceneBuilder;
import com.simibubi.create.infrastructure.ponder.AllCreatePonderTags;

import net.createmod.catnip.math.Pointing;
import net.createmod.ponder.api.PonderPalette;
import net.createmod.ponder.api.registration.PonderSceneRegistrationHelper;
import net.createmod.ponder.api.scene.SceneBuilder;
import net.createmod.ponder.api.scene.SceneBuildingUtil;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.material.Fluids;
import net.neoforged.neoforge.fluids.FluidStack;

/**
 * Industry IV scenes: the Carbon Steel chain (Vacuum Arc Remelter, Cementation Furnace, Quench & Temper Line), the
 * mills (Rail Mill, Rebar Mill, Spring Coiler) and the fluid machines (Gun Barrel Drill, Edge Grinder, Wire Rope Walk,
 * Case-Hardening Bath). Each registers on the base and Compressed block of its kinds. Structures:
 * {@code tools/ponder/industry4.py}; text: inline literals numbered by {@code tools/gen_ponder_lang.py}. The numbers in
 * the text come from {@code tools/industry4/gen_industry4.py} (recipes) and {@link Industry4Kind}.
 */
public final class Industry4Scenes {

    private Industry4Scenes() {}

    /** Called from {@code Industry4PonderScenes.register}. */
    public static void register(PonderSceneRegistrationHelper<ResourceLocation> helper) {
        helper.forComponents(ids(Industry4Kind.VACUUM_ARC_REMELTER, Industry4Kind.CEMENTATION_FURNACE, Industry4Kind.QUENCH_TEMPER_LINE))
            .addStoryBoard("industry4/chain", Industry4Scenes::chain, IndustryPonderTags.INDUSTRY, AllCreatePonderTags.KINETIC_APPLIANCES);
        helper.forComponents(ids(Industry4Kind.RAIL_MILL, Industry4Kind.REBAR_MILL, Industry4Kind.SPRING_COILER))
            .addStoryBoard("industry4/mills", Industry4Scenes::mills, IndustryPonderTags.INDUSTRY, AllCreatePonderTags.KINETIC_APPLIANCES);
        helper.forComponents(ids(Industry4Kind.GUN_BARREL_DRILL, Industry4Kind.EDGE_GRINDER, Industry4Kind.WIRE_ROPE_WALK,
                Industry4Kind.CASE_HARDENING_BATH))
            .addStoryBoard("industry4/fluid_machines", Industry4Scenes::fluidMachines, IndustryPonderTags.INDUSTRY,
                AllCreatePonderTags.KINETIC_APPLIANCES);
    }

    private static List<ResourceLocation> ids(Industry4Kind... kinds) {
        List<ResourceLocation> ids = new ArrayList<>();
        for (Industry4Kind kind : kinds) {
            ids.add(Industry4.machine(kind).block().getId());
            ids.add(Industry4.compressedMachine(kind).block().getId());
        }
        return ids;
    }

    // ---- The Carbon Steel chain ----------------------------------------------------------------------------------

    public static void chain(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("industry4/chain", "Making Carbon Steel");
        scene.configureBasePlate(0, 0, 9);
        scene.scaleSceneView(.7f);
        scene.world().showSection(util.select().layer(0), Direction.UP);

        BlockPos remelter = util.grid().at(1, 2, 2);
        BlockPos pump = util.grid().at(0, 2, 2);
        BlockPos furnace = util.grid().at(4, 2, 2);
        BlockPos line = util.grid().at(7, 2, 2);

        scene.idle(5);
        scene.world().showSection(util.select().fromTo(1, 1, 2, 1, 2, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(1, 0, 2, 1, 2, 2), 32);
        scene.idle(15);
        input(scene, remelter, 0, ours("steel_ingot", 4));
        setInputFluid(scene, remelter, fluid("argon", 1000));
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(remelter))
            .text("Carbon Steel takes three machines, one Steel Ingot for one Carbon Steel Ingot. First the Vacuum Arc Remelter, turned from below, remelts a Steel Ingot with 25 mB of Argon into a Degassed Steel Billet.");
        scene.idle(120);

        machineState(scene, remelter, State.NEEDS_HEAT);
        scene.overlay().showText(90)
            .attachKeyFrame()
            .placeNearTarget()
            .colored(PonderPalette.RED)
            .pointAt(util.vector().blockSurface(remelter, Direction.WEST))
            .text("It only works with a running Vacuum Pump right beside it. Without one it waits and uses nothing.");
        scene.idle(100);

        scene.world().showSection(util.select().fromTo(0, 1, 2, 0, 2, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(0, 0, 2, 0, 2, 2), 32);
        scene.idle(10);
        machineState(scene, remelter, State.RUNNING);
        scene.overlay().showText(90)
            .placeNearTarget()
            .colored(PonderPalette.GREEN)
            .pointAt(util.vector().topOf(pump))
            .text("Turn the pump at 32 RPM or more and the Remelter starts.");
        scene.idle(100);
        input(scene, remelter, 0, ours("steel_ingot", 3));
        output(scene, remelter, 0, new ItemStack(Industry4.DEGASSED_STEEL_BILLET.get()));
        scene.effects().indicateSuccess(remelter);
        scene.idle(20);

        scene.world().showSection(util.select().fromTo(4, 1, 2, 4, 4, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(4, 2, 2, 4, 4, 2), 32);
        scene.idle(15);
        input(scene, furnace, 0, new ItemStack(Industry4.DEGASSED_STEEL_BILLET.get(), 4));
        input(scene, furnace, 1, ours("coke", 4));
        machineState(scene, furnace, State.RUNNING);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(furnace))
            .text("The Cementation Furnace packs billets in Coke, Charcoal, Carbon Black or Petroleum Coke and bakes up to 4 at a time into Blister Steel Bars. It needs Superheated heat below, so its shaft comes in from the top.");
        scene.idle(120);
        input(scene, furnace, 0, ItemStack.EMPTY);
        input(scene, furnace, 1, ItemStack.EMPTY);
        output(scene, furnace, 0, new ItemStack(Industry4.BLISTER_STEEL_BAR.get(), 4));
        scene.effects().indicateSuccess(furnace);
        scene.idle(20);

        scene.world().showSection(util.select().fromTo(7, 1, 2, 7, 4, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(7, 2, 2, 7, 4, 2), 32);
        scene.idle(15);
        input(scene, line, 0, new ItemStack(Industry4.BLISTER_STEEL_BAR.get(), 4));
        setInputFluid(scene, line, new FluidStack(Fluids.WATER, 2000));
        machineState(scene, line, State.RUNNING);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(line))
            .text("The Quench & Temper Line hardens each bar into a Carbon Steel Ingot. It needs Heated heat below and quenches in Water, Brine, Base Oil or Coolant, the fastest, from pipes.");
        scene.idle(120);
        input(scene, line, 0, new ItemStack(Industry4.BLISTER_STEEL_BAR.get(), 3));
        output(scene, line, 0, ours("carbon_steel_ingot", 1));
        scene.effects().indicateSuccess(line);
        scene.idle(20);

        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .colored(PonderPalette.BLUE)
            .pointAt(util.vector().topOf(furnace))
            .text("Every Industry IV machine has a Compressed twin: twice as fast, up to 16 runs per cycle, 8 times the tank and 8 times the stress.");
        scene.idle(120);
        scene.markAsFinished();
    }

    // ---- Mills ---------------------------------------------------------------------------------------------------

    public static void mills(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("industry4/mills", "Rail Mill, Rebar Mill and Spring Coiler");
        scene.configureBasePlate(0, 0, 7);
        scene.scaleSceneView(.8f);
        scene.world().showSection(util.select().layer(0), Direction.UP);

        BlockPos rail = util.grid().at(1, 2, 2);
        BlockPos rebar = util.grid().at(3, 2, 2);
        BlockPos coiler = util.grid().at(5, 2, 2);

        scene.idle(5);
        scene.world().showSection(util.select().fromTo(1, 1, 2, 5, 2, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(1, 0, 2, 5, 2, 2), 32);
        scene.idle(15);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().centerOf(util.grid().at(3, 1, 2)))
            .text("These three Carbon Steel machines are turned by a shaft from below. Load them by hand, funnel or belt; an empty hand or a funnel takes the products out.");
        scene.idle(120);

        input(scene, rail, 0, new ItemStack(Items.IRON_INGOT, 8));
        input(scene, rail, 1, new ItemStack(Items.STICK, 8));
        machineState(scene, rail, State.RUNNING);
        scene.overlay().showText(100)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(rail))
            .text("The Rail Mill rolls rails, Create train track and girders, far cheaper than the crafting table: an Iron Ingot and a Stick make 5 Rails.");
        scene.idle(110);
        output(scene, rail, 0, new ItemStack(Items.RAIL, 5));
        scene.effects().indicateSuccess(rail);

        input(scene, rebar, 0, ours("steel_ingot", 8));
        machineState(scene, rebar, State.RUNNING);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(rebar))
            .text("The Rebar Mill rolls a Steel Ingot into 4 Rebar, which reinforces a Formwork like a Steel Rod. It also rolls Carbon Steel and every utility metal into 3 rods per ingot, and draws a Carbon Steel Rod into 2 wires.");
        scene.idle(120);
        output(scene, rebar, 0, new ItemStack(Industry4.REBAR.get(), 8));
        scene.effects().indicateSuccess(rebar);

        input(scene, coiler, 0, ours("carbon_steel_rod", 8));
        input(scene, coiler, 1, ours("carbon_steel_spring", 4));
        machineState(scene, coiler, State.RUNNING);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(coiler))
            .text("The Spring Coiler coils one rod into one spring for Carbon Steel and every utility metal, up to 4 per cycle, and winds 2 Carbon Steel Rods around a spring into a Heavy Coil Spring.");
        scene.idle(120);
        output(scene, coiler, 0, new ItemStack(Industry4.HEAVY_COIL_SPRING.get(), 2));
        scene.effects().indicateSuccess(coiler);

        scene.overlay().showControls(util.vector().blockSurface(coiler, Direction.NORTH), Pointing.DOWN, 40).rightClick()
            .withItem(new ItemStack(Industry4.HEAVY_COIL_SPRING.get()));
        scene.idle(10);
        scene.overlay().showText(100)
            .attachKeyFrame()
            .placeNearTarget()
            .colored(PonderPalette.BLUE)
            .pointAt(util.vector().blockSurface(coiler, Direction.NORTH))
            .text("When several recipes share an input, set the filter on a side of the Rail Mill or Spring Coiler to the product you want.");
        scene.idle(110);
        scene.markAsFinished();
    }

    // ---- Fluid machines ------------------------------------------------------------------------------------------

    public static void fluidMachines(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("industry4/fluid_machines", "Drilling, Grinding, Rope Laying and Case Hardening");
        scene.configureBasePlate(0, 0, 9);
        scene.scaleSceneView(.7f);
        scene.world().showSection(util.select().layer(0), Direction.UP);

        BlockPos drill = util.grid().at(1, 2, 2);
        BlockPos grinder = util.grid().at(3, 2, 2);
        BlockPos walk = util.grid().at(5, 2, 2);
        BlockPos bath = util.grid().at(7, 2, 2);

        scene.idle(5);
        scene.world().showSection(util.select().fromTo(1, 1, 2, 1, 2, 4), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(1, 0, 2, 1, 2, 2), 32);
        tank(scene, util.grid().at(1, 2, 4), fluid("soluble_oil", 8000));
        setInputFluid(scene, drill, fluid("soluble_oil", 2000));
        input(scene, drill, 0, ours("carbon_steel_rod", 8));
        machineState(scene, drill, State.RUNNING);
        scene.idle(15);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(drill))
            .text("The Gun Barrel Drill drills Carbon Steel Rods into gun barrels and Gas Tubes, with no die. It takes Soluble Oil, or Sulfurized Cutting Oil at twice the speed, from pipes.");
        scene.idle(120);
        output(scene, drill, 0, ours("smoothbore_barrel", 1));
        scene.effects().indicateSuccess(drill);

        scene.world().showSection(util.select().fromTo(3, 1, 2, 3, 2, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(3, 0, 2, 3, 2, 2), 32);
        input(scene, grinder, 0, ours("carbon_steel_sheet", 4));
        input(scene, grinder, 1, new ItemStack(Items.FLINT, 4));
        setInputFluid(scene, grinder, new FluidStack(Fluids.WATER, 2000));
        machineState(scene, grinder, State.RUNNING);
        scene.idle(15);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(grinder))
            .text("The Edge Grinder grinds Carbon Steel Sheets and Flint into Blades and Saw Blades, cooled by Water or by Soluble Oil at twice the speed.");
        scene.idle(120);
        output(scene, grinder, 0, new ItemStack(Industry4.CARBON_STEEL_BLADE.get(), 2));
        scene.effects().indicateSuccess(grinder);

        scene.world().showSection(util.select().fromTo(5, 1, 2, 5, 2, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(5, 0, 2, 5, 2, 2), 32);
        input(scene, walk, 0, ours("carbon_steel_wire", 12));
        setInputFluid(scene, walk, fluid("base_oil", 1000));
        machineState(scene, walk, State.RUNNING);
        scene.idle(15);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(walk))
            .text("The Wire Rope Walk lays 6 Carbon Steel Wires into 2 Wire Rope with Base Oil or Synthetic Lubricant, and twists String into Rope.");
        scene.idle(120);
        output(scene, walk, 0, new ItemStack(Industry4.WIRE_ROPE.get(), 2));
        scene.effects().indicateSuccess(walk);

        scene.world().showSection(util.select().fromTo(7, 1, 2, 7, 4, 2), Direction.DOWN);
        scene.world().setKineticSpeed(util.select().fromTo(7, 2, 2, 7, 4, 2), 32);
        input(scene, bath, 0, ours("carbon_steel_gear", 4));
        setInputFluid(scene, bath, fluid("molten_salt", 2000));
        machineState(scene, bath, State.RUNNING);
        scene.idle(15);
        scene.overlay().showText(120)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(bath))
            .text("The Case-Hardening Bath stands on Heated heat and is turned from the top. Ammonia, Carbon Monoxide or Molten Salt, the fastest, give Carbon Steel Gears and Bushings a hard skin, up to 4 per cycle.");
        scene.idle(130);
        output(scene, bath, 0, new ItemStack(Industry4.CASE_HARDENED_GEAR.get(), 4));
        scene.effects().indicateSuccess(bath);
        scene.idle(10);

        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .colored(PonderPalette.BLUE)
            .pointAt(util.vector().topOf(grinder))
            .text("Each of these parts goes, 2 at a time, into a Compressed twin. The Drill and the Grinder have a filter on their sides to pick the product.");
        scene.idle(120);
        scene.markAsFinished();
    }
}
