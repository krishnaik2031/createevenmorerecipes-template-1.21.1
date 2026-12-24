package com.more_recipes.even_more_recipes.awayfactory;

import net.minecraft.world.level.material.Fluid;
import java.util.HashMap;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.more_recipes.even_more_recipes.compat.sable.SableCompat;
import com.simibubi.create.api.equipment.goggles.IHaveGoggleInformation;
import com.simibubi.create.foundation.blockEntity.SmartBlockEntity;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.neoforged.neoforge.items.IItemHandler;
import org.jetbrains.annotations.Nullable;

/**
 * Runs one factory's measurement and its payout. The rules that keep it honest (guide {@code away-factory}): recipes decide what is
 * paid ({@link RecipeSolver}), measuring only how fast; the machines must be the same on return; inputs are real and leave first;
 * the time comes from {@link AwayClock} and each dock keeps up to when it was paid.
 */
public class FactoryLedgerBlockEntity extends SmartBlockEntity implements IHaveGoggleInformation {

    /** Ticks of one measuring window. */
    public static final int WINDOW = 1800;
    /** Ticks between two looks at the docked storages while measuring. */
    public static final int SAMPLE = 5;
    /** Ticks every chunk of the factory must tick before it is paid, so chunks and shafts are up again. */
    public static final int SETTLE = 100;
    /** Ticks after which machines that still differ count as changed. */
    public static final int GIVE_UP = 600;
    /** Shorter trips add up until they are worth a payout. */
    public static final int MIN_AWAY = 600;
    private static final int CHECK = 20;
    private static final int LINES = 6;

    /** Why the Ledger does not measure or pay; NONE when all is well. */
    public enum Problem {
        NONE, NO_FUEL, NO_OWNER, MOVING, NO_AREA, NO_DOCKS, DOCK_LOST, NO_STORAGE, OUTSIDE, SHARED, OVERLAP, NO_MACHINES, NOT_LOADED,
        MACHINES_CHANGED, NO_INPUT, NO_OUTPUT, IRREGULAR, NO_RECIPE, OUT_OF_INPUT, OUTPUT_FULL;

        MutableComponent text() {
            return AwayFactory.text("problem." + name().toLowerCase(Locale.ROOT));
        }
    }

    private UUID id = UUID.randomUUID();
    private @Nullable UUID owner;
    private String ownerName = "";
    private @Nullable BoundingBox area;
    private final List<BlockPos> docks = new ArrayList<>();
    private @Nullable Measurement measured;
    private Problem problem = Problem.NONE;
    private long paidUpTo;
    private int lastItems;
    private int lastTicks;

    // while measuring; not saved: a measurement the chunk unloads in the middle of starts over
    private @Nullable Measurement running;
    private int windowTicks;
    int windowLength = WINDOW;
    private int settled;

    // the client's copy for the goggles
    private int progress = -1;
    private List<Component> lines = List.of();

    public FactoryLedgerBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    @Override
    public void addBehaviours(List<BlockEntityBehaviour> behaviours) {}

    public LedgerTier tier() {
        return getBlockState().getBlock() instanceof FactoryLedgerBlock block ? block.tier : LedgerTier.BRASS;
    }

    public UUID id() {
        return id;
    }

    public @Nullable BoundingBox area() {
        return area;
    }

    public List<BlockPos> docks() {
        return docks;
    }

    public Problem problem() {
        return problem;
    }

    public boolean isMeasuring() {
        return running != null;
    }

    public @Nullable Measurement measurement() {
        return measured;
    }

    void setOwner(Player player) {
        owner = player.getUUID();
        ownerName = player.getGameProfile().getName();
        notifyUpdate();
    }

    // ---- setting up ----

