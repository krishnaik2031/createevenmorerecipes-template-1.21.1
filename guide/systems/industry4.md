# Industry IV: Carbon Steel

Package `industry4/` (holder `Industry4`, enum `Industry4Kind`, `Industry4Recipe`, `Industry4MachineBlock(Entity)`), JEI `compat/jei/Industry4Category` + `Industry4JEI`, generator `tools/industry4/gen_industry4.py`. Hooked with one line each in `CreateEvenMoreRecipes` (init, commonSetup, capabilities, creative tab) and `CreateEvenMoreRecipesJEI`. Plan: 7 chats (memory `industry-4-plan`); built so far: chat 1 (the metal, its chain and the Rail Mill, v1.0.65), chat 2 (Carbon Steel II: six Carbon Steel machines and their parts, v1.0.67) and chat 3 (the Cast Iron foundry line: six machines, v1.0.68); Ponder for every kind.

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
| Rebar Mill | `rebar_rolling` | 2 / 4 | none | 2 | 14 | none | bottom |
| Spring Coiler | `spring_coiling` | 2 / 2 | none | 4 | 8 | none; has a filter | bottom |
| Edge Grinder | `edge_grinding` | 2 / 2 | 2000 | 2 | 10 | none; has a filter | bottom |
| Wire Rope Walk | `rope_laying` | 2 / 2 | 2000 | 2 | 12 | none | bottom |
| Case-Hardening Bath | `case_hardening` | 2 / 2 | 4000 | 4 | 10 | heat below (recipes ask Heated) | top |
| Gun Barrel Drill | `barrel_drilling` | 2 / 2 | 4000 | 1 | 16 | none; has a filter | bottom |
| Core Oven | `core_baking` | 2 / 2 | 2000 | 4 | 8 | heat below (recipes ask Heated) | top |
| Sand Reclaimer | `sand_reclaiming` | 2 / 2 | 2000 | 4 | 8 | none | bottom |
| Pattern Shop Bench | `pattern_making` | 2 / 2 | none | 2 | 6 | none | bottom |
| Casting Conveyor | `conveyor_casting` | 3 / 4 | 4000 | 4 | 14 | none | bottom |
| Belt Grinder | `belt_grinding` | 2 / 2 | none | 2 | 12 | none | bottom |
| Drill Press | `press_drilling` | 2 / 2 | 2000 | 2 | 12 | none | bottom |

Heat comes from the block below through `AutoclaveHeat.of` with `holdHeat` (Blaze Burners, Thermal heaters, Heat Pipes). JEI: one category per kind, base and Compressed as catalysts, a Vacuum Pump slot for the Remelter, the heat bar and Blaze Burner / Blaze Cake for heated kinds; info pages `info.industry4.<kind id>` on both tiers and `info.industry4.carbon_steel_chain` on the billet, bar and Carbon Steel Sheet Block.

### Recipes (`gen_industry4.py` `machine_recipes()`)
- **Vacuum Arc Remelting:** `gated/ingots/steel` + 25 mB Argon → Degassed Steel Billet (100 t); Titanium Sponge + 100 mB Argon → Titanium Ingot (100 t; the Autoclave takes 250 mB and 200 t Superheated).
- **Cementation (Superheated):** billet + 1 `#coke` (400 t), + 2 Charcoal (600 t), + 1 Carbon Black (300 t), + 1 Petroleum Coke (400 t) → Blister Steel Bar.
- **Quench & Tempering (Heated):** bar + 100 mB Water (200 t), 100 mB Brine (100 t), 50 mB Base Oil (120 t), 50 mB Coolant (80 t) → Carbon Steel Ingot.
- **Rail Rolling:** iron ingot + stick → 5 Rails; gold ingot + redstone + stick → 2 Powered Rails; iron + redstone + stone pressure plate → 2 Detector Rails; iron + redstone torch + stick → 2 Activator Rails; iron nugget + `#create:sleepers` → 1 Track; `gated/nuggets/carbon_steel` + 2 sleepers → 4 Track; `c:plates/iron` + Andesite Alloy → 4 Metal Girders; 2 Steel sheets + 2 Steel ingots → 1 Steel Girder (crafting: 4 + 4 + Chemical Mechanism). No-infinite-metal: the Salvager gives 1 iron nugget per Rail and 4 nuggets per Powered/Detector/Activator Rail, so every rate stays under 9 nuggets per ingot; Track and girders are not salvaged. `rail_rolling` is not in `part_costs.ROUTE_DIRS`, so the Salvager prices do not move.

