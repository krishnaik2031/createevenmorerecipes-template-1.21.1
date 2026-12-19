package com.more_recipes.even_more_recipes.fluids3.earth;

import com.simibubi.create.foundation.block.IBE;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.neoforge.fluids.FluidUtil;

/** The Aquifer Well and the Geothermal Well: passive well heads with an 8000 mB drain-only tank (see {@link EarthWellBlockEntity}). */
public class EarthWellBlock extends Block implements IBE<EarthWellBlockEntity> {

    public enum Kind { AQUIFER, GEOTHERMAL }

    private final Kind kind;

    public EarthWellBlock(Properties properties, Kind kind) {
        super(properties);
        this.kind = kind;
    }

    public Kind kind() {
        return kind;
    }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                              InteractionHand hand, BlockHitResult hit) {
        if (!stack.isEmpty() && FluidUtil.interactWithFluidHandler(player, hand, level, pos, hit.getDirection()))
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    public Class<EarthWellBlockEntity> getBlockEntityClass() {
        return EarthWellBlockEntity.class;
    }

    @Override
    public BlockEntityType<? extends EarthWellBlockEntity> getBlockEntityType() {
        return kind == Kind.AQUIFER ? Earth.AQUIFER_WELL.type().get() : Earth.GEOTHERMAL_WELL.type().get();
    }
}
