package com.more_recipes.even_more_recipes.logext.link;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

import com.more_recipes.even_more_recipes.logext.LogExtLockBlock;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Link Ledger: meters what the Stock Link sends. It keeps a count per item kind (the {@value #KINDS} biggest are kept, the
 * top {@value #ROWS} shown by a Display Link and the goggles), the total, and a comparator signal of 15 for 2 seconds after
 * every send. A redstone signal turning on clears the ledger. The counts are what the link promised to a request.
 */
public class LinkLedgerBlockEntity extends LinkExtBlockEntity {

    public static final int KINDS = 32;
    public static final int ROWS = 8;
    public static final int ACTIVE_TICKS = 40;
    public static final int SYNC_TICKS = 20;

    /** One row: the item (count 1) and how many were sent. */
    public record Row(ItemStack stack, long count) {}

    private final List<Row> rows = new ArrayList<>();
    private long total;
    private int active;
    private boolean dirty;
    private int syncIn;

    public LinkLedgerBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    public List<Row> topRows() {
        List<Row> sorted = new ArrayList<>(rows);
        sorted.sort(Comparator.comparingLong(Row::count).reversed());
        return sorted.size() > ROWS ? sorted.subList(0, ROWS) : sorted;
    }

    public long total() {
        return total;
    }

    @Override
    public int comparatorSignal() {
        return active > 0 ? 15 : 0;
    }

    @Override
    public void sent(ItemStack stack, int count) {
        total += count;
        boolean found = false;
        for (int i = 0; i < rows.size(); i++) {
            Row row = rows.get(i);
            if (ItemStack.isSameItemSameComponents(row.stack(), stack)) {
                rows.set(i, new Row(row.stack(), row.count() + count));
                found = true;
                break;
            }
        }
        if (!found) {
            if (rows.size() >= KINDS)
                rows.remove(rows.stream().min(Comparator.comparingLong(Row::count)).orElseThrow());
            rows.add(new Row(stack.copyWithCount(1), count));
        }
        if (active == 0)
            notifyComparator();
        active = ACTIVE_TICKS;
        dirty = true;
        setChanged();
    }

    private void notifyComparator() {
        if (level != null)
            level.updateNeighbourForOutputSignal(worldPosition, getBlockState().getBlock());
    }

    @Override
    public void onStateChanged() {
        BlockState state = getBlockState();
        if (state.hasProperty(LogExtLockBlock.POWERED) && state.getValue(LogExtLockBlock.POWERED) && (total > 0 || !rows.isEmpty())) {
            rows.clear();
            total = 0;
            dirty = true;
            setChanged();
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level == null || level.isClientSide)
            return;
        if (active > 0 && --active == 0)
            notifyComparator();
        if (dirty && --syncIn <= 0) {
            syncIn = SYNC_TICKS;
            dirty = false;
            sendData();
        }
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        tag.putLong("Total", total);
        ListTag list = new ListTag();
        for (Row row : rows) {
            CompoundTag entry = new CompoundTag();
            entry.put("Item", row.stack().save(registries));
            entry.putLong("N", row.count());
            list.add(entry);
        }
        tag.put("Rows", list);
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        total = tag.getLong("Total");
        rows.clear();
        ListTag list = tag.getList("Rows", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag entry = list.getCompound(i);
            ItemStack.parse(registries, entry.getCompound("Item")).ifPresent(stack -> rows.add(new Row(stack, entry.getLong("N"))));
        }
    }

    @Override
    public List<MutableComponent> readout() {
        return List.of(Component.translatable(KEY + "linkledger.total", total));
    }

    @Override
    protected void addDetails(List<Component> tooltip) {
        tooltip.add(line(Component.translatable(KEY + "linkledger.total", total), ChatFormatting.GREEN));
        List<Row> top = topRows();
        if (top.isEmpty()) {
            tooltip.add(line(Component.translatable(KEY + "linkledger.empty"), ChatFormatting.DARK_GRAY));
            return;
        }
        for (Row row : top)
            tooltip.add(line(Component.literal(row.count() + " x ").append(row.stack().getHoverName()), ChatFormatting.GRAY));
    }
}