    /** Sets the factory's area, or says why it cannot be: null = done. */
    @Nullable
    Component setArea(BoundingBox box) {
        int edge = Math.max(box.getXSpan(), Math.max(box.getYSpan(), box.getZSpan()));
        if (edge > tier().maxEdge())
            return AwayFactory.text("tool.too_big", tier().maxEdge());
        if (!box.isInside(worldPosition))
            return AwayFactory.text("tool.ledger_outside");
        area = box;
        reset();
        return null;
    }

    /** Links or unlinks a dock and returns what to tell the player. */
    Component toggleDock(FactoryDockBlockEntity dock) {
        if (docks.contains(dock.getBlockPos()) && id.equals(dock.ledgerId())) {
            dock.unlink();
            return AwayFactory.text("tool.dock_removed");
        }
        if (dock.ledgerId() != null && !worldPosition.equals(dock.ledgerPos()) && ledgerStands(dock.ledgerPos(), dock.ledgerId()))
            return AwayFactory.text("tool.dock_taken");
        if (docks.size() >= tier().maxDocks())
            return AwayFactory.text("tool.docks_full", tier().maxDocks());
        if (!dock.hasStorage())
            return Problem.NO_STORAGE.text();
        if (DockStorage.otherDock(level, DockStorage.blocks(level, dock.storagePos()), dock.getBlockPos()) != null)
            return Problem.SHARED.text();
        docks.remove(dock.getBlockPos());
        docks.add(dock.getBlockPos().immutable());
        dock.link(this, clock().away(id));
        reset();
        return AwayFactory.text("tool.dock_added", docks.size(), tier().maxDocks());
    }

    /** False only if the Ledger is surely gone; one in an unloaded chunk still counts. */
    private boolean ledgerStands(BlockPos pos, UUID ledger) {
        return !level.isLoaded(pos) || level.getBlockEntity(pos) instanceof FactoryLedgerBlockEntity other && other.id.equals(ledger);
    }

    void dockGone(BlockPos pos) {
        if (docks.remove(pos))
            reset();
    }

    /** Every change of the setup throws the measurement away. */
    private void reset() {
        running = null;
        measured = null;
        problem = Problem.NONE;
        if (level instanceof ServerLevel)
            clock().forget(id);
        id = UUID.randomUUID(); // the old count is gone, so the old stamps must not match a new one
        paidUpTo = 0;
        for (BlockPos pos : docks)
            if (level != null && level.isLoaded(pos) && level.getBlockEntity(pos) instanceof FactoryDockBlockEntity dock)
                dock.link(this, 0);
        notifyUpdate();
    }

    /** The Ledger was broken: its docks are free again. */
    void dismantle() {
        if (!(level instanceof ServerLevel))
            return;
        clock().forget(id);
        for (BlockPos pos : List.copyOf(docks))
            if (level.isLoaded(pos) && level.getBlockEntity(pos) instanceof FactoryDockBlockEntity dock && id.equals(dock.ledgerId()))
                dock.clearLink();
        docks.clear();
    }

    private AwayClock clock() {
        return AwayClock.get(((ServerLevel) level).getServer());
    }

    /** Everything that must hold before measuring and again before paying. */
    private Problem checkSetup(ServerLevel server) {
        if (owner == null)
            return Problem.NO_OWNER;
        if (SableCompat.onSubLevel(server, worldPosition))
            return Problem.MOVING;
        if (area == null)
            return Problem.NO_AREA;
        if (!AwayClock.chunksTicking(server, area, false))
            return Problem.NOT_LOADED;
        boolean in = false;
        boolean out = false;
        boolean harvest = false;
        for (BlockPos pos : docks) {
            if (!area.isInside(pos))
                return Problem.OUTSIDE;
            if (!(server.getBlockEntity(pos) instanceof FactoryDockBlockEntity dock) || !id.equals(dock.ledgerId()))
                return Problem.DOCK_LOST;
            if (!dock.hasStorage())
                return Problem.NO_STORAGE;
            Set<BlockPos> storage = DockStorage.blocks(server, dock.storagePos());
            for (BlockPos block : storage)
                if (!area.isInside(block))
                    return Problem.OUTSIDE;
            if (DockStorage.otherDock(server, storage, pos) != null)
                return Problem.SHARED;
            in |= dock.isInput();
            out |= !dock.isInput() && dock.kind() != FactoryDockBlock.Kind.HARVEST;
            harvest |= dock.kind() == FactoryDockBlock.Kind.HARVEST;
        }
        if (!harvest && (!in || !out))
            return Problem.NO_DOCKS;
        Map.Entry<UUID, AwayClock.Factory> other = clock().overlapping(id, server.dimension(), area);
        if (other != null && !ledgerStands(other.getValue().ledger, other.getKey())) {
            clock().forget(other.getKey()); // removed without a trace (a command, a deleted chunk)
            other = clock().overlapping(id, server.dimension(), area);
        }
        if (other != null)
            return Problem.OVERLAP;
        return Problem.NONE;
    }

