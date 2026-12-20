# Frontier + Workshop expansion

<!-- tldr -->
**TL;DR** Expansion of the pre-Bronze tiers (Frontier) and the Workshop machines in 7 chats (plan: memory `frontier-workshop-plan`, 34 features): fibre and early fluids (chat 1, built), textiles and Cobbler (chat 2, built), gear and fletching, woodworks, mining and prospecting, tier twins, polish. Chat 1 adds 8 early fluids, Flax and Hemp, the Retting Tank and the Spinning Wheel; chat 2 adds cloth, the Rope Walk, textile decor, the Cobbler's Bench and Hardened Leather armor.
- **Code**: `frontier2/` (hub `Frontier2`, one sub-holder per chat: `frontier2/fibre/Fibre`, `frontier2/textile/Textile`; fluids `Frontier2Fluids` is generated), client `frontier2/client/Frontier2Client`, JEI `compat/jei/frontier2/` (`Frontier2JEI`, generic `GridCategory`). Hooked from `Frontier` / `FrontierClient` / `FrontierJEI` with one line per method.
- **Generated (never hand-edit)**: `Frontier2Fluids.java`, fluid lang / tags: `tools/frontier2/gen_f2_core.py` from `f2_fluids.py` (also read by `tools/fluids/gen_fluid_textures.py`); everything else of a chat: `tools/frontier2/gen_f2_<chat>.py` (chat 1 `gen_f2_fibre.py`: textures, models, loot, recipes, tags, lang, advancements `frontier2/`; chat 2 `gen_f2_textile.py`, run after it: it appends to `frontier2_items`; advancement trees go through `f2_common.build_advancements`); `f2_table.py` shares tables with the checks.
- **Rules**: pre-Bronze (Andesite Mechanism, no Bronze / Cast Iron / Steel / Thermal Mechanism in base recipes), no infinite metal, hand-copied numbers (lang and JEI quote the constants at the top of the generator), never re-register an id, enums append at the end.
- **Start with**: "Chat 1 as built", "Chat 2 as built".
<!-- /tldr -->

## Chat plan (the saved plan lives in memory `frontier-workshop-plan`)
1 foundation, 8 fluids, Flax / Hemp, Retting Tank, Spinning Wheel (built) - 2 textiles and Cobbler (built) - 3 gear and fletching - 4 woodworks - 5 mining and prospecting - 6 tier twins - 7 polish (Ponder, JEI, advancements, audit).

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
Sinks of the thread: Loom `weaving/frontier2/` `linen_canvas` (3 Linen Thread = 1 Canvas) and `hemp_rope` (4 Hemp Twine = 4 Rope, one more than 4 String). Wool Yarn weaves into Wool Cloth (chat 2).

**Hooks**: `Frontier` (init / commonSetup / registerCapabilities / tabItems), `FrontierClient.init`, `FrontierJEI` (categories `retting`, `spinning` through `GridCategory`, info pages `createevenmorerecipes.info.frontier2.*`). Display Source on both machines (`Workshop.MACHINE_DISPLAY_SOURCE`). Item tag `frontier2_items`, `frontier2_buckets`. Advancements `frontier2/` (8: root "Cottage Industry" through Spun to Order, Drying Oil, Burning the Midnight Oil).
Checks touched: `check_assets.py` (fibre plants have no item), `check_progression.py` (fibre seeds and stalks are natural sources, via `f2_table.py`).

**Not verified**: visuals (all textures are generated, never seen in game), the machines in a real world, the grass drop and villager trades, Ponder (chat 7).

## Chat 2 as built (Textiles and Cobbler)
Holder `frontier2/textile/Textile` (one line per hub method in `Frontier2`, plus `Frontier2.register(bus)` for the armor material, hooked from `Frontier.register`); client `textile/client/TextileClient` (partials `rope_walk/hook`, `cobbler_bench/stitcher`); generator `tools/frontier2/gen_f2_textile.py` (the numbers are constants at its top, quoted by lang and JEI).