### Chat 2 recipes (`gen_industry4.py` `chat2_recipes()`, times at 16 RPM)
Yields stay at or under 1.5x the Trip Hammer's (rod 2, spring 2, wire 4 per ingot), like Hardware's crafting alternatives. Steel, iron and titanium rods, chains and iron bars are left out on purpose: the Extruder and the Stamping Press own them (one Fabrication machine per part). Nothing here gives metal back, so the Fabrication loop check (`gen_fabrication_recipes.py`) still passes.
- **Rebar Rolling:** `gated/ingots/steel` → 4 Rebar (60 t); `gated/ingots/<m>` → 3 `<m>_rod` for Carbon Steel and every utility metal (`UTILITY_METALS`, 16; 60 t); `gated/rods/carbon_steel` → 2 Carbon Steel Wire (40 t).
- **Spring Coiling:** `gated/rods/<m>` → 1 `<m>_spring` for the same 16 metals (40 t); 2 Carbon Steel Rods + 1 Carbon Steel Spring → Heavy Coil Spring (120 t). The filter picks plain or heavy (both start from Carbon Steel Rods).
- **Edge Grinding:** Carbon Steel Sheet + Flint → 2 Carbon Steel Blades (160 t, 50 mB Water; 80 t, 25 mB Soluble Oil); 2 sheets + Flint → Carbon Steel Saw Blade (200 / 100 t).
- **Rope Laying:** 6 `gated/wires/carbon_steel` → 2 Wire Rope (160 t, 25 mB Base Oil; 100 t, 10 mB Synthetic Lubricant); 4 String → 4 Rope (40 t; the Loom's `weaving` makes 3).
- **Case Hardening (Heated):** `gated/gears/carbon_steel` → Case-Hardened Gear and `gated/bushings/carbon_steel` → Case-Hardened Bearing Race, each with 50 mB Ammonia (200 t), 100 mB Carbon Monoxide (160 t) or 50 mB Molten Salt (100 t).
- **Barrel Drilling** (no die, unlike the Rifling Bench; 50 mB Soluble Oil, or Sulfurized Cutting Oil at half the time): 1 Carbon Steel Rod → Smoothbore Barrel (100 t) or 2 Gas Tubes (60 t); rod + `gated/bolts/carbon_steel` → Short Rifled Barrel (120 t); 2 rods + `gated/bushings/carbon_steel` → Long Rifled Barrel (200 t); 2 rods + `gated/bushings/titanium_carbide` → Heavy Fluted Barrel (260 t). `recipe/rifling/` stays `tools/tacz/gen_armory.py`'s.
- **Parts** (`Industry4.parts()`, plain items, info page `info.industry4.carbon_steel_parts`): Rebar is in the item tag `createevenmorerecipes:rebar` (`#gated/rods/steel` + `rebar`), which the Formwork's rebar slot now checks (`FormworkBlockEntity.REBAR`; its text is `tools/fluids/gen_concrete.py`'s). Each chat 2 Compressed twin takes 2 of a part instead of 2 bolts (`SIGNATURE`): Rebar Mill ← Case-Hardened Gears, Spring Coiler ← Heavy Coil Springs, Edge Grinder ← Saw Blades, Wire Rope Walk ← Wire Rope, Case-Hardening Bath ← Bearing Races, Gun Barrel Drill ← Carbon Steel Blades. Later chats use them too (Blades for the chat 7 Saw/Drill blade upgrade, Case-Hardened parts for the Bearing Kit / Gearset, Heavy Coil Springs and Wire Rope for the chat 6 Drop Forge / Mass Driver).

### Chat 3 recipes (`gen_industry4.py` `chat3_recipes()`, the Cast Iron foundry line, times at 16 RPM)
Six machines, all Cast Iron (Brass Casing, Cast Iron sheet blocks and gears). The only metal is the Casting Conveyor's Molten Cast Iron at the Blast Furnace's own rate (90 mB an ingot, 10 mB a nugget, 1:1, the mold comes back), so no loop; every other product is a NEW part that no Salvager price or Fabrication ratio knows (`sand_casting`, `rolling` and the Cast Iron parts of Fabrication/Hardware are untouched). Nothing here is in `part_costs.ROUTE_DIRS`.
- **Core Baking (Heated):** 2 Casting Sand + 50 mB Base Oil (200 t), Molasses (160 t) or Starch Slurry (120 t) → 2 Sand Core.
- **Sand Reclaiming:** 3 Spent Foundry Sand + 50 mB Water (100 t) or Brine (60 t) → 2 Casting Sand.
- **Pattern Making:** 2 `#planks` + Andesite Alloy → 2 Housing Pattern (80 t); 1 `#logs` + Andesite Alloy → 3 (120 t).
- **Conveyor Casting** (Molten Cast Iron): `ingot_mold` + 90 mB → Cast Iron Ingot (40 t), `nugget_mold` + 10 mB → Nugget (20 t), `sheet_mold` + 90 mB → Sheet (40 t), each returning its mold; Housing Pattern + Sand Core + 270 mB → Cast Iron Housing + Spent Foundry Sand (120 t).
- **Belt Grinding:** Cast Iron Housing → Ground Cast Iron Housing (100 t); Create `rose_quartz` → `polished_rose_quartz` (60 t).
- **Press Drilling:** Ground Housing + 25 mB Soluble Oil (160 t) or Sulfurized Cutting Oil (80 t) → Machined Cast Iron Housing.
- **Parts** (`Industry4.castIronParts()`, plain items, info page `info.industry4.cast_iron_parts`): Sand Core, Spent Foundry Sand, Housing Pattern, Cast Iron Housing, Ground Cast Iron Housing, Machined Cast Iron Housing. Every chat 3 Compressed twin takes 2 Machined Housings in place of the bolts (`SIGNATURE`). The six twins are in `check_supercompressed.py` `CAST_IRON` (no Supercompressed version until the Fortified Steel chat). Later chats can use the housings (Steel/Titanium frames, chat 7 frame tiers).

