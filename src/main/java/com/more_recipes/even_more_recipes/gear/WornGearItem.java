package com.more_recipes.even_more_recipes.gear;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Equipable;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Gear in an armour slot: its actions work on the wearer once a second. */
public class WornGearItem extends GearItem implements Equipable {

    public WornGearItem(Properties properties, GearSpec spec) {
        super(properties, spec);
    }

    @Override
    public EquipmentSlot getEquipmentSlot() {
        return spec.slot;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        return swapWithEquipmentSlot(this, level, player, hand);
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slotId, boolean selected) {
        if (level instanceof ServerLevel server && entity.tickCount % 20 == 0 && entity instanceof LivingEntity wearer
            && wearer.getItemBySlot(spec.slot) == stack && spend(stack, wearer, spec.slot))
            spec.actions.forEach(action -> action.entity(server, wearer, wearer, wearer.position()));
    }
}
