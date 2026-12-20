# Culinary update ("A lot more foods and drinks")

<!-- tldr -->
**TL;DR** New crops, bakery / sweets / dairy / preserve machines, about 30 new drinks, a Food Factory Grand Multiblock and a Well Fed variety bonus, built in 6 sequential chats (plan: memory `culinary-plan`). Chat 1 (this guide so far): 10 new crops, the Tea Bush and Grape Trellis, spices and the Spice Rack, the Well Fed variety bonus and `tools/check_food.py`.
- **Code**: `culinary/` (hub `Culinary`; `crops/` `CulinaryCrops`, `CulinaryCropBlock`, `Perennials`, `PerennialBlock`, `CulinarySeedsLootModifier`, `CulinaryTrades`; `eating/` `WellFed`, `FoodTier`, `FoodEvents`; `spices/` `Spices`, `SpiceRackBlock`; `client/CulinaryClient`); JEI `compat/jei/culinary/CulinaryJEI`.
- **Generated (never hand-edit)**: `tools/culinary/gen_culinary_core.py` (textures, models, blockstates, loot, recipes, tags, lang), `gen_culinary_advancements.py` (`advancement/culinary/`); the shared table is `tools/culinary/culinary_table.py`. One run each leaves `git status` clean. Debarking recipes are `tools/frontier/gen_tanning.py`'s (jungle log and wood also give Cinnamon).
- **Rules**: no mixin, no new gate, Sonnet only. No recipe may turn food back into an ingredient and nothing but loot tables, grass drops and trades makes seeds or produce (`tools/check_food.py`, `food-source` / `food-loop`). Crops must stay `CropBlock` (plants) or `SweetBerryBushBlock` (Tea Bush, Grape Trellis) so the Crop Harvester / Planter and Create's Mechanical Harvester work.
- **Gotchas**: the Coffee Bush is Fluid Expansion II's (`fluids2/coffee`), not rebuilt; the planted block of every crop has no item (`check_assets.py` `NO_ITEM`); seeds count as natural sources in `check_progression.py`.
- **Start with**: "Chat 1 as built".
<!-- /tldr -->

## Chat plan (the saved plan lives in memory `culinary-plan`)

1. Foundation, crops, eating: built (below). 2. Bakery and kitchen (Proofing Cabinet, Brick Oven, Deep Fryer, Noodle Press, Plating Station). 3. Sweets, dairy, preserves (Confectionery Kettle, Ice Cream Churn, Cheese Cave, Pickling Crock, Canning Line). 4. Drinks (about 30 fluids, Tea Press, Withering Rack, Coffee Roaster, Espresso Machine, Cocktail Shaker). 5. Food Factory Grand Multiblock, Compressed / Supercompressed twins, dining decor, Pantry Cabinet. 6. Ponder, JEI categories, advancements, audit.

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

**Tags** (all written by `gen_culinary_core.py`): `culinary_foods` (edible produce and grapes; later chats append their foods), `culinary_seeds`, `culinary_spices`, `well_fed_ignored`.

**Extras**: JEI info pages `createevenmorerecipes.info.culinary.*` (seeds, food, tea_bush, grape_trellis, spices, spice_rack); advancement tree `culinary/` (9, root "Seeds of Flavour"); compost chances in `data_maps/item/compostables.json`.

**Safety script**: `tools/check_food.py` (in `check_all.py`): Java table versus `culinary_table.py`, block classes, blockstate ages / models / textures / loot / tags / lang of every plant, seeds / foods / spices in their tags, nutrition and saturation caps, and the recipe rules (`food-source`, `food-loop`, with ranks seed 0, produce 1, spice 2, prepared food 3). Later chats extend it with their machines and foods.

**Not verified**: visuals (all textures are generated pixel art, never seen in game), Well Fed in a real client, villager trades, the grass drop.