    private List<FactoryDockBlockEntity> loadedDocks() {
        List<FactoryDockBlockEntity> found = new ArrayList<>();
        for (BlockPos pos : docks)
            if (level.getBlockEntity(pos) instanceof FactoryDockBlockEntity dock && id.equals(dock.ledgerId()))
                found.add(dock);
        return found;
    }

    // ---- measuring ----

    /** Starts a new measurement and returns what to tell the player. */
    Component startMeasuring() {
        ServerLevel server = (ServerLevel) level;
        Problem found = checkSetup(server);
        Map<String, Integer> machines = Map.of();
        if (found == Problem.NONE) {
            machines = FactoryMachines.scan(server, area).signature();
            if (machines.isEmpty())
                found = Problem.NO_MACHINES;
        }
        if (found != Problem.NONE) {
            problem = found;
            notifyUpdate();
            return found.text().withStyle(ChatFormatting.RED);
        }
        problem = Problem.NONE;
        measured = null;
        running = new Measurement();
        running.machines = machines;
        windowTicks = 0;
        // registered from here on, so that no other Ledger measures the same machines meanwhile
        clock().register(id, server.dimension(), worldPosition, owner, area);
        loadedDocks().forEach(FactoryDockBlockEntity::startCount);
        notifyUpdate();
        return AwayFactory.text("measuring_started", Measurement.WINDOWS * windowLength / 1200).withStyle(ChatFormatting.GREEN);
    }

    @Override
    public void tick() {
        super.tick();
        if (!(level instanceof ServerLevel server) || area == null)
            return;
        if (running != null)
            measure(server);
        else if (measured != null && server.getGameTime() % CHECK == 0)
            checkPayout(server);
    }

    private void measure(ServerLevel server) {
        windowTicks++;
        if (windowTicks % SAMPLE != 0)
            return;
        if (!AwayClock.chunksTicking(server, area, false)) {
            stopMeasuring(Problem.NOT_LOADED);
            return;
        }
        for (FactoryDockBlockEntity dock : loadedDocks()) {
            if (!dock.sample(running)) {
                stopMeasuring(Problem.NO_STORAGE);
                return;
            }
        }
        if (windowTicks % 100 == 0)
            sendData();
        if (windowTicks < windowLength)
            return;
        running.closeWindow(windowTicks);
        windowTicks = 0;
        FactoryMachines.Scan scan = FactoryMachines.scan(server, area);
        Problem found = checkSetup(server);
        if (found == Problem.NONE && !scan.signature().equals(running.machines))
            found = Problem.MACHINES_CHANGED;
        if (found == Problem.NONE && running.windows.size() < Measurement.WINDOWS)
            return;
        if (found == Problem.NONE)
            found = judge(server, scan, running);
        if (found != Problem.NONE) {
            stopMeasuring(found);
            return;
        }
        measured = running;
        running = null;
        stamp(clock().away(id));
        notifyUpdate();
    }

