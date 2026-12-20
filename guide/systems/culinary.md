# Culinary update ("A lot more foods and drinks")

<!-- tldr -->
**TL;DR** New crops, bakery / sweets / dairy / preserve machines, about 30 new drinks, a Food Factory Grand Multiblock and a Well Fed variety bonus, built in 6 sequential chats (plan: memory `culinary-plan`). Chat 1: 10 new crops, the Tea Bush and Grape Trellis, spices and the Spice Rack, the Well Fed variety bonus and `tools/check_food.py`. Chat 2: five kitchen machines (Proofing Cabinet, Brick Oven, Deep Fryer, Noodle Press, Plating Station), 45 dishes and 12 kitchen ingredients.
- **Code**: `culinary/` (hub `Culinary`; `crops/` `CulinaryCrops`, `CulinaryCropBlock`, `Perennials`, `PerennialBlock`, `CulinarySeedsLootModifier`, `CulinaryTrades`; `eating/` `WellFed`, `FoodTier`, `FoodEvents`; `spices/` `Spices`, `SpiceRackBlock`; `client/CulinaryClient`; chat 2 `kitchen/` `Kitchen`, `Station`, `Dishes`, `KitchenRecipes`, `StationBlockEntity`, `HeatedStationBlockEntity`); JEI `compat/jei/culinary/CulinaryJEI` (+ `KitchenCategory.station`).
- **Generated (never hand-edit)**: `tools/culinary/gen_culinary_core.py` (textures, models, blockstates, loot, recipes, tags, lang), `gen_culinary_advancements.py` (`advancement/culinary/`), chat 2 `gen_culinary_kitchen.py` (art in `culinary_art.py`); the shared table is `tools/culinary/culinary_table.py`. One run each leaves `git status` clean. Debarking recipes are `tools/frontier/gen_tanning.py`'s (jungle log and wood also give Cinnamon).
- **Rules**: no mixin, no new gate, Sonnet only. No recipe may turn food back into an ingredient and nothing but loot tables, grass drops and trades makes seeds or produce (`tools/check_food.py`, `food-source` / `food-loop`). Crops must stay `CropBlock` (plants) or `SweetBerryBushBlock` (Tea Bush, Grape Trellis) so the Crop Harvester / Planter and Create's Mechanical Harvester work.
- **Gotchas**: the Coffee Bush is Fluid Expansion II's (`fluids2/coffee`), not rebuilt; the planted block of every crop has no item (`check_assets.py` `NO_ITEM`); seeds count as natural sources in `check_progression.py`.
- **Start with**: "Chat 1 as built", "Chat 2 as built".
<!-- /tldr -->

## Chat plan (the saved plan lives in memory `culinary-plan`)

1. Foundation, crops, eating: built (below). 2. Bakery and kitchen (Proofing Cabinet, Brick Oven, Deep Fryer, Noodle Press, Plating Station): built (below). 3. Sweets, dairy, preserves (Confectionery Kettle, Ice Cream Churn, Cheese Cave, Pickling Crock, Canning Line). 4. Drinks (about 30 fluids, Tea Press, Withering Rack, Coffee Roaster, Espresso Machine, Cocktail Shaker). 5. Food Factory Grand Multiblock, Compressed / Supercompressed twins, dining decor, Pantry Cabinet. 6. Ponder, JEI categories, advancements, audit.

## Chat 1 as built

**Crops** (`culinary/crops/`, table `CulinaryCrops.CROPS`, mirrored in `tools/culinary/culinary_table.py`). Ten plants, each a `<id>_plant` block (a `CulinaryCropBlock`, four ages, `minecraft:crops` and `maintains_farmland`) with a produce item and a seed item:

| crop | seed | produce | food | notes |
| :--- | :--- | :--- | :--- | :--- |
| tomato | `tomato_seeds` | `tomato` | 2 / 0.3 | |
| rice | `rice` (plants itself) | `rice` | none | |
| corn | `corn_kernels` | `corn_cob` | 3 / 0.4 | half speed |
| onion | `onion` (itself) | `onion` | none | |
| chili | `chili_seeds` | `chili_pepper` | 1 / 0.1, Speed 15 s | |
| lettuce | `lettuce_seeds` | `lettuce` | 2 / 0.3 | |
| garlic | `garlic` (itself) | `garlic` | none | |
| cucumber | `cucumber_seeds` | `cucumber` | 2 / 0.3 | |
| vanilla | `vanilla_cuttings` | `vanilla_pod` | none | a third of the speed |
| pepper | `peppercorns` (itself) | `peppercorns` | none | half speed |

