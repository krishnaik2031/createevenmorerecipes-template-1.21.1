package com.more_recipes.even_more_recipes.fluids.drilling;

import java.util.List;

import com.more_recipes.even_more_recipes.fluids.ExpansionFluids;
import com.more_recipes.even_more_recipes.fluids.crude.MudPumpBlockEntity;
import com.more_recipes.even_more_recipes.fluids.crude.OilDeposit;
import com.more_recipes.even_more_recipes.fluids.crude.OilDeposits;
import com.more_recipes.even_more_recipes.fluids.crude.WellheadBlockEntity;
import com.simibubi.create.content.kinetics.base.KineticBlockEntity;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemStackHandler;

/**
 * Drills the Wellhead below: every {@value #INTERVAL} ticks it advances |RPM| / 64 metres per second (from
 * {@value #MIN_RPM} RPM). Each metre wears the bit by 1 and turns {@value #MUD_PER_METRE} mB of Drilling Mud into Spent
 * Mud; each Drill Pipe lasts {@value #METRES_PER_PIPE} m. It stops at the chunk's target depth (deep reservoir, else the
 * shallow deposit) or at the bit's reach. The depth is stored in the chunk ({@link DeepReservoirs}).
 */
public class RotaryTableBlockEntity extends KineticBlockEntity {

    public static final String KEY = "createevenmorerecipes.fluids.rotary_table.";
    public static final int INTERVAL = 10;
    public static final float MIN_RPM = 32f;
    public static final double STRESS = 32;
    public static final int MUD_CAPACITY = 4000;
    public static final int MUD_PER_METRE = 25;
    public static final int METRES_PER_PIPE = 5;
    public static final int MAST_HEIGHT = 3;

    private static final int BIT = 0;
    private static final int PIPE = 1;

    public enum Status { IDLE, DRILLING, SLOW, NO_DERRICK, NO_OIL, DONE, NO_BIT, TOO_SHORT, NO_PIPE, NO_MUD, SPENT_FULL }

    private final ItemStackHandler items = new ItemStackHandler(2) {
        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            return slot == BIT ? stack.getItem() instanceof DrillBitItem : stack.is(DrillingWorks.DRILL_PIPE.get());
        }

        @Override
        public int getSlotLimit(int slot) {
            return slot == BIT ? 1 : 64;
        }

