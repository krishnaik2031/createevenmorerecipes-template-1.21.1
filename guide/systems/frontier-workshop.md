# Frontier + Workshop expansion

<!-- tldr -->
**TL;DR** Expansion of the pre-Bronze tiers (Frontier) and the Workshop machines in 7 chats (plan: memory `frontier-workshop-plan`, 34 features): fibre and early fluids (chat 1, built), textiles and Cobbler, gear and fletching, woodworks, mining and prospecting, tier twins, polish. Chat 1 adds 8 early fluids, Flax and Hemp, the Retting Tank and the Spinning Wheel.
- **Code**: `frontier2/` (hub `Frontier2`, one sub-holder per chat: `frontier2/fibre/Fibre`; fluids `Frontier2Fluids` is generated), client `frontier2/client/Frontier2Client`, JEI `compat/jei/frontier2/` (`Frontier2JEI`, generic `GridCategory`). Hooked from `Frontier` / `FrontierClient` / `FrontierJEI` with one line per method.
- **Generated (never hand-edit)**: `Frontier2Fluids.java`, fluid lang / tags: `tools/frontier2/gen_f2_core.py` from `f2_fluids.py` (also read by `tools/fluids/gen_fluid_textures.py`); everything else of a chat: `tools/frontier2/gen_f2_<chat>.py` (chat 1 `gen_f2_fibre.py`: textures, models, loot, recipes, tags, lang, advancements `frontier2/`); `f2_table.py` shares tables with the checks.
- **Rules**: pre-Bronze (Andesite Mechanism, no Bronze / Cast Iron / Steel / Thermal Mechanism in base recipes), no infinite metal, hand-copied numbers (lang and JEI quote the constants at the top of the generator), never re-register an id, enums append at the end.
- **Start with**: "Chat 1 as built".
<!-- /tldr -->

## Chat plan (the saved plan lives in memory `frontier-workshop-plan`)
1 foundation, 8 fluids, Flax / Hemp, Retting Tank, Spinning Wheel (built) - 2 textiles and Cobbler - 3 gear and fletching - 4 woodworks - 5 mining and prospecting - 6 tier twins - 7 polish (Ponder, JEI, advancements, audit).

## Chat 1 as built (Foundation, fluids, fibre)
**Fluids** (`f2_fluids.py`, all buckets, none placeable; each has a source and a sink in an existing machine, all recipes by `gen_f2_fibre.py`):

| fluid | made by | used by |
| :--- | :--- | :--- |
| Linseed Oil (F, V2) | Seed Oil Press: 1 Flax Seed = 60 mB | Mixer: 800 + 200 Turpentine = 1000 Lamp Oil; Loom `waterproof_canvas_linseed` (Canvas + 80 mB) |
| Tannin Liquor | Mixer, heated: 1000 Tannin = 500 | Tanning Vat: 2 Rabbit Hide + 50 mB or 3 Rotten Flesh + 125 mB = 1 Leather (60 / 120 ticks, half the time of Tannin; same leather per mB of Tannin) |
| Hide Glue (V4) | Mixer, heated: 2 Rabbit Hide or 3 Rotten Flesh + 250 mB Water = 250 | Spout: Piston + 100 mB = Sticky Piston |
| Molten Beeswax (345 K, V2) | Honey Extractor: 1 Honeycomb = 150 mB | Spout: Copper, Exposed, Weathered, Oxidized Copper block + 50 mB = the waxed block |
| Molten Tallow (F, 330 K, V2) | Mixer, heated: 2 Tallow = 200 | Spout: String + 100 mB = Candle |
| Lamp Oil (F) | Mixer (above) | Blaze Burner fuel: 100 mB = 600 ticks (`Fibre.LAMP_OIL_BURNER_TICKS`) |
| Pine Pitch (F, V4) | Mixer, heated: 3 Rosin + 1 Charcoal = 300 | Blaze Burner fuel: 100 mB = 1200 ticks |
| Retting Liquor (T) | Retting Tank | Sewage Digester (heated): 1000 = 200 Biogas + 350 Digestate |