    private Problem judge(ServerLevel server, FactoryMachines.Scan scan, Measurement m) {
        if (m.outputs.isEmpty() && m.harvest.isEmpty())
            return Problem.NO_OUTPUT;
        if (m.outputs.isEmpty())
            return m.steadiness() == 0 ? Problem.IRREGULAR : Problem.NONE;
        if (m.inputs.isEmpty() && m.harvest.isEmpty())
            return Problem.NO_INPUT;
        if (m.steadiness() == 0)
            return Problem.IRREGULAR;
        RecipeSolver.Plan plan = RecipeSolver.solve(server, scan, m);
        if (plan.noFuel())
            return Problem.NO_FUEL;
        return plan.paid().isEmpty() && m.harvest.isEmpty() ? Problem.NO_RECIPE : Problem.NONE;
    }

    private void stopMeasuring(Problem why) {
        running = null;
        problem = why;
        notifyUpdate();
    }

    // ---- paying ----

    private void stamp(long count) {
        paidUpTo = count;
        loadedDocks().forEach(dock -> dock.setPaidUpTo(count));
        setChanged();
    }

    /** Away ticks not paid yet, by the newest stamp of the Ledger and its docks: after a crash the missing side never pays again. */
    private long due() {
        long newest = paidUpTo;
        for (FactoryDockBlockEntity dock : loadedDocks())
            newest = Math.max(newest, dock.paidUpTo());
        return clock().away(id) - newest;
    }

    private void checkPayout(ServerLevel server) {
        if (!AwayClock.chunksTicking(server, area, false)) {
            settled = 0;
            return;
        }
        settled += CHECK;
        if (settled < SETTLE)
            return;
        long away = due();
        if (away < MIN_AWAY)
            return;
        Problem found = checkSetup(server);
        FactoryMachines.Scan scan = FactoryMachines.scan(server, area);
        if (found == Problem.NONE && !scan.signature().equals(measured.machines)) {
            if (settled < GIVE_UP)
                return; // the shafts may still be coming up
            found = Problem.MACHINES_CHANGED;
        }
        if (found != Problem.NONE) {
            measured = null;
            problem = found;
            stamp(clock().away(id));
            notifyUpdate();
            return;
        }
        int ticks = (int) Math.min(away, tier().maxTicks());
        // stamped before anything moves: an error in between costs the player this trip, never pays it twice
        stamp(clock().away(id));
        Payout.Result result = Payout.pay(loadedDocks(), measured, RecipeSolver.solve(server, scan, measured), ticks * tier().speed(),
            ticks, clock());
        problem = result.stop();
        lastItems = result.items();
        lastTicks = ticks;
        notifyUpdate();
    }