        @Override
        protected void onContentsChanged(int slot) {
            setChanged();
        }
    };
    /** Automation may only put items in. */
    private final IItemHandler insertOnly = new IItemHandler() {
        @Override
        public int getSlots() {
            return items.getSlots();
        }

        @Override
        public ItemStack getStackInSlot(int slot) {
            return items.getStackInSlot(slot);
        }

        @Override
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            return items.insertItem(slot, stack, simulate);
        }

        @Override
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            return ItemStack.EMPTY;
        }

        @Override
        public int getSlotLimit(int slot) {
            return items.getSlotLimit(slot);
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            return items.isItemValid(slot, stack);
        }
    };
    private final FluidTank mud = new FluidTank(MUD_CAPACITY, stack -> stack.getFluid() == ExpansionFluids.DRILLING_MUD.source().get()) {
        @Override
        protected void onContentsChanged() {
            setChanged();
        }
    };
    private final FluidTank spent = new FluidTank(MUD_CAPACITY) {
        @Override
        protected void onContentsChanged() {
            setChanged();
        }
    };
    private final IFluidHandler fluids = new Fluids();

    private double progress;
    /** Metres the pipe string can still go down before the next Drill Pipe. */
    private int pipeLeft;
    private Status status = Status.IDLE;
    private int repDrilled;
    private int repTarget;

    public RotaryTableBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    public IFluidHandler fluidHandler() {
        return fluids;
    }

    public IItemHandler itemHandler() {
        return insertOnly;
    }

    public FluidTank mudTank() {
        return mud;
    }

    public FluidTank spentTank() {
        return spent;
    }

    public Status status() {
        return status;
    }

    public void insert(ItemStack held) {
        int slot = held.getItem() instanceof DrillBitItem ? BIT : PIPE;
        ItemStack rest = items.insertItem(slot, held.copy(), false);
        held.setCount(rest.getCount());
        sendData();
    }

    public void takeOut(Player player) {
        for (int slot = 0; slot < items.getSlots(); slot++) {
            ItemStack stack = items.getStackInSlot(slot);
            if (stack.isEmpty())
                continue;
            items.setStackInSlot(slot, ItemStack.EMPTY);
            player.getInventory().placeItemBackInInventory(stack);
        }
        sendData();
    }

    private boolean hasDerrick() {
        for (int up = 1; up <= MAST_HEIGHT; up++) {
            if (!level.getBlockState(worldPosition.above(up)).is(DrillingWorks.DERRICK_MAST.get()))
                return false;
        }
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (!(level instanceof ServerLevel server) || (server.getGameTime() + worldPosition.asLong()) % INTERVAL != 0)
            return;
        Status before = status;
        int drilledBefore = repDrilled;
        status = drill(server);
        if (status != before || drilledBefore != repDrilled) {
            setChanged();
            sendData();
        }
    }

    private Status drill(ServerLevel server) {
        if (!(server.getBlockEntity(worldPosition.below()) instanceof WellheadBlockEntity well) || !well.canPump())
            return Status.IDLE;
        ChunkPos pos = well.depositChunk();
        LevelChunk chunk = server.getChunk(pos.x, pos.z);
        DeepReservoir deep = DeepReservoirs.get(server, chunk);
        OilDeposit shallow = OilDeposits.get(server, chunk);
        repDrilled = deep.drilled();
        repTarget = deep.exists() ? deep.depth() : shallow.exists() ? DeepReservoirs.shallowDepth(server.getSeed(), pos) : 0;
        if (repTarget == 0)
            return Status.NO_OIL;
        if (deep.drilled() >= repTarget)
            return Status.DONE;
        float rpm = Math.abs(getSpeed());
        if (rpm < MIN_RPM)
            return rpm == 0 ? Status.IDLE : Status.SLOW;
        if (!hasDerrick())
            return Status.NO_DERRICK;

        progress += rpm / 64.0 * INTERVAL / 20.0;
        int drilled = deep.drilled();
        Status result = Status.DRILLING;
        while (progress >= 1 && drilled < repTarget) {
            result = metre(well, drilled);
            if (result != Status.DRILLING) {
                progress = 0;
                break;
            }
            progress -= 1;
            drilled++;
        }
        if (drilled != deep.drilled()) {
            DeepReservoirs.set(chunk, deep.withDrilled(drilled));
            repDrilled = drilled;
        }
        if (result == Status.DRILLING) {
            // Report a missing bit, pipe or mud straight away, not only once a whole metre is due.
            return drilled >= repTarget ? Status.DONE : ready(well, drilled);
        }
        return result;
    }

    /** DRILLING if the next metre below {@code drilled} has its bit, pipe, mud and room. */
    private Status ready(WellheadBlockEntity well, int drilled) {
        ItemStack bit = items.getStackInSlot(BIT);
        if (!(bit.getItem() instanceof DrillBitItem item))
            return Status.NO_BIT;
        if (drilled >= item.reach())
            return Status.TOO_SHORT;
        if (pipeLeft <= 0 && items.getStackInSlot(PIPE).isEmpty())
            return Status.NO_PIPE;
        MudPumpBlockEntity pump = well.runningMudPump();
        if (pump == null && mud.getFluidAmount() < MUD_PER_METRE)
            return Status.NO_MUD;
        if (spent.getSpace() < MUD_PER_METRE)
            return Status.SPENT_FULL;
        return Status.DRILLING;
    }

    private Status metre(WellheadBlockEntity well, int drilled) {
        Status check = ready(well, drilled);
        if (check != Status.DRILLING)
            return check;
        // Mud: a running Mud Pump beside the Wellhead first, then our own tank.
        MudPumpBlockEntity pump = well.runningMudPump();
        int got = pump != null ? pump.takeMud(MUD_PER_METRE) : 0;
        if (got < MUD_PER_METRE)
            got += mud.drain(MUD_PER_METRE - got, IFluidHandler.FluidAction.EXECUTE).getAmount();
        if (got < MUD_PER_METRE)
            return Status.NO_MUD;
        spent.fill(new FluidStack(DrillingWorks.SPENT_MUD.source().get(), MUD_PER_METRE), IFluidHandler.FluidAction.EXECUTE);
        if (pipeLeft <= 0) {
            items.extractItem(PIPE, 1, false);
            pipeLeft = METRES_PER_PIPE;
        }
        pipeLeft--;
        ItemStack bit = items.getStackInSlot(BIT).copy();
        bit.setDamageValue(bit.getDamageValue() + 1);
        items.setStackInSlot(BIT, bit.getDamageValue() >= bit.getMaxDamage() ? ItemStack.EMPTY : bit);
        return Status.DRILLING;
    }

    @Override
    public void destroy() {
        super.destroy();
        for (int slot = 0; slot < items.getSlots(); slot++)
            Block.popResource(level, worldPosition, items.getStackInSlot(slot));
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        tooltip.add(Component.literal("    ").append(getBlockState().getBlock().getName()));
        boolean good = status == Status.DRILLING || status == Status.DONE;
        line(tooltip, Component.translatable(KEY + "status." + status.name().toLowerCase(java.util.Locale.ROOT)),
            good ? ChatFormatting.GREEN : ChatFormatting.RED);
        if (repTarget > 0)
            line(tooltip, Component.translatable(KEY + "depth", repDrilled, repTarget), ChatFormatting.AQUA);
        ItemStack bit = items.getStackInSlot(BIT);
        if (!bit.isEmpty())
            line(tooltip, Component.translatable(KEY + "bit", bit.getHoverName(), bit.getMaxDamage() - bit.getDamageValue()),
                ChatFormatting.GRAY);
        line(tooltip, Component.translatable(KEY + "pipes", items.getStackInSlot(PIPE).getCount()), ChatFormatting.GRAY);
        line(tooltip, Component.translatable(KEY + "mud", mud.getFluidAmount(), spent.getFluidAmount(), MUD_CAPACITY),
            ChatFormatting.GOLD);
        super.addToGoggleTooltip(tooltip, isPlayerSneaking);
        return true;
    }

    private static void line(List<Component> tooltip, net.minecraft.network.chat.MutableComponent text, ChatFormatting colour) {
        tooltip.add(Component.literal("    ").append(text.withStyle(colour)));
    }

    @Override
    public void write(CompoundTag compound, HolderLookup.Provider registries, boolean clientPacket) {
        compound.put("Items", items.serializeNBT(registries));
        compound.put("Mud", mud.writeToNBT(registries, new CompoundTag()));
        compound.put("Spent", spent.writeToNBT(registries, new CompoundTag()));
        compound.putDouble("Progress", progress);
        compound.putInt("PipeLeft", pipeLeft);
        compound.putInt("Status", status.ordinal());
        compound.putInt("Drilled", repDrilled);
        compound.putInt("Target", repTarget);
        super.write(compound, registries, clientPacket);
    }

    @Override
    protected void read(CompoundTag compound, HolderLookup.Provider registries, boolean clientPacket) {
        items.deserializeNBT(registries, compound.getCompound("Items"));
        mud.readFromNBT(registries, compound.getCompound("Mud"));
        spent.readFromNBT(registries, compound.getCompound("Spent"));
        progress = compound.getDouble("Progress");
        pipeLeft = compound.getInt("PipeLeft");
        status = Status.values()[Math.min(compound.getInt("Status"), Status.values().length - 1)];
        repDrilled = compound.getInt("Drilled");
        repTarget = compound.getInt("Target");
        super.read(compound, registries, clientPacket);
    }

    /** Tank 0: Spent Mud, drain only. Tank 1: Drilling Mud, fill only. */
    private final class Fluids implements IFluidHandler {
        @Override
        public int getTanks() {
            return 2;
        }

        @Override
        public FluidStack getFluidInTank(int tank) {
            return tank == 0 ? spent.getFluid() : mud.getFluid();
        }

        @Override
        public int getTankCapacity(int tank) {
            return MUD_CAPACITY;
        }

        @Override
        public boolean isFluidValid(int tank, FluidStack stack) {
            return tank == 1 && mud.isFluidValid(stack);
        }

        @Override
        public int fill(FluidStack resource, FluidAction action) {
            return mud.fill(resource, action);
        }

        @Override
        public FluidStack drain(FluidStack resource, FluidAction action) {
            return spent.drain(resource, action);
        }

        @Override
        public FluidStack drain(int maxDrain, FluidAction action) {
            return spent.drain(maxDrain, action);
        }
    }
}
