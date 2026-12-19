package com.more_recipes.even_more_recipes.frontier.calloy;

import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCKS;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES;
import static com.more_recipes.even_more_recipes.CreateEvenMoreRecipes.ITEMS;

import java.util.List;

import com.simibubi.create.AllBlocks;
import com.simibubi.create.content.decoration.encasing.CasingBlock;
import com.simibubi.create.content.decoration.encasing.EncasingRegistry;
import com.simibubi.create.content.kinetics.base.KineticBlockEntity;
import com.simibubi.create.content.kinetics.simpleRelays.SimpleKineticBlockEntity;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Frontier FR22: Calloy Casing and its encased Shaft, Cogwheel and Large Cogwheel.
 */
public final class CalloyCasing {

    public static final DeferredBlock<CasingBlock> CALLOY_CASING = BLOCKS.registerBlock(
        "calloy_casing", CasingBlock::new,
        BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).mapColor(MapColor.COLOR_GRAY));
    public static final DeferredItem<BlockItem> CALLOY_CASING_ITEM = ITEMS.registerSimpleBlockItem(CALLOY_CASING);

    private static BlockBehaviour.Properties encased() {
        return BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).mapColor(MapColor.COLOR_GRAY).noOcclusion();
    }

    public static final DeferredBlock<CalloyEncasedShaftBlock> CALLOY_ENCASED_SHAFT = BLOCKS.registerBlock(
        "calloy_encased_shaft", CalloyEncasedShaftBlock::new, encased());
    public static final DeferredItem<BlockItem> CALLOY_ENCASED_SHAFT_ITEM =
        ITEMS.registerSimpleBlockItem(CALLOY_ENCASED_SHAFT);

    public static final DeferredBlock<CalloyEncasedCogwheelBlock> CALLOY_ENCASED_COGWHEEL = BLOCKS.registerBlock(
        "calloy_encased_cogwheel", p -> new CalloyEncasedCogwheelBlock(p, false), encased());
    public static final DeferredItem<BlockItem> CALLOY_ENCASED_COGWHEEL_ITEM =
        ITEMS.registerSimpleBlockItem(CALLOY_ENCASED_COGWHEEL);

    public static final DeferredBlock<CalloyEncasedCogwheelBlock> CALLOY_ENCASED_LARGE_COGWHEEL = BLOCKS.registerBlock(
        "calloy_encased_large_cogwheel", p -> new CalloyEncasedCogwheelBlock(p, true), encased());
    public static final DeferredItem<BlockItem> CALLOY_ENCASED_LARGE_COGWHEEL_ITEM =
        ITEMS.registerSimpleBlockItem(CALLOY_ENCASED_LARGE_COGWHEEL);

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<KineticBlockEntity>> CALLOY_ENCASED_SHAFT_BE =
        BLOCK_ENTITY_TYPES.register("calloy_encased_shaft",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new KineticBlockEntity(CalloyCasing.CALLOY_ENCASED_SHAFT_BE.get(), pos, state),
                CALLOY_ENCASED_SHAFT.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> CALLOY_ENCASED_COGWHEEL_BE =
        BLOCK_ENTITY_TYPES.register("calloy_encased_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(CalloyCasing.CALLOY_ENCASED_COGWHEEL_BE.get(), pos, state),
                CALLOY_ENCASED_COGWHEEL.get()).build(null));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SimpleKineticBlockEntity>> CALLOY_ENCASED_LARGE_COGWHEEL_BE =
        BLOCK_ENTITY_TYPES.register("calloy_encased_large_cogwheel",
            () -> BlockEntityType.Builder.of(
                (pos, state) -> new SimpleKineticBlockEntity(CalloyCasing.CALLOY_ENCASED_LARGE_COGWHEEL_BE.get(), pos, state),
                CALLOY_ENCASED_LARGE_COGWHEEL.get()).build(null));

    private CalloyCasing() {}

    public static void init() {}

    public static void commonSetup() {
        EncasingRegistry.addVariant(AllBlocks.SHAFT.get(), CALLOY_ENCASED_SHAFT.get());
        EncasingRegistry.addVariant(AllBlocks.COGWHEEL.get(), CALLOY_ENCASED_COGWHEEL.get());
        EncasingRegistry.addVariant(AllBlocks.LARGE_COGWHEEL.get(), CALLOY_ENCASED_LARGE_COGWHEEL.get());
    }

    public static void tabItems(List<ItemStack> items) {
        items.add(new ItemStack(CALLOY_CASING_ITEM.get()));
        items.add(new ItemStack(CALLOY_ENCASED_SHAFT_ITEM.get()));
        items.add(new ItemStack(CALLOY_ENCASED_COGWHEEL_ITEM.get()));
        items.add(new ItemStack(CALLOY_ENCASED_LARGE_COGWHEEL_ITEM.get()));
    }
}
