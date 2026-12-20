# Grand Multiblocks

Package `multiblocks/` (holder `GrandMultiblocks`, enum `MultiblockDef`, `MultiblockControllerBlock(Entity)`, `MultiblockHatchBlock(Entity)`, `KineticPortBlock(Entity)`, `StructureProjectorItem`, `HatchUpgradeItem`, `GrandDisplaySource`), client `multiblocks/client/GrandMultiblocksClient`, JEI `compat/jei/GrandMultiblockCategory` + `GrandMultiblockJEI`, generator `tools/multiblocks/gen_multiblocks.py`. Leaves `industry3/frame/` (`FrameTier`) completely untouched so Industry IV chat 7 can add its frame tiers without conflicts.

## Architecture
- **Passive shells, single ticking controller:** the 15 wall/casing blocks (`MultiblockWallBlock`, plus translucent `greenhouse_frame_glass`) have NO `BlockEntity` and NO ticker. The 10 shared hatches (`MultiblockHatchBlock`, roles in `HatchRole`) also have NO ticker and forward item/fluid capabilities directly to the linked controller. Only the controller ticks (and only while forming or running).
- **Dirty-flag scanning:** controllers scan their exact 3D hollow shell on neighbour change, wrench right-click, `StructureProjectorItem` right-click, or a 20-tick lazy check while unformed. Once formed, hatches and `KineticPortBlock`s are linked and the best `HatchTier` multiplier is cached.
- **Upgradeable shared hatches:** `gm_item_input_hatch`, `gm_item_output_hatch`, `gm_fluid_input_hatch`, `gm_fluid_output_hatch`, `gm_maintenance_hatch`, `gm_redstone_port`, `gm_kinetic_input_port`. Right-click any placed hatch/port with `steel_hatch_upgrade` (2x), `titanium_hatch_upgrade` (4x), `carbon_steel_hatch_upgrade` (6x) or `blazesteel_hatch_upgrade` (8x) to upgrade it in place without rebuilding the shell.
- **Extras:** `structure_projector` (marks missing shell positions using `SableCompat.distanceSqr`), Maintenance Lubricant boost (+25% speed when Lubricant is in the maintenance tank), redstone throttle (1–14 slows, 15 pauses), comparator output (0–14 progress, fill % for `bulk_silo_complex`, 15 stalled), goggles readout, Display Source `grand_multiblock_controller`, JEI `grand_multiblock` category + info pages, advancements `advancement/multiblocks/`.

## Carbon Steel tier and special hatches (More Multiblocks, chat 1)
- **`GrandTier.CARBON_STEEL`** sits between Titanium and Blazesteel: batch 12, tank 12, speed 6 (Blazesteel 16 / 16 / 8). `HatchTier.CARBON_STEEL` is 6x; `canUpgradeTo` compares ordinals, so the enum order is the tier order. New wall `carbon_forge_casing` (Carbon Steel plates + Blast Furnace); no structure uses the tier yet (chat 5 adds them), so there is no `carbon_steel` tier advancement yet.
- Four hatches are new `HatchRole`s on the same block/BE classes (all have the five-tier `tier` property, textures generated):
  - **Parallel Hatch** (`gm_parallel_hatch`): +2 runs per hatch-tier multiplier per cycle, at most 4 count (`MAX_PARALLEL_HATCHES`), each makes the cycle 8% longer (`PARALLEL_SLOWDOWN`) and the run cap rises 64 -> 64 + 16 per hatch. Recipes are still consumed once per run: nothing is multiplied for free.
  - **Muffler Hatch** (`gm_muffler_hatch`): a structure stalled for `VENT_DELAY` = 100 ticks empties gases (tag `createevenmorerecipes:gases`) from its output tanks. Never items, never non-gas fluids.
  - **Heat Input Hatch** (`gm_heat_input_hatch`): `readHeat()` takes the best of the block below the controller and the block below every such hatch (so it can sit on a Heat Pipe). The hatch BE implements `HeatDemander` (forwards the controller's demand), so a Heat Exchanger whose Heat Pipe chain ends under the hatch serves the structure.
  - **Recipe Lock Hatch** (`gm_recipe_lock_hatch`): empty-hand right-click locks the controller to `lastRecipe` (stored by recipe id, `RECIPE_IDS`), sneak clears; only active while the hatch is in the shell. Messages `createevenmorerecipes.gm.lock.*`.
- The controller scan fills `parallelCount/parallelBonus/muffler/heatFeeds/recipeLockHatch` (NBT `ParallelCount` ... for the client goggles). JEI info text per special hatch: `createevenmorerecipes.info.gm.hatch.<id>` (`HatchRole.special()`).

## The 18 multiblocks
- **Frontier (Pre-Bronze, no Bronze/Cast Iron/Steel/Thermal):** `charcoal_pit_mound` (3×3×3), `brick_lime_kiln` (3×4×3), `timber_dry_kiln` (3×3×5).
- **Cast Iron:** `rotary_drum_kiln` (3×3×7), `cupola_melt_tower` (3×5×3, 1:1 scrap remelt), `hyperbolic_cooling_tower` (5×6×5), `bulk_silo_complex` (3×6×3, 54-slot bulk storage).
- **Steel:** `vacuum_degassing_chamber` (3×4×3), `fractionation_column` (3×8×3), `electrolytic_tankhouse` (5×3×7), `greenhouse_dome` (7×5×7), `wastewater_basin` (5×2×7).
- **Titanium:** `air_separation_plant` (5×7×5), `beneficiation_trommel` (3×3×7), `pressure_autoclave_vat` (3×5×3, Titanium, 1:1 Steel→Fortified Steel nitriding).
- **Blazesteel:** `rotary_fusion_kiln` (5×4×9, Ultra/Superheated), `steam_turbine_hall` (3×4×9), `deep_core_rig` (5×9×5, **0 metal multiplication**: deep rock, slag, brine, crude traces only).

## Generator
`python3 tools/multiblocks/gen_multiblocks.py` writes all 44 blocks' textures, blockstates, models, loot tables, mineable tags, crafting recipes, `grand_multiblock` recipes, advancements, and lang keys (via `tools/lang_add.py`). Never hand-edit those files.
