package com.more_recipes.even_more_recipes.fortified.decor;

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
 * Fortified Casing (with encased shaft/cogwheels) and Fortified Industrial Decor (plating, grating, catwalk, bars,
 * door, lamp).
 */
public final class FortifiedDecor {

    public static final BlockSetType FORTIFIED_SET = BlockSetType.register(new BlockSetType(
        CreateEvenMoreRecipes.MODID + ":fortified_steel_decor", false, false, false,
        BlockSetType.PressurePlateSensitivity.EVERYTHING, SoundType.NETHERITE_BLOCK,
        SoundEvents.IRON_DOOR_CLOSE, SoundEvents.IRON_DOOR_OPEN,
        SoundEvents.IRON_TRAPDOOR_CLOSE, SoundEvents.IRON_TRAPDOOR_OPEN,
        SoundEvents.METAL_PRESSURE_PLATE_CLICK_OFF, SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON,
        SoundEvents.STONE_BUTTON_CLICK_OFF, SoundEvents.STONE_BUTTON_CLICK_ON));

    private static final List<DeferredItem<? extends Item>> TAB = new ArrayList<>();

    private static BlockBehaviour.Properties fortified() {
        return BlockBehaviour.Properties.of()
            .mapColor(MapColor.WARPED_STEM)
            .strength(6.5f, 8.0f)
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
    public static final DeferredBlock<CasingBlock> FORTIFIED_CASING =
        block("fortified_steel_casing", CasingBlock::new, fortified());
    public static final DeferredBlock<FortifiedEncasedShaftBlock> FORTIFIED_ENCASED_SHAFT =
        block("fortified_steel_encased_shaft", FortifiedEncasedShaftBlock::new, fortified().noOcclusion());
    public static final DeferredBlock<FortifiedEncasedCogwheelBlock> FORTIFIED_ENCASED_COGWHEEL =
        block("fortified_steel_encased_cogwheel", p -> new FortifiedEncasedCogwheelBlock(p, false), fortified().noOcclusion());
    public static final DeferredBlock<FortifiedEncasedCogwheelBlock> FORTIFIED_ENCASED_LARGE_COGWHEEL =
        block("fortified_steel_encased_large_cogwheel", p -> new FortifiedEncasedCogwheelBlock(p, true), fortified().noOcclusion());

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<KineticBlockEntity>> FORTIFIED_ENCASED_SHAFT_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("fortified_steel_encased_shaft",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new KineticBlockEntity(FortifiedDecor.FORTIFIED_ENCASED_SHAFT_BE.get(), pos, state),
                FORTIFIED_ENCASED_SHAFT.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> FORTIFIED_ENCASED_COGWHEEL_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("fortified_steel_encased_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(FortifiedDecor.FORTIFIED_ENCASED_COGWHEEL_BE.get(), pos, state),
                FORTIFIED_ENCASED_COGWHEEL.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> FORTIFIED_ENCASED_LARGE_COGWHEEL_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("fortified_steel_encased_large_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(FortifiedDecor.FORTIFIED_ENCASED_LARGE_COGWHEEL_BE.get(), pos, state),
                FORTIFIED_ENCASED_LARGE_COGWHEEL.get()).build(null));

    // Industrial decor
    public static final DeferredBlock<Block> FORTIFIED_PLATING = block("fortified_steel_plating", Block::new, fortified());
    public static final DeferredBlock<SlabBlock> FORTIFIED_PLATING_SLAB = block("fortified_steel_plating_slab", SlabBlock::new, fortified());
    public static final DeferredBlock<StairBlock> FORTIFIED_PLATING_STAIRS = block("fortified_steel_plating_stairs",
        p -> new StairBlock(FORTIFIED_PLATING.get().defaultBlockState(), p), fortified());
    public static final DeferredBlock<WallBlock> FORTIFIED_PLATING_WALL = block("fortified_steel_plating_wall",
        WallBlock::new, fortified().forceSolidOn());

    public static final DeferredBlock<TransparentBlock> FORTIFIED_GRATING = block("fortified_steel_grating",
        TransparentBlock::new, fortified().noOcclusion()
            .isSuffocating((s, l, p) -> false)
            .isViewBlocking((s, l, p) -> false)
            .isRedstoneConductor((s, l, p) -> false));

    public static final DeferredBlock<SteelCatwalkBlock> FORTIFIED_CATWALK = block("fortified_steel_catwalk",
        SteelCatwalkBlock::new, fortified().noOcclusion());
    public static final DeferredBlock<StairBlock> FORTIFIED_CATWALK_STAIRS = block("fortified_steel_catwalk_stairs",
        p -> new StairBlock(FORTIFIED_CATWALK.get().defaultBlockState(), p), fortified().noOcclusion());

    public static final DeferredBlock<IronBarsBlock> FORTIFIED_BARS = block("fortified_steel_bars",
        IronBarsBlock::new, fortified().noOcclusion());

    public static final DeferredBlock<DoorBlock> FORTIFIED_DOOR = CreateEvenMoreRecipes.BLOCKS.registerBlock(
        "fortified_steel_door", p -> new DoorBlock(FORTIFIED_SET, p),
        fortified().noOcclusion().pushReaction(PushReaction.DESTROY));
    public static final DeferredItem<DoubleHighBlockItem> FORTIFIED_DOOR_ITEM =
        CreateEvenMoreRecipes.ITEMS.registerItem("fortified_steel_door",
            p -> new DoubleHighBlockItem(FORTIFIED_DOOR.get(), p), new Item.Properties());

    public static final DeferredBlock<Block> FORTIFIED_LAMP = block("fortified_steel_lamp",
        Block::new, fortified().noOcclusion().lightLevel(s -> 15));

    static {
        TAB.add(FORTIFIED_DOOR_ITEM);
    }

    private FortifiedDecor() {}

    public static void init() {}

    public static void commonSetup() {
        EncasingRegistry.addVariant(AllBlocks.SHAFT.get(), FORTIFIED_ENCASED_SHAFT.get());
        EncasingRegistry.addVariant(AllBlocks.COGWHEEL.get(), FORTIFIED_ENCASED_COGWHEEL.get());
        EncasingRegistry.addVariant(AllBlocks.LARGE_COGWHEEL.get(), FORTIFIED_ENCASED_LARGE_COGWHEEL.get());
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> items = new ArrayList<>();
        for (DeferredItem<? extends Item> item : TAB)
            items.add(item.toStack());
        return items;
    }
}
