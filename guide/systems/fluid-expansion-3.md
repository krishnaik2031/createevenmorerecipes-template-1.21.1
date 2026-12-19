# Fluid Expansion III update

<!-- tldr -->
**TL;DR** Earth Fluids (chat 1 of 4, built): 22 water / brine / geothermal fluids, aquifers and geothermal fields under chunks, Aquifer Well, Geothermal Well, Rain Catcher, Atmospheric Water Generator, Water Treatment Tower (an Industry III frame machine), Hot Spring world feature and Spa Bath. Later chats (Exotic Chemistry, Power and Thermal, Tiers and extras) are planned in the plan memory, not built.
- Code: `fluids3/` (holder `FluidExpansion3`, one sub-holder per chat: `fluids3/earth/Earth`, client `fluids3/client/FluidExpansion3Client`), JEI `compat/jei/fluids3/`. Generators `tools/fluids3/`: `fe3_fluids.py` table -> `gen_fe3_core.py` (writes `Fluids3.java`, lang, tags), `gen_fe3_earth.py` (wells), `gen_fe3_water.py` (Rain Catcher, Atmospheric Water Generator, Spa Bath, Hot Spring), `gen_fe3_advancements.py`; the Water Treatment Tower is a `FrameMachine` line plus recipes in `tools/industry3/gen_industry3_assets.py`.
- Never hand-edit: `Fluids3.java`, fluid assets from `tools/fluids/gen_fluid_textures.py` (the FE3 table is imported there), the generators' files, advancements `fluids3/`.
- Bites hardest: no metal (Water Treatment recipes give Salt, Sulfur, Sand, Calcite, Glass only); Cast Iron wells keep the Thermal gate (Thermal Mechanism in both recipes); the Geothermal Brine fuel is Heated only, never Ultra; Blazesteel and Oxy-Hydrogen gates untouched.
- **Start with**: "Deposits", "Wells", "Water Treatment Tower", "Heat Exchanger fuel", "Chat 1 as built".
<!-- /tldr -->

## Deposits (`fluids3/earth/EarthDeposits`, `EarthDeposit`)
- A chunk attachment `earth_deposit` (codec `EarthDeposit`), rolled deterministically from `seed ^ chunkPos * 0xC2B2AE3D27D4EB4F` (its own constant, so oil deposits never change). Written on a well's first touch; `peek` / `roll` never load or write (the Seismic Surveyor uses `peek`).
- **Aquifer**: 1 chunk in 4 (1 in 2 when the centre biome is in `#createevenmorerecipes:aquifer_rich`: forests, taigas, rivers, plains, sunflower plains, meadow, swamp), 100-400 B, richness 0.5-1.5, kind by weight FRESH 30 (Artesian Water), HARD 25 (Hard Water), WARM 14 (Warm Water), BRINE 12 (Deep Brine), SULFUR 10 (Sulfur Water), CARBONIC 9 (Carbonic Water); brine x4 in oceans and beaches, sulfur and warm x3 in `geothermal_rich` biomes, hard x2 in badlands. It **recharges** 2 mB/s up to its capacity (`waterNow`: remaining + elapsed/20 x 2, capped; `stamp` 0 with remaining = capacity means never touched). A drained aquifer gives only what recharged.
- **Geothermal field**: 1 chunk in 14 (1 in 4 in `#createevenmorerecipes:geothermal_rich`: badlands, mountains, savanna plateau, windswept savanna, ice spikes, dripstone caves), richness 0.5-1.5, kind 60% liquid (Geothermal Brine), 25% dry steam (Geothermal Steam), 15% sour steam (Fumarole Gas). Never depletes.
- **Seismic Surveyor** (`fluids/crude/SeismicSurveyorBlockEntity`): a second 5x5 grid (`earthRows`) after the oil report: aquifer letter (f h w b s c) and a field mark (T S X), plus own-chunk lines (`earthOwnLines`). Same data in goggles. Old saves read the new arrays as empty.

## Wells (`EarthWellBlock` / `EarthWellBlockEntity`, one block entity class, two block entity types)
- `aquifer_well` and `geothermal_well` (Cast Iron look, no power). Every 10 ticks: rate 200 mB/s x richness (aquifer) or 120 mB/s x field richness (geothermal) into an 8000 mB drain-only tank (`EarthTank`). One active well of each kind per chunk (a static claim map, lapses after 200 ticks). The Geothermal Well must sit at Y 0 or below (status TOO_SHALLOW). Statuses IDLE, PUMPING, FULL, OTHER_WELL, NO_DEPOSIT, TOO_SHALLOW. Goggles and Display Source `earth_well`.
- Recipes (`recipe/crafting/fluids3/`): Aquifer Well = Fluid Tank + Mechanical Pump + 3 gated Cast Iron plates + Thermal Mechanism; Geothermal Well = Aquifer Well + 2 gated Cast Iron plates + Fluid Valve + Thermal Mechanism.

