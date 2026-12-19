package com.more_recipes.even_more_recipes.multiblocks;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.jetbrains.annotations.Nullable;

import com.more_recipes.even_more_recipes.industry.exchanger.HeatDemander;
import com.more_recipes.even_more_recipes.ore_processing.ProcessingOutputs;
import com.more_recipes.even_more_recipes.ore_processing.autoclave.AutoclaveHeat;
import com.simibubi.create.api.equipment.goggles.IHaveGoggleInformation;
import com.simibubi.create.content.processing.burner.BlazeBurnerBlock.HeatLevel;
import com.simibubi.create.content.processing.recipe.HeatCondition;
import com.simibubi.create.foundation.blockEntity.SmartBlockEntity;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import com.simibubi.create.foundation.item.ItemHelper;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeManager;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;
import net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemHandlerHelper;
import net.neoforged.neoforge.items.ItemStackHandler;

/**
 * The single ticking brain of any formed Grand Multiblock.
 * <ul>
 * <li>Validates its exact 3D hollow shell on neighbour change, wrench/projector right-click, or a 20-tick lazy check while unformed.</li>
 * <li>Caches hatch positions and the best {@link HatchTier} multiplier, linking all hatches/ports back to itself.</li>
 * <li>Executes cached {@link GrandMultiblockRecipe}s, scaling batch size, tank capacity, and speed by tier and hatch upgrades.</li>
 * <li>Supports Lubricant maintenance boost (+25% speed when Lubricant is in the Maintenance Hatch), redstone throttle (1-14 slows, 15 pauses), heat below, kinetic port speed, comparator output, goggles, and Display Links.</li>
 * </ul>
 */