Loot: a ripe plant drops the produce (a plant that plants itself: 2 to 4; the others 1 to 3 produce and 1 to 2 seeds); an unripe one drops one seed. Slowdown = only 1 in N random ticks count; bone meal adds half the vanilla age. Verified: Create's Mechanical Harvester and the Nature Crop Harvester / Planter handle any `CropBlock` (`CropPlanterBlockEntity.plantOf`, `CropHarvesterBlockEntity.isRipe`), the planter tills Dirt / Grass / Loam under a seed, and Loam becomes farmland with a hoe, so a rice paddy is plain farmland (rice has no water rule). Getting the first seed: breaking short or tall grass or a fern by hand or tool (not shears) drops one random seed or cutting with a 1 in 25 chance (`CulinarySeedsLootModifier`, `loot_modifiers/culinary_seeds.json`, registered in `global_loot_modifiers.json`); farmers sell them by villager level and the Wandering Trader sells rice, tea and vanilla (`CulinaryTrades`).

**Tea Bush and Grape Trellis** (`Perennials`, `PerennialBlock extends SweetBerryBushBlock`): plant `tea_cuttings` / `grape_cuttings` on farmland or dirt. Same growth as a sweet berry bush; a right click on age 2 or 3 picks 1 to 3 (ripe: 2 to 4) `tea_leaves` / `grapes` and sets it back to age 1; the Crop Harvester cuts a ripe one back to age 1 without uprooting it (loot: ripe 2 to 3, age 2 one or two, 25% extra cuttings). No pricking. `grapes` is a food (2 / 0.3); `tea_leaves` are for the teas of chat 4. The Coffee Bush (`fluids2/coffee`) is the third bush.

**Well Fed variety bonus** (`eating/`, no mixin): `FoodEvents` listens to `LivingEntityUseItemEvent.Finish` (the event carries a copy of the eaten stack). Any item with a `food` component counts except the tag `well_fed_ignored` (rotten flesh, spider eye, poisonous potato, pufferfish, chorus fruit, suspicious stew). The last 8 foods are a player attachment (`WellFed.RECENT_FOODS`, lost on death); variety = different foods among them. Level (`WellFed.level`): 3 or 4 different = I, 5 or 6 = II, 7 or 8 = III; a Feast adds a level (max IV); a Snack only counts from 5 different foods. Tier by nutrition (`FoodTier`): Snack up to 3 (effect 1 minute), Meal 4 to 9 (5 minutes), Feast 10 and more (10 minutes). Effect `well_fed`: +2 max health per level (`WellFedEffect`). The client adds a tier line to every food tooltip (`CulinaryClient`).

**Spices and Spice Rack** (`spices/`): `black_pepper`, `chili_powder`, `garlic_powder`, `cinnamon_stick`, `vanilla_extract`, `curry_powder` (item tag `culinary_spices`, which also holds `salt`). Milling (Create Millstone, 100 ticks): peppercorns, chili pepper and garlic each give 2 powder. Jungle log / jungle wood in the Debarker also give a cinnamon stick. Mixer: 2 vanilla pods + sugar give 2 vanilla extract; 2 chili powder + garlic powder + pepper + cinnamon + dandelion give 4 curry powder. The Spice Rack (`SpiceRackBlock`, nine slots, spices only, no GUI): a right click with spices stores them, an empty hand lists them on the action bar, sneak takes the last stack; item handler on every side; redstone comparator output.

**Tags** (all written by `gen_culinary_core.py`): `culinary_foods` (edible produce, grapes and every `DISHES` row of `culinary_table.py`: `gen_culinary_core.py` owns the whole file, later chats add their foods to the table), `culinary_seeds`, `culinary_spices`, `well_fed_ignored`.

**Extras**: JEI info pages `createevenmorerecipes.info.culinary.*` (seeds, food, tea_bush, grape_trellis, spices, spice_rack); advancement tree `culinary/` (9, root "Seeds of Flavour"); compost chances in `data_maps/item/compostables.json`.

**Safety script**: `tools/check_food.py` (in `check_all.py`): Java table versus `culinary_table.py`, block classes, blockstate ages / models / textures / loot / tags / lang of every plant, seeds / foods / spices in their tags, nutrition and saturation caps, and the recipe rules (`food-source`, `food-loop`, with ranks seed 0, produce 1, spice 2, prepared food 3). Later chats extend it with their machines and foods.

**Not verified**: visuals (all textures are generated pixel art, never seen in game), Well Fed in a real client, villager trades, the grass drop.

## Chat 2 as built (Bakery and kitchen)

