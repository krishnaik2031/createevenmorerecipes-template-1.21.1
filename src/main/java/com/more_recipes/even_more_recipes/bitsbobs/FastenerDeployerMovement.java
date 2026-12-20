package com.more_recipes.even_more_recipes.bitsbobs;

import com.more_recipes.even_more_recipes.hardware.nailgun.NailGuns;
import com.simibubi.create.api.behaviour.movement.MovementBehaviour;
import com.simibubi.create.content.contraptions.behaviour.MovementContext;
import com.simibubi.create.content.contraptions.glue.SuperGlueEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.DirectionalBlock;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.items.IItemHandler;

/**
 * What a Fastener Deployer does on a moving contraption: each time its active area (the block in front of its nozzle) enters a
 * new block, it glues that block to the one beyond it (a Nail Gun's 1x1x2 box), paying with nails, rivets and bolts
 * from the contraption's storage ({@link NailGuns#payFrom}). Leftover credit (a bolt pays four blocks) is kept in the
 * actor's data. Blocks already inside a glue box and boxes with fewer than two solid blocks are skipped. Server only.
 */
public class FastenerDeployerMovement implements MovementBehaviour {

    private static final String CREDIT = "FastenerCredit";

    @Override
    public Vec3 getActiveAreaOffset(MovementContext context) {
        return Vec3.atLowerCornerOf(context.state.getValue(DirectionalBlock.FACING).getNormal());
    }

    @Override
    public void visitNewPosition(MovementContext context, BlockPos pos) {
        Level level = context.world;
        if (level == null || level.isClientSide || context.contraption == null || context.contraption.getStorage() == null)
            return;
        Vec3 normal = context.rotation.apply(Vec3.atLowerCornerOf(context.state.getValue(DirectionalBlock.FACING).getNormal()));
        Direction face = Direction.getNearest(normal.x, normal.y, normal.z);
        AABB box = SuperGlueEntity.span(pos, pos.relative(face));
        if (NailGuns.countSolid(level, box) < 2 || NailGuns.covered(level, box))
            return;
        IItemHandler inventory = context.contraption.getStorage().getAllItems();
        int left = NailGuns.payFrom(inventory, context.data.getInt(CREDIT), NailGuns.countSolid(level, box));
        if (left < 0)
            return;
        context.data.putInt(CREDIT, left);
        SuperGlueEntity glue = new SuperGlueEntity(level, box);
        level.addFreshEntity(glue);
        glue.playPlaceSound();
        glue.spawnParticles();
    }
}