Deviation from the plan: **Limewash was replaced by Pine Pitch** (FE2's `whitewash` / `lime_water` already do what Limewash would). Liquid fuels are registered in `Fibre.commonSetup` through `BurnerFluidFuel` (regular fuel only; the Extreme Blaze Burner never takes it).

**Crops** (`fibre/FibreCrops`, table mirrored by `f2_table.FIBRE_CROPS`; block `FibreCropBlock`, a copy of the Culinary crop block): `flax_plant` (`flax_seeds` -> `flax`, like wheat) and `hemp_plant` (`hemp_seeds` -> `hemp`, half speed). Ripe drops 2 to 3 produce and 1 to 2 seeds, unripe one seed; `minecraft:crops`, `maintains_farmland`, compostables. First seed: `CulinarySeedsLootModifier.wildSeeds()` now includes `FibreCrops.seeds()` (grass / ferns, 4%); farmers sell Flax Seeds at level 1 and Hemp Seeds at level 2 (`FibreTrades`). Seed oil: Flax Seed = 60 mB Linseed Oil, Hemp Seed = 50 mB Plant Oil (`recipe/oil_pressing/frontier2/`).

**Retting Tank** (`retting_tank`, Workshop base, `RettingTankBlock` / `RettingTankBlockEntity`; the plan said "event-driven timer": it is a kinetic Workshop machine instead, since the base already caches recipes and ticks only while running): 4 SU/RPM, layout `items(3, 9)` + 4000 mB input tank + one 2000 mB output tank. Recipe type `createevenmorerecipes:retting` (`RettingRecipe`: up to 6 item ingredients, 1 fluid in, 2 item results, 1 fluid out): 4 Flax or 4 Hemp + 500 mB Water -> 4 `retted_flax` / `retted_hemp` + 100 mB Retting Liquor, 400 ticks at 16 RPM. Frame = the Tanning Vat frame (generator reuses `gen_tanning.vat_frame`) with a green-brown water and an `agitator` partial. Crafting `PMP`/`SCS`/` B ` (iron plate, Andesite Mechanism, shaft, Andesite Casing, barrel).

**Spinning Wheel** (`spinning_wheel`, Workshop base): 4 SU/RPM, layout `items(4, 9)`, no fluids. Recipe type `createevenmorerecipes:spinning` (`SpinningRecipe`): 2 Retted Flax -> 3 `linen_thread` (80), 2 Retted Hemp -> 3 `hemp_twine` (80), 1 `#minecraft:wool` -> 2 `wool_yarn` (60). Crafting `STS`/`MCM`/` G ` (stick, string, Andesite Mechanism, Andesite Casing, iron gear). Partial `spinning_wheel/wheel` (a flat wheel spinning about Y with the shaft, not an upright wheel).
Sinks of the thread: Loom `weaving/frontier2/` `linen_canvas` (3 Linen Thread = 1 Canvas) and `hemp_rope` (4 Hemp Twine = 4 Rope, one more than 4 String). **Wool Yarn has no sink yet** (chat 2: cloth).

**Hooks**: `Frontier` (init / commonSetup / registerCapabilities / tabItems), `FrontierClient.init`, `FrontierJEI` (categories `retting`, `spinning` through `GridCategory`, info pages `createevenmorerecipes.info.frontier2.*`). Display Source on both machines (`Workshop.MACHINE_DISPLAY_SOURCE`). Item tag `frontier2_items`, `frontier2_buckets`. Advancements `frontier2/` (8: root "Cottage Industry" through Spun to Order, Drying Oil, Burning the Midnight Oil).
Checks touched: `check_assets.py` (fibre plants have no item), `check_progression.py` (fibre seeds and stalks are natural sources, via `f2_table.py`).

**Not verified**: visuals (all textures are generated, never seen in game), the machines in a real world, the grass drop and villager trades, Ponder (chat 7).
