# Steel Variants

<!-- tldr -->
**TL;DR** Side-grades of Steel and Cast Iron (no new tier): Stainless (older), Electrical, Weathering and Armour Steel, White Iron, Silal. 60 features in 10 chats (plan memory `steel-variants-plan`); chat 1 built (alloys, Alloy Annealer, signature parts, six casing + decor sets, advancement tab, JEI).
- **Code**: `steelvariants/` (`SteelVariants`, `AlloyAnnealerBlockEntity`, `AnnealingRecipe`, `AlloyEncased*Block`), client `steelvariants/client/SteelVariantsClient`, JEI `compat/jei/SteelVariantsJEI`.
- **Generated**: alloys by `tools/alloys/gen_alloy_{assets,recipes,polish}.py`; everything else by `tools/steelvariants/gen_steel_variants.py` (run after them).
- **Rules**: never more ingots out than in; inputs use `gated/` tags; all Thermal gated; no part turns back into metal.
<!-- /tldr -->

## Alloys
`UtilityMetal` entries (full hardware set, storage blocks, `c:` and `gated/` tags), Alloy Hearth, superheated, 3 + 1 -> 4:

| Alloy | Recipe | Perk (for later chats) |
|---|---|---|
| Stainless Steel (older) | 2 Steel + Copper + Zinc | clean, acid-proof, food-grade |
| Electrical Steel | 3 Steel + Ferrosilicon | magnetic |
| Weathering Steel | 3 Steel + Copper | patina, outdoor |
| Armour Steel | 3 Steel + Nichrome | shock and blast |
| White Iron | 3 Cast Iron + Nichrome | abrasion, grinding |
| Silal | 3 Cast Iron + Ferrosilicon | holds heat |

The plan said Nickel for Armour Steel and White Iron; the mod has no Nickel Ingot of its own (only Immersive Engineering / Thermal), so Nichrome is used.

## Alloy Annealer and signature parts (chat 1)
Workshop-base bench (`TradeBlock` / `TradeBlockEntity`, shaft from below, 6 SU/RPM, 1 input slot, 3 outputs, 4000 mB water tank), type `annealing`, 80 ticks at 16 RPM, 100 mB water per run. Crafting: 4 Steel Sheets, 2 Shafts, Thermal Mechanism, Item Drain, Steel Casing.

| Input | Output |
|---|---|
| Stainless Sheet | Polished Stainless Sheet |
| Electrical Sheet | 2 Electrical Laminations |
| Weathering Sheet | Weathering Cladding Sheet |
| 2 Armour Sheets | Armour Plate |
| White Iron Ingot | 4 Grinding Balls |
| Silal Ingot | 2 Grate Bars |

Later chats should consume these parts (laminations: Motor Coil; armour plate: chat 8; balls: Ball Mill; grate bars: Silal machines).

## Casing and decor (chat 1)
`SteelVariants.SETS` (order = `PARTS` = `SteelVariantsClient.IDS`): a `util/MetalDecorSet` per metal (casing, encased shaft / cogwheels, plating + slab / stairs / wall, grating, catwalk + stairs, bars, door, lamp). Casing = Andesite Casing + the metal's part (item application). Decor recipes mirror Fortified Steel's.

## Advancements, JEI
`advancement/steel_variants/` (root, one per new alloy, Annealer, casing). JEI: Annealing category, info pages for the Annealer and casings; per-alloy pages come from `UtilityAlloysJEI`. Numbers are copied in lang: change the generator constants and this guide together.

## Not done
No Ponder (chat 10), no Compressed Annealer (chat 9). Never seen in a client; Sable not run (no mixins).
