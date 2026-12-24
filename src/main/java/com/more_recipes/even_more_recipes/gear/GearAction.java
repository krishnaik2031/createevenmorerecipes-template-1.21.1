package com.more_recipes.even_more_recipes.gear;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;

/** One thing a sprayed or thrown gear item does to what it reaches: an entity, a block position, or both. */
public interface GearAction {

    default void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {}

    /** Called for each block position reached. */
    default void block(ServerLevel level, @Nullable LivingEntity user, BlockPos pos) {}

    static GearAction damage(float amount) {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.hurt(user instanceof Player player ? level.damageSources().playerAttack(player)
                    : user != null ? level.damageSources().mobAttack(user) : level.damageSources().generic(), amount);
            }
        };
    }

    static GearAction heal(float amount) {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.heal(amount);
            }
        };
    }

    /** Sets entities on fire, and with mob griefing on, the ground now and then. */
    static GearAction burn(int seconds) {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.igniteForSeconds(seconds);
            }

            @Override
            public void block(ServerLevel level, @Nullable LivingEntity user, BlockPos pos) {
                if (level.random.nextInt(4) == 0 && mayChange(level, user, pos) && BaseFireBlock.canBePlacedAt(level, pos, Direction.UP))
                    level.setBlockAndUpdate(pos, BaseFireBlock.getState(level, pos));
            }
        };
    }

    /** Puts out burning entities and fires. */
    static GearAction douse() {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.clearFire();
            }

            @Override
            public void block(ServerLevel level, @Nullable LivingEntity user, BlockPos pos) {
                if (level.getBlockState(pos).getBlock() instanceof BaseFireBlock && mayChange(level, user, pos))
                    level.removeBlock(pos, false);
            }
        };
    }

    static GearAction effect(String id, int seconds, int amplifier) {
        ResourceLocation key = ResourceLocation.parse(id);
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                BuiltInRegistries.MOB_EFFECT.getHolder(key).ifPresent(effect ->
                    target.addEffect(new MobEffectInstance(effect, seconds * 20, amplifier), user));
            }
        };
    }

    /** Pushes entities away from where the spray or throw came from. */
    static GearAction push(double strength) {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.knockback(strength, from.x - target.getX(), from.z - target.getZ());
                target.hurtMarked = true;
            }
        };
    }

    /** Pulls entities towards where it comes from. */
    static GearAction pull(double strength) {
        return new GearAction() {
            @Override
            public void entity(ServerLevel level, @Nullable LivingEntity user, LivingEntity target, Vec3 from) {
                target.addDeltaMovement(from.subtract(target.position()).normalize().scale(strength));
                target.hurtMarked = true;
            }
        };
    }

    private static boolean mayChange(ServerLevel level, @Nullable LivingEntity user, BlockPos pos) {
        return user instanceof Player player ? player.mayInteract(level, pos) && player.getAbilities().mayBuild
            : level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
    }
}
