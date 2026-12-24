package com.more_recipes.even_more_recipes.travel.wear;

import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterials;

/** Boots on wheels: much faster on roads and walkways, a little faster elsewhere. */
public class SkatesItem extends ArmorItem {

    /** Speed bonuses (share of walking speed) and extra step height in blocks. */
    public enum Tier {
        ROLLER(0.6, 0.1, 0.0),
        STEEL(0.9, 0.2, 0.5);

        final double roadBonus;
        final double groundBonus;
        final double step;

        Tier(double roadBonus, double groundBonus, double step) {
            this.roadBonus = roadBonus;
            this.groundBonus = groundBonus;
            this.step = step;
        }
    }

    final Tier tier;

    SkatesItem(Tier tier, Properties properties) {
        super(ArmorMaterials.IRON, Type.BOOTS, properties);
        this.tier = tier;
    }
}
