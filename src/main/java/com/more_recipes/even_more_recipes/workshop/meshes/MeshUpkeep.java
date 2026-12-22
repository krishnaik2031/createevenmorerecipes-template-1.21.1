package com.more_recipes.even_more_recipes.workshop.meshes;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.Machine;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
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
 * Mesh upkeep (Sifting Industry chat 2): the Mesh Loom (weaving, repair, coatings; recipe type {@code mesh_weaving}),
 * the Mesh Rack (holds spares; an adjacent Sifter refits from it) and the Hand Sieve (pre-Bronze, clicked by hand).
 */
public final class MeshUpkeep {

    public static final WorkshopRecipeType MESH_WEAVING = WorkshopRecipeType.create("mesh_weaving", MeshWorkRecipe::new);

    public static final Machine<MeshLoomBlock, MeshLoomBlockEntity> LOOM = WorkshopMachines.register("mesh_loom",
        MeshLoomBlock::new,
        (type, pos, state) -> new MeshLoomBlockEntity(type, pos, state),
        WorkshopMachines.properties(MapColor.WOOD));

    public static final DeferredBlock<MeshRackBlock> RACK = CreateEvenMoreRecipes.BLOCKS.registerBlock("mesh_rack",
        MeshRackBlock::new, wood());
    public static final DeferredItem<BlockItem> RACK_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(RACK);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MeshRackBlockEntity>> RACK_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("mesh_rack",
            () -> BlockEntityType.Builder.of(MeshRackBlockEntity::new, RACK.get()).build(null));

    public static final DeferredBlock<HandSieveBlock> SIEVE = CreateEvenMoreRecipes.BLOCKS.registerBlock("hand_sieve",
        HandSieveBlock::new, wood());
    public static final DeferredItem<BlockItem> SIEVE_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(SIEVE);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<HandSieveBlockEntity>> SIEVE_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("hand_sieve",
            () -> BlockEntityType.Builder.of(HandSieveBlockEntity::new, SIEVE.get()).build(null));

    /** The meshes a Hand Sieve takes (the pre-Bronze ones). */
    public static final TagKey<Item> HAND_SIEVE_MESHES = TagKey.create(Registries.ITEM,
        ResourceLocation.fromNamespaceAndPath(CreateEvenMoreRecipes.MODID, "hand_sieve_meshes"));

    static {
        WorkshopMachines.armPoint("mesh_loom", LOOM.block());
    }

    private MeshUpkeep() {}

    private static BlockBehaviour.Properties wood() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2f).sound(SoundType.WOOD).noOcclusion();
    }

    /** Called from {@code Workshop.init()}. */
    public static void init() {
        MeshCoatings.init();
    }

    public static void commonSetup() {
        WorkshopMachines.stress(LOOM.block(), MeshLoomBlockEntity.STRESS_IMPACT, false);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        WorkshopMachineBlockEntity.registerCapabilities(event, LOOM.type().get());
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, RACK_BE.get(), (rack, side) -> rack.inventory);
    }

    public static List<ItemStack> tabItems() {
        return List.of(LOOM.stack(), RACK_ITEM.toStack(), SIEVE_ITEM.toStack());
    }
}
