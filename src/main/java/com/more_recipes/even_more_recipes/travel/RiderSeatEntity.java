package com.more_recipes.even_more_recipes.travel;

import java.util.UUID;

import com.more_recipes.even_more_recipes.compat.sable.SableCompat;
import com.more_recipes.even_more_recipes.millworks.pneumatic.TubeItem;
import com.more_recipes.even_more_recipes.trolley.RailPartBlock;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.entity.IEntityWithComplexSpawn;

/**
 * A seat hanging under the rail on a route fixed at the start. Server and client both advance it by the same speed, so
 * no movement packets are needed ({@link #lerpTo} ignores the server's). Empty seats (called ones) deliver themselves to a
 * Boarding Station; a ridden seat lets its rider off at the end and returns the item.
 */
public class RiderSeatEntity extends Entity implements IEntityWithComplexSpawn {

    /** How far below the centre of the rail the seat entity sits. */
    public static final double DROP = 1.75;

    private TubeItem path;
    private ItemStack seat = ItemStack.EMPTY;
    private UUID rider;
    private boolean borrowed;
    private int checked = -1;

    public RiderSeatEntity(EntityType<? extends RiderSeatEntity> type, Level level) {
        super(type, level);
        noPhysics = true;
    }

    /** Creates a seat at the start of {@code route} from {@code origin} and sits {@code player} (may be null) on it. */
    static void spawn(Level level, BlockPos origin, byte[] route, float speed, ItemStack seat, Player player, boolean borrowed) {
        RiderSeatEntity entity = Travel.SEAT_ENTITY.get().create(level);
        entity.path = new TubeItem(0, ItemStack.EMPTY, route, origin, speed, 0);
        entity.seat = seat;
        entity.borrowed = borrowed;
        entity.rider = player == null ? null : player.getUUID();
        entity.follow();
        level.addFreshEntity(entity);
        if (player != null)
            player.startRiding(entity, true);
    }

    public ItemStack seat() {
        return seat;
    }

    private Vec3 at(float distance) {
        Vec3 local = path.position(distance).add(0, -DROP, 0);
        return SableCompat.toGlobal(level(), path.origin, local);
    }

    private void follow() {
        Vec3 pos = at(path.d);
        setPos(pos.x, pos.y, pos.z);
        if (path.length() > 0) {
            Direction dir = Direction.from3DDataValue(path.route[Math.min(path.length() - 1, (int) path.d)]);
            if (dir.getAxis().isHorizontal())
                setYRot(dir.toYRot());
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (path == null) {
            if (!level().isClientSide)
                discard();
            return;
        }
        path.d = Math.min(path.length(), path.d + path.speed);
        follow();
        if (level().isClientSide)
            return;
        for (Entity passenger : getPassengers())
            passenger.resetFallDistance();
        if (rider != null && getPassengers().isEmpty() && tickCount > 10) {
            end(false);
            return;
        }
        int node = path.holderIndex();
        if (node != checked) {
            checked = node;
            BlockPos pos = path.nodePos(node);
            if (level().isLoaded(pos) && !(level().getBlockState(pos).getBlock() instanceof RailPartBlock<?>)) {
                end(false);
                return;
            }
        }
        if (path.d >= path.length())
            end(true);
    }

    /** Lets the rider off and puts the seat away. {@code arrived}: at the end of the route. */
    private void end(boolean arrived) {
        BlockPos stop = path.nodePos(arrived ? path.length() : path.holderIndex());
        Player player = rider == null ? null : level().getPlayerByUUID(rider);
        if (player != null && player.getVehicle() == this) {
            player.stopRiding();
            if (arrived) {
                Vec3 spot = SableCompat.toGlobal(level(), stop, dismountSpot(stop));
                player.teleportTo(spot.x, spot.y, spot.z);
            }
            player.resetFallDistance();
        }
        BlockPos home = arrived ? stop : path.origin;
        ItemStack stack = seat;
        seat = ItemStack.EMPTY;
        if ((borrowed || rider == null) && level().getBlockEntity(home) instanceof BoardingStationBlockEntity station)
            stack = station.add(stack);
        if (!stack.isEmpty()) {
            if (player != null && player.isAlive())
                player.getInventory().placeItemBackInInventory(stack);
            else
                spawnAtLocation(stack);
        }
        discard();
    }

    /** Somewhere to stand near the end of a ride: two free blocks with a floor, up to 4 blocks below the rail. */
    private Vec3 dismountSpot(BlockPos rail) {
        for (int dy = -1; dy >= -5; dy--)
            for (Direction dir : new Direction[] { Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST }) {
                BlockPos pos = rail.above(dy);
                if (dir != Direction.UP)
                    pos = pos.relative(dir);
                if (free(pos) && free(pos.above()) && !free(pos.below()))
                    return Vec3.atBottomCenterOf(pos);
            }
        return Vec3.atCenterOf(rail).add(0, -DROP, 0);
    }

    private boolean free(BlockPos pos) {
        BlockState state = level().getBlockState(pos);
        return state.getCollisionShape(level(), pos).isEmpty() && state.getFluidState().isEmpty();
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity passenger) {
        return position();
    }

    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int steps) {}

    @Override
    public boolean hurt(DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {}

    @Override
    public void writeSpawnData(RegistryFriendlyByteBuf buffer) {
        CompoundTag tag = new CompoundTag();
        addAdditionalSaveData(tag);
        buffer.writeNbt(tag);
    }

    @Override
    public void readSpawnData(RegistryFriendlyByteBuf buffer) {
        CompoundTag tag = buffer.readNbt();
        if (tag != null)
            readAdditionalSaveData(tag);
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (path == null)
            return;
        tag.put("Seat", seat.saveOptional(registryAccess()));
        tag.putByteArray("Route", path.route);
        tag.putLong("Origin", path.origin.asLong());
        tag.putFloat("Speed", path.speed);
        tag.putFloat("D", path.d);
        tag.putBoolean("Borrowed", borrowed);
        if (rider != null)
            tag.putUUID("Rider", rider);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        if (!tag.contains("Route"))
            return;
        byte[] route = tag.getByteArray("Route");
        for (byte b : route)
            if (b < 0 || b > 5)
                return;
        path = new TubeItem(0, ItemStack.EMPTY, route, BlockPos.of(tag.getLong("Origin")), tag.getFloat("Speed"), tag.getFloat("D"));
        seat = ItemStack.parseOptional(registryAccess(), tag.getCompound("Seat"));
        borrowed = tag.getBoolean("Borrowed");
        rider = tag.hasUUID("Rider") ? tag.getUUID("Rider") : null;
    }
}
