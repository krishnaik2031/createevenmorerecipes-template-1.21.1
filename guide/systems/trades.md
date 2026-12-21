# Trades (Workshop Machines)

<!-- tldr -->
**TL;DR** 60 new Workshop-base benches (42 Andesite / 9 Brass / 9 Bronze), each with its own recipe type and sinks, in 12 chats (plan memory `workshop-machines-plan`; chats 1 fibre, 2 leather, 3 clay, 4 farm, 5 forage and 6 crafts built). Same machine base as the Workshop and Frontier 2 benches; the numbers are constants at the top of each generator.
- **Code**: `trades/` (hub `Trades`, one sub-holder per chat: `trades/fibre/Fibrecraft`, `trades/leather/Leathercraft`, `trades/clay/Claycraft`, `trades/farm/Farmcraft`, `trades/forage/Foragecraft`, `trades/crafts/Handicrafts`; shared `TradeBlock`, `TradeBlockEntity`, `TradeRecipe`), client `trades/client/TradesClient` (+ `trades/fibre/client/FibrecraftClient`, `trades/leather/client/LeathercraftClient`, `trades/clay/client/ClaycraftClient`, `trades/farm/client/FarmcraftClient`, `trades/forage/client/ForagecraftClient`, `trades/crafts/client/HandicraftsClient`), JEI `compat/jei/trades/TradesJEI` (generic `compat/jei/frontier2/GridCategory`). Hooked from `Frontier` / `FrontierClient` / `FrontierJEI` with one line per method.
- **Generated (never hand-edit)**: everything of a chat comes from `tools/trades/gen_trades_<chat>.py` (textures, models, blockstates, loot, recipes, tags, lang, advancements `trades/`); `tools/trades/trades_common.py` holds the advancement builder.
- **Rules**: tier gates (Andesite: Andesite Mechanism, no Bronze / Cast Iron / Steel / Blazesteel / Thermal; Brass: Precision Mechanism; Bronze: Thermal Mechanism + gated bronze), no infinite metal, hand-copied numbers (lang, JEI, this guide), one input / one recipe per machine (several outputs from one input need a filter slot), no `%` in lang text built by a generator (write "percent": the check wants `%%`).
- **Start with**: "Machine pattern", then the section of the chat you extend.
<!-- /tldr -->

