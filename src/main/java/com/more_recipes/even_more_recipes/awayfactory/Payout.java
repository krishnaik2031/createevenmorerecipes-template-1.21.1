package com.more_recipes.even_more_recipes.awayfactory;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/** Turns away time into items: one calculation over the docked storages, inputs out first, then outputs in. */
public final class Payout {

    private static final int SEARCH_STEPS = 24;
    private static final double EPSILON = 1e-6;

    /** What a payout did: items put out, and what ended it early (NONE if the whole time was paid). */
    public record Result(int items, FactoryLedgerBlockEntity.Problem stop) {}

    /**
     * @param ticks away time to pay, already cut to the tier's longest trip and speed
     */
    static Result pay(List<FactoryDockBlockEntity> docks, Measurement measured, RecipeSolver.Plan plan, double ticks) {
        FactoryLedgerBlockEntity.Problem stop = FactoryLedgerBlockEntity.Problem.NONE;
        if (plan.paid().isEmpty() || measured.ticks <= 0)
            return new Result(0, FactoryLedgerBlockEntity.Problem.NO_RECIPE);
        // how often the whole measurement is repeated
        double times = ticks / measured.ticks * measured.steadiness() * plan.speedLimit();

        List<IItemHandler> inputs = new ArrayList<>();
        Map<Item, Long> stock = new HashMap<>();
        Map<IItemHandler, Map<Item, Long>> outputs = new LinkedHashMap<>();
        for (FactoryDockBlockEntity dock : docks) {
            IItemHandler storage = dock.storage();
            if (storage == null)
                return new Result(0, FactoryLedgerBlockEntity.Problem.NO_STORAGE);
            if (dock.isInput()) {
                inputs.add(storage);
                DockStorage.count(storage).forEach((item, count) -> stock.merge(item, count, Long::sum));
            } else {
                Map<Item, Long> made = new HashMap<>(measured.outputs.getOrDefault(dock.getBlockPos(), Map.of()));
                made.keySet().retainAll(plan.paid());
                if (!made.isEmpty())
                    outputs.put(storage, made);
            }
        }
        for (Map.Entry<Item, Double> cost : plan.costs().entrySet()) {
            double enough = stock.getOrDefault(cost.getKey(), 0L) / cost.getValue();
            if (enough < times) {
                times = enough;
                stop = FactoryLedgerBlockEntity.Problem.OUT_OF_INPUT;
            }
        }
        if (!fits(outputs, times)) {
            double low = 0;
            double high = times;
            for (int i = 0; i < SEARCH_STEPS; i++) {
                double middle = (low + high) / 2;
                if (fits(outputs, middle))
                    low = middle;
                else
                    high = middle;
            }
            times = low;
            stop = FactoryLedgerBlockEntity.Problem.OUTPUT_FULL;
        }

        int items = 0;
        for (Map<Item, Long> made : outputs.values())
            for (long count : made.values())
                items += (int) whole(count, times);
        if (items == 0)
            return new Result(0, stop);
        for (Map.Entry<Item, Double> cost : plan.costs().entrySet()) {
            long need = (long) Math.ceil(cost.getValue() * times - EPSILON);
            for (IItemHandler storage : inputs)
                need -= extract(storage, cost.getKey(), need);
            if (need > 0) // a storage that shows items it does not give: nothing is paid for them
                return new Result(0, FactoryLedgerBlockEntity.Problem.OUT_OF_INPUT);
        }
        for (Map.Entry<IItemHandler, Map<Item, Long>> entry : outputs.entrySet())
            for (Map.Entry<Item, Long> made : entry.getValue().entrySet()) {
                long left = whole(made.getValue(), times);
                while (left > 0) {
                    ItemStack stack = new ItemStack(made.getKey());
                    stack.setCount((int) Math.min(left, stack.getMaxStackSize()));
                    left -= stack.getCount();
                    ItemHandlerHelper.insertItemStacked(entry.getKey(), stack, false);
                }
            }
        return new Result(items, stop);
    }

    private static long whole(long count, double times) {
        return (long) Math.floor(count * times + EPSILON);
    }

    private static long extract(IItemHandler storage, Item item, long wanted) {
        long got = 0;
        for (int slot = 0; slot < storage.getSlots() && got < wanted; slot++)
            while (got < wanted) {
                ItemStack there = storage.getStackInSlot(slot);
                if (!there.is(item) || !there.isComponentsPatchEmpty())
                    break;
                int taken = storage.extractItem(slot, (int) Math.min(wanted - got, there.getCount()), false).getCount();
                if (taken == 0)
                    break;
                got += taken;
            }
        return got;
    }

    /** Whether every output storage has room for {@code times} measurements, all its items together. */
    private static boolean fits(Map<IItemHandler, Map<Item, Long>> outputs, double times) {
        for (Map.Entry<IItemHandler, Map<Item, Long>> entry : outputs.entrySet()) {
            IItemHandler storage = entry.getKey();
            Map<Item, Long> left = new HashMap<>();
            entry.getValue().forEach((item, count) -> {
                long amount = whole(count, times);
                if (amount > 0)
                    left.put(item, amount);
            });
            // stacks already there first, then the empty slots
            for (int slot = 0; slot < storage.getSlots() && !left.isEmpty(); slot++) {
                ItemStack there = storage.getStackInSlot(slot);
                if (!there.isEmpty() && there.isComponentsPatchEmpty() && left.containsKey(there.getItem()))
                    take(left, there.getItem(), room(storage, slot, there) - there.getCount());
            }
            for (int slot = 0; slot < storage.getSlots() && !left.isEmpty(); slot++) {
                if (!storage.getStackInSlot(slot).isEmpty())
                    continue;
                for (Item item : left.keySet()) {
                    ItemStack stack = new ItemStack(item);
                    if (storage.isItemValid(slot, stack)) {
                        take(left, item, room(storage, slot, stack));
                        break;
                    }
                }
            }
            if (!left.isEmpty())
                return false;
        }
        return true;
    }

    private static int room(IItemHandler storage, int slot, ItemStack stack) {
        return Math.min(storage.getSlotLimit(slot), stack.getMaxStackSize());
    }

    private static void take(Map<Item, Long> left, Item item, int room) {
        long rest = left.get(item) - Math.max(0, room);
        if (rest > 0)
            left.put(item, rest);
        else
            left.remove(item);
    }

    private Payout() {}
}
