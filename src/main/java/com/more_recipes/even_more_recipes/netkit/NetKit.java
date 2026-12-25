package com.more_recipes.even_more_recipes.netkit;

import java.util.ArrayList;
import java.util.List;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.util.BlockKit;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;

/** Conduit networks, one line each: tools/tables/networks_table.py writes {@link GeneratedNetworks}. */
public final class NetKit {

    private static final List<DeferredItem<BlockItem>> CONDUITS = new ArrayList<>();
    private static volatile int generation;

    private NetKit() {}

    /** Every port looks its network up again at its next move. */
    static void changed() {
        generation++;
    }

    static int generation() {
        return generation;
    }

    public static void network(String conduitId, String portId, NetSpec spec, MapColor colour) {
        DeferredBlock<ConduitBlock> conduit = CreateEvenMoreRecipes.BLOCKS.registerBlock(conduitId, ConduitBlock::new,
            WorkshopMachines.properties(colour).strength(1.5f, 6f));
        CONDUITS.add(CreateEvenMoreRecipes.ITEMS.registerSimpleBlockItem(conduit));
        List<BlockKit<PortBlock, PortBlockEntity>> self = new ArrayList<>(1);
        self.add(BlockKit.block(portId, props -> new PortBlock(props, spec, conduit, () -> self.get(0).type()),
            WorkshopMachines.properties(colour).strength(1.5f, 6f)).entity(PortBlockEntity::new).tab());
    }

    public static List<ItemStack> tabItems() {
        return CONDUITS.stream().map(DeferredItem::toStack).toList();
    }

    public static void init() {
        GeneratedNetworks.init();
    }
}
