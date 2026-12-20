package com.more_recipes.even_more_recipes.bitsbobs;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.fabrication.FabricationDisplaySources;
import com.more_recipes.even_more_recipes.hardware.upgrade.MachineUpgradeItem;
import com.more_recipes.even_more_recipes.hardware.upgrade.MachineUpgradeItem.Kind;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.Machine;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;
import com.simibubi.create.api.behaviour.display.DisplaySource;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The Bits & Bobs update: small parts (washers, screws, studs, staples, ...) in eight metals that ONLY new machines make.
 * This holder (hooked into {@code Fabrication}, one line per method) registers the seven machines (four of chat 1,
 * Gear Shaper, Ring Roller and Bearing Assembler of chat 2), their recipe types, the 22 forms x 8 metals = 176 part
 * items, the three Machine Upgrades and (through {@link SprocketDrives}) the Sprocket Chain Drives. Ids, tags, textures and recipes are generated from
 * {@code tools/smallparts/forms.py}; keep {@link #METAL_IDS}, {@link #FORMS} and the machine table in step with it.
 * See {@code guide/systems/bitsbobs.md}.
 */
public final class BitsBobs {

    /** Metals with a part of every form (the plan leaves a hook for the alloys: add the id here and in forms.py). */
    public static final List<String> METAL_IDS = List.of("iron", "brass", "bronze", "cast_iron", "steel", "stainless_steel",
        "titanium", "carbon_steel");

    /** A form: item-id suffix and the machine that makes it. */
    public record Form(String id, String machine) {}

    public static final List<Form> FORMS = List.of(
        new Form("washer", "washer_punch"), new Form("lock_washer", "washer_punch"),
        new Form("shim", "washer_punch"), new Form("circlip", "washer_punch"),
        new Form("screw", "cold_header"), new Form("hex_nut", "cold_header"),
        new Form("blind_rivet", "cold_header"), new Form("ferrule", "cold_header"),
        new Form("stud", "thread_roller"), new Form("threaded_rod", "thread_roller"),
        new Form("staple", "wire_former"), new Form("cotter_pin", "wire_former"),
        new Form("hook_and_eye", "wire_former"),
        new Form("bevel_gear", "gear_shaper"), new Form("worm_gear", "gear_shaper"),
        new Form("helical_gear", "gear_shaper"), new Form("rack", "gear_shaper"), new Form("sprocket", "gear_shaper"),
        new Form("piston_ring", "ring_roller"), new Form("collar", "ring_roller"),
        new Form("roller_bearing", "bearing_assembler"), new Form("thrust_bearing", "bearing_assembler"));

    /** Every part made by the Bits & Bobs machines (all chats add their forms to this tag by generator). */
    public static final TagKey<Item> PARTS_TAG = TagKey.create(Registries.ITEM,
        ResourceLocation.fromNamespaceAndPath(CreateEvenMoreRecipes.MODID, "bits_bobs_parts"));

    public static final WorkshopRecipeType PUNCHING = WorkshopRecipeType.create("punching",
        params -> new BitsRecipe(BitsBobs.PUNCHING, params));
    public static final WorkshopRecipeType COLD_HEADING = WorkshopRecipeType.create("cold_heading",
        params -> new BitsRecipe(BitsBobs.COLD_HEADING, params));
    public static final WorkshopRecipeType THREAD_ROLLING = WorkshopRecipeType.create("thread_rolling",
        params -> new BitsRecipe(BitsBobs.THREAD_ROLLING, params));
    public static final WorkshopRecipeType WIRE_FORMING = WorkshopRecipeType.create("wire_forming",
        params -> new BitsRecipe(BitsBobs.WIRE_FORMING, params));

    public static final WorkshopRecipeType GEAR_SHAPING = WorkshopRecipeType.create("gear_shaping",
        params -> new BitsRecipe(BitsBobs.GEAR_SHAPING, params));
    public static final WorkshopRecipeType RING_ROLLING = WorkshopRecipeType.create("ring_rolling",
        params -> new BitsRecipe(BitsBobs.RING_ROLLING, params));
    public static final WorkshopRecipeType BEARING_ASSEMBLY = WorkshopRecipeType.create("bearing_assembly",
        params -> new BitsRecipe(BitsBobs.BEARING_ASSEMBLY, params));

    /** Machine id -> machine, in tab order. */
    public static final Map<String, Machine<BitsMachineBlock, BitsMachineBlockEntity>> MACHINES = new LinkedHashMap<>();
    private static final Map<String, WorkshopRecipeType> TYPES = new LinkedHashMap<>();
    private static final Map<String, Double> STRESS = new LinkedHashMap<>();

    /** Roller Bearing Kit (Bearing kind): stress x0.60, between the Fortified Steel (0.62) and Titanium (0.55) kits. */
    public static final DeferredItem<MachineUpgradeItem> ROLLER_BEARING_KIT = upgrade("roller_bearing_kit", Kind.BEARING, 1, 0.60f);
    /** Worm Gearset (Gearset kind): speed x1.75 at only +5% stress, the efficient gearset. */
    public static final DeferredItem<MachineUpgradeItem> WORM_GEARSET = upgrade("worm_gearset", Kind.GEARSET, 1.75f, 1.05f);
    /** Seal Kit (Seal kind): the machine draws no stress while it has nothing to do (see {@code KineticNetworkSealMixin}). */
    public static final DeferredItem<MachineUpgradeItem> SEAL_KIT = upgrade("seal_kit", Kind.SEAL, 1, 1);

    /** Part id (`steel_washer`) -> item, in tab order (by form, then metal). */
    public static final Map<String, DeferredItem<Item>> PARTS = new LinkedHashMap<>();

    static {
        machine("washer_punch", PUNCHING, 4, MapColor.COLOR_GRAY);
        machine("cold_header", COLD_HEADING, 8, MapColor.COLOR_YELLOW);
        machine("thread_roller", THREAD_ROLLING, 8, MapColor.COLOR_ORANGE);
        machine("wire_former", WIRE_FORMING, 6, MapColor.COLOR_ORANGE);
        machine("gear_shaper", GEAR_SHAPING, 12, MapColor.COLOR_LIGHT_GRAY);
        machine("ring_roller", RING_ROLLING, 10, MapColor.COLOR_BLACK);
        machine("bearing_assembler", BEARING_ASSEMBLY, 12, MapColor.COLOR_LIGHT_BLUE);
        for (Form form : FORMS)
            for (String metal : METAL_IDS) {
                String id = metal + "_" + form.id();
                PARTS.put(id, CreateEvenMoreRecipes.ITEMS.registerItem(id, props -> new BitsPartItem(props, form.machine())));
            }
    }

    private BitsBobs() {}

    private static DeferredItem<MachineUpgradeItem> upgrade(String id, Kind kind, float speed, float stress) {
        return CreateEvenMoreRecipes.ITEMS.registerItem(id,
            props -> new MachineUpgradeItem(props.stacksTo(16), kind, speed, stress, 0, false));
    }

    private static void machine(String id, WorkshopRecipeType type, double stress, MapColor colour) {
        MACHINES.put(id, WorkshopMachines.register(id,
            props -> new BitsMachineBlock(props, id),
            (blockEntityType, pos, state) -> new BitsMachineBlockEntity(blockEntityType, pos, state, type),
            WorkshopMachines.properties(colour)));
        TYPES.put(id, type);
        STRESS.put(id, stress);
        WorkshopMachines.armPoint(id, MACHINES.get(id).block());
    }

    public static WorkshopRecipeType recipeTypeOf(String machineId) {
        return TYPES.get(machineId);
    }

    /** Stress per RPM of a machine (4 Washer Punch, 8 Cold Header, 8 Thread Roller, 6 Wire Former, 12 Gear Shaper, 10 Ring Roller, 12 Bearing Assembler). */
    public static double stressOf(String machineId) {
        return STRESS.get(machineId);
    }

    /** Called from {@code Fabrication.init()}: loading the class registers everything above. */
    public static void init() {
        SprocketDrives.init();
    }

    /** In {@code commonSetup}'s {@code enqueueWork}: stress values and Display Links. */
    public static void commonSetup() {
        MACHINES.forEach((id, machine) -> {
            WorkshopMachines.stress(machine.block(), stressOf(id), false);
            DisplaySource.BY_BLOCK.add(machine.block().get(), FabricationDisplaySources.MACHINE.get());
        });
        SprocketDrives.commonSetup();
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        MACHINES.values().forEach(machine -> WorkshopMachineBlockEntity.registerCapabilities(event, machine.type().get()));
    }

    /** The three Bits & Bobs Machine Upgrades (fitted like every other upgrade; tab and JEI list them here). */
    public static List<ItemStack> upgradeStacks() {
        return List.of(ROLLER_BEARING_KIT.toStack(), WORM_GEARSET.toStack(), SEAL_KIT.toStack());
    }

    /** The machines, the Sprocket Chain Drives, the upgrades, then every part by form and metal. */
    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        MACHINES.values().forEach(machine -> items.add(machine.stack()));
        SprocketDrives.tabItems(items);
        items.addAll(upgradeStacks());
        PARTS.values().forEach(part -> items.add(part.toStack()));
        return items;
    }
}
