package com.more_recipes.even_more_recipes.supply.contracts;

import com.more_recipes.even_more_recipes.supply.tracking.Tracking;
import com.simibubi.create.api.equipment.goggles.IHaveGoggleInformation;
import com.simibubi.create.content.logistics.box.PackageItem;
import com.simibubi.create.foundation.blockEntity.SmartBlockEntity;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.common.crafting.SizedIngredient;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemStackHandler;

import java.util.ArrayList;
import java.util.List;

/**
 * One clipboard; what arrives (items, whole packages, fluid) is booked against its contract in the ledger and consumed.
 * A filled contract leaves vouchers here and reputation on its taker. No ticker: everything happens on arrival.
 */
public class DeliveryDockBlockEntity extends SmartBlockEntity implements IHaveGoggleInformation {

    private ItemStack clipboard = ItemStack.EMPTY;
    private int vouchers;

    private final IItemHandler items = new Items();
    private final IFluidHandler fluids = new Fluids();

    public DeliveryDockBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, Contracts.DOCK_BE.get(), (be, side) -> be.items);
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, Contracts.DOCK_BE.get(), (be, side) -> be.fluids);
    }

    @Override
    public void addBehaviours(List<BlockEntityBehaviour> behaviours) {}

    public ContractRef ref() {
        return clipboard.isEmpty() ? null : ContractClipboardItem.ref(clipboard);
    }

    public int signal() {
        ContractRef ref = ref();
        return vouchers > 0 ? 15 : ref == null ? 0 : ref.percent() * 14 / 100;
    }

    public void insertClipboard(Player player, ItemStack stack) {
        ContractRef ref = ContractClipboardItem.ref(stack);
        ContractRef live = ref == null ? null
            : ContractLedger.get(level.getServer()).find(ref.owner(), ref.instance());
        if (!clipboard.isEmpty() || live == null) {
            player.displayClientMessage(Component.translatable("createevenmorerecipes.contract."
                + (clipboard.isEmpty() ? "closed" : "dock_busy")), true);
            return;
        }
        clipboard = ContractClipboardItem.of(live);
        stack.shrink(1);
        changed();
    }

    public ItemStack takeClipboard() {
        ItemStack taken = clipboard;
        clipboard = ItemStack.EMPTY;
        if (!taken.isEmpty())
            changed();
        return taken;
    }

    public ItemStack takeVouchers(int max) {
        int count = Math.min(Math.min(max, vouchers), 64);
        if (count <= 0)
            return ItemStack.EMPTY;
        vouchers -= count;
        changed();
        return new ItemStack(Contracts.VOUCHER.get(), count);
    }

    /** The clipboard's contract as the ledger has it now; null without one or when it was closed elsewhere. */
    private ContractRef live() {
        ContractRef ref = ref();
        if (ref == null || level == null || level.isClientSide)
            return null;
        return ContractLedger.get(level.getServer()).find(ref.owner(), ref.instance());
    }

    /** Books as much of the stack as line {@code i} onwards still wants into {@code have}; returns how much. */
    private static int book(ContractDefs.Contract contract, ContractRef ref, int[] have, ItemStack stack, int amount) {
        int left = amount;
        for (int i = 0; i < contract.items().size() && i < have.length && left > 0; i++) {
            SizedIngredient need = contract.items().get(i);
            if (!need.ingredient().test(stack))
                continue;
            int taken = Math.max(0, Math.min(left, ref.lines().get(i).need() - have[i]));
            have[i] += taken;
            left -= taken;
        }
        return amount - left;
    }

    private static int[] have(ContractRef ref) {
        return ref.lines().stream().mapToInt(ContractRef.Line::have).toArray();
    }

    /** Stores the new progress and pays out a filled contract. */
    private void commit(ContractRef ref, int[] have) {
        List<ContractRef.Line> lines = new ArrayList<>();
        boolean done = true;
        for (int i = 0; i < have.length; i++) {
            ContractRef.Line line = ref.lines().get(i);
            lines.add(new ContractRef.Line(line.icon(), line.need(), have[i]));
            done &= have[i] >= line.need();
        }
        ContractRef updated = ref.withLines(lines);
        ContractLedger ledger = ContractLedger.get(level.getServer());
        if (!done) {
            ledger.update(updated);
            clipboard = ContractClipboardItem.of(updated);
            changed();
            return;
        }
        boolean levelUp = ledger.complete(updated);
        vouchers += updated.vouchers();
        clipboard = updated.terms().standing() ? ContractClipboardItem.of(updated.restarted()) : ItemStack.EMPTY;
        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(updated.owner());
        if (owner != null) {
            owner.sendSystemMessage(Component.translatable("createevenmorerecipes.contract.done", updated.title(),
                updated.vouchers(), updated.reputation()).withStyle(ChatFormatting.GOLD));
            if (levelUp)
                owner.sendSystemMessage(Component.translatable("createevenmorerecipes.contract.level_up",
                    Component.translatable("createevenmorerecipes.contract.level."
                        + ledger.account(updated.owner()).level())).withStyle(ChatFormatting.AQUA));
        }
        changed();
    }

    private void changed() {
        notifyUpdate();
        if (level != null)
            level.updateNeighbourForOutputSignal(worldPosition, getBlockState().getBlock());
    }

    private final class Items implements IItemHandler {
        @Override
        public int getSlots() {
            return 2;
        }

        @Override
        public ItemStack getStackInSlot(int slot) {
            return slot == 1 && vouchers > 0 ? new ItemStack(Contracts.VOUCHER.get(), Math.min(64, vouchers))
                : ItemStack.EMPTY;
        }

        @Override
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            ContractRef ref = slot == 0 && !stack.isEmpty() ? live() : null;
            ContractDefs.Contract contract = ref == null ? null : ContractDefs.contracts().get(ref.contract());
            if (contract == null || ref.lines().size() < contract.items().size() + contract.fluids().size())
                return stack;
            int[] have = have(ref);
            if (contract.courier() > 0 && stack.is(Contracts.CRATE.get())) {
                if (!SealedCrateItem.delivers(stack, ref, level, worldPosition) || have[have.length - 1] > 0)
                    return stack;
                if (!simulate) {
                    have[have.length - 1] = 1;
                    commit(ref, have);
                }
                return stack.copyWithCount(stack.getCount() - 1);
            }
            if (PackageItem.isPackage(stack)) {
                // A package is taken only when every item in it is wanted.
                ItemStackHandler contents = PackageItem.getContents(stack);
                for (int i = 0; i < contents.getSlots(); i++) {
                    ItemStack inside = contents.getStackInSlot(i);
                    if (!inside.isEmpty()
                        && book(contract, ref, have, inside, inside.getCount()) < inside.getCount())
                        return stack;
                }
                if (!simulate) {
                    Tracking.delivered(level, worldPosition, stack);
                    commit(ref, have);
                }
                return stack.copyWithCount(stack.getCount() - 1);
            }
            int taken = book(contract, ref, have, stack, stack.getCount());
            if (taken == 0)
                return stack;
            if (!simulate)
                commit(ref, have);
            return stack.copyWithCount(stack.getCount() - taken);
        }

        @Override
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            if (slot != 1)
                return ItemStack.EMPTY;
            if (simulate) {
                int count = Math.min(Math.min(amount, vouchers), 64);
                return count <= 0 ? ItemStack.EMPTY : new ItemStack(Contracts.VOUCHER.get(), count);
            }
            return takeVouchers(amount);
        }

        @Override
        public int getSlotLimit(int slot) {
            return 64;
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            return slot == 0;
        }
    }

    private final class Fluids implements IFluidHandler {
        @Override
        public int getTanks() {
            return 1;
        }

        @Override
        public FluidStack getFluidInTank(int tank) {
            return FluidStack.EMPTY;
        }

        @Override
        public int getTankCapacity(int tank) {
            return 64000;
        }

        @Override
        public boolean isFluidValid(int tank, FluidStack stack) {
            return true;
        }

        @Override
        public int fill(FluidStack resource, FluidAction action) {
            ContractRef ref = resource.isEmpty() ? null : live();
            ContractDefs.Contract contract = ref == null ? null : ContractDefs.contracts().get(ref.contract());
            if (contract == null || ref.lines().size() < contract.items().size() + contract.fluids().size())
                return 0;
            int[] have = have(ref);
            int left = resource.getAmount();
            for (int i = 0; i < contract.fluids().size() && left > 0; i++) {
                SizedFluidIngredient need = contract.fluids().get(i);
                int line = contract.items().size() + i;
                if (!need.ingredient().test(resource))
                    continue;
                int taken = Math.max(0, Math.min(left, ref.lines().get(line).need() - have[line]));
                have[line] += taken;
                left -= taken;
            }
            int accepted = resource.getAmount() - left;
            if (accepted > 0 && action.execute())
                commit(ref, have);
            return accepted;
        }

        @Override
        public FluidStack drain(FluidStack resource, FluidAction action) {
            return FluidStack.EMPTY;
        }

        @Override
        public FluidStack drain(int maxDrain, FluidAction action) {
            return FluidStack.EMPTY;
        }
    }

    private List<Component> lines() {
        List<Component> lines = new ArrayList<>();
        ContractRef ref = ref();
        if (ref == null)
            lines.add(Component.translatable("createevenmorerecipes.contract.dock_empty"));
        else {
            lines.add(ref.title().copy().withStyle(ChatFormatting.GOLD));
            ref.lines().forEach(line -> lines.add(line.text()));
            if (ref.terms().courier() > 0)
                lines.add(Component.translatable("createevenmorerecipes.contract.courier_from", ref.terms().courier()));
        }
        if (vouchers > 0)
            lines.add(Component.translatable("createevenmorerecipes.contract.waiting_vouchers", vouchers));
        return lines;
    }

    public void report(Player player) {
        lines().forEach(player::sendSystemMessage);
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        lines().forEach(line -> tooltip.add(Component.literal("    ").append(line)));
        return true;
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        if (!clipboard.isEmpty())
            tag.put("Clipboard", clipboard.save(registries));
        tag.putInt("Vouchers", vouchers);
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        clipboard = ItemStack.parseOptional(registries, tag.getCompound("Clipboard"));
        vouchers = tag.getInt("Vouchers");
    }
}