**Machines** (`culinary/kitchen/`, holder `Kitchen`, table `Station`, mirrored by `STATIONS` in `culinary_table.py`). All five are Workshop machines (`guide/systems/workshop.md` "Machine base"): a shaft from below, a horizontal `facing`, `KitchenMachineBlock` (the Millworks block, now bound to any `WorkshopMachineBlockEntity`), items on every side, a Display Link source (`workshop_machine`) and a Mechanical Arm point each. The recipe with the most ingredients is tried first (`Station.mostSpecificFirst`), so `dough + sugar` beats `dough`.

| machine | recipe type | heat | slots in / out | stress | recipes (ticks at 16 RPM) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Proofing Cabinet | `proofing` | no | 2 / 4 | 2 | Dough -> Risen Dough; + Sugar -> Sweet Dough; + Egg -> Rich Dough; + Cinnamon Stick -> Cinnamon Dough (200 each, 1 for 1) |
| Brick Oven | `baking` | heated | 3 / 4 | 4 | 17 recipes: breads, muffins, cupcakes, cornbread, pretzel, flatbread (160), pizzas and pies (200) |
| Deep Fryer | `frying` | heated | 3 / 4, 2000 mB oil tank | 4 | 12 recipes, 50 mB Plant Oil each (100) |
| Noodle Press | `noodle_pressing` | no | 2 / 4 | 4 | Dough -> 2 Raw Pasta; Dough + Salt -> 3 Raw Ramen; 3 Rice -> 2 Raw Rice Noodles; 2 Wheat Flour -> 6 Dumpling Wrappers (100) |
| Plating Station | `dish_plating` | no | 5 / 2 | 2 | a Dinner Plate + 3 to 4 ingredients -> one Feast meal (60), 12 meals |

The heat of the Brick Oven and the Deep Fryer is the Pressure Cooker's (`HeatedKitchenBlockEntity`: the block against the back or above, Create's Basin rule, looked at every 10 ticks); recipes carry `heat_requirement: heated`. The Plating Station's recipe type is `dish_plating` because `plating` already is the Bits and Bobs type. Recipes live in `recipe/<type>/culinary/` (generated by `gen_culinary_kitchen.py`; the numbers above and the lang text are copied by hand from its lists).

**Other recipe types used**: Create's Mechanical Press (`pressing/culinary/`: Risen Dough -> Pizza Base, Sweet Dough -> Pie Crust), the Pressure Cooker (`pressure_cooking/culinary/`, water, heated: Pasta, Ramen Noodles, Rice Noodles from 3 / 3 / 2 raw noodles, Cooked Rice from 3 Rice, Steamed Dumpling, Tomato Sauce from 2 Tomato + Onion), a furnace recipe (Clay Ball -> Dinner Plate).

**Items** (`Dishes`, table `DISHES` / `INGREDIENTS`): 45 dishes (plain foods in `culinary_foods`; Snack to Feast by nutrition; the 12 plated meals are 10 to 16 hunger) and 12 ingredients (item tag `culinary_ingredients`: 4 doughs, Pizza Base, Pie Crust, 3 raw noodles, Dumpling Wrapper, Tomato Sauce, Dinner Plate). Nothing turns a dish back into an ingredient; `check_food.py` ranks ingredients as rank 2 (like spices) and dishes as rank 3.

**Crafting**: Proofing Cabinet and Brick Oven are Frontier tier (Andesite Mechanism; planks / glass pane / casing and bricks / furnace), the Noodle Press too (Mechanical Press + Andesite Casing + mechanism), the Plating Station Brass (Precision Mechanism, Brass Sheets and Casing), the Deep Fryer Cast Iron (gated plates, which makes it Thermal-gated like the Pressure Cooker).

**Extras**: JEI categories `proofing`, `baking`, `frying`, `noodle_pressing`, `dish_plating` (`KitchenCategory.station`: the Pressure Cooker's page, heat bar only for the two heated machines) with info pages for the machines, the Dinner Plate, one for every dish and one for every ingredient; 7 advancements (`proofing_cabinet`, `brick_oven`, `pizza_night`, `deep_fryer`, `noodle_press`, `plating_station`, `chefs_special`).

**Checks**: `check_food.py` `food-kitchen` (Java tables, assets, tags, crafting recipe, every dish made by a recipe, Dinner Plate / Plant Oil present).

**Not verified**: all art (textures were checked on a contact sheet only, never in game), the machines in a real world (the shaft stays hidden below the body like the Pressure Cooker), Ponder (chat 6), Compressed twins (chat 5).