## Heat Exchanger fuel
`Earth.commonSetup` registers Geothermal Brine in `HeatExchangerFuel`: Heated (KINDLED), 8 mB per 60 ticks of work, 1 Salt per 500 mB. Never SEETHING (never Ultra). Geothermal Steam is not a Heat Exchanger fuel (gas).

## Water Treatment Tower (Industry III `water_treatment_tower`, TOWER, body Treatment Stage, special Dosing Chamber)
Standard framework rules (see `industry3.md`); the 17 recipes live in `RECIPES` of `tools/industry3/gen_industry3_assets.py` (`recipe/frame_processing/water_treatment_tower/`): softening (hard water + Salt -> soft water + scale slurry), scale to Calcite, feedwater polish (heated, special 1), potable from artesian / rain + Charcoal / atmospheric + Charcoal, chilled water (soft water + 2 Ice), condensate polish, steam condensing, fumarole scrub (Hydrogen Sulfide + Carbon Dioxide), brine flash (spent brine + silica sol), silica to Glass (heated), deep brine / spent brine / concentrate to Salt, sulfur water to Sulfur, carbonic degas.

## Chat 1 as built (v1.0.58, branch `fluids3-1`)
Package `fluids3/earth/water/` (sub-holder `Water`, generator `tools/fluids3/gen_fe3_water.py`; JEI info via `Water.registerInfo` from `compat/jei/fluids3/EarthJEI`):
- **Rain Catcher** (`rain_catcher`): 4000 mB drain-only Rain Water; every 20 ticks +20 mB when `isRainingAt(above)` and the sky is open, +40 mB in a thunderstorm. Recipe: copper sheets + cauldron + fluid pipe (no gates).
- **Atmospheric Water Generator** (`atmospheric_water_generator`, kinetic, 8 SU per RPM, at least 16 RPM): every 20 ticks `10 x |RPM| / 32 x humidity x cold boost` mB Atmospheric Water into a 4000 mB drain-only tank; humidity = max(0.25, biome downfall), x1.5 in rain; cold boost from an adjacent Cold Plate (`ColdLevel.around`): Chilled 1.5, Frozen 2.5, Cryogenic 3. It is a `ColdDemander` (demands CHILLED while it runs with room in the tank). Recipe: brass sheets, propeller, fluid pipes, Precision Mechanism, brass casing.
- **Spa Bath** (`spa_bath`, blockstate `fill` 0 / 1 water / 2 mud): one 1000 mB tank for Hot Spring Water, Warm Water or Thermal Mud (buckets and pipes fill, nothing drains). Empty-hand soak: 100 mB, 200-tick per-player cooldown. Water: Regeneration II 10 s + cures Poison. Mud: Resistance I 60 s + Regeneration I 10 s + cures Slowness.
- **Hot Spring** (`createevenmorerecipes:hot_spring` feature, rarity 1 in 60, step `lakes`, biomes `#createevenmorerecipes:hot_spring_biomes`: taiga, mountains, badlands, snowy plains, ice spikes, swamp): pool radius 2-3, 2 deep, Hot Spring Water sources, gravel / stone / smooth basalt rim, 25% get a mud pot of 1-3 Thermal Mud. Standing in Hot Spring Water: Regeneration and fire put out; Thermal Mud: slow and Regeneration (`fluids2/PlacedFluids`).
- **Advancements**: `fluids3/` tree (13), generator `gen_fe3_advancements.py`.
- Progression check: the machine-pumped fluids are listed in `OWN_NATURAL_FLUIDS` of `tools/check_progression.py`.

**Deferred (chat 4 or later):** Ponder scenes for chat 1 (none written), Compressed / Parallel / Routed tiers of the new machines, Rain Barrel, visual check of every model and texture in a client, Hot Spring placement in a real world, a Sable run (`check_boot.py --sable`; no new mixin, no global-vs-block position check).

**Verified:** `build_quiet`, `check_all` (28 checks, incl. generated drift), `check_boot` (7 game tests, 154 log lines; only the headless `server.properties` message). Not verified: everything visual, bucket-filling the Spa Bath, wells in a real world.
