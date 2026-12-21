# Trades (Workshop Machines)

<!-- tldr -->
**TL;DR** 60 new Workshop-base benches (42 Andesite / 9 Brass / 9 Bronze), each with its own recipe type and sinks, in 12 chats (plan memory `workshop-machines-plan`; chats 1 fibre and 2 leather built). Same machine base as the Workshop and Frontier 2 benches; the numbers are constants at the top of each generator.
- **Code**: `trades/` (hub `Trades`, one sub-holder per chat: `trades/fibre/Fibrecraft`, `trades/leather/Leathercraft`; shared `TradeBlock`, `TradeBlockEntity`, `TradeRecipe`), client `trades/client/TradesClient` (+ `trades/fibre/client/FibrecraftClient`, `trades/leather/client/LeathercraftClient`), JEI `compat/jei/trades/TradesJEI` (generic `compat/jei/frontier2/GridCategory`). Hooked from `Frontier` / `FrontierClient` / `FrontierJEI` with one line per method.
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