public class MultiblockControllerBlockEntity extends SmartBlockEntity
        implements IHaveGoggleInformation, HeatDemander {

    public static final int BASE_INPUT_SLOTS = 9;
    public static final int BASE_OUTPUT_SLOTS = 12;
    public static final int SILO_SLOTS = 54;
    public static final int BASE_TANK = 16000;
    public static final int MAINTENANCE_TANK = 8000;

    private static @Nullable RecipeManager cachedManager;
    private static final Map<String, List<GrandMultiblockRecipe>> RECIPE_CACHE = new ConcurrentHashMap<>();

    public enum State {
        UNFORMED, IDLE, RUNNING, STALLED, NEEDS_HEAT, NEEDS_KINETIC, PAUSED
    }

    private final MultiblockDef def;
    public final ItemStackHandler inputInv;
    public final ItemStackHandler outputInv;
    public final FluidTank fluidInA;
    public final FluidTank fluidInB;
    public final FluidTank fluidOutA;
    public final FluidTank fluidOutB;
    public final FluidTank maintenanceTank;

    private final IFluidHandler fluidInHandler;
    private final IFluidHandler fluidOutHandler;

    private boolean formed;
    private boolean scanRequested = true;
    private int missingCount;
    private int hatchMultiplier = 1;
    private int redstoneThrottle;
    private float progress;
    private int recipeTime;
    private boolean running;
    private boolean stalled;
    private boolean needsHeat;
    private boolean needsKinetic;
    private boolean lubricated;
    private boolean dirty;
    private boolean recheck = true;
    private AutoclaveHeat heat = AutoclaveHeat.NONE;
    private final List<BlockPos> linkedHatches = new ArrayList<>();
    private final List<BlockPos> kineticPorts = new ArrayList<>();
    private @Nullable GrandMultiblockRecipe lastRecipe;

    public MultiblockControllerBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, MultiblockDef def) {
        super(type, pos, state);
        this.def = def;
        setLazyTickRate(20);
        int inSlots = def.storageOnly ? SILO_SLOTS : BASE_INPUT_SLOTS;
        int outSlots = def.storageOnly ? SILO_SLOTS : BASE_OUTPUT_SLOTS;
        inputInv = new ItemStackHandler(inSlots) {
            @Override
            protected void onContentsChanged(int slot) {
                recheck = true;
                dirty = true;
                setChanged();
            }
        };
        outputInv = new ItemStackHandler(outSlots) {
            @Override
            protected void onContentsChanged(int slot) {
                dirty = true;
                setChanged();
            }
        };
        int cap = BASE_TANK * def.tier.tankFactor;
        fluidInA = tank(cap, true);
        fluidInB = tank(cap, true);
        fluidOutA = tank(cap, false);
        fluidOutB = tank(cap, false);
        maintenanceTank = tank(MAINTENANCE_TANK, false);

        fluidInHandler = new CombinedFluidHandler(new FluidTank[]{fluidInA, fluidInB}, true, false);
        fluidOutHandler = new CombinedFluidHandler(new FluidTank[]{fluidOutA, fluidOutB}, false, true);
    }

    private FluidTank tank(int capacity, boolean isInput) {
        return new FluidTank(capacity) {
            @Override
            protected void onContentsChanged() {
                if (isInput)
                    recheck = true;
                dirty = true;
                setChanged();
            }
        };
    }

    @Override
    public void addBehaviours(List<BlockEntityBehaviour> behaviours) {}

    public MultiblockDef def() {
        return def;
    }

    public boolean isFormed() {
        return formed;
    }

    public int missingCount() {
        return missingCount;
    }

    public int hatchMultiplier() {
        return hatchMultiplier;
    }

    public boolean isLubricated() {
        return lubricated;
    }

    public IItemHandler itemInputHandler() {
        return def.storageOnly ? inputInv : inputInv;
    }

    public IItemHandler itemOutputHandler() {
        return def.storageOnly ? inputInv : outputInv;
    }

    public IFluidHandler fluidInputHandler() {
        return fluidInHandler;
    }

    public IFluidHandler fluidOutputHandler() {
        return fluidOutHandler;
    }

    public IFluidHandler maintenanceFluidHandler() {
        return maintenanceTank;
    }

    public void requestScan() {
        scanRequested = true;
    }

    public void onRedstoneChanged(int signal) {
        if (this.redstoneThrottle != signal) {
            this.redstoneThrottle = Math.max(0, Math.min(15, signal));
            dirty = true;
            setChanged();
        }
    }

    public State state() {
        if (!formed)
            return State.UNFORMED;
        if (redstoneThrottle >= 15)
            return State.PAUSED;
        if (stalled)
            return State.STALLED;
        if (needsKinetic)
            return State.NEEDS_KINETIC;
        if (needsHeat)
            return State.NEEDS_HEAT;
        return running ? State.RUNNING : State.IDLE;
    }

    public int progressPercent() {
        if (!running || recipeTime <= 0)
            return 0;
        return Math.min(100, (int) (progress * 100f / recipeTime));
    }

    public int storageFillPercent() {
        int filled = 0;
        int total = inputInv.getSlots() * 64;
        for (int i = 0; i < inputInv.getSlots(); i++) {
            ItemStack s = inputInv.getStackInSlot(i);
            if (!s.isEmpty())
                filled += s.getCount();
        }
        return total == 0 ? 0 : Math.min(100, filled * 100 / total);
    }

    public int comparatorOutput() {
        if (!formed)
            return 0;
        if (stalled)
            return 15;
        if (def.storageOnly)
            return Math.min(15, storageFillPercent() * 15 / 100);
        if (!running)
            return 0;
        return Math.min(14, Math.max(1, progressPercent() * 14 / 100));
    }

    @Override
    public HeatCondition heatDemand() {
        if (!formed || !def.needsHeat)
            return HeatCondition.NONE;
        return lastRecipe != null ? lastRecipe.heat() : HeatCondition.HEATED;
    }

    public void dropContents() {
        if (level == null || level.isClientSide)
            return;
        ItemHelper.dropContents(level, worldPosition, inputInv);
        ItemHelper.dropContents(level, worldPosition, outputInv);
    }

    public void unlinkHatches() {
        if (level == null)
            return;
        for (BlockPos p : linkedHatches) {
            if (level.isLoaded(p)) {
                BlockEntity be = level.getBlockEntity(p);
                if (be instanceof MultiblockHatchBlockEntity h && worldPosition.equals(h.controllerPos()))
                    h.setController(null);
            }
        }
        for (BlockPos p : kineticPorts) {
            if (level.isLoaded(p)) {
                BlockEntity be = level.getBlockEntity(p);
                if (be instanceof KineticPortBlockEntity k && worldPosition.equals(k.controllerPos()))
                    k.setController(null);
            }
        }
        linkedHatches.clear();
        kineticPorts.clear();
    }

    private boolean isValidShellBlock(BlockState state, Block expectedWall) {
        Block b = state.getBlock();
        return b == expectedWall
            || b instanceof MultiblockHatchBlock
            || b instanceof KineticPortBlock
            || b instanceof MultiblockControllerBlock && state == getBlockState();
    }

    public List<BlockPos> missingPositions(int limit) {
        List<BlockPos> out = new ArrayList<>();
        if (level == null)
            return out;
        Direction facing = getBlockState().getValue(MultiblockControllerBlock.FACING);
        Block wall = GrandMultiblocks.WALLS.get(def.wallId).get();
        for (BlockPos p : def.shellPositions(worldPosition, facing)) {
            if (!level.isLoaded(p) || !isValidShellBlock(level.getBlockState(p), wall)) {
                out.add(p);
                if (out.size() >= limit)
                    break;
            }
        }
        return out;
    }

    public void scanNow() {
        if (level == null || level.isClientSide)
            return;
        scanRequested = false;
        Direction facing = getBlockState().getValue(MultiblockControllerBlock.FACING);
        Block wall = GrandMultiblocks.WALLS.get(def.wallId).get();

        unlinkHatches();
        int missing = 0;
        int bestTier = 1;
        int maxRedstone = 0;
        List<BlockPos> foundHatches = new ArrayList<>();
        List<BlockPos> foundKinetic = new ArrayList<>();

        for (BlockPos p : def.shellPositions(worldPosition, facing)) {
            if (!level.isLoaded(p)) {
                missing++;
                continue;
            }
            BlockState s = level.getBlockState(p);
            Block b = s.getBlock();
            if (b == wall) {
                continue;
            }
            if (b instanceof MultiblockHatchBlock && level.getBlockEntity(p) instanceof MultiblockHatchBlockEntity h) {
                foundHatches.add(p);
                h.setController(worldPosition);
                bestTier = Math.max(bestTier, h.tier().multiplier);
                if (h.role.redstone)
                    maxRedstone = Math.max(maxRedstone, h.redstoneSignal());
                continue;
            }
            if (b instanceof KineticPortBlock && level.getBlockEntity(p) instanceof KineticPortBlockEntity k) {
                foundKinetic.add(p);
                k.setController(worldPosition);
                bestTier = Math.max(bestTier, k.tier().multiplier);
                continue;
            }
            missing++;
        }

        boolean wasFormed = formed;
        formed = (missing == 0);
        missingCount = missing;
        hatchMultiplier = bestTier;
        redstoneThrottle = maxRedstone;
        linkedHatches.addAll(foundHatches);
        kineticPorts.addAll(foundKinetic);

        if (formed) {
            int cap = BASE_TANK * def.tier.tankFactor * hatchMultiplier;
            fluidInA.setCapacity(cap);
            fluidInB.setCapacity(cap);
            fluidOutA.setCapacity(cap);
            fluidOutB.setCapacity(cap);
        }

        if (wasFormed != formed) {
            level.setBlock(worldPosition, getBlockState()
                .setValue(MultiblockControllerBlock.FORMED, formed)
                .setValue(MultiblockControllerBlock.ACTIVE, false), 3);
        }
        recheck = true;
        dirty = true;
        setChanged();
    }

    @Override
    public void lazyTick() {
        super.lazyTick();
        if (level == null || level.isClientSide)
            return;
        if (scanRequested || !formed)
            scanNow();
        if (def.needsHeat)
            heat = AutoclaveHeat.of(level.getBlockState(worldPosition.below()));
        if (dirty) {
            dirty = false;
            sendData();
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level == null || level.isClientSide)
            return;
        if (scanRequested)
            scanNow();
        if (!formed || def.storageOnly)
            return;
        if (redstoneThrottle >= 15) {
            setRunning(false);
            return;
        }

        if (def.needsKinetic) {
            float speed = bestKineticSpeed();
            needsKinetic = speed < 8f;
            if (needsKinetic) {
                setRunning(false);
                return;
            }
        } else {
            needsKinetic = false;
        }

        if (recheck || lastRecipe == null) {
            recheck = false;
            lastRecipe = findMatchingRecipe();
        }
        if (lastRecipe == null) {
            running = false;
            stalled = false;
            needsHeat = false;
            progress = 0f;
            setRunning(false);
            return;
        }

        heat = AutoclaveHeat.of(level.getBlockState(worldPosition.below()));
        if (!lastRecipe.heatSatisfied(heat)) {
            needsHeat = true;
            setRunning(false);
            return;
        }
        needsHeat = false;

        if (!hasOutputSpace(lastRecipe)) {
            stalled = true;
            setRunning(false);
            return;
        }
        stalled = false;

        // Maintenance Lubricant boost (+25% speed when Lubricant is present)
        FluidStack maint = maintenanceTank.getFluid();
        lubricated = !maint.isEmpty() && maint.getAmount() >= 10;

        recipeTime = Math.max(10, lastRecipe.time());
        float speedMult = def.tier.speedFactor
            * (1f + (hatchMultiplier - 1) * 0.25f)
            * (lubricated ? 1.25f : 1f);
        if (def.needsKinetic)
            speedMult *= Math.min(4f, Math.max(0.5f, bestKineticSpeed() / 32f));
        if (redstoneThrottle > 0)
            speedMult *= Math.max(1f / 15f, (15 - redstoneThrottle) / 15f);

        progress += speedMult;
        running = true;
        setRunning(true);

        if (progress >= recipeTime) {
            progress -= recipeTime;
            completeRecipe(lastRecipe);
            if (lubricated && level.getRandom().nextInt(4) == 0)
                maintenanceTank.drain(5, IFluidHandler.FluidAction.EXECUTE);
            recheck = true;
            dirty = true;
            setChanged();
        }
    }

    private void setRunning(boolean active) {
        BlockState state = getBlockState();
        if (state.hasProperty(MultiblockControllerBlock.ACTIVE)
                && state.getValue(MultiblockControllerBlock.ACTIVE) != active) {
            level.setBlock(worldPosition, state.setValue(MultiblockControllerBlock.ACTIVE, active), 3);
        }
    }

    private float bestKineticSpeed() {
        if (level == null)
            return 0f;
        float best = 0f;
        for (BlockPos p : kineticPorts) {
            if (level.isLoaded(p) && level.getBlockEntity(p) instanceof KineticPortBlockEntity k)
                best = Math.max(best, k.absSpeed());
        }
        return best;
    }

    private @Nullable GrandMultiblockRecipe findMatchingRecipe() {
        if (level == null)
            return null;
        for (GrandMultiblockRecipe recipe : recipesFor(level.getRecipeManager(), def.id)) {
            if (recipe.matches(inputInv, fluidInA.getFluid(), fluidInB.getFluid()))
                return recipe;
        }
        return null;
    }

    private boolean hasOutputSpace(GrandMultiblockRecipe recipe) {
        for (var out : recipe.getRollableResults()) {
            ItemStack stack = out.getStack().copy();
            if (!stack.isEmpty() && !ItemHandlerHelper.insertItemStacked(outputInv, stack, true).isEmpty())
                return false;
        }
        for (FluidStack f : recipe.getFluidResults()) {
            if (!f.isEmpty()
                    && fluidOutA.fill(f, IFluidHandler.FluidAction.SIMULATE) < f.getAmount()
                    && fluidOutB.fill(f, IFluidHandler.FluidAction.SIMULATE) < f.getAmount())
                return false;
        }
        return true;
    }

    private void completeRecipe(GrandMultiblockRecipe recipe) {
        int runs = Math.min(def.tier.batchFactor * hatchMultiplier, 64);
        int executed = 0;
        while (executed < runs && recipe.matches(inputInv, fluidInA.getFluid(), fluidInB.getFluid())
                && hasOutputSpace(recipe)) {
            recipe.consumeItems(inputInv);
            for (SizedFluidIngredient ing : recipe.fluidInputs()) {
                if (!fluidInA.getFluid().isEmpty() && ing.test(fluidInA.getFluid()))
                    fluidInA.drain(ing.amount(), IFluidHandler.FluidAction.EXECUTE);
                else if (!fluidInB.getFluid().isEmpty() && ing.test(fluidInB.getFluid()))
                    fluidInB.drain(ing.amount(), IFluidHandler.FluidAction.EXECUTE);
            }
            for (ItemStack rolled : recipe.rollResults(level.getRandom())) {
                if (!rolled.isEmpty())
                    ItemHandlerHelper.insertItemStacked(outputInv, rolled, false);
            }
            for (FluidStack f : recipe.getFluidResults()) {
                if (!f.isEmpty()) {
                    int filled = fluidOutA.fill(f, IFluidHandler.FluidAction.EXECUTE);
                    if (filled < f.getAmount()) {
                        FluidStack rem = f.copy();
                        rem.shrink(filled);
                        fluidOutB.fill(rem, IFluidHandler.FluidAction.EXECUTE);
                    }
                }
            }
            executed++;
        }
    }

    @SuppressWarnings("unchecked")
    public static List<GrandMultiblockRecipe> recipesFor(RecipeManager manager, String machineId) {
        if (manager != cachedManager) {
            cachedManager = manager;
            RECIPE_CACHE.clear();
            RecipeType<GrandMultiblockRecipe> type = GrandMultiblocks.RECIPE_TYPE.getType();
            for (RecipeHolder<GrandMultiblockRecipe> holder : manager.getAllRecipesFor(type)) {
                GrandMultiblockRecipe r = holder.value();
                RECIPE_CACHE.computeIfAbsent(r.machine(), k -> new ArrayList<>()).add(r);
            }
        }
        return RECIPE_CACHE.getOrDefault(machineId, List.of());
    }

    @Override
    public boolean addToGoggleTooltip(List<Component> tooltip, boolean isPlayerSneaking) {
        tooltip.add(Component.literal("    ").append(Component.literal(def.displayName).withStyle(def.tier.formatting)));
        tooltip.add(Component.literal("    Tier: " + def.tier.displayName + " (" + def.width + "x" + def.height + "x" + def.depth + ")")
            .withStyle(ChatFormatting.GRAY));
        if (!formed) {
            tooltip.add(Component.literal("    Status: UNFORMED (" + missingCount + " missing)")
                .withStyle(ChatFormatting.RED));
            ResourceLocation wallId = BuiltInRegistries.BLOCK.getKey(GrandMultiblocks.WALLS.get(def.wallId).get());
            tooltip.add(Component.literal("    Shell: " + wallId.getPath() + " or hatches/ports")
                .withStyle(ChatFormatting.DARK_GRAY));
            return true;
        }
        tooltip.add(Component.literal("    Status: " + state().name()
            + (running ? " (" + progressPercent() + "%)" : ""))
            .withStyle(stalled ? ChatFormatting.RED : running ? ChatFormatting.GREEN : ChatFormatting.GOLD));
        tooltip.add(Component.literal("    Hatch Tier: " + hatchMultiplier + "x"
            + (lubricated ? "  | Lubricated (+25%)" : ""))
            .withStyle(ChatFormatting.AQUA));
        if (def.storageOnly) {
            tooltip.add(Component.literal("    Fill: " + storageFillPercent() + "%")
                .withStyle(ChatFormatting.YELLOW));
        }
        return true;
    }

    @Override
    protected void write(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.write(tag, registries, clientPacket);
        tag.putBoolean("Formed", formed);
        tag.putInt("Missing", missingCount);
        tag.putInt("HatchMult", hatchMultiplier);
        tag.putInt("Throttle", redstoneThrottle);
        tag.putFloat("Progress", progress);
        tag.putInt("RecipeTime", recipeTime);
        tag.putBoolean("Running", running);
        tag.putBoolean("Stalled", stalled);
        tag.putBoolean("NeedsHeat", needsHeat);
        tag.putBoolean("NeedsKinetic", needsKinetic);
        tag.putBoolean("Lubricated", lubricated);
        if (!clientPacket) {
            tag.put("InputInv", inputInv.serializeNBT(registries));
            tag.put("OutputInv", outputInv.serializeNBT(registries));
            tag.put("FluidInA", fluidInA.writeToNBT(registries, new CompoundTag()));
            tag.put("FluidInB", fluidInB.writeToNBT(registries, new CompoundTag()));
            tag.put("FluidOutA", fluidOutA.writeToNBT(registries, new CompoundTag()));
            tag.put("FluidOutB", fluidOutB.writeToNBT(registries, new CompoundTag()));
            tag.put("MaintTank", maintenanceTank.writeToNBT(registries, new CompoundTag()));
            ListTag hList = new ListTag();
            for (BlockPos p : linkedHatches)
                hList.add(NbtUtils.writeBlockPos(p));
            tag.put("Hatches", hList);
            ListTag kList = new ListTag();
            for (BlockPos p : kineticPorts)
                kList.add(NbtUtils.writeBlockPos(p));
            tag.put("KineticPorts", kList);
        }
    }

    @Override
    protected void read(CompoundTag tag, HolderLookup.Provider registries, boolean clientPacket) {
        super.read(tag, registries, clientPacket);
        formed = tag.getBoolean("Formed");
        missingCount = tag.getInt("Missing");
        hatchMultiplier = Math.max(1, tag.getInt("HatchMult"));
        redstoneThrottle = tag.getInt("Throttle");
        progress = tag.getFloat("Progress");
        recipeTime = tag.getInt("RecipeTime");
        running = tag.getBoolean("Running");
        stalled = tag.getBoolean("Stalled");
        needsHeat = tag.getBoolean("NeedsHeat");
        needsKinetic = tag.getBoolean("NeedsKinetic");
        lubricated = tag.getBoolean("Lubricated");
        if (!clientPacket) {
            inputInv.deserializeNBT(registries, tag.getCompound("InputInv"));
            outputInv.deserializeNBT(registries, tag.getCompound("OutputInv"));
            fluidInA.readFromNBT(registries, tag.getCompound("FluidInA"));
            fluidInB.readFromNBT(registries, tag.getCompound("FluidInB"));
            fluidOutA.readFromNBT(registries, tag.getCompound("FluidOutA"));
            fluidOutB.readFromNBT(registries, tag.getCompound("FluidOutB"));
            maintenanceTank.readFromNBT(registries, tag.getCompound("MaintTank"));
            linkedHatches.clear();
            for (Tag t : tag.getList("Hatches", Tag.TAG_COMPOUND))
                NbtUtils.readBlockPos((CompoundTag) t, "").ifPresent(linkedHatches::add);
            kineticPorts.clear();
            for (Tag t : tag.getList("KineticPorts", Tag.TAG_COMPOUND))
                NbtUtils.readBlockPos((CompoundTag) t, "").ifPresent(kineticPorts::add);
        }
    }

    private record CombinedFluidHandler(FluidTank[] tanks, boolean allowFill, boolean allowDrain)
            implements IFluidHandler {

        @Override
        public int getTanks() {
            return tanks.length;
        }

        @Override
        public FluidStack getFluidInTank(int tank) {
            return tanks[tank].getFluid();
        }

        @Override
        public int getTankCapacity(int tank) {
            return tanks[tank].getCapacity();
        }

        @Override
        public boolean isFluidValid(int tank, FluidStack stack) {
            return allowFill;
        }

        @Override
        public int fill(FluidStack resource, FluidAction action) {
            if (!allowFill || resource.isEmpty())
                return 0;
            FluidStack rem = resource.copy();
            int total = 0;
            for (FluidTank t : tanks) {
                if (rem.isEmpty())
                    break;
                int filled = t.fill(rem, action);
                total += filled;
                rem.shrink(filled);
            }
            return total;
        }

        @Override
        public FluidStack drain(FluidStack resource, FluidAction action) {
            if (!allowDrain || resource.isEmpty())
                return FluidStack.EMPTY;
            for (FluidTank t : tanks) {
                FluidStack drained = t.drain(resource, action);
                if (!drained.isEmpty())
                    return drained;
            }
            return FluidStack.EMPTY;
        }

        @Override
        public FluidStack drain(int maxDrain, FluidAction action) {
            if (!allowDrain || maxDrain <= 0)
                return FluidStack.EMPTY;
            for (FluidTank t : tanks) {
                FluidStack drained = t.drain(maxDrain, action);
                if (!drained.isEmpty())
                    return drained;
            }
            return FluidStack.EMPTY;
        }
    }
}
