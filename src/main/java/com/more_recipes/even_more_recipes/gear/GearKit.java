package com.more_recipes.even_more_recipes.gear;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Tools, sprayers, throwables and worn gear, one {@code GearKit.gear(id, GearSpec...)} line each (tools/tables/gear_table.py writes them). */
public final class GearKit {

    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, CreateEvenMoreRecipes.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<ThrownGear>> THROWN = ENTITIES.register("thrown_gear",
        () -> EntityType.Builder.<ThrownGear>of(ThrownGear::new, MobCategory.MISC).sized(0.25f, 0.25f)
            .clientTrackingRange(4).updateInterval(10).build("thrown_gear"));

    private static final List<DeferredItem<GearItem>> ALL = new ArrayList<>();

    private GearKit() {}

    public static DeferredItem<GearItem> gear(String id, GearSpec spec) {
        DeferredItem<GearItem> item = CreateEvenMoreRecipes.ITEMS.registerItem(id,
            properties -> spec.use == GearSpec.Use.WEAR ? new WornGearItem(properties, spec) : new GearItem(properties, spec));
        ALL.add(item);
        return item;
    }

    public static void init(IEventBus modEventBus) {
        ENTITIES.register(modEventBus);
        GeneratedGear.init();
    }

    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        for (DeferredItem<GearItem> item : ALL) {
            GearSpec spec = item.get().spec();
            if (spec.fluid != null)
                event.registerItem(Capabilities.FluidHandler.ITEM, (stack, context) -> new GearItem.Handler(stack, spec), item);
        }
    }

    public static List<ItemStack> tabItems() {
        return ALL.stream().map(DeferredItem::toStack).toList();
    }
}
