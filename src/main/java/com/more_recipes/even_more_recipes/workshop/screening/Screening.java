package com.more_recipes.even_more_recipes.workshop.screening;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.Machine;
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

/** Sifting Industry chat 5: the Deck Sifter and the Mesh Changer (the other screening machines come from the tables). */
public final class Screening {

    public static final Machine<DeckSifterBlock, DeckSifterBlockEntity> DECK_SIFTER = WorkshopMachines.register("deck_sifter",
        props -> new DeckSifterBlock(props, false),
        (type, pos, state) -> new DeckSifterBlockEntity(type, pos, state, false),
        WorkshopMachines.properties(MapColor.COLOR_ORANGE));

    public static final DeferredBlock<MeshChangerBlock> CHANGER = CreateEvenMoreRecipes.BLOCKS.registerBlock("mesh_changer",
        MeshChangerBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2f).sound(SoundType.WOOD)
            .noOcclusion());
    public static final DeferredItem<BlockItem> CHANGER_ITEM = CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(CHANGER);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MeshChangerBlockEntity>> CHANGER_BE =
        CreateEvenMoreRecipes.BLOCK_ENTITY_TYPES.register("mesh_changer",
            () -> BlockEntityType.Builder.of(MeshChangerBlockEntity::new, CHANGER.get()).build(null));

    static {
        WorkshopMachines.armPoint("deck_sifter", DECK_SIFTER.block());
    }

    private Screening() {}

    public static void init() {}

    public static void commonSetup() {
        WorkshopMachines.stress(DECK_SIFTER.block(), 8, false);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        WorkshopMachineBlockEntity.registerCapabilities(event, DECK_SIFTER.type().get());
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, CHANGER_BE.get(), (changer, side) -> changer.inventory);
    }

    public static List<ItemStack> tabItems() {
        return List.of(DECK_SIFTER.stack(), CHANGER_ITEM.toStack());
    }
}
