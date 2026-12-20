package com.more_recipes.even_more_recipes.trolley;

import java.util.List;
import java.util.function.Predicate;

import com.more_recipes.even_more_recipes.millworks.pneumatic.PneumaticNetwork;
import com.more_recipes.even_more_recipes.millworks.pneumatic.PneumaticNodeBlockEntity;
import com.more_recipes.even_more_recipes.millworks.pneumatic.PneumaticPackets;
import com.more_recipes.even_more_recipes.millworks.pneumatic.TubeItem;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A rail part: carries trolleys only. The parts that end a route (Trolley Depot, Loading Station) also launch trolleys
 * with {@link #launchTrolley}; a part that a trolley was sent to is {@link #reserve reserved} until it arrives, so two
 * trolleys are never sent to the same free station.
 */
public class RailPartBlockEntity extends PneumaticNodeBlockEntity {

    /** Game time until which a trolley is on its way here (0 = none). */
    private long reservedUntil;

    public RailPartBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    @Override
    public void addBehaviours(List<BlockEntityBehaviour> behaviours) {}

    @Override
    protected boolean carries(ItemStack stack) {
        return stack.getItem() instanceof TrolleyItem;
    }

    @Override
    protected float speedCap() {
        return Trolleys.FRONTIER_SPEED;
    }

    /** Marks a trolley as on its way here for {@code ticks} ticks. */
    void reserve(long untilGameTime) {
        reservedUntil = Math.max(reservedUntil, untilGameTime);
    }

    void clearReservation() {
        reservedUntil = 0;
    }

    boolean isReserved() {
        return level != null && level.getGameTime() < reservedUntil;
    }

    /**
     * Plans a route for {@code trolley} from this part and launches it if the line has room, there is a destination
     * {@code accept} agrees with and the line gives a speed (a Drive Wheel, or gravity on a downhill route). Returns
     * whether it was launched; the caller then forgets the stack.
     */
    protected boolean launchTrolley(ItemStack trolley, Predicate<BlockPos> accept) {
        if (!(level instanceof ServerLevel server))
            return false;
        PneumaticNetwork network = network();
        if (!network.hasRoom())
            return false;
        PneumaticNetwork.Plan plan = network.plan(level, this, trolley);
        if (plan == null || !accept.test(plan.destination()))
            return false;
        float speed = Trolleys.launchSpeed(level, network, plan);
        if (speed <= 0)
            return false;
        if (level.getBlockEntity(plan.destination()) instanceof RailPartBlockEntity target)
            target.reserve(level.getGameTime() + (long) Math.ceil(plan.route().length / speed) + 60);
        TubeItem flight = new TubeItem(level.getRandom().nextLong(), trolley.copy(), plan.route(), worldPosition, speed, 0f);
        launch(flight);
        network.addFlight(1);
        PneumaticPackets.sendStart(server, flight);
        return true;
    }

    /** The trolley that reached this part has been taken in: it is no longer in flight. */
    protected void landed() {
        clearReservation();
        PneumaticNetwork network = networkIfValid();
        if (network != null)
            network.addFlight(-1);
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        if (!clientPacket && reservedUntil > 0)
            tag.putLong("ReservedUntil", reservedUntil);
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        if (!clientPacket)
            reservedUntil = tag.getLong("ReservedUntil");
    }
}
