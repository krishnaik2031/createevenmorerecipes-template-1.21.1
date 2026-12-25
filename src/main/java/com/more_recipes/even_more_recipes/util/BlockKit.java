package com.more_recipes.even_more_recipes.util;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BiFunction;
import java.util.function.Function;
import java.util.function.Supplier;

import org.jetbrains.annotations.Nullable;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.BlockEntityFactory;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines.Machine;

import com.simibubi.create.api.behaviour.display.DisplaySource;

import net.minecraft.core.Direction;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.ICapabilityProvider;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import com.more_recipes.even_more_recipes.util.device.Device;
import com.more_recipes.even_more_recipes.util.device.DeviceDisplay;

/**
 * Registers a block with a block entity, and everything that is usually wired by hand in four other places, in one chain:
 * <pre>{@code
 * public static final BlockKit<TurnstileBlock, TurnstileBlockEntity> TURNSTILE =
 *     BlockKit.block("turnstile", TurnstileBlock::new, WorkshopMachines.properties(MapColor.METAL))
 *         .entity(TurnstileBlockEntity::new)
 *         .stress(4)                                 // SU per RPM (kinetic blocks)
 *         .items(TurnstileBlockEntity::itemHandler)  // hoppers, funnels, chutes; or (be, side) -> ...
 *         .fluids(TurnstileBlockEntity::fluidHandler)
 *         .display(SOURCE)                          // a Display Link reads it: DisplayKit.source(...)
 *         .device()                                 // a util/device block entity: instead of items, fluids and display
 *         .tab();                                    // the mod's items in Create's creative tab, and so JEI
 * }</pre>
 * Block, item and block entity type share the id. Every step after {@code entity} is optional; add no line for them to a
 * {@code commonSetup}, {@code registerCapabilities} or {@code tabItems()} (a second tab entry is a duplicate). The holder
 * needs an {@code init()} called from the mod constructor. The block's {@code getBlockEntityType()} returns
 * {@code TURNSTILE.type()}. A processing machine with a recipe type is a {@code MachineKit.machine} line instead.
 */
public final class BlockKit<B extends Block, BE extends BlockEntity> {

    private static final List<BlockKit<?, ?>> ALL = new CopyOnWriteArrayList<>();

    private final Machine<B, BE> parts;
    private double stress;
    private boolean inTab;
    @Nullable
    private ICapabilityProvider<? super BE, Direction, IItemHandler> items;
    @Nullable
    private ICapabilityProvider<? super BE, Direction, IFluidHandler> fluids;

    private BlockKit(Machine<B, BE> parts) {
        this.parts = parts;
    }

    /** First half of the chain: nothing is registered until {@link Start#entity}. */
    public static <B extends Block> Start<B> block(String id, Function<BlockBehaviour.Properties, B> block,
                                                   BlockBehaviour.Properties properties) {
        return new Start<>(id, block, properties);
    }

    public record Start<B extends Block>(String id, Function<BlockBehaviour.Properties, B> block,
                                         BlockBehaviour.Properties properties) {

        /** Registers the block, its item and its block entity type. The constructor takes (type, pos, state). */
        public <BE extends BlockEntity> BlockKit<B, BE> entity(BlockEntityFactory<BE> blockEntity) {
            BlockKit<B, BE> kit = new BlockKit<>(WorkshopMachines.register(id, block, blockEntity, properties));
            ALL.add(kit);
            return kit;
        }
    }

    /** Stress impact in SU per RPM. */
    public BlockKit<B, BE> stress(double impactPerRpm) {
        stress = impactPerRpm;
        return this;
    }

    /** Item access from every side. */
    public BlockKit<B, BE> items(Function<? super BE, ? extends IItemHandler> handler) {
        return items((be, side) -> handler.apply(be));
    }

    /** Item access per side; the side is null for an access without one, and a null answer means none. */
    public BlockKit<B, BE> items(BiFunction<? super BE, Direction, ? extends IItemHandler> handler) {
        items = handler::apply;
        return this;
    }

    /** Fluid access from every side. */
    public BlockKit<B, BE> fluids(Function<? super BE, ? extends IFluidHandler> handler) {
        return fluids((be, side) -> handler.apply(be));
    }

    /** Fluid access per side; the side is null for an access without one, and a null answer means none. */
    public BlockKit<B, BE> fluids(BiFunction<? super BE, Direction, ? extends IFluidHandler> handler) {
        fluids = handler::apply;
        return this;
    }

    /** Lists the item in the creative tab. */
    /**
     * For a {@code util/device} block entity: item and fluid capabilities from its parts, and the "Device" Display Link source.
     */
    public BlockKit<B, BE> device() {
        items((be, side) -> ((Device) be).parts().items());
        fluids((be, side) -> ((Device) be).parts().fluids());
        return display(DeviceDisplay.SOURCE);
    }

    public BlockKit<B, BE> tab() {
        inTab = true;
        return this;
    }

    /** What a Display Link on the block can show: a source made with {@link DisplayKit#source}. */
    public BlockKit<B, BE> display(Supplier<? extends DisplaySource> source) {
        DisplayKit.attach(source, parts.block());
        return this;
    }

    public DeferredBlock<B> block() {
        return parts.block();
    }

    public DeferredItem<BlockItem> item() {
        return parts.item();
    }

    /** The block entity type (after registration). */
    public BlockEntityType<BE> type() {
        return parts.type().get();
    }

    public ItemStack stack() {
        return parts.stack();
    }

    /** Inside {@code enqueueWork}: stress of every kit block. */
    public static void commonSetup() {
        for (BlockKit<?, ?> kit : ALL)
            if (kit.stress > 0)
                WorkshopMachines.stress(kit.block(), kit.stress, false);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        ALL.forEach(kit -> kit.capabilities(event));
    }

    private void capabilities(RegisterCapabilitiesEvent event) {
        if (items != null)
            event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, type(), items);
        if (fluids != null)
            event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, type(), fluids);
    }

    public static List<ItemStack> tabItems() {
        List<ItemStack> stacks = new ArrayList<>();
        for (BlockKit<?, ?> kit : ALL)
            if (kit.inTab)
                stacks.add(kit.stack());
        return stacks;
    }
}
