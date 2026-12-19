package com.more_recipes.even_more_recipes.industry4.decor;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.industry.decor.SteelCatwalkBlock;
import com.simibubi.create.AllBlocks;
import com.simibubi.create.content.decoration.encasing.CasingBlock;
import com.simibubi.create.content.decoration.encasing.EncasingRegistry;
import com.simibubi.create.content.kinetics.base.KineticBlockEntity;
import com.simibubi.create.content.kinetics.simpleRelays.SimpleKineticBlockEntity;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Carbon Steel Casing (with encased shaft/cogwheels) and Carbon Steel Industrial Decor (plating, grating, catwalk, bars,
 * door, lamp).
 */
public final class CarbonSteelDecor {

    public static final BlockSetType CARBON_STEEL_SET = BlockSetType.register(new BlockSetType(
        CreateEvenMoreRecipes.MODID + ":carbon_steel_decor", false, false, false,
        BlockSetType.PressurePlateSensitivity.EVERYTHING, SoundType.NETHERITE_BLOCK,
        SoundEvents.IRON_DOOR_CLOSE, SoundEvents.IRON_DOOR_OPEN,
        SoundEvents.IRON_TRAPDOOR_CLOSE, SoundEvents.IRON_TRAPDOOR_OPEN,
        SoundEvents.METAL_PRESSURE_PLATE_CLICK_OFF, SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON,
        SoundEvents.STONE_BUTTON_CLICK_OFF, SoundEvents.STONE_BUTTON_CLICK_ON));

    private static final List<DeferredItem<? extends Item>> TAB = new ArrayList<>();

    private static BlockBehaviour.Properties carbon() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.COLOR_BLUE)
            .strength(7.5f, 9.0f)
            .sound(SoundType.NETHERITE_BLOCK)
            .requiresCorrectToolForDrops();
    }

    private static <B extends Block> DeferredBlock<B> block(String id,
            java.util.function.Function<BlockBehaviour.Properties, B> factory, BlockBehaviour.Properties props) {
        DeferredBlock<B> b = CreateEvenMoreRecipes.BLOCKS.registerBlock(id, factory, props);
        TAB.add(CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(b));
        return b;
    }

    // Casing + encased shafts/cogwheels
    public static final DeferredBlock<CasingBlock> CARBON_STEEL_CASING =
        block("carbon_steel_casing", CasingBlock::new, carbon());
    public static final DeferredBlock<CarbonSteelEncasedShaftBlock> CARBON_STEEL_ENCASED_SHAFT =
        block("carbon_steel_encased_shaft", CarbonSteelEncasedShaftBlock::new, carbon().noOcclusion());
    public static final DeferredBlock<CarbonSteelEncasedCogwheelBlock> CARBON_STEEL_ENCASED_COGWHEEL =
        block("carbon_steel_encased_cogwheel", p -> new CarbonSteelEncasedCogwheelBlock(p, false), carbon().noOcclusion());
    public static final DeferredBlock<CarbonSteelEncasedCogwheelBlock> CARBON_STEEL_ENCASED_LARGE_COGWHEEL =
        block("carbon_steel_encased_large_cogwheel", p -> new CarbonSteelEncasedCogwheelBlock(p, true), carbon().noOcclusion());

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<KineticBlockEntity>> CARBON_STEEL_ENCASED_SHAFT_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("carbon_steel_encased_shaft",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new KineticBlockEntity(CarbonSteelDecor.CARBON_STEEL_ENCASED_SHAFT_BE.get(), pos, state),
                CARBON_STEEL_ENCASED_SHAFT.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> CARBON_STEEL_ENCASED_COGWHEEL_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("carbon_steel_encased_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(CarbonSteelDecor.CARBON_STEEL_ENCASED_COGWHEEL_BE.get(), pos, state),
                CARBON_STEEL_ENCASED_COGWHEEL.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> CARBON_STEEL_ENCASED_LARGE_COGWHEEL_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("carbon_steel_encased_large_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(CarbonSteelDecor.CARBON_STEEL_ENCASED_LARGE_COGWHEEL_BE.get(), pos, state),
                CARBON_STEEL_ENCASED_LARGE_COGWHEEL.get()).build(null));

    // Industrial decor
    public static final DeferredBlock<Block> CARBON_STEEL_PLATING = block("carbon_steel_plating", Block::new, carbon());
    public static final DeferredBlock<SlabBlock> CARBON_STEEL_PLATING_SLAB = block("carbon_steel_plating_slab", SlabBlock::new, carbon());
    public static final DeferredBlock<StairBlock> CARBON_STEEL_PLATING_STAIRS = block("carbon_steel_plating_stairs",
        p -> new StairBlock(CARBON_STEEL_PLATING.get().defaultBlockState(), p), carbon());
    public static final DeferredBlock<WallBlock> CARBON_STEEL_PLATING_WALL = block("carbon_steel_plating_wall",
        WallBlock::new, carbon().forceSolidOn());

    public static final DeferredBlock<TransparentBlock> CARBON_STEEL_GRATING = block("carbon_steel_grating",
        TransparentBlock::new, carbon().noOcclusion()
            .isSuffocating((s, l, p) -> false)
            .isViewBlocking((s, l, p) -> false)
            .isRedstoneConductor((s, l, p) -> false));

    public static final DeferredBlock<SteelCatwalkBlock> CARBON_STEEL_CATWALK = block("carbon_steel_catwalk",
        SteelCatwalkBlock::new, carbon().noOcclusion());
    public static final DeferredBlock<StairBlock> CARBON_STEEL_CATWALK_STAIRS = block("carbon_steel_catwalk_stairs",
        p -> new StairBlock(CARBON_STEEL_CATWALK.get().defaultBlockState(), p), carbon().noOcclusion());

    public static final DeferredBlock<IronBarsBlock> CARBON_STEEL_BARS = block("carbon_steel_bars",
        IronBarsBlock::new, carbon().noOcclusion());

    public static final DeferredBlock<DoorBlock> CARBON_STEEL_DOOR = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "carbon_steel_door", p -> new DoorBlock(CARBON_STEEL_SET, p),
        carbon().noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredItem<DoubleHighBlockItem> CARBON_STEEL_DOOR_ITEM =
        CreateEvenMoreRecipes.ITEMS.registerItem("carbon_steel_door",
            p -> new DoubleHighBlockItem(CARBON_STEEL_DOOR.get(), p), new Item.Properties());

    public static final DeferredBlock<Block> CARBON_STEEL_LAMP = block("carbon_steel_lamp",
        Block::new, carbon().noOcclusion().lightLevel(s -> 15));

    static {
        TAB.add(CARBON_STEEL_DOOR_ITEM);
    }

    private CarbonSteelDecor() {}

    public static void init() {}

    public static void commonSetup() {
        EncasingRegistry.addVariant(AllBlocks.SHAFT.get(), CARBON_STEEL_ENCASED_SHAFT.get());
        EncasingRegistry.addVariant(AllBlocks.COGWHEEL.get(), CARBON_STEEL_ENCASED_COGWHEEL.get());
        EncasingRegistry.addVariant(AllBlocks.LARGE_COGWHEEL.get(), CARBON_STEEL_ENCASED_LARGE_COGWHEEL.get());
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        for (DeferredItem<? extends Item> item : TAB)
            items.add(item.toStack());
        return items;
    }
}
