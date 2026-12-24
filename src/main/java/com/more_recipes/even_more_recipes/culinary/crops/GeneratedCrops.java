package com.more_recipes.even_more_recipes.culinary.crops;

import com.more_recipes.even_more_recipes.CreateEvenMoreRecipes;
import com.more_recipes.even_more_recipes.culinary2.farm.FarmBushes;
import com.more_recipes.even_more_recipes.util.TradeKit;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** Table lines written by tools/tables/gen_crops.py: never edit them by hand, add an entry to tools/tables/crops_table.py instead. */
public final class GeneratedCrops {

    private GeneratedCrops() {}

    /** Registers everything; called once by the mod constructor. */
    public static void init() {
        // <table>
        // </table>
    }

    /** The plant that grows wild and gives the crop's first seeds. */
    private static void wild(String id, CulinaryCrops.Crop crop) {
        CreateEvenMoreRecipes.BLOCKS.registerBlock(id, properties -> new WildCropBlock(properties, crop.seed()),
            BlockBehaviour.Properties.ofFullCopy(Blocks.DANDELION));
    }
}
