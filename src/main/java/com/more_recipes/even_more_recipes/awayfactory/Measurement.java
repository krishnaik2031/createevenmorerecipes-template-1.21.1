package com.more_recipes.even_more_recipes.awayfactory;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import java.util.TreeMap;
import org.jetbrains.annotations.Nullable;

/**
 * What a Ledger saw its factory do: items taken out of the input storages and put into the output storages over a few equal windows,
 * and the machines that stood there. Saved with the Ledger. The recipes are looked at again on every payout ({@link RecipeSolver}), so
 * a datapack reload never pays by old recipes.
 */
public class Measurement {

    /** Windows of one measurement; the slowest one sets the speed. */
    public static final int WINDOWS = 4;

    public final Map<Item, Long> inputs = new HashMap<>();
    public final Map<BlockPos, Map<Item, Long>> outputs = new HashMap<>();
    /** Items put out per finished window. */
    public final List<Long> windows = new ArrayList<>();
    public Map<String, Integer> machines = new TreeMap<>();
    public long ticks;
    private long windowItems;

    public void took(Item item, long count) {
        inputs.merge(item, count, Long::sum);
    }

    public void made(BlockPos dock, Item item, long count) {
        outputs.computeIfAbsent(dock.immutable(), p -> new HashMap<>()).merge(item, count, Long::sum);
        windowItems += count;
    }

    public void closeWindow(long length) {
        windows.add(windowItems);
        windowItems = 0;
        ticks += length;
    }

    /** Items made in total, over all output docks. */
    public Map<Item, Long> outputTotals() {
        Map<Item, Long> totals = new HashMap<>();
        for (Map<Item, Long> dock : outputs.values())
            dock.forEach((item, count) -> totals.merge(item, count, Long::sum));
        return totals;
    }

    /** The slowest window's speed as a part of the average one's: 1 for a steady factory, 0 for one that stood still. */
    public double steadiness() {
        long total = windows.stream().mapToLong(Long::longValue).sum();
        if (total == 0)
            return 0;
        long slowest = windows.stream().mapToLong(Long::longValue).min().orElse(0);
        return slowest * (double) windows.size() / total;
    }

    public CompoundTag save() {
        CompoundTag tag = new CompoundTag();
        tag.put("In", saveItems(inputs));
        ListTag docks = new ListTag();
        outputs.forEach((pos, items) -> {
            CompoundTag row = saveItems(items);
            row.putLong("DockPos", pos.asLong());
            docks.add(row);
        });
        tag.put("Out", docks);
        tag.putLongArray("Windows", windows);
        CompoundTag seen = new CompoundTag();
        machines.forEach(seen::putInt);
        tag.put("Machines", seen);
        tag.putLong("Ticks", ticks);
        return tag;
    }

    public static Measurement load(CompoundTag tag) {
        Measurement m = new Measurement();
        loadItems(tag.getCompound("In"), m.inputs);
        for (Tag each : tag.getList("Out", Tag.TAG_COMPOUND)) {
            Map<Item, Long> items = new HashMap<>();
            loadItems((CompoundTag) each, items);
            m.outputs.put(BlockPos.of(((CompoundTag) each).getLong("DockPos")), items);
        }
        for (long window : tag.getLongArray("Windows"))
            m.windows.add(window);
        CompoundTag seen = tag.getCompound("Machines");
        for (String key : seen.getAllKeys())
            m.machines.put(key, seen.getInt(key));
        m.ticks = tag.getLong("Ticks");
        return m;
    }

    private static CompoundTag saveItems(Map<Item, Long> items) {
        CompoundTag tag = new CompoundTag();
        items.forEach((item, count) -> tag.putLong(BuiltInRegistries.ITEM.getKey(item).toString(), count));
        return tag;
    }

    private static void loadItems(CompoundTag tag, Map<Item, Long> items) {
        for (String key : tag.getAllKeys()) {
            ResourceLocation id = ResourceLocation.tryParse(key);
            if (id != null && BuiltInRegistries.ITEM.containsKey(id))
                items.put(BuiltInRegistries.ITEM.get(id), tag.getLong(key));
        }
    }

    static int[] boxToArray(BoundingBox box) {
        return new int[] {box.minX(), box.minY(), box.minZ(), box.maxX(), box.maxY(), box.maxZ()};
    }

    @Nullable
    static BoundingBox boxFromArray(int[] a) {
        return a.length == 6 ? new BoundingBox(a[0], a[1], a[2], a[3], a[4], a[5]) : null;
    }
}
