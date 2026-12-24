package com.more_recipes.even_more_recipes.storagekit;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import com.more_recipes.even_more_recipes.util.BlockKit;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;
import net.minecraft.world.level.material.MapColor;

/** Storage and display blocks, one {@code StorageKit.storage(id, StorageSpec, ...)} line each (tools/tables/storage_table.py writes them). */
public final class StorageKit {

    private static final List<BlockKit<StorageBlock, StorageBlockEntity>> SHOWING = new ArrayList<>();

    private StorageKit() {}

    public static void storage(String id, StorageSpec spec, MapColor colour) {
        List<BlockKit<StorageBlock, StorageBlockEntity>> self = new ArrayList<>(1);
        self.add(BlockKit.block(id, props -> new StorageBlock(props, spec, () -> self.get(0).type()),
                WorkshopMachines.properties(colour).strength(2.5f, 6f).noOcclusion())
            .entity(StorageBlockEntity::new).items(StorageBlockEntity::handler).tab());
        if (spec.places() > 0)
            SHOWING.add(self.get(0));
    }

    /** From the mod constructor. */
    public static void init() {
        GeneratedStorage.init();
    }

    /** Those that show their items. */
    public static List<BlockKit<StorageBlock, StorageBlockEntity>> showing() {
        return Collections.unmodifiableList(SHOWING);
    }
}