    // ---- saving, goggles ----

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        tag.putLong("Own", worldPosition.asLong());
        tag.putUUID("Id", id);
        if (owner != null)
            tag.putUUID("Owner", owner);
        tag.putString("OwnerName", ownerName);
        if (area != null)
            tag.putIntArray("Area", Measurement.boxToArray(area));
        tag.putLongArray("Docks", docks.stream().map(BlockPos::asLong).toList());
        tag.putInt("Problem", problem.ordinal());
        tag.putInt("LastItems", lastItems);
        tag.putInt("LastTicks", lastTicks);
        if (clientPacket) {
            tag.putInt("Progress", running == null ? -1
                : 100 * (running.windows.size() * windowLength + windowTicks) / (Measurement.WINDOWS * windowLength));
            if (measured != null)
                tag.put("Rates", measured.save());
            return;
        }
        tag.putLong("Paid", paidUpTo);
        if (measured != null)
            tag.put("Measured", measured.save());
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        docks.clear();
        measured = null;
        if (!tag.hasUUID("Id") || tag.getLong("Own") != worldPosition.asLong()) {
            // moved, copied or from a schematic: nothing carries over
            id = UUID.randomUUID();
            owner = null;
            ownerName = "";
            area = null;
            paidUpTo = 0;
            return;
        }
        id = tag.getUUID("Id");
        owner = tag.hasUUID("Owner") ? tag.getUUID("Owner") : null;
        ownerName = tag.getString("OwnerName");
        area = Measurement.boxFromArray(tag.getIntArray("Area"));
        for (long dock : tag.getLongArray("Docks"))
            docks.add(BlockPos.of(dock));
        problem = Problem.values()[Math.floorMod(tag.getInt("Problem"), Problem.values().length)];
        lastItems = tag.getInt("LastItems");
        lastTicks = tag.getInt("LastTicks");
        if (clientPacket) {
            progress = tag.getInt("Progress");
            lines = tag.contains("Rates") ? rateLines(Measurement.load(tag.getCompound("Rates"))) : List.of();
            return;
        }
        paidUpTo = tag.getLong("Paid");
        if (tag.contains("Measured"))
            measured = Measurement.load(tag.getCompound("Measured"));
    }

    private static List<Component> rateLines(Measurement m) {
        List<Component> found = new ArrayList<>();
        double perHour = m.ticks == 0 ? 0 : m.steadiness() * 72000 / m.ticks;
        found.add(AwayFactory.text("goggles.takes").withStyle(ChatFormatting.GRAY));
        addRates(found, m.inputs, perHour);
        found.add(AwayFactory.text("goggles.makes").withStyle(ChatFormatting.GRAY));
        addRates(found, m.outputTotals(), perHour);
        Map<Object, Long> harvested = new HashMap<>();
        m.harvest.values().forEach(dock -> dock.forEach((item, count) -> harvested.merge(item, count, Long::sum)));
        if (!harvested.isEmpty()) {
            found.add(AwayFactory.text("goggles.harvest", Payout.HARVEST_PER_HOUR).withStyle(ChatFormatting.GRAY));
            addRates(found, harvested, perHour);
        }
        return found;
    }

    private static void addRates(List<Component> found, Map<Object, Long> items, double perHour) {
        items.entrySet().stream().sorted(Map.Entry.<Object, Long>comparingByValue().reversed()).limit(LINES)
            .forEach(e -> found.add(Component.literal(" ").append((e.getKey() instanceof Item item
                ? AwayFactory.text("goggles.rate", (long) (e.getValue() * perHour), item.getDescription())
                : AwayFactory.text("goggles.fluid_rate", (long) (e.getValue() * perHour),
                    ((Fluid) e.getKey()).getFluidType().getDescription())).withStyle(ChatFormatting.AQUA))));
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        List<Component> all = new ArrayList<>();
        all.add(getBlockState().getBlock().getName().withStyle(ChatFormatting.WHITE));
        if (!ownerName.isEmpty())
            all.add(AwayFactory.text("goggles.owner", ownerName).withStyle(ChatFormatting.GRAY));
        all.add(AwayFactory.text("goggles.docks", docks.size(), tier().maxDocks()).withStyle(ChatFormatting.GRAY));
        if (progress >= 0)
            all.add(AwayFactory.text("goggles.measuring", progress).withStyle(ChatFormatting.GOLD));
        else if (!lines.isEmpty())
            all.add(AwayFactory.text("goggles.ready", (int) Math.round(tier().speed() * 100), tier().maxTicks() / 72000)
                .withStyle(ChatFormatting.GREEN));
        else if (problem == Problem.NONE)
            all.add(AwayFactory.text(area == null ? "goggles.no_area" : "goggles.not_measured").withStyle(ChatFormatting.YELLOW));
        if (problem != Problem.NONE)
            all.add(problem.text().withStyle(ChatFormatting.RED));
        all.addAll(lines);
        if (lastTicks > 0)
            all.add(AwayFactory.text("goggles.last", lastItems, lastTicks / 1200).withStyle(ChatFormatting.GRAY));
        all.forEach(line -> tooltip.add(Component.literal("    ").append(line)));
        return true;
    }
}
