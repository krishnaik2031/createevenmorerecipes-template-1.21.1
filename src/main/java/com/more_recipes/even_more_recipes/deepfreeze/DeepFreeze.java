package com.more_recipes.even_more_recipes.deepfreeze;

import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.simibubi.create.content.processing.sequenced.SequencedAssemblyItem;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Deep Freeze: more cryo machines, items and blocks around the cold system, gated by three new mechanisms that sit
 * between the Thermal Mechanism and the Cryo Mechanism ({@code Cryosteel.CRYO_MECHANISM} stays at the top, unchanged).
 * The ladder is Chilled &lt; Frozen &lt; Ice: each is a sequenced assembly on the one before (Chilled on a Thermal
 * Mechanism), so everything made from them inherits the Thermal gate. Recipes, textures, advancements and lang come
 * from {@code tools/deepfreeze/gen_deepfreeze.py}; the gate is {@code gates.json} {@code cold} +
 * {@code tools/check_gates.py} gate-cold; see {@code guide/systems/deep-freeze.md}.
 */
public final class DeepFreeze {
    /** CHILLED-level gate item (Ice Chest, Frost Sensor, Cold Manifold, Flash Freezer, Cryo Grenade, ...). */
    public static final DeferredItem<Item> CHILLED_MECHANISM = item("chilled_mechanism");
    public static final DeferredItem<SequencedAssemblyItem> INCOMPLETE_CHILLED_MECHANISM = incomplete("incomplete_chilled_mechanism");
    /** FROZEN-level gate item (Crystallizer, Deposition Chamber, Frozen Foods, Frost Armor, ...). */
    public static final DeferredItem<Item> FROZEN_MECHANISM = item("frozen_mechanism");
    public static final DeferredItem<SequencedAssemblyItem> INCOMPLETE_FROZEN_MECHANISM = incomplete("incomplete_frozen_mechanism");
    /** Cryogenic-level and top gate item (Cryo Launcher, Superconducting Magnet, Foundry and Hall controllers, ...). */
    public static final DeferredItem<Item> ICE_MECHANISM = item("ice_mechanism");
    public static final DeferredItem<SequencedAssemblyItem> INCOMPLETE_ICE_MECHANISM = incomplete("incomplete_ice_mechanism");

    private DeepFreeze() {}

    private static DeferredItem<Item> item(String id) {
        return CreateEvenMoreRecipes.ITEMS.registerSimpleItem(id, new Item.Properties());
    }

    private static DeferredItem<SequencedAssemblyItem> incomplete(String id) {
        return CreateEvenMoreRecipes.ITEMS.registerItem(id, SequencedAssemblyItem::new, new Item.Properties().stacksTo(1));
    }

    /** Called from the mod constructor: loading the class adds the items to our register. */
    public static void init() {}

    /** The update's items for the mod's creative tab. */
    public static List<ItemStack> tabItems() {
        return List.of(CHILLED_MECHANISM.toStack(), FROZEN_MECHANISM.toStack(), ICE_MECHANISM.toStack());
    }
}