### Crafting (`recipe/crafting/industry4/`)
Base `BRB/GMG/BCB`: B sheet block, G `gated/gears`, M Thermal Mechanism, C Titanium Casing, R the kind's part (Remelter: Graphite Electrode, Cementation: Blast Furnace, Q&T: Create Spout, Rail Mill: Rolling Mill). The first three use Titanium (they come before the first Carbon Steel Ingot); the Rail Mill and every chat 2 kind use Carbon Steel (centre part: Rebar Mill the Rail Mill, Spring Coiler the Coil Winder, Edge Grinder a Grindstone, Wire Rope Walk the Mechanical Loom, Case-Hardening Bath the Galvanizing Vat, Gun Barrel Drill the Rifling Bench). Chat 3 kinds use Cast Iron instead (sheet blocks and `gated/gears/cast_iron`, a Brass Casing; centre part: Core Oven a Blast Furnace, Sand Reclaimer a Kinetic Sifter, Pattern Shop Bench a Crafting Table, Casting Conveyor a Sand Caster, Belt Grinder a Belt (`create:belt_connector`), Drill Press a Mechanical Drill). Compressed `GMG/SXS/BSB`: the base machine, 3 sheet blocks, 2 gears, 2 bolts (Titanium for the Remelter, Carbon Steel for the rest) and a Thermal Mechanism (chat 2 twins: 2 of the kind's part, see above, in place of the bolts). All are Thermal-gated through the Thermal Mechanism.

## Assets, advancements, lang
`gen_industry4.py` writes the 32 machine blockstates/models (static frame plus a kind feature, shaft stub where the Kinetic input is) and textures (recoloured `steel_sheet_block.png`), loot tables, the pickaxe tag entries, the billet, bar and chat 2 part textures/models (the Saw Blade is drawn, the rest recoloured), the `rebar` item tag, advancements `advancement/industry4/` (root, degassed, blister, carbon_steel, rail_mill, compressed; chat 2: rebar, heavy_coil_spring, blade, wire_rope, case_hardened, gun_barrel_drill; chat 3: sand_core, housing, machined_housing) and every lang key, through `tools/lang_add.py`. Visuals are unchecked in a client.

## Ponder
`industry4/ponder/` (`Industry4PonderScenes`, `scenes/Industry4Scenes` + `Industry4SceneKit`), hooked in `KineticPonderScenes`, Industry tag and Kinetic Appliances; structures `tools/ponder/industry4.py` (`ponder/industry4/{chain,mills,fluid_machines,foundry_line,finishing}.nbt`). Five scenes, each on the base and Compressed block of its kinds: `industry4/chain` (Remelter with its Vacuum Pump, Cementation Furnace on a Superheated burner, Quench & Temper Line), `industry4/mills` (Rail Mill, Rebar Mill, Spring Coiler, the filter), `industry4/fluid_machines` (Gun Barrel Drill with a tank, Edge Grinder, Wire Rope Walk, Case-Hardening Bath), `industry4/foundry_line` (Core Oven on a burner, Pattern Shop Bench, Casting Conveyor with a tank, Sand Reclaimer), `industry4/finishing` (Belt Grinder, Drill Press with a tank). Numbers in the text are copied from the recipes. Not checked in a client.

## Not built yet
Chats 4-7 (more Steel, Titanium and Blazesteel machines; frame tiers, a Carbon Steel Bearing Kit / Gearset, decor, a blade upgrade). Possible extras: a Carbon Steel fluid tier or canister, Supercompressed versions.
