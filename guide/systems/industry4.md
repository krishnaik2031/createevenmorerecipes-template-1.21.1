# Industry IV: Carbon Steel

Package `industry4/` (holder `Industry4`, enum `Industry4Kind`, `Industry4Recipe`, `Industry4MachineBlock(Entity)`), JEI `compat/jei/Industry4Category` + `Industry4JEI`, generator `tools/industry4/gen_industry4.py`. Hooked with one line each in `CreateEvenMoreRecipes` (init, commonSetup, capabilities, creative tab) and `CreateEvenMoreRecipesJEI`. Plan: 7 chats (memory `industry-4-plan`); chat 1 (this guide so far) is the metal, its chain and the Rail Mill.

## Carbon Steel metal
- `UtilityMetal.CARBON_STEEL` (colour `0xFF3C4C6C`, hardness 7, resistance 9): the full utility part set (ingot, nugget, sheet, rod, gear, bolts, spring, wire, bushing, offcuts, sheet block, bolt keg, rod bundle, gear/spring crates, wire spool), their `c:` and `gated/<form>/carbon_steel` tags and part recipes come from `tools/alloys/gen_alloy_{assets,recipes,polish}.py` (the ramp, the METALS list, the info text). `check_gated_tags.py` knows `carbon_steel`: recipe inputs use the `gated/` tags.
- Tier: Titanium < Carbon Steel < Blazesteel. Every Blazesteel Blend (`recipe/mixing/blazesteel/blazesteel_blend.json`, hand-written) takes **4 Carbon Steel Ingots** (it took 4 Steel before). The ore-line Blazesteel Crystal route (Steel Slurry + Netherite Slurry, `gen_ore_recipes.py`) still skips Carbon Steel: a known gap.
- **Molten Carbon Steel** (`Industry4.MOLTEN_CARBON_STEEL`, `OreProcessing.molten`, tint `0xFF5A6E96`): ingot remelt in a superheated Mixer (90 mB, `recipe/mixing/industry4/`), casts in the Slag Molds (ingot 90, nugget 10, sheet 90, sheet block 810 mB; `recipe/compacting/industry4/`).
- **The chain, 1 Steel Ingot = 1 Carbon Steel Ingot, nothing turns it back:** Steel Ingot + 25 mB Argon → Degassed Steel Billet (Vacuum Arc Remelter) → + carbon → Blister Steel Bar (Cementation Furnace, Superheated) → + quench fluid → Carbon Steel Ingot (Quench & Temper Line, Heated). There is no Quench Oil fluid in the mod (Iron Works planned one, never built): water, brine, Base Oil and Coolant quench instead.

## Machines (Industry4Kind)
One shared block/BE (`Industry4MachineBlockEntity extends WorkshopMachineBlockEntity`, `HeatDemander`), one recipe type per kind (`createevenmorerecipes:<recipeName>`, dir `recipe/<recipeName>/`, the whole dir owned by the generator). Each kind has a base and a Compressed block (`compressed_<id>`: 2x speed, 8x stress, 16 runs per cycle, 8x tank, twice the output slots: `MachineLayout.compressed()`). Recipes are cached per kind (sorted by id, rebuilt when the RecipeManager changes); heat and vacuum are scanned on lazy tick and neighbour change only. While heat or vacuum is missing, progress holds just short of done and nothing is used (status NEEDS_HEAT, goggles text `industry4.needs_heat` / `needs_vacuum`). Times are ticks at 16 RPM.

| Kind | Recipe type | In / out slots | Tank | Runs | SU/RPM | Needs | Shaft |
|---|---|---|---|---|---|---|---|
| Vacuum Arc Remelter | `vacuum_arc_remelting` | 2 / 2 | 4000 | 1 | 12 | a running Vacuum Pump (≥32 RPM, not overstressed) on a horizontal side | bottom |
| Cementation Furnace | `cementation` | 2 / 4 | none | 4 | 8 | heat below (recipes ask Superheated) | top |
| Quench & Temper Line | `quench_tempering` | 1 / 2 | 4000 | 1 | 10 | heat below (recipes ask Heated) | top |
| Rail Mill | `rail_rolling` | 3 / 4 | none | 1 | 16 | none; has a filter | bottom |

