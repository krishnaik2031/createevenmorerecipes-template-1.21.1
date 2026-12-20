package com.more_recipes.even_more_recipes.culinary.bakery;

import java.util.List;

import com.more_recipes.even_more_recipes.workshop.machine.WorkshopRecipeType;
import com.simibubi.create.content.processing.recipe.ProcessingRecipeParams;
import com.simibubi.create.content.processing.recipe.StandardProcessingRecipe;

import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.Level;

/**
 * The recipe classes of the Bakery update (Create's standard processing JSON; {@code processing_time} is in ticks at 16 RPM).
 * The machine matches by its own inventories, so {@code matches} is false. Recipes live in {@code recipe/<type>/culinary/}.
 */
public final class BakeryRecipes {

    private BakeryRecipes() {}

    /**
     * Decorating Station: up to 4 item ingredients (a repeated entry is a count) and exactly one fluid ingredient (a frosting,
     * 250 mB), one item result (a cake or a topping), no heat.
     */
    public static final class CakeDecorating extends StandardProcessingRecipe<SingleRecipeInput> {
        public CakeDecorating(ProcessingRecipeParams params) {
            super(Bakery.CAKE_DECORATING, params);
        }

        @Override
        public boolean matches(SingleRecipeInput input, Level level) {
            return false;
        }

        @Override
        public List<String> validate() {
            List<String> errors = super.validate();
            if (fluidIngredients.size() != 1)
                errors.add("This recipe type needs exactly one fluid ingredient, not " + fluidIngredients.size() + ".");
            return errors;
        }

        @Override
        protected boolean canSpecifyDuration() {
            return true;
        }

        @Override
        protected int getMaxInputCount() {
            return 4;
        }

        @Override
        protected int getMaxOutputCount() {
            return 1;
        }

        @Override
        protected int getMaxFluidInputCount() {
            return 1;
        }
    }
}