## Machine pattern
A machine is: a tiny `TradeBlockEntity` subclass naming its recipe type (nested static class of the chat's holder), a `TradeRecipe` subclass (`super(TYPE, params, maxItemEntries, maxFluidIngredients)`; a repeated entry is a count), `WorkshopMachines.register(id, p -> new TradeBlock(p, () -> Holder.ID.type().get()), XBE::new, WorkshopMachines.properties(colour))` (self-reference through the qualified holder name, a lambda cannot name its own field), `armPoint`, `stress` and Display Source in the holder's `commonSetup`, `registerCapabilities`, a partial in the chat's client class (`SpinningPartRenderer`), a JEI category in `TradesJEI` and a generator row. The hub gets ONE line per method per chat. Layouts (`MachineLayout`) are constants of the holder: `items(in, 9)`, `.withInputTank(2000)` for water benches. Crafting is the Frontier 2 shape `XMX / SCS / P P` (Andesite Mechanism, Shaft, Andesite Casing, iron plate; X names the bench).

## Chat 1 as built (Fibre)
Holder `trades/fibre/Fibrecraft`, generator `tools/trades/gen_trades_fibre.py` (constants at its top, mirrored by `Fibrecraft`, `FishingNetItem`, `SafetyNetBlock`). All six benches are Andesite tier, plain (no Compressed twin yet: chat 11), 4 SU/RPM (the Fulling Mill 6), 9 output slots.

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Wool Carder (X = shears) | `carding` | 2 in | any wool (`#minecraft:wool`) -> 4 Wool Roving (60 ticks) |
| Fulling Mill (cauldron) | `fulling` | 3 in + 2000 mB water | 1 Wool Cloth + 100 mB water -> 2 Felt (80); 2 Wool Roving + 100 mB water -> 1 Felt (60) |
| Knitting Frame (iron bars) | `knitting` | 3 in | 3 Wool Yarn + Felt -> Knit Cap (80); 4 Yarn + String -> Scarf (100); 2 Yarn + Leather Strap -> Knit Socks (60) |
| Dye Trough (bucket) | `dyeing` | 3 in + 2000 mB water | 8 White Wool + 1 dye + 250 mB water -> 8 coloured wool (100); same with White Felt -> coloured Felt; 15 colours each |
| Sailmaker's Bench (Canvas) | `sailmaking` | 3 in | 2 Sailcloth + Rope -> 4 `create:white_sail`; 4 Waterproof Canvas + 2 Sticks -> 4 Canvas Tents; 2 Waterproof Canvas + String -> 6 Awnings; 2 Canvas + 2 Sticks -> 6 Windmill Sails; 2 Canvas + Tarred Rope -> 4 Canvas Tarps |
| Net Maker (Netting) | `net_making` | 3 in | 3 Hemp Twine -> 4 Netting (60); 4 Netting + 2 Rope -> Fishing Net (100); 6 Rope -> 4 Cargo Nets (80); 6 Netting + 2 Tarred Rope -> Safety Net (140) |

- **Spinning Wheel**: `spinning/trades/wool_roving` (1 Roving -> 1 Wool Yarn, 40 ticks). A wool carded first gives 4 Yarn instead of 2.
- **Dye Trough vs the Industry III Dye Vat**: the Vat (HALL multiblock) makes mordant wool; the Trough dyes plain vanilla wool and our Felt, so no recipe overlaps.
- **Items**: Wool Roving, Felt, Knit Cap / Scarf / Knit Socks (`KnitwearItem implements Equipable`: right-click or the slot wears it, drawn as its item model, no armor value; in the item tag `minecraft:freeze_immune_wearables`, so powder snow does not freeze the wearer; replaces the plan's Mittens, there is no hand slot), Fishing Net (`FishingNetItem`, 64 durability, 40 tick cooldown: right-click water rolls `FisherLoot` with the bait-less odds 85 / 10 / 5; replaces the plan's Fisher net upgrade, which has no clean hook).
- **Decor**: 16 Felt blocks (`<colour>_felt`, White by crafting 2x2 Felt -> 4, the rest 1 White Felt + dye shapeless or at the Trough), Canvas Tarp (`CarpetBlock`), Cargo Net (`LadderBlock`, in `minecraft:climbable`), Safety Net (`SafetyNetBlock extends ShapedBlock`: 6 px sheet, `fallOn` takes 20 percent of the fall damage like a hay bale). Wool-like blocks are flammable.
- **Extras**: JEI categories `carding`, `fulling`, `knitting`, `dyeing`, `sailmaking`, `net_making` (generic grid) and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; advancements `trades/` (14, root = any of the six benches); item tag `trades_items`.
- **Not verified**: visuals (every texture and the six models are generated, never seen in game), a real powered run of each bench, worn knitwear in game, the Fishing Net on water, Ponder (chat 12).

## Chat 2 as built (Leather and woodcraft)
Holder `trades/leather/Leathercraft`, client `trades/leather/client/LeathercraftClient`, generator `tools/trades/gen_trades_leather.py` (constants at its top, mirrored by `Leathercraft`). Six Andesite benches, plain (no twin yet: chat 11), 4 SU/RPM (the Hide Scraper 6), crafting `XMX`/`SCS`/`P P` with X = leather / flint / bamboo / feather / barrel / glass pane. The plan's Saddle and Lead are NOT here: the Tanning Vat makes the Saddle and the Loom the Lead.

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Saddler's Bench | `saddlery` | 3 in | 3 Leather + 4 Leather Strap -> Leather Horse Armor (120); Strap + Paper + Ink Sac -> Name Tag (60); 2 Leather + 4 Stick + Strap -> Saddle Rack (100) |
| Hide Scraper | `fleshing` | 1 in | Rabbit Hide -> Scraped Hide + Fat Scrap (50) |
| Basket Weaver's Bench | `basket_weaving` | 3 in | 3 Bamboo -> 4 Wicker Strip (60); 4 Strip -> 2 Wicker Weave (80); 5 Strip + String -> Wicker Basket (120) |
| Brush Maker | `brush_making` | 3 in | 3 Hemp Twine -> 2 Bristle Tuft (40); Tuft + Copper Ingot + Stick -> Brush (80); 3 Tuft + 2 Stick -> Broom (100); 4 Tuft + 2 String -> 2 Bristle Mat (80) |
| Wheelwright's Bench | `wheelwrighting` | 3 in | 4 `#planks` + 2 Stick -> Wooden Wheel (100); Wheel + 2 `#c:nuggets/iron` -> Shod Wheel (80); Wheel + 2 Stick -> Cart Wheel (80); Shod Wheel + 2 `#c:plates/iron` + 3 Stick -> Wheelbarrow (140) |
| Lampwright's Bench | `lampwrighting` | 3 in | Torch + 4 Iron Nugget + Glass Pane -> Lantern (80); Soul Torch the same -> Soul Lantern (80); 3 Paper + Tallow Candle + Stick -> 2 Paper Lantern (100); Tallow Candle + 4 Iron Nugget + Glass Pane -> Candle Lantern (100) |

- **Sinks on other machines** (generator-owned): `tanning/trades/leather_from_scraped_hide` (Scraped Hide + 50 mB Tannin -> Leather, 80; a plain Rabbit Hide needs 2) and `rendering/trades/tallow_from_fat_scrap` (2 Fat Scrap + 100 mB water -> 1 Tallow, heated, 100). Nothing turns Leather back into hide or scraps (no loops). A Scraped Hide -> parchment line is a reserve idea for the Scribe's Desk (chat 6).
- **Items**: Wicker Strip, Bristle Tuft, Scraped Hide, Fat Scrap, Wooden Wheel, Shod Wheel (all plain items; the Wheelbarrow is the Homestead item, now also made at the bench).
- **Decor** (nine blocks, `ShapedBlock` boxes except where noted): Wicker Weave (cube), Wicker Basket, Bristle Mat (`CarpetBlock`), Broom, Cart Wheel (lies flat), Saddle Rack, Hide Rack, Paper Lantern (light 14), Candle Lantern (light 12, cutout glass). Wood-like ones are in `mineable/axe`; wicker, mat, broom and paper are flammable.
- **Extras**: JEI categories `saddlery`, `fleshing`, `basket_weaving`, `brush_making`, `wheelwrighting`, `lampwrighting` and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; 14 more advancements `trades/` (children of `trades/root`).
- **Not verified**: visuals (all textures, the six bench models and the nine decor models are generated, never seen in game), powered runs of the benches, the Tanning / Rendering Vat recipes in game, Ponder (chat 12).

## Chat 3 as built (Clay and stone)
Holder `trades/clay/Claycraft` (the ware blocks are registered in a loop: `WARE` map `<finish>_<shape>`), client `trades/clay/client/ClaycraftClient`, generator `tools/trades/gen_trades_clay.py` (constants at its top, mirrored by `Claycraft`; run after the leather one). Six Andesite benches, plain (no twin yet: chat 11), 4 SU/RPM (Brick Press and Stone Carver 6), crafting `XMX`/`SCS`/`P P` with X = clay ball / bowl / brick / mud / amethyst shard / stone bricks. The Glaze Mill and the Cob Mixer have a 2000 mB water tank (`WET_LAYOUT`).

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Potter's Wheel | `potting` | 3 in | 3 Clay Ball -> Unfired Pot (80); 5 Clay Ball -> Unfired Urn (120); 2 Clay Ball + Clay Slip -> Unfired Jug (80) |
| Glaze Mill | `glaze_milling` | 3 in + water | Clay Ball + 100 mB -> 2 Clay Slip (50); Glass -> 2 Glass Frit (60); 2 Frit + Moss Block / Lapis / 2 Bone Meal + 100 mB -> 4 Celadon / Cobalt / Ash Glaze (100) |
| Brick Press | `brick_pressing` | 3 in | 3 Clay Ball -> 4 Green Brick (60); 3 Fireclay Ball -> 4 Green Firebrick (80); 2 Clay Ball + Slip -> 4 Green Roof Tile (60); 4 Roof Tile -> 2 Clay Roof Tiles (60) |
| Cob Mixer | `cob_mixing` | 3 in + water | 3 Clay Ball + 2 `#c:sands` + 2 Wheat + 200 mB -> 4 Cob Lump (80); 4 Lump -> 2 Cob (60); 2 Lump + 2 Wicker Strip + 100 mB -> 2 Wattle and Daub (80) |
| Mosaic Tile Cutter | `mosaic_cutting` | 3 in | Terracotta / Ceramic Tile / Glass -> 4 Terracotta / Ceramic Tesserae / Smalti (60); 4 of one kind -> 2 mosaic block (80); 2 Ceramic Tesserae + 2 Smalti -> 2 Harlequin Mosaic (100) |
| Stone Carver | `stone_carving` | 3 in | 2 Ashlar -> 2 Stone Column (80); Ashlar + Charcoal -> Carved Relief (100); Ashlar + Stick -> 4 Stone Baluster (60); 3 Ashlar + 2 Flint -> Gargoyle (160) |

- **Pottery Kiln sinks** (generator-owned `kiln_firing/trades/`, 100 ticks): `unfired_<shape>` -> `clay_<shape>`; with `glaze_celadon` / `glaze_cobalt` / `glaze_ash` in the glaze slot -> `celadon_` / `cobalt_` / `ash_<shape>` (the kiln's "glaze wins" rule); Green Brick -> Brick, Green Firebrick -> Firebrick, Green Roof Tile -> Roof Tile. The 16 colour glazes of the kiln guide are untouched. A Brick Press brick (3 clay -> 4) beats the kiln's clay ball -> brick (1:1); no metal, no loop.
- **Items** (all plain): Unfired Pot / Urn / Jug, Clay Slip, Glass Frit, the three glazes, Green Brick / Firebrick / Roof Tile, Roof Tile, Cob Lump, Terracotta / Ceramic Tesserae, Smalti.
- **Decor** (25 blocks): 12 ware blocks (`ShapedBlock`, three shapes x clay / celadon / cobalt / ash, one texture per finish), Clay Roof Tiles + stairs + slab (stonecutter and crafting), Cob, Wattle and Daub, four mosaics (cubes), Stone Column (`RotatedPillarBlock`), Carved Relief, Gargoyle and Stone Baluster (`ShapedBlock`, Ashlar texture). Pickaxe except Cob / Wattle (shovel). Chat 11's "Potter's decor" and "Cob and Wattle" sets extend these (walls, stairs, slabs), do not redo them.
- **Extras**: JEI categories `potting`, `glaze_milling`, `brick_pressing`, `cob_mixing`, `mosaic_cutting`, `stone_carving` and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; 14 more advancements `trades/` (children of `trades/root`).
- **Not verified**: visuals (all textures, the six bench models and the 25 decor models are generated, never seen in game), powered runs, the kiln recipes with a glaze in a real kiln, Ponder (chat 12).

## Chat 4 as built (Bone and farm)
Holder `trades/farm/Farmcraft`, client `trades/farm/client/FarmcraftClient`, generator `tools/trades/gen_trades_farm.py` (constants at its top, mirrored by `Farmcraft`; run after the clay one). Five Andesite benches plus the first Bronze bench, plain (no twin yet: chat 11), 4 SU/RPM (Bone Mill and Hay Baler 6, Bronze Rendering Vat 8), crafting `XMX`/`SCS`/`P P` with X = bone / flint / wooden hoe / shears / hay block. The Bone Mill has a 2000 mB water tank, the Bronze Rendering Vat 4000 mB.

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Bone Mill | `bone_milling` | 3 in + water | Bone -> 4 Bone Meal (60); 2 Bone Meal + Charcoal -> 2 Bone Char (80); 4 Bone Meal + 100 mB -> Bone Glue (100); Bone Char + 50 mB -> 2 Black Dye (60) |
| Horner's Bench | `horn_working` | 3 in | Bone + Flint -> 4 Bone Button (40); Bone + Iron Nugget -> 2 Bone Hook (60); 2 Bone + Stick -> Bone Comb (60); 4 Button -> 2 Bone Inlay (80); 2 Hook + Comb + 2 Stick -> Coat Rack (100) |
| Thresher | `threshing` | 3 in | 2 Wheat -> 3 Straw + Wheat Seeds (60); Hay Block -> 6 Straw + 2 Seeds (80); 3 Dead Bush -> 2 Straw (50) |
| Chaff Cutter | `chaff_cutting` | 3 in | 2 Straw -> 3 Chaff (40); Hay Block -> 8 Chaff (60); 3 Chaff + Carrot / Beetroot / Apple -> 3 Animal Fodder (80) |
| Hay Baler | `hay_baling` | 3 in | 6 Straw -> Straw Bale (80); 6 Fodder -> Fodder Bale (80); 4 Straw + 2 Wicker Strip -> 4 Thatch (100); 4 Fodder + Hemp Twine -> Feed Sack (100) |
| Bronze Rendering Vat (Z) | `bronze_rendering` | 3 in + 4000 mB water | 4 Bone + 200 mB -> 3 Tallow + Bone Glue (120); 6 Fat Scrap + 200 mB -> 4 Tallow (100); 8 Rotten Flesh + 200 mB -> 3 Tallow (100) |

- **Bronze bench**: crafted `PMP`/`SRS`/`PCP` = gated bronze plates, Thermal Mechanism, Shaft, the Rendering Vat, Bronze Casing. It heats itself (no burner under it) and beats the Rendering Vat's rate (2 Fat Scrap per Tallow there, 1.5 here). Its outputs are not metal and nothing feeds back.
- **Sink on the Mixer** (generator-owned): `mixing/trades/hide_glue_from_bone_glue` (2 Bone Glue + 250 mB water, heated -> 250 mB Hide Glue). Compost entries (data map `neoforge/data_maps/item/compostables.json`): Straw and Chaff 0.3, Fodder 0.5, Bone Char 0.3. Bone Char's other sink is black dye (the Dye Trough and dye recipes). Wicker Strip finally has a sink (Thatch).
- **Items**: Bone Char, Bone Glue, Bone Button, Bone Hook, Bone Comb, Straw, Chaff (plain) and Animal Fodder (`FodderItem`: right-click an animal; an adult that can breed goes into love mode, a baby ages up like vanilla feeding; one Fodder per animal; the Feeding Trough does not take it because it asks `Animal.isFood`).
- **Decor** (five blocks): Straw Bale and Fodder Bale (`HayBlock`, rotated pillars, `mineable/hoe`), Bone Inlay (cube, pickaxe), Coat Rack (`ShapedBlock`, axe), Feed Sack (`ShapedBlock`, hoe). Thatch (+ stairs, slab) is the Frontier 2 Woodworks block (a duplicate id would crash the registry), the Hay Baler only adds a second recipe for it.
- **Extras**: JEI categories `bone_milling`, `horn_working`, `threshing`, `chaff_cutting`, `hay_baling`, `bronze_rendering` and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; 13 more advancements `trades/` (children of `trades/root`).
- **Not verified**: visuals (all textures, the six bench models and the decor models are generated, never seen in game), powered runs, Animal Fodder on a live animal, the Bronze vat's crafting in a client, Ponder (chat 12).

## Chat 5 as built (Food, forest and fowl)
Holder `trades/forage/Foragecraft`, client `trades/forage/client/ForagecraftClient`, generator `tools/trades/gen_trades_forage.py` (constants at its top, mirrored by `Foragecraft`; run after the farm one). Six Andesite benches, plain (no twin yet: chat 11), 4 SU/RPM (Cane Crusher 6), crafting `XMX`/`SCS`/`P P` with X = sugar cane / barrel / cauldron / feather / string / fishing rod. A bench has item outputs only (`TradeRecipe` has no fluid results), so the Sap Boiler outputs Maple Sugar.

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Cane Crusher | `cane_crushing` | 3 in + 2000 mB water | 3 Sugar Cane + 50 mB -> 4 Sugar + Bagasse (80); 4 Bagasse + 50 mB -> 3 Paper (60); 4 Bamboo -> Bagasse (60) |
| Silage Clamp | `ensiling` | 3 in + 2000 mB water | 6 Chaff / 6 Bran / 6 Kelp + 100 mB -> 4 Silage (200) |
| Sap Boiler | `sap_boiling` | 3 in + 4000 mB Tree Sap | 500 mB sap + Bagasse -> 2 Maple Sugar (200); 500 mB sap + Charcoal -> 3 (300) |
| Dovecote | `pigeon_keeping` | 3 in + 1000 mB water | 4 Wheat Seeds + 50 mB -> 2 Feather + Droppings (200); 4 Beetroot Seeds -> Egg + Droppings (200); 2 Fodder -> 2 Feather + Egg (250) |
| Flour Bolter | `bolting` | 3 in | 2 Wheat Flour (`create:wheat_flour`) -> White Flour + Bran (80) |
| Fish Weir | `weiring` | 3 in + 4000 mB water | 2 Chaff -> Cod, 2 Bran -> Salmon, 3 Kelp -> Tropical Fish (200 mB, 400); 2 Silage -> Cod + Salmon (300 mB, 500) |

- **VERIFY results**: Guano already exists (Nature fertilizer, Composter Drum), so the Dovecote makes Feathers, Eggs and the new Pigeon Droppings (compost only); Maple Syrup already comes from the Evaporating Pan (Tree Sap -> Syrup -> Mixer sugar, about 1.6 Sugar per 1000 mB), the Sap Boiler gives about 4 per 1000 mB but costs a fuel item; the Mechanical Fisher stays the free catcher (the Fish Weir costs bait, no area scan); Wheat Flour was only Create's item (no White Flour or Bran before).
- **Items**: Bagasse (fuel 200 ticks, Block 1800 via `furnace_fuels.json`), Maple Sugar, Silage (`FodderItem` like Animal Fodder: love mode or baby growth), White Flour, Bran, Pigeon Droppings; compost entries Bagasse 0.3, Silage 0.5, Bran 0.3, Droppings 0.5.
- **Sinks** (generator-owned): Hay Baler `hay_baling/trades/silage_bale` (6 Silage); crafting `crafting/trades/` (3 White Flour -> 2 Bread, Maple Sugar -> Sugar, 9 <-> block for Maple Sugar and Bagasse).
- **Decor** (four blocks): Silage Bale (`HayBlock`, `mineable/hoe`), Bagasse Block (hoe), Maple Sugar Block (pickaxe), Weir Stakes (`ShapedBlock`, axe).
- **Extras**: JEI categories `cane_crushing`, `ensiling`, `sap_boiling`, `pigeon_keeping`, `bolting`, `weiring` and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; 11 more advancements `trades/`.
- **Not verified**: visuals (textures and the six bench models are generated, never seen in game), powered runs, Tree Sap piped into the Sap Boiler, Silage on a live animal, Ponder (chat 12).

## Chat 6 as built (Crafts)
Holder `trades/crafts/Handicrafts`, client `trades/crafts/client/HandicraftsClient`, generator `tools/trades/gen_trades_crafts.py` (constants at its top, mirrored by `Handicrafts`, `ClockworkTimerBlockEntity`, `ScytheItem`, `BillhookItem`, `PitchforkItem`, `PocketWatchItem`; run after the forage one). Five Andesite benches plus the first Brass bench, plain (no twin yet: chat 11), 4 SU/RPM (Wax Press and Toolwright's Bench 6, Watchmaker's Bench 2), crafting `XMX`/`SCS`/`P P` with X = candle / honeycomb / glass bottle / grindstone / book. The Tincture Press has a 2000 mB water tank.

| Bench | Type | Layout | Recipes |
|---|---|---|---|
| Candle Dipper | `candle_dipping` | 3 in | 2 Rendered Tallow + String -> 5 Tallow Candle (80); 2 Tallow or 2 Beeswax + String -> 5 Candle (80); 2 Paraffin Wax + String -> 9 Paraffin Candle (100) |
| Wax Press | `wax_pressing` | 3 in | 2 Honeycomb -> 3 Beeswax (80); Honeycomb Block -> 6 (100); 4 copper blocks / cut copper (any of the 4 stages) + Beeswax -> 4 waxed (60) |
| Tincture Press | `tincture_pressing` | 3 in + 2000 mB water | 4 Dried Herbs + 100 mB -> 2 Herbal Tincture (100); 4 small flowers + 100 mB -> 1 (120); Tincture + Rendered Tallow -> 3 Herbal Poultice (80); Tincture + 2 Glow Berries + Beeswax -> 3 Miners Salve (100) |
| Toolwright's Bench | `toolwrighting` | 3 in | Scythe: 3 Copper Ingot + 2 Stick + Hemp Twine (120); Billhook: 2 Ingot + Stick + Leather Strap (100); Pitchfork: 3 Ingot + 2 Stick + Rope (100) |
| Scribe's Desk | `scribing` | 3 in | Scraped Hide -> 2 Parchment (60); Feather -> Quill (40); Glass Bottle + 2 Black Dye -> Ink Pot, Glass Bottle + Ink Sac -> 2 Ink Pot (60); 2 Parchment + Stick + Ink Pot -> 2 Scroll (80); 3 Parchment + Quill + Ink Pot -> Book and Quill (140) |
| Brass Watchmaker's Bench (B) | `watchmaking` | 3 in | 2 Brass Gear + 2 Brass Nugget -> Watch Movement (160); Movement + Brass Sheet + Glass Pane -> Pocket Watch (120); Movement + Gold Ingot + Redstone -> Clock (100); Movement + Brass Casing + 2 Redstone -> Clockwork Timer (160) |

- **VERIFY results**: Tallow Candle and Paraffin Candle already existed (crafting), so the Dipper is a faster second route; Bandage (Compounding), Herbal Poultice and Miners Salve (crafting with Rendered Tallow) exist, the Tincture Press adds a Tincture route to the two latter, not to the Bandage; no ink, quill, scroll, scythe, billhook, pitchfork or pocket watch existed (Tower Clock, Shift Timer and Clockwork Spring are different things); Copper Tools exist (`CopperTools.TIER`), so the three new tools reuse the Copper tier without oxidation.
- **Brass bench**: crafted `BMB`/`SXS`/`BCB` = `#c:plates/brass`, Create's Precision Mechanism, Shaft, a Clock, Brass Casing (no Bronze, no Thermal Mechanism). Its outputs are not metal and nothing feeds back.
- **Items**: Beeswax, Herbal Tincture, Parchment, Quill, Ink Pot, Scroll, Watch Movement (plain), Pocket Watch (`PocketWatchItem`: right-click shows "Day N, HH:MM" in the action bar, 20 tick cooldown), Scythe (`ScytheItem extends HoeItem`, Copper tier: right-click a ripe `CropBlock` cuts and replants every ripe crop in the 3x3, 1 durability each; else tills), Billhook (`AxeItem`, leaves and vines at speed 8), Pitchfork (`ShovelItem`, every `HayBlock` at speed 10). Tagged `minecraft:hoes` / `axes` / `shovels`.
- **Clockwork Timer** (`ClockworkTimerBlock extends HorizontalKineticBlock`, `ClockworkTimerBlockEntity extends KineticBlockEntity`, own BE type, 1 SU/RPM, `ShaftRenderer` + `SingleAxisRotatingVisual` like the Whetstone Bench): one counter per timer, a pulse of 2 ticks every `1280 / RPM` ticks (at least 4), `powered` state, redstone 15 (direct too), comparator = progress 0 to 15 (neighbour update only when it changes). No scans.
- **Decor** (three blocks): Beeswax Block (cube), Hanging Scroll and Tool Rack (`ShapedBlock`, fixed shape). Crafting sinks: `crafting/trades/` (Beeswax Block 9, Hanging Scroll = 2 Scroll + Stick, Tool Rack).
- **Extras**: JEI categories `candle_dipping`, `wax_pressing`, `tincture_pressing`, `toolwrighting`, `scribing`, `watchmaking` and info pages `createevenmorerecipes.info.trades.*`; Display Source on every bench; 13 more advancements `trades/`.
- **Reserve** (chat 8 and later): Parchment, Ink Pot and Quill are the inputs of the Bookbinder; Watch Movement of the Tally Counter / Cam Sequencer; Beeswax has sinks in the Dipper, waxing and the salve.
- **Not verified**: visuals (textures, the six bench models, the timer model and the decor models are generated, never seen in game), powered runs, the Timer's pulses and comparator in a client, the Scythe on a live field, Ponder (chat 12).