Heat comes from the block below through `AutoclaveHeat.of` with `holdHeat` (Blaze Burners, Thermal heaters, Heat Pipes). JEI: one category per kind, base and Compressed as catalysts, a Vacuum Pump slot for the Remelter, the heat bar and Blaze Burner / Blaze Cake for heated kinds; info pages `info.industry4.<kind id>` on both tiers and `info.industry4.carbon_steel_chain` on the billet, bar and Carbon Steel Sheet Block.

### Recipes (`gen_industry4.py` `machine_recipes()`)
- **Vacuum Arc Remelting:** `gated/ingots/steel` + 25 mB Argon → Degassed Steel Billet (100 t); Titanium Sponge + 100 mB Argon → Titanium Ingot (100 t; the Autoclave takes 250 mB and 200 t Superheated).
- **Cementation (Superheated):** billet + 1 `#coke` (400 t), + 2 Charcoal (600 t), + 1 Carbon Black (300 t), + 1 Petroleum Coke (400 t) → Blister Steel Bar.
- **Quench & Tempering (Heated):** bar + 100 mB Water (200 t), 100 mB Brine (100 t), 50 mB Base Oil (120 t), 50 mB Coolant (80 t) → Carbon Steel Ingot.
- **Rail Rolling:** iron ingot + stick → 5 Rails; gold ingot + redstone + stick → 2 Powered Rails; iron + redstone + stone pressure plate → 2 Detector Rails; iron + redstone torch + stick → 2 Activator Rails; iron nugget + `#create:sleepers` → 1 Track; `gated/nuggets/carbon_steel` + 2 sleepers → 4 Track; `c:plates/iron` + Andesite Alloy → 4 Metal Girders; 2 Steel sheets + 2 Steel ingots → 1 Steel Girder (crafting: 4 + 4 + Chemical Mechanism). No-infinite-metal: the Salvager gives 1 iron nugget per Rail and 4 nuggets per Powered/Detector/Activator Rail, so every rate stays under 9 nuggets per ingot; Track and girders are not salvaged. `rail_rolling` is not in `part_costs.ROUTE_DIRS`, so the Salvager prices do not move.

### Crafting (`recipe/crafting/industry4/`)
Base `BRB/GMG/BCB`: B sheet block, G `gated/gears`, M Thermal Mechanism, C Titanium Casing, R the kind's part (Remelter: Graphite Electrode, Cementation: Blast Furnace, Q&T: Create Spout, Rail Mill: Rolling Mill). The first three use Titanium (they come before the first Carbon Steel Ingot), the Rail Mill uses Carbon Steel. Compressed `GMG/SXS/BSB`: the base machine, 3 sheet blocks, 2 gears, 2 bolts (Titanium for the Remelter, Carbon Steel for the rest) and a Thermal Mechanism. All are Thermal-gated through the Thermal Mechanism.

## Assets, advancements, lang
`gen_industry4.py` writes the 8 machine blockstates/models (static frame plus a kind feature, shaft stub where the Kinetic input is) and textures (recoloured `steel_sheet_block.png`), loot tables, the pickaxe tag entries, the billet and bar textures/models, advancements `advancement/industry4/` (root, degassed, blister, carbon_steel, rail_mill, compressed) and every lang key, through `tools/lang_add.py`. Visuals are unchecked in a client.

## Not built yet
Ponder for these machines, chats 2-7 (more Cast Iron, Steel, Titanium, Carbon Steel and Blazesteel machines; frame tiers, a Carbon Steel Bearing Kit / Gearset, decor, a blade upgrade). Possible extras: a Carbon Steel fluid tier or canister, Supercompressed versions.
