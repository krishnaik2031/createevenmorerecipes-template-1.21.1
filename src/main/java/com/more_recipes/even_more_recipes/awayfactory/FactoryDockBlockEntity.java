package com.more_recipes.even_more_recipes.awayfactory;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.simibubi.create.api.equipment.goggles.IHaveGoggleInformation;
import com.simibubi.create.foundation.blockEntity.SmartBlockEntity;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.items.IItemHandler;
import org.jetbrains.annotations.Nullable;

/**
 * The dock's link to its Ledger and how much of the Ledger's away time its storage was already paid for. Both belong to this very
 * block: a dock that was moved, copied or printed from a schematic starts unlinked.
 */
public class FactoryDockBlockEntity extends SmartBlockEntity implements IHaveGoggleInformation {

    private @Nullable UUID ledgerId;
    private @Nullable BlockPos ledgerPos;
    private long paidUpTo;
    /** The storage's items at the last look while the Ledger measures; null = the next look only starts the count. */
    private @Nullable Map<Item, Long> last;

    public FactoryDockBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    @Override
    public void addBehaviours(List<BlockEntityBehaviour> behaviours) {}

    public boolean isInput() {
        return getBlockState().getBlock() instanceof FactoryDockBlock dock && dock.input;
    }

    public @Nullable UUID ledgerId() {
        return ledgerId;
    }

    public @Nullable BlockPos ledgerPos() {
        return ledgerPos;
    }

    public long paidUpTo() {
        return paidUpTo;
    }

    void setPaidUpTo(long count) {
        paidUpTo = count;
        setChanged();
    }

    void link(FactoryLedgerBlockEntity ledger, long count) {
        ledgerId = ledger.id();
        ledgerPos = ledger.getBlockPos();
        paidUpTo = count;
        last = null;
        notifyUpdate();
    }

    /** Leaves the Ledger; the Ledger then needs to be measured again. */
    void unlink() {
        if (level != null && !level.isClientSide && ledgerPos != null && level.isLoaded(ledgerPos)
            && level.getBlockEntity(ledgerPos) instanceof FactoryLedgerBlockEntity ledger && ledger.id().equals(ledgerId))
            ledger.dockGone(worldPosition);
        clearLink();
    }

    void clearLink() {
        ledgerId = null;
        ledgerPos = null;
        last = null;
        if (level != null && !isRemoved())
            notifyUpdate();
    }

    public BlockPos storagePos() {
        return worldPosition.relative(getBlockState().getValue(FactoryDockBlock.FACING));
    }

    public @Nullable IItemHandler storage() {
        return level == null ? null
            : DockStorage.handler(level, storagePos(), getBlockState().getValue(FactoryDockBlock.FACING).getOpposite());
    }

    void startCount() {
        last = null;
    }

    /** Compares the storage with the last look: an Input Dock tells what left it, an Output Dock what came in. */
    void sample(IItemHandler storage, Measurement into) {
        Map<Item, Long> now = DockStorage.count(storage);
        if (last != null) {
            Map<Item, Long> from = isInput() ? now : last;
            Map<Item, Long> to = isInput() ? last : now;
            to.forEach((item, count) -> {
                long moved = count - from.getOrDefault(item, 0L);
                if (moved <= 0)
                    return;
                if (isInput())
                    into.took(item, moved);
                else
                    into.made(worldPosition, item, moved);
            });
        }
        last = now;
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        if (ledgerId == null || ledgerPos == null)
            return;
        tag.putUUID("LedgerId", ledgerId);
        tag.putLong("LedgerPos", ledgerPos.asLong());
        tag.putLong("Paid", paidUpTo);
        tag.putLong("Own", worldPosition.asLong());
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        boolean own = tag.hasUUID("LedgerId") && tag.getLong("Own") == worldPosition.asLong();
        ledgerId = own ? tag.getUUID("LedgerId") : null;
        ledgerPos = own ? BlockPos.of(tag.getLong("LedgerPos")) : null;
        paidUpTo = own ? tag.getLong("Paid") : 0;
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        tooltip.add(Component.literal("    ").append(getBlockState().getBlock().getName().withStyle(ChatFormatting.WHITE)));
        tooltip.add(Component.literal("    ").append(ledgerPos == null
            ? AwayFactory.text("dock.unlinked").withStyle(ChatFormatting.GRAY)
            : AwayFactory.text("dock.linked", ledgerPos.toShortString()).withStyle(ChatFormatting.GREEN)));
        if (storage() == null && !level.getBlockState(storagePos()).is(DockStorage.DOCKABLE))
            tooltip.add(Component.literal("    ").append(AwayFactory.text("problem.no_storage").withStyle(ChatFormatting.RED)));
        return true;
    }
}