**Cloth** (Loom, `weaving/frontier2/`): 2 Linen Thread = Linen Cloth (40 ticks), 2 Hemp Twine = Hemp Cloth (40), 3 Wool Yarn = Wool Cloth (50, the sink of Wool Yarn), 2 Hemp Cloth + 100 mB Linseed Oil = Sailcloth (80). Linen Cloth + 50 mB Antiseptic = 2 Bandages (`compounding/frontier2/bandage_linen`).

**Rope Walk** (`rope_walk`, Workshop base, 4 SU/RPM, `items(3, 9)` + 2000 mB input tank; recipe type `createevenmorerecipes:rope_walking`, `RopeWalkRecipe`, up to 9 entries because a repeated entry is a count): 3 Hemp Twine = 4 Rope (80; the Loom needs 4 Twine), 8 Rope = Rope Coil (100), 4 Rope + 100 mB Pine Pitch = 4 Tarred Rope (160). Crafting `RMR`/`SCS`/`P P` (Rope, Andesite Mechanism, shaft, Andesite Casing, iron plate). Rope Coil turns back into 8 Rope by crafting (shapeless). Rope Ladder: 7 Rope = 3 (vanilla `LadderBlock`, in `minecraft:climbable`, model parent `block/ladder`).

**Decor**: 16 Curtains (`CurtainBlock`: 2 px panel on the far side of the block, facing = the player's facing, no collision) and 16 Rugs (vanilla `CarpetBlock`) per dye, Hammock and Bunting (`AxisDecorBlock`, axis = player's facing axis). White ones are crafted (6 Linen Cloth = 3 Curtains, 3 Wool Cloth = 2 Rugs, `T T`/`SSS` Tarred Rope + Sailcloth = Hammock, `TLT` Hemp Twine + Linen Cloth = 2 Bunting); the other 15 colours are shapeless `#createevenmorerecipes:curtains` / `rugs` (own item tags) + the vanilla dye. No Sable concern (no position-vs-entity checks).

**Cobbler's Bench** (`cobbler_bench`, Workshop base, 4 SU/RPM, `items(4, 9)`; type `createevenmorerecipes:cobbling`, `CobblingRecipe`, up to 12 entries): 1 Leather = 4 Leather Straps (60), 2 Straps + Iron Nugget = Leather Belt (80), armor pieces below. Crafting `LML`/`SCS`/`P P` (Leather, Andesite Mechanism, ...). The plan's saddle is NOT here: `recipe/tanning/saddle.json` already exists.

**Hardened Leather** (item): Tanning Vat, Leather + 100 mB Tannin Liquor, 160 ticks. Armor material `hardened_leather` (registered by `Textile.register`): helmet 2, chestplate 5, leggings 4, boots 2 (body 5), durability factor 14 (iron 15), enchantability 12, no toughness; repair item Hardened Leather. Pieces at the Cobbler (Hardened Leather + Straps + lining): helmet 5 + 1 + 1 Linen Cloth, chestplate 8 + 2 + 2 Wool Cloth, leggings 7 + 2 + 1 Linen Cloth, boots 4 + 1 + 1 Wool Cloth. Item art and the armor layers are the vanilla leather art recoloured from the client jar by the generator (`workshop_common.recolour`); the enchantable and `trimmable_armor` tags get the four pieces.

**Hooks and extras**: JEI categories `rope_walking`, `cobbling` (`GridCategory`), info pages for both machines and every item / block group; Display Source on both machines; advancements `frontier2/` (10 more: Woven Goods ... Tough as Old Boots). `Frontier2JEI` info keys `createevenmorerecipes.info.frontier2.*`.

**Not verified**: visuals (textures, models, curtains / hammock / bunting shapes and the two machine models are generated and never seen in game), armor layers on a player, Ponder (chat 7). Tarred Rope has one sink (Hammock); chat 3 (Waterskin, Satchel, Quiver) will use Leather Straps and Belts.
